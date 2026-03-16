# ⚡ Início Rápido - Bot Vedanta/Ashram

## 🚀 Comece em 3 Passos!

### Passo 1: Instale as Dependências

```bash
cd /home/ubuntu/reencontro_almas_bot
pip install -r requirements.txt
```

### Passo 2: Verifique o Arquivo `.env`

```bash
cat .env
```

Certifique-se de que tem:
- ✅ BOT_TOKEN
- ✅ ADMIN_ID
- ✅ GOOGLE_SHEETS_ID

### Passo 3: Inicie o Bot

```bash
python bot_final.py
```

---

## 📱 Acesse o Bot no Telegram

1. Abra o Telegram
2. Procure por `@reencontro_almas_bot`
3. Clique em "Iniciar"
4. Digite `/start`

---

## 🎯 Como Funciona

```
Sevaka preenche formulário
        ↓
Bot detecta resposta (a cada 60 segundos)
        ↓
Você recebe notificação com:
  - Informações críticas
  - Sugestão de aprovação/rejeição
  - Mensagens propostas
        ↓
Você clica em: ✅ Aprovar / ❌ Rejeitar / ✏️ Editar
        ↓
Você confirma
        ↓
Mensagem enviada ao Sevaka
```

---

## 📋 Critérios de Aprovação (Resumido)

| Critério | Resultado |
|----------|-----------|
| Tem experiência em Vedanta Camp + Sem impedimentos | ✅ APROVADO |
| Tem impedimento (psicológico, físico, TDAH, etc) | ❌ NÃO APTO |
| Sem experiência em Vedanta Camp + Sem impedimentos | ⏳ INDETERMINADO |

**Você sempre decide!** O bot apenas sugere.

---

## 🎨 Campos Críticos Destacados

O bot mostra em destaque:

1. **Vedanta Camp Anterior:** Sim/Não
2. **Impedimento Psicológico:** Sim/Não
3. **Impedimento Físico:** Sim/Não
4. **TDAH/Dislexia/Autismo:** Sim/Não

---

## 💡 Dicas

- ✅ O bot verifica novas respostas a cada 60 segundos
- ✅ Você pode usar `/check_forms` para verificar manualmente
- ✅ Use `/status` para ver o status do bot
- ✅ Use `/help` para ver todos os comandos

---

## ⚙️ Configurações Opcionais

### Adicionar OpenAI (para mensagens com IA)

1. Vá para https://platform.openai.com/api-keys
2. Crie uma chave
3. Edite `.env` e adicione: `OPENAI_API_KEY=sua_chave`
4. Reinicie o bot

### Configurar Google Sheets (para ler respostas)

1. Vá para https://console.cloud.google.com/
2. Crie um projeto
3. Ative Google Sheets API
4. Crie uma chave de serviço (Service Account)
5. Baixe o JSON
6. Salve em: `/home/ubuntu/reencontro_almas_bot/google_credentials.json`
7. Edite `.env`: `GOOGLE_CREDENTIALS_JSON=/home/ubuntu/reencontro_almas_bot/google_credentials.json`
8. Reinicie o bot

---

## 🆘 Problemas Comuns

### Bot não recebe mensagens
- Verifique `BOT_TOKEN` e `ADMIN_ID` no `.env`
- Reinicie o bot

### Bot não lê Google Sheets
- Verifique `GOOGLE_SHEETS_ID`
- Verifique se a planilha foi compartilhada
- Verifique as credenciais do Google

### Mensagens com IA não funcionam
- O bot usará mensagens padrão (também muito boas!)
- Configure `OPENAI_API_KEY` se quiser IA

---

## 📞 Precisa de Ajuda?

Veja o arquivo `GUIA_INSTALACAO.md` para instruções detalhadas.

---

**Pronto! Você está com o bot funcionando! 🎉**

*Criado com 🙏 para o projeto Vedanta/Ashram*
