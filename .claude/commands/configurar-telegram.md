---
description: Ajuda a configurar o bot do Telegram que recebe o plano do dia
---

Ajude a pessoa a configurar o Telegram, passo a passo, esperando a confirmação dela em cada etapa:

1. No Telegram, procurar **@BotFather**, mandar `/newbot`, escolher nome e usuário (termina em "bot"). O BotFather devolve um token.
2. Copiar `.env.example` para `.env` e colar o token em `TELEGRAM_BOT_TOKEN=`. Nunca mostre o token de volta na conversa.
3. Abrir o bot criado e mandar `/start`.
4. Rodar `scripts/plano_do_dia.py --descobrir-chat` e colocar o número em `TELEGRAM_CHAT_ID=` no `.env`.
5. Rodar `scripts/plano_do_dia.py --telegram-teste` e confirmar que a mensagem chegou.

Depois ofereça agendar o envio diário às 7h (seção "Agendar às 7h" do README.md).
