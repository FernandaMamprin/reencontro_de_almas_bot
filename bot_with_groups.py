#!/usr/bin/env python3
"""
Bot Telegram para Vedanta/Ashram - Com Agrupamento
Versao final com agrupamento de Sevakas por data de disponibilidade
"""

import logging
import os
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes
)

from google_sheets_manager import GoogleSheetsManager
from message_generator_v2 import MessageGeneratorV2
from approval_logic import ApprovalLogic, ApprovalStatus
from group_manager_v2 import GroupManagerV2

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = int(os.getenv('ADMIN_ID', '0'))
GOOGLE_SHEETS_ID = os.getenv('GOOGLE_SHEETS_ID', '')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

class VedantaBotWithGroups:
    """Bot com agrupamento de Sevakas"""
    
    def __init__(self, token):
        self.token = token
        self.application = Application.builder().token(token).build()
        
        self.sheets_manager = GoogleSheetsManager(
            sheet_id=GOOGLE_SHEETS_ID
        )
        self.message_generator = MessageGeneratorV2(api_key=OPENAI_API_KEY)
        self.group_manager = GroupManagerV2()
        
        self.pending_messages = {}
        self.processed_sevakas = set()
        
        self.setup_handlers()
    
    def setup_handlers(self):
        """Configura handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        self.application.add_handler(CommandHandler("groups", self.groups_command))
        self.application.add_handler(CommandHandler("check_forms", self.check_forms_command))
        
        self.application.add_handler(CallbackQueryHandler(self.approve_message, pattern="^approve_"))
        self.application.add_handler(CallbackQueryHandler(self.reject_message, pattern="^reject_"))
        self.application.add_handler(CallbackQueryHandler(self.confirm_send, pattern="^confirm_send_"))
        
        self.application.job_queue.run_repeating(
            self.check_new_responses,
            interval=60,
            first=10
        )
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /start"""
        user = update.effective_user
        
        if update.effective_user.id != ADMIN_ID:
            await update.message.reply_text("Acesso negado.")
            return
        
        message = f"""
🙏 Bot Vedanta/Ashram com Agrupamento

Ola {user.first_name}!

Funcionalidades:
✨ Detecta novos Sevakas
📋 Mostra informacoes criticas
🤖 Sugere aprovacao/rejeicao
💬 Gera mensagens personalizadas
👥 Agrupa por data de disponibilidade
🔔 Notifica quando grupo completa

Comandos:
/start - Inicia
/help - Ajuda
/status - Status
/groups - Ver grupos
/check_forms - Verificar respostas
        """
        await update.message.reply_text(message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /help"""
        help_text = """
Comandos:
/start - Inicia o bot
/help - Mostra ajuda
/status - Status do bot
/groups - Mostra resumo dos grupos
/check_forms - Verifica respostas agora

Funcionalidades:
- Agrupamento automatico por data
- Sugestoes de aprovacao/rejeicao
- Mensagens personalizadas
- Notificacao de grupos completos
        """
        await update.message.reply_text(help_text)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /status"""
        status_text = f"""
Status do Bot: ONLINE

Google Sheets: {"Conectado" if GOOGLE_SHEETS_ID else "Nao configurado"}
OpenAI: {"Ativo" if OPENAI_API_KEY else "Desativado"}
Mensagens pendentes: {len(self.pending_messages)}
Sevakas processados: {len(self.processed_sevakas)}
Grupos criados: {len(self.group_manager.groups)}
        """
        await update.message.reply_text(status_text)
    
    async def groups_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /groups - Mostra resumo dos grupos"""
        summary = self.group_manager.get_group_summary()
        await update.message.reply_text(summary)
    
    async def check_forms_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /check_forms"""
        await update.message.reply_text("Verificando novas respostas...")
        
        responses = self.sheets_manager.get_new_responses()
        
        if not responses:
            await update.message.reply_text("Nenhuma nova resposta.")
            return
        
        await update.message.reply_text(f"Encontradas {len(responses)} resposta(s)!")
        
        for response in responses:
            await self.process_sevaka_response(update, response)
    
    async def process_sevaka_response(self, update: Update, sevaka_data: dict):
        """Processa resposta de um novo Sevaka"""
        sevaka_id = f"{sevaka_data.get('First name', 'Unknown')}_{sevaka_data.get('row_number', 0)}"
        
        if sevaka_id in self.processed_sevakas:
            return
        
        self.processed_sevakas.add(sevaka_id)
        
        # Verificar aprovacao
        approval_status, reason, critical_data = ApprovalLogic.check_approval(sevaka_data)
        
        # Adicionar ao grupo
        start_date, end_date = self.group_manager.add_sevaka_to_group(sevaka_data)
        
        # Formatar informacoes criticas
        critical_info = ApprovalLogic.format_critical_info(critical_data, approval_status)
        
        # Adicionar informacao de grupo
        if start_date and end_date:
            critical_info += f"\n\n📅 **GRUPO:** {start_date} a {end_date}\n"
            group_count = self.group_manager.group_status[start_date]['count']
            critical_info += f"👥 **Sevakas no grupo:** {group_count}/10\n"
        
        # Gerar mensagens
        approval_message = self.message_generator.generate_approval_message(sevaka_data)
        rejection_message = self.message_generator.generate_rejection_message(sevaka_data)
        
        # Criar ID unico
        message_id = f"{sevaka_id}_{datetime.now().timestamp()}"
        
        # Armazenar dados
        self.pending_messages[message_id] = {
            'sevaka_data': sevaka_data,
            'approval_message': approval_message,
            'rejection_message': rejection_message,
            'approval_status': approval_status,
            'critical_data': critical_data,
            'sevaka_id': sevaka_id,
            'group_key': start_date
        }
        
        # Criar botoes
        keyboard = [
            [
                InlineKeyboardButton("Aprovar", callback_data=f"approve_{message_id}"),
                InlineKeyboardButton("Rejeitar", callback_data=f"reject_{message_id}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Enviar notificacao
        notification = f"""
NOVO SEVAKA!

{critical_info}

---

Mensagem de Aprovacao:
{approval_message}

---

Mensagem de Rejeicao:
{rejection_message}

---

O que voce quer fazer?
        """
        
        await update.message.reply_text(notification, reply_markup=reply_markup)
        
        # Verificar se grupo completou
        completed = self.group_manager.check_group_completion()
        for group_key, message in completed:
            await update.message.reply_text(message)
    
    async def approve_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Aprova mensagem"""
        query = update.callback_query
        await query.answer()
        
        message_id = query.data.replace("approve_", "")
        
        if message_id not in self.pending_messages:
            await query.edit_message_text(text="Mensagem nao encontrada.")
            return
        
        pending = self.pending_messages[message_id]
        message_text = pending['approval_message']
        
        keyboard = [
            [
                InlineKeyboardButton("Confirmar Envio", callback_data=f"confirm_send_{message_id}_approval"),
                InlineKeyboardButton("Cancelar", callback_data=f"reject_{message_id}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        confirmation_text = f"""
Voce selecionou: APROVAR

Mensagem que sera enviada:

{message_text}

---

Deseja confirmar?
        """
        
        await query.edit_message_text(text=confirmation_text, reply_markup=reply_markup)
    
    async def reject_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Rejeita mensagem"""
        query = update.callback_query
        await query.answer()
        
        message_id = query.data.replace("reject_", "")
        
        if message_id not in self.pending_messages:
            await query.edit_message_text(text="Mensagem nao encontrada.")
            return
        
        pending = self.pending_messages[message_id]
        message_text = pending['rejection_message']
        
        keyboard = [
            [
                InlineKeyboardButton("Confirmar Envio", callback_data=f"confirm_send_{message_id}_rejection"),
                InlineKeyboardButton("Cancelar", callback_data=f"approve_{message_id}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        confirmation_text = f"""
Voce selecionou: REJEITAR

Mensagem que sera enviada:

{message_text}

---

Deseja confirmar?
        """
        
        await query.edit_message_text(text=confirmation_text, reply_markup=reply_markup)
    
    async def confirm_send(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Confirma envio"""
        query = update.callback_query
        await query.answer()
        
        callback_data = query.data.replace("confirm_send_", "")
        parts = callback_data.rsplit("_", 1)
        
        if len(parts) != 2:
            await query.edit_message_text(text="Erro ao processar.")
            return
        
        message_id, message_type = parts
        
        if message_id not in self.pending_messages:
            await query.edit_message_text(text="Mensagem nao encontrada.")
            return
        
        pending = self.pending_messages[message_id]
        sevaka_data = pending['sevaka_data']
        
        if message_type == "approval":
            status = "APROVADO"
        else:
            status = "NAO APROVADO"
        
        await query.edit_message_text(
            text=f"{status}\n\nMensagem enviada para {sevaka_data.get('First name', 'Sevaka')}!"
        )
        
        del self.pending_messages[message_id]
        logger.info(f"Mensagem enviada para {sevaka_data.get('First name', 'Unknown')}")
    
    async def check_new_responses(self, context: ContextTypes.DEFAULT_TYPE):
        """Verifica novas respostas periodicamente"""
        try:
            responses = self.sheets_manager.get_new_responses()
            
            if responses and ADMIN_ID:
                for response in responses:
                    sevaka_id = f"{response.get('First name', 'Unknown')}_{response.get('row_number', 0)}"
                    
                    if sevaka_id not in self.processed_sevakas:
                        # Processar Sevaka
                        approval_status, reason, critical_data = ApprovalLogic.check_approval(response)
                        
                        # Adicionar ao grupo
                        start_date, end_date = self.group_manager.add_sevaka_to_group(response)
                        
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
                            'sevaka_id': sevaka_id,
                            'group_key': start_date
                        }
                        self.processed_sevakas.add(sevaka_id)
                        
                        # Formatar notificacao
                        critical_info = ApprovalLogic.format_critical_info(critical_data, approval_status)
                        
                        if start_date and end_date:
                            critical_info += f"\n\nGRUPO: {start_date} a {end_date}\n"
                            group_count = self.group_manager.group_status[start_date]['count']
                            critical_info += f"Sevakas no grupo: {group_count}/10\n"
                        
                        keyboard = [
                            [
                                InlineKeyboardButton("Aprovar", callback_data=f"approve_{message_id}"),
                                InlineKeyboardButton("Rejeitar", callback_data=f"reject_{message_id}")
                            ]
                        ]
                        reply_markup = InlineKeyboardMarkup(keyboard)
                        
                        notification = f"""
NOVO SEVAKA!

{critical_info}

---

Mensagem de Aprovacao:
{approval_message}

---

Mensagem de Rejeicao:
{rejection_message}

---

O que voce quer fazer?
                        """
                        
                        await context.bot.send_message(
                            chat_id=ADMIN_ID,
                            text=notification,
                            reply_markup=reply_markup
                        )
                        
                        # Verificar completacao
                        completed = self.group_manager.check_group_completion()
                        for group_key, message in completed:
                            await context.bot.send_message(
                                chat_id=ADMIN_ID,
                                text=message
                            )
        
        except Exception as e:
            logger.error(f"Erro ao verificar respostas: {e}")
    
    def run(self):
        """Inicia o bot"""
        logger.info("Iniciando bot com agrupamento...")
        logger.info(f"Admin ID: {ADMIN_ID}")
        logger.info(f"Google Sheets: {GOOGLE_SHEETS_ID if GOOGLE_SHEETS_ID else 'Nao configurado'}")
        
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

def main():
    """Funcao principal"""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN nao configurado!")
        return
    
    if not ADMIN_ID or ADMIN_ID == 0:
        logger.error("ADMIN_ID nao configurado!")
        return
    
    bot = VedantaBotWithGroups(BOT_TOKEN)
    bot.run()

if __name__ == '__main__':
    main()
