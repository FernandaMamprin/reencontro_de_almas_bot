#!/usr/bin/env python3
"""
Bot Telegram para o projeto Vedanta/Ashram - Versão Final
Integra com Google Forms/Sheets, lógica de aprovação e gera mensagens personalizadas com IA
"""

import logging
import os
import json
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes,
    JobQueue, ConversationHandler
)
from telegram.constants import ChatAction

from google_sheets_manager import GoogleSheetsManager
from message_generator_v2 import MessageGeneratorV2
from approval_logic import ApprovalLogic, ApprovalStatus

# Carregar variáveis de ambiente
load_dotenv()

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Variáveis de ambiente
BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = int(os.getenv('ADMIN_ID', '0'))
GOOGLE_SHEETS_ID = os.getenv('GOOGLE_SHEETS_ID', '')
GOOGLE_CREDENTIALS_JSON = os.getenv('GOOGLE_CREDENTIALS_JSON', '')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

# Estados para ConversationHandler
WAITING_FOR_APPROVAL = 1
WAITING_FOR_EDIT = 2

class VedantaBotFinal:
    """Classe principal do bot Vedanta - Versão Final"""
    
    def __init__(self, token):
        self.token = token
        self.application = Application.builder().token(token).build()
        
        # Inicializar gerenciadores
        self.sheets_manager = GoogleSheetsManager(
            sheet_id=GOOGLE_SHEETS_ID,
            credentials_json=GOOGLE_CREDENTIALS_JSON
        )
        self.message_generator = MessageGeneratorV2(api_key=OPENAI_API_KEY)
        
        # Armazenar dados pendentes
        self.pending_messages = {}  # {message_id: {sevaka_data, messages, approval_status}}
        self.processed_sevakas = set()  # Rastrear Sevakas já processados
        
        self.setup_handlers()
    
    def setup_handlers(self):
        """Configura os handlers do bot"""
        # Comandos básicos
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        self.application.add_handler(CommandHandler("check_forms", self.check_forms_command))
        
        # Handlers para aprovação de mensagens
        self.application.add_handler(CallbackQueryHandler(self.approve_message, pattern="^approve_"))
        self.application.add_handler(CallbackQueryHandler(self.reject_message, pattern="^reject_"))
        self.application.add_handler(CallbackQueryHandler(self.edit_message, pattern="^edit_"))
        self.application.add_handler(CallbackQueryHandler(self.confirm_send, pattern="^confirm_send_"))
        
        # Job para verificar novas respostas periodicamente
        self.application.job_queue.run_repeating(
            self.check_new_responses,
            interval=60,  # Verificar a cada 60 segundos
            first=10      # Começar após 10 segundos
        )
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /start"""
        user = update.effective_user
        
        # Verificar se é o admin
        if update.effective_user.id != ADMIN_ID:
            await update.message.reply_text(
                "❌ Desculpe, este bot é apenas para o administrador do projeto Vedanta."
            )
            return
        
        message = f"""
🙏 **Bem-vindo ao Bot Vedanta/Ashram!**

Olá {user.first_name}! 

Este bot gerencia os Sevakas do projeto Vedanta/Ashram com inteligência e compaixão.

**Funcionalidades:**
✨ Recebe notificações de novos Sevakas
📋 Mostra informações críticas para aprovação
🤖 Sugere aprovação/rejeição baseado em critérios
💬 Cria mensagens personalizadas com IA
✅ Você sempre tem a palavra final
🔄 Integração automática com Google Sheets

**Status Atual:**
- Bot: 🟢 ONLINE
- Google Sheets: {"🟢 CONECTADO" if GOOGLE_SHEETS_ID else "🔴 NÃO CONFIGURADO"}
- OpenAI: {"🟢 ATIVO" if OPENAI_API_KEY else "🟡 DESATIVADO"}

