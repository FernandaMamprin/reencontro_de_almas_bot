#!/usr/bin/env python3
"""
Bot Telegram para o projeto Reencontro de Almas
Integra com Google Forms/Sheets para gerenciar Sevakas
"""

import logging
import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, ConversationHandler
from telegram.constants import ChatAction

# Carregar variáveis de ambiente
load_dotenv()

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Variáveis de ambiente
BOT_TOKEN = os.getenv('BOT_TOKEN', '8770114318:AAFsYRpVU4389bZhXYmFHhhTmWh2J-Ntvyo')
ADMIN_ID = os.getenv('ADMIN_ID', '1234567890')  # Será atualizado com o ID real de @FernandaMamprin
GOOGLE_SHEETS_ID = os.getenv('GOOGLE_SHEETS_ID', '')

# Estados para ConversationHandler
WAITING_FOR_APPROVAL = 1
WAITING_FOR_EDIT = 2

class ReecontroBot:
    """Classe principal do bot Reencontro de Almas"""
    
    def __init__(self, token):
        self.token = token
        self.application = Application.builder().token(token).build()
        self.pending_messages = {}  # Armazena mensagens pendentes de aprovação
        self.setup_handlers()
    
    def setup_handlers(self):
        """Configura os handlers do bot"""
        # Comandos básicos
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        
        # Handlers para aprovação de mensagens
        self.application.add_handler(CallbackQueryHandler(self.approve_message, pattern="^approve_"))
        self.application.add_handler(CallbackQueryHandler(self.reject_message, pattern="^reject_"))
        self.application.add_handler(CallbackQueryHandler(self.edit_message, pattern="^edit_"))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /start"""
        user = update.effective_user
        message = f"""
🙏 Bem-vindo ao Bot do Reencontro de Almas!

Olá {user.first_name}! Este bot gerencia os Sevakas do projeto Reencontro de Almas em São Thomé das Letras.

**Funcionalidades:**
✨ Recebe notificações de novos Sevakas
📋 Mostra respostas do Google Forms
💬 Cria mensagens personalizadas
✅ Aprova ou rejeita mensagens antes de enviar

Use /help para mais informações.
        """
        await update.message.reply_text(message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /help"""
        help_text = """
**Comandos disponíveis:**

/start - Inicia o bot
/help - Mostra esta mensagem
/status - Mostra o status do bot
/connect_sheets - Conecta ao Google Sheets (em desenvolvimento)

**Como funciona:**

1. Novos Sevakas preenchem o Google Forms
2. O bot detecta as respostas
3. Você recebe uma notificação
4. Você aprova ou rejeita a mensagem
5. A mensagem é enviada ao Sevaka

Para mais informações, entre em contato com o administrador.
        """
        await update.message.reply_text(help_text)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /status"""
        status_text = """
🟢 **Status do Bot: ONLINE**

✅ Bot conectado
⏳ Aguardando conexão com Google Sheets
📊 Nenhuma resposta pendente no momento

Quando você conectar o Google Sheets, o bot começará a receber notificações de novos Sevakas.
        """
        await update.message.reply_text(status_text)
    
    async def approve_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Aprova uma mensagem pendente"""
        query = update.callback_query
        await query.answer()
        
        message_id = query.data.replace("approve_", "")
        
        if message_id in self.pending_messages:
            pending = self.pending_messages[message_id]
            # Aqui será implementado o envio da mensagem ao Sevaka
            await query.edit_message_text(
                text=f"✅ Mensagem aprovada para {pending['sevaka_name']}!\n\n"
                     f"A mensagem será enviada em breve."
            )
            del self.pending_messages[message_id]
        else:
            await query.edit_message_text(text="❌ Mensagem não encontrada.")
    
    async def reject_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Rejeita uma mensagem pendente"""
        query = update.callback_query
        await query.answer()
        
        message_id = query.data.replace("reject_", "")
        
        if message_id in self.pending_messages:
            pending = self.pending_messages[message_id]
            await query.edit_message_text(
                text=f"❌ Mensagem rejeitada para {pending['sevaka_name']}.\n\n"
                     f"Nenhuma mensagem foi enviada."
            )
            del self.pending_messages[message_id]
        else:
            await query.edit_message_text(text="❌ Mensagem não encontrada.")
    
    async def edit_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Permite editar uma mensagem antes de enviar"""
        query = update.callback_query
        await query.answer()
        
        message_id = query.data.replace("edit_", "")
        
        if message_id in self.pending_messages:
            await query.edit_message_text(
                text="📝 Funcionalidade de edição em desenvolvimento.\n\n"
                     "Por enquanto, você pode rejeitar e criar uma nova mensagem manualmente."
            )
        else:
            await query.edit_message_text(text="❌ Mensagem não encontrada.")
    
    def run(self):
        """Inicia o bot"""
        logger.info("Iniciando bot Reencontro de Almas...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

def main():
    """Função principal"""
    bot = ReecontroBot(BOT_TOKEN)
    bot.run()

if __name__ == '__main__':
    main()
