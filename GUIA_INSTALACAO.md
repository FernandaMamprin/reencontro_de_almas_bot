# 🙏 Guia de Instalação e Uso - Bot Vedanta/Ashram

## Bem-vindo!

Este é o guia completo para instalar e usar o bot Telegram para gerenciar Sevakas do projeto Vedanta/Ashram.

---

## 📋 Índice

1. [Pré-requisitos](#pré-requisitos)
2. [Instalação](#instalação)
3. [Configuração](#configuração)
4. [Como Usar](#como-usar)
5. [Critérios de Aprovação](#critérios-de-aprovação)
6. [Troubleshooting](#troubleshooting)

---

## 🔧 Pré-requisitos

- Python 3.8 ou superior
- Conta no Telegram
- Google Account (para Google Sheets)
- Token do bot Telegram (já criado: `@reencontro_almas_bot`)
- OpenAI API Key (opcional, mas recomendado)

---

## 💻 Instalação

### Passo 1: Clonar/Copiar o Projeto

```bash
cd /home/ubuntu/reencontro_almas_bot
```

### Passo 2: Instalar Dependências

```bash
pip install -r requirements.txt
```

### Passo 3: Configurar Variáveis de Ambiente

Edite o arquivo `.env`:

```bash
nano .env
```

Certifique-se de que contém:

```env
# Bot Token (já configurado)
BOT_TOKEN=8770114318:AAFsYRpVU4389bZhXYmFHhhTmWh2J-Ntvyo

# ID do Telegram da administradora (já configurado)
ADMIN_ID=1073887837

# ID da planilha do Google Sheets (já configurado)
GOOGLE_SHEETS_ID=1WgAbBINjqU37XhFyqAKzJgD1uKY8f5MFux_p0XLnX_0

# Credenciais do Google (será configurado depois)
GOOGLE_CREDENTIALS_JSON=

# Chave da API OpenAI (opcional)
OPENAI_API_KEY=
```

---

## ⚙️ Configuração

### Configuração do Google Sheets (Importante!)

Para que o bot leia as respostas do Google Forms, você precisa:

1. **Compartilhar a planilha com o bot:**
   - Abra a planilha do Google Sheets
   - Clique em "Compartilhar"
   - Adicione: `reencontro-almas-bot@PROJECT_ID.iam.gserviceaccount.com`
   - Dê acesso de leitura

2. **Configurar credenciais do Google:**
   - Vá para https://console.cloud.google.com/
   - Crie um novo projeto
   - Ative a API do Google Sheets
   - Crie uma chave de serviço (Service Account)
   - Baixe o arquivo JSON
   - Salve em: `/home/ubuntu/reencontro_almas_bot/google_credentials.json`
   - Atualize `.env`: `GOOGLE_CREDENTIALS_JSON=/home/ubuntu/reencontro_almas_bot/google_credentials.json`

### Configuração do OpenAI (Opcional)

Para gerar mensagens personalizadas com IA:

1. Vá para https://platform.openai.com/api-keys
2. Crie uma nova chave
3. Atualize `.env`: `OPENAI_API_KEY=sua_chave_aqui`

---

## 🚀 Como Usar

### Iniciar o Bot

```bash
python bot_final.py
```

Você deve ver:

```
🚀 Iniciando bot Vedanta/Ashram...
Admin ID: 1073887837
Google Sheets ID: 1WgAbBINjqU37XhFyqAKzJgD1uKY8f5MFux_p0XLnX_0
OpenAI: Ativo
```

### Acessar o Bot no Telegram

1. Abra o Telegram
2. Procure por `@reencontro_almas_bot`
3. Clique em "Iniciar" ou envie `/start`

### Comandos Disponíveis

| Comando | Descrição |
|---------|-----------|
| `/start` | Inicia o bot e mostra boas-vindas |
| `/help` | Mostra ajuda e comandos disponíveis |
| `/status` | Mostra status do bot e conexões |
| `/check_forms` | Verifica novas respostas manualmente |

### Fluxo de Aprovação

1. **Novo Sevaka preenche o formulário**
2. **Bot detecta a resposta** (automático a cada 60 segundos)
3. **Você recebe notificação** com:
   - Informações críticas em destaque
   - Sugestão de aprovação/rejeição
   - Mensagem proposta de aprovação
   - Mensagem proposta de rejeição
4. **Você clica em um botão:**
   - ✅ Aprovar
   - ❌ Rejeitar
   - ✏️ Editar (em desenvolvimento)
5. **Você confirma o envio**
6. **Mensagem é enviada ao Sevaka** (em desenvolvimento)

---

## 🎯 Critérios de Aprovação

### ✅ APROVADO

- ✅ Já participou de Vedanta Camp
- ✅ Sem impedimentos psicológicos
- ✅ Sem impedimentos físicos
- ✅ Sem TDAH/Dislexia/Autismo

### ❌ NÃO APTO

- ❌ Tem impedimento psicológico
- ❌ Tem impedimento físico
- ❌ Tem TDAH/Dislexia/Autismo

### ⏳ INDETERMINADO

- ⏳ Nunca participou de Vedanta Camp
- ✅ Sem impedimentos

**Nota:** Você sempre tem a palavra final. Pode aprovar ou rejeitar independentemente da sugestão do bot.

---

## 🔍 Informações Críticas Destacadas

O bot mostra em destaque:

```
📋 INFORMAÇÕES CRÍTICAS PARA APROVAÇÃO

👤 Sevaka: Nome Completo
📧 Email: email@example.com
📱 Telefone: (XX) XXXXX-XXXX

🎯 CRITÉRIOS DE APROVAÇÃO:

1️⃣ Vedanta Camp Anterior: Sim/Não
2️⃣ Impedimento Psicológico: Sim/Não
3️⃣ Impedimento Físico: Sim/Não
4️⃣ TDAH/Dislexia/Autismo: Sim/Não

💡 SUGESTÃO DO SISTEMA: ✅ APROVADO / ❌ NÃO APTO / ⏳ INDETERMINADO

🎨 Habilidades: ...
💭 Motivação: ...
```

---

## 📝 Campos do Formulário

O bot utiliza TODOS os campos do seu Google Forms:

- First name
- Last name
- Phone number
- Email
- Foto
- Data de nascimento
- Sexo
- Estado civil
- Cidade
- Profissão
- Turma
- Vedanta Camp anterior
- Impedimentos psicológicos
- Impedimentos físicos
- TDAH/Dislexia/Autismo
- Habilidades
- Descrição de habilidades
- Motivação para Seva
- Informações adicionais

---

## 🐛 Troubleshooting

### O bot não está recebendo mensagens

**Solução:**
1. Verifique se o `BOT_TOKEN` está correto
2. Verifique se o `ADMIN_ID` está correto
3. Reinicie o bot: `python bot_final.py`

### O bot não consegue ler o Google Sheets

**Solução:**
1. Verifique se o `GOOGLE_SHEETS_ID` está correto
2. Verifique se a planilha foi compartilhada
3. Verifique as credenciais do Google
4. Veja os logs para mais informações

### As mensagens com IA não estão sendo geradas

**Solução:**
1. Verifique se o `OPENAI_API_KEY` está configurado
2. Verifique se a chave é válida
3. O bot usará mensagens padrão se a IA não estiver disponível

### Erro: "Mensagem não encontrada"

**Solução:**
1. Isso pode acontecer se o bot foi reiniciado
2. Tente novamente com uma nova resposta do formulário

---

## 📞 Suporte

Se encontrar problemas:

1. Verifique os logs: `tail -f bot.log`
2. Verifique o arquivo `.env`
3. Verifique as credenciais do Google
4. Entre em contato com Rama

---

## 🔄 Próximas Melhorias

- [ ] Integração completa com Google Sheets (credenciais)
- [ ] Envio de mensagens direto para Sevakas via Telegram
- [ ] Edição de mensagens antes de enviar
- [ ] Dashboard de estatísticas
- [ ] Automação completa de aprovação
- [ ] Suporte a múltiplos idiomas
- [ ] Integração com banco de dados

---

## 📚 Recursos Úteis

- [Documentação do Telegram Bot API](https://core.telegram.org/bots/api)
- [Documentação do Google Sheets API](https://developers.google.com/sheets/api)
- [Documentação do OpenAI API](https://platform.openai.com/docs)

---

**Criado com 🙏 para o projeto Vedanta/Ashram**

*Versão: 1.0*
*Data: Março 2026*
