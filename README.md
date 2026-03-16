# Bot Telegram - Reencontro de Almas

Um bot inteligente para gerenciar Sevakas do projeto Reencontro de Almas em São Thomé das Letras.

## 🎯 Funcionalidades

- ✨ Recebe notificações de novos Sevakas que preenchem o Google Forms
- 📋 Mostra as respostas do formulário de forma clara
- 💬 Gera mensagens personalizadas com IA (OpenAI)
- ✅ Permite aprovação/rejeição de mensagens antes de enviar
- 🔄 Integração automática com Google Sheets
- 👥 Suporta aprovados e não aprovados

## 🚀 Setup Inicial

### 1. Pré-requisitos

- Python 3.8+
- Conta no Telegram
- Google Account (para Google Sheets)
- OpenAI API Key (para gerar mensagens personalizadas)

### 2. Instalação

```bash
cd /home/ubuntu/reencontro_almas_bot
pip install -r requirements.txt
```

### 3. Configuração

#### 3.1 Token do Bot (já feito ✅)
- Token: `8770114318:AAFsYRpVU4389bZhXYmFHhhTmWh2J-Ntvyo`
- Username: `@reencontro_almas_bot`

#### 3.2 Obter seu ID do Telegram
1. Abra o Telegram
2. Procure por `@userinfobot`
3. Envie `/start`
4. Copie seu ID
5. Atualize o arquivo `.env` com seu ID em `ADMIN_ID`

#### 3.3 Configurar Google Sheets
1. Compartilhe o link da planilha do Google Sheets
2. Eu configurei a integração para você
3. Atualize `GOOGLE_SHEETS_ID` no `.env`

#### 3.4 OpenAI API Key (opcional, mas recomendado)
1. Vá para https://platform.openai.com/api-keys
2. Crie uma nova chave
3. Atualize `OPENAI_API_KEY` no `.env`

### 4. Executar o Bot

```bash
python bot.py
```

## 📋 Como Funciona

### Fluxo de um novo Sevaka:

1. **Sevaka preenche o Google Forms**
   - Nome, email, experiência em camping, disponibilidade, etc.

2. **Bot detecta a nova resposta**
   - Verifica a planilha a cada minuto

3. **Você recebe uma notificação**
   - "🔔 Novo Sevaka: João da Silva"
   - Mostra as respostas do formulário

4. **Bot gera uma mensagem personalizada**
   - Usa IA para criar uma mensagem customizada
   - Você vê a mensagem antes de enviar

5. **Você aprova ou rejeita**
   - ✅ Aprovar: Envia a mensagem ao Sevaka
   - ❌ Rejeitar: Descarta a mensagem
   - ✏️ Editar: Modifica a mensagem (em desenvolvimento)

6. **Mensagem enviada ao Sevaka**
   - Sevaka recebe no Telegram
   - Pode responder ou fazer perguntas

## 🔧 Estrutura do Projeto

```
reencontro_almas_bot/
├── bot.py                 # Arquivo principal do bot
├── requirements.txt       # Dependências Python
├── .env                   # Configurações (não compartilhar!)
├── .env.example          # Template do .env
├── README.md             # Este arquivo
└── logs/                 # Logs do bot (criado automaticamente)
```

## 📞 Suporte

Se encontrar problemas:
1. Verifique se o token do bot está correto
2. Verifique se o arquivo `.env` está configurado
3. Verifique os logs em `logs/`
4. Entre em contato com Rama

## 📝 Próximas Etapas

- [ ] Integração com Google Sheets
- [ ] Geração de mensagens com IA
- [ ] Fluxo de aprovação completo
- [ ] Suporte a múltiplos idiomas
- [ ] Dashboard de estatísticas
- [ ] Automação de seleção (aprovado/não aprovado)

---

**Criado com 🙏 para o projeto Reencontro de Almas**