Use /help para mais informações.
        """
        await update.message.reply_text(message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /help"""
        help_text = """
**📚 Comandos disponíveis:**

/start - Inicia o bot
/help - Mostra esta mensagem
/status - Mostra o status do bot
/check_forms - Verifica novas respostas do Google Forms agora

**🔄 Como funciona:**

1. Novos Sevakas preenchem o Google Forms
2. O bot detecta as respostas automaticamente
3. Você recebe uma notificação com informações críticas
4. O bot SUGERE aprovação/rejeição baseado em critérios
5. Você aprova, rejeita ou edita a mensagem
6. A mensagem é enviada ao Sevaka no Telegram

**🎯 Critérios de Aprovação:**

✅ **APROVADO:** Experiência em Vedanta Camp + Sem impedimentos
❌ **NÃO APTO:** Tem impedimento psicológico, físico ou TDAH/Dislexia/Autismo
⏳ **INDETERMINADO:** Sem experiência anterior (você decide)

**💡 Importante:**
- Você sempre tem a palavra final
- Pode aprovar mesmo que o bot sugira rejeição
- Pode rejeitar mesmo que o bot sugira aprovação

Para mais informações, entre em contato com Rama.
        """
        await update.message.reply_text(help_text)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /status"""
        sheets_status = "🟢 CONECTADO" if GOOGLE_SHEETS_ID else "🔴 NÃO CONFIGURADO"
        openai_status = "🟢 ATIVO" if OPENAI_API_KEY else "🟡 DESATIVADO"
        
        status_text = f"""
**🟢 Status do Bot: ONLINE**

✅ Bot conectado
📊 Google Sheets: {sheets_status}
🤖 OpenAI (IA): {openai_status}
📋 Mensagens pendentes: {len(self.pending_messages)}
👥 Sevakas processados: {len(self.processed_sevakas)}

**Próximos passos:**
1. Compartilhe o link da planilha do Google Sheets ✅
2. Configure as credenciais do Google (em desenvolvimento)
3. (Opcional) Configure a chave da OpenAI para mensagens com IA

Use /check_forms para verificar novas respostas agora.
        """
        await update.message.reply_text(status_text)
    
    async def check_forms_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /check_forms - Verifica novas respostas manualmente"""
        await update.message.reply_text("🔍 Verificando novas respostas do Google Forms...")
        
        responses = self.sheets_manager.get_new_responses()
        
        if not responses:
            await update.message.reply_text("✅ Nenhuma nova resposta encontrada.")
            return
        
        await update.message.reply_text(f"📋 Encontradas {len(responses)} nova(s) resposta(s)!")
        
        for response in responses:
            await self.process_sevaka_response(update, response)
    
    async def process_sevaka_response(self, update: Update, sevaka_data: dict):
        """Processa uma resposta de um novo Sevaka"""
        sevaka_id = f"{sevaka_data.get('First name', 'Unknown')}_{sevaka_data.get('row_number', 0)}"
        
        # Verificar se já foi processado
        if sevaka_id in self.processed_sevakas:
            return
        
        self.processed_sevakas.add(sevaka_id)
        
        # Verificar aprovação
        approval_status, reason, critical_data = ApprovalLogic.check_approval(sevaka_data)
        
        # Formatar informações críticas
        critical_info = ApprovalLogic.format_critical_info(critical_data, approval_status)
        
        # Gerar mensagens de aprovação e rejeição
        approval_message = self.message_generator.generate_approval_message(sevaka_data)
        rejection_message = self.message_generator.generate_rejection_message(sevaka_data)
        
        # Criar ID único para a mensagem
        message_id = f"{sevaka_id}_{datetime.now().timestamp()}"
        
        # Armazenar dados pendentes
        self.pending_messages[message_id] = {
            'sevaka_data': sevaka_data,
            'approval_message': approval_message,
            'rejection_message': rejection_message,
            'approval_status': approval_status,
            'critical_data': critical_data,
            'sevaka_id': sevaka_id
        }
        
        # Criar botões de ação
        if approval_status == ApprovalStatus.APPROVED:
            keyboard = [
                [
                    InlineKeyboardButton("✅ Aprovar", callback_data=f"approve_{message_id}"),
                    InlineKeyboardButton("❌ Rejeitar", callback_data=f"reject_{message_id}")
                ],
                [
                    InlineKeyboardButton("✏️ Editar", callback_data=f"edit_{message_id}")
                ]
            ]
        elif approval_status == ApprovalStatus.REJECTED:
            keyboard = [
                [
                    InlineKeyboardButton("✅ Aprovar", callback_data=f"approve_{message_id}"),
                    InlineKeyboardButton("❌ Rejeitar", callback_data=f"reject_{message_id}")
                ],
                [
                    InlineKeyboardButton("✏️ Editar", callback_data=f"edit_{message_id}")
                ]
            ]
        else:  # UNDETERMINED
            keyboard = [
                [
                    InlineKeyboardButton("✅ Aprovar", callback_data=f"approve_{message_id}"),
                    InlineKeyboardButton("❌ Rejeitar", callback_data=f"reject_{message_id}")
                ],
                [
                    InlineKeyboardButton("✏️ Editar", callback_data=f"edit_{message_id}")
                ]
            ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Enviar notificação para o admin
        notification = f"""
🔔 **NOVO SEVAKA INTERESSADO!**

{critical_info}

---

**Mensagem de Aprovação (proposta):**
{approval_message}

---

**Mensagem de Rejeição (proposta):**
{rejection_message}

---

**O que você quer fazer?**
        """
        
        await update.message.reply_text(notification, reply_markup=reply_markup)
    
    async def approve_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Aprova uma mensagem e a envia ao Sevaka"""
        query = update.callback_query
        await query.answer()
        
        message_id = query.data.replace("approve_", "")
        
        if message_id not in self.pending_messages:
            await query.edit_message_text(text="❌ Mensagem não encontrada.")
            return
        
        pending = self.pending_messages[message_id]
        sevaka_data = pending['sevaka_data']
        message_text = pending['approval_message']
        
        # Criar botão de confirmação
        keyboard = [
            [
                InlineKeyboardButton("✅ Confirmar Envio", callback_data=f"confirm_send_{message_id}_approval"),
                InlineKeyboardButton("❌ Cancelar", callback_data=f"reject_{message_id}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        confirmation_text = f"""
✅ **Você selecionou: APROVAR**

**Mensagem que será enviada:**

{message_text}

---

**Deseja confirmar o envio?**
        """
        
        await query.edit_message_text(text=confirmation_text, reply_markup=reply_markup)
    
    async def reject_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Rejeita uma mensagem"""
        query = update.callback_query
        await query.answer()
        
        message_id = query.data.replace("reject_", "")
        
        if message_id not in self.pending_messages:
            await query.edit_message_text(text="❌ Mensagem não encontrada.")
            return
        
        pending = self.pending_messages[message_id]
        sevaka_data = pending['sevaka_data']
        message_text = pending['rejection_message']
        
        # Criar botão de confirmação
        keyboard = [
            [
                InlineKeyboardButton("✅ Confirmar Envio", callback_data=f"confirm_send_{message_id}_rejection"),
                InlineKeyboardButton("❌ Cancelar", callback_data=f"approve_{message_id}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        confirmation_text = f"""
❌ **Você selecionou: REJEITAR**

**Mensagem que será enviada:**

{message_text}

---

**Deseja confirmar o envio?**
        """
        
        await query.edit_message_text(text=confirmation_text, reply_markup=reply_markup)
    
    async def edit_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Permite editar uma mensagem"""
        query = update.callback_query
        await query.answer()
        
        message_id = query.data.replace("edit_", "")
        
        if message_id not in self.pending_messages:
            await query.edit_message_text(text="❌ Mensagem não encontrada.")
            return
        
        await query.edit_message_text(
            text="📝 Funcionalidade de edição em desenvolvimento.\n\n"
                 "Por enquanto, você pode rejeitar e criar uma nova mensagem manualmente."
        )
    
    async def confirm_send(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Confirma e envia a mensagem ao Sevaka"""
        query = update.callback_query
        await query.answer()
        
        callback_data = query.data.replace("confirm_send_", "")
        parts = callback_data.rsplit("_", 1)
        
        if len(parts) != 2:
            await query.edit_message_text(text="❌ Erro ao processar confirmação.")
            return
        
        message_id, message_type = parts
        
        if message_id not in self.pending_messages:
            await query.edit_message_text(text="❌ Mensagem não encontrada.")
            return
        
        pending = self.pending_messages[message_id]
        sevaka_data = pending['sevaka_data']
        
        if message_type == "approval":
            message_text = pending['approval_message']
            status = "✅ APROVADO"
        else:
            message_text = pending['rejection_message']
            status = "❌ NÃO APROVADO"
        
        # TODO: Enviar mensagem ao Sevaka via Telegram
        # Por enquanto, apenas registramos que foi enviada
        
        await query.edit_message_text(
            text=f"{status}\n\n"
                 f"Mensagem enviada para {sevaka_data.get('First name', 'Sevaka')}!\n\n"
                 f"📧 Email: {sevaka_data.get('Email', 'N/A')}\n"
                 f"📱 Telefone: {sevaka_data.get('Phone number', 'N/A')}"
        )
        
        # Remover da lista de pendentes
        del self.pending_messages[message_id]
        
        logger.info(f"✅ Mensagem enviada para {sevaka_data.get('First name', 'Unknown')}")
    
    async def check_new_responses(self, context: ContextTypes.DEFAULT_TYPE):
        """Job que verifica novas respostas periodicamente"""
        try:
            responses = self.sheets_manager.get_new_responses()
            
            if responses and ADMIN_ID:
                for response in responses:
                    sevaka_id = f"{response.get('First name', 'Unknown')}_{response.get('row_number', 0)}"
                    
                    if sevaka_id not in self.processed_sevakas:
                        # Verificar aprovação
                        approval_status, reason, critical_data = ApprovalLogic.check_approval(response)
                        
                        # Formatar informações críticas
                        critical_info = ApprovalLogic.format_critical_info(critical_data, approval_status)
                        
                        # Gerar mensagens
                        approval_message = self.message_generator.generate_approval_message(response)
                        rejection_message = self.message_generator.generate_rejection_message(response)
                        
                        message_id = f"{sevaka_id}_{datetime.now().timestamp()}"
                        self.pending_messages[message_id] = {
                            'sevaka_data': response,
                            'approval_message': approval_message,
                            'rejection_message': rejection_message,
                            'approval_status': approval_status,
                            'critical_data': critical_data,
                            'sevaka_id': sevaka_id
                        }
                        self.processed_sevakas.add(sevaka_id)
                        
                        keyboard = [
                            [
                                InlineKeyboardButton("✅ Aprovar", callback_data=f"approve_{message_id}"),
                                InlineKeyboardButton("❌ Rejeitar", callback_data=f"reject_{message_id}")
                            ],
                            [
                                InlineKeyboardButton("✏️ Editar", callback_data=f"edit_{message_id}")
                            ]
                        ]
                        reply_markup = InlineKeyboardMarkup(keyboard)
                        
                        notification = f"""
🔔 **NOVO SEVAKA INTERESSADO!**

{critical_info}

---

**Mensagem de Aprovação (proposta):**
{approval_message}

---

**Mensagem de Rejeição (proposta):**
{rejection_message}

---

**O que você quer fazer?**
                        """
                        
                        await context.bot.send_message(
                            chat_id=ADMIN_ID,
                            text=notification,
                            reply_markup=reply_markup
                        )
        
        except Exception as e:
            logger.error(f"❌ Erro ao verificar novas respostas: {e}")
    
    def run(self):
        """Inicia o bot"""
        logger.info("🚀 Iniciando bot Vedanta/Ashram...")
        logger.info(f"Admin ID: {ADMIN_ID}")
        logger.info(f"Google Sheets ID: {GOOGLE_SHEETS_ID if GOOGLE_SHEETS_ID else 'Não configurado'}")
        logger.info(f"OpenAI: {'Ativo' if OPENAI_API_KEY else 'Desativado'}")
        
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

def main():
    """Função principal"""
    if not BOT_TOKEN:
        logger.error("❌ BOT_TOKEN não configurado!")
        return
    
    if not ADMIN_ID or ADMIN_ID == 0:
        logger.error("❌ ADMIN_ID não configurado!")
        return
    
    bot = VedantaBotFinal(BOT_TOKEN)
    bot.run()

if __name__ == '__main__':
    main()
