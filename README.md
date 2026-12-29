# Agente Forex da Manhã

**Prompt responde. Agente trabalha.**

Presente do Carlos Veiga (@ocarlosveiga).

Este é um projeto para o **Claude Code**. Toda manhã ele:

1. lê o **calendário econômico** da semana (fonte pública);
2. lê o **índice do dólar (DXY)**, o **VIX** e os **juros de 10 anos dos EUA**;
3. lê os 4 ativos principais: **EURUSD, GBPUSD, USDJPY e XAUUSD** (ouro);
4. classifica o dia como **risk-on**, **risk-off** ou **misto**;
5. monta o **plano do dia** e, se você configurar, manda no seu **Telegram** às **7h**.

Tudo com dados gratuitos, **sem chave paga**.

> Conteúdo educacional. Não é recomendação individual de investimento.

---

## O que você precisa

- Computador **Windows** ou **Mac**.
- **Python 3.10 ou mais novo** (gratuito).
- **Claude Code** instalado e uma conta com acesso (Claude Pro, Max ou Console com créditos), se quiser conversar com o agente. O plano diário também roda sem o Claude, direto pelo agendador.
- Internet.
- Opcional: uma conta no **Telegram**, para receber o plano no celular.

---

## Instalação no Windows

1. **Baixe e extraia o zip.** A pasta extraída se chama `agente-forex-da-manha`.
2. **Instale o Python**, se ainda não tiver: abra o PowerShell e rode
   ```
   winget install Python.Python.3.12
   ```
   Ou baixe em [python.org/downloads](https://www.python.org/downloads/) e marque **Add python.exe to PATH** na instalação. Depois feche e abra o terminal.
3. **Abra o terminal dentro da pasta**: no Explorador de Arquivos, entre na pasta, clique com o botão direito num espaço vazio e escolha **Abrir no Terminal**.
4. **Crie o ambiente e instale as bibliotecas**:
   ```
   python -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
5. **Rode o agente pela primeira vez**:
   ```
   .venv\Scripts\python.exe scripts\plano_do_dia.py --sem-envio
   ```
   O plano do dia aparece na tela e fica salvo em `saidas\`.

## Instalação no Mac

1. **Baixe e extraia o zip.** A pasta extraída se chama `agente-forex-da-manha`.
2. **Confira o Python**: abra o Terminal e digite `python3 --version`. Se não tiver, instale em [python.org/downloads](https://www.python.org/downloads/) ou com `brew install python`.
3. **Entre na pasta**: digite `cd`, dê um espaço, arraste a pasta para o Terminal e aperte Enter.
4. **Crie o ambiente e instale as bibliotecas**:
   ```
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   ```
5. **Rode o agente pela primeira vez**:
   ```
   .venv/bin/python scripts/plano_do_dia.py --sem-envio
   ```

## Usar pelo Claude Code

1. Instale o Claude Code, se ainda não tiver:
   - Windows (PowerShell): `irm https://claude.ai/install.ps1 | iex`
   - Mac (Terminal): `curl -fsSL https://claude.ai/install.sh | bash`
2. Com o terminal dentro da pasta `agente-forex-da-manha`, digite `claude`. Se pedir login, entre na sua conta.
3. Peça com as suas palavras, por exemplo: *"monta o plano do dia"*, ou use os comandos:
   - `/plano-do-dia` — gera o plano e explica em linguagem simples;
   - `/agenda` — mostra só a agenda econômica do dia;
   - `/configurar-telegram` — te guia na configuração do Telegram.

Quando ele pedir permissão para rodar o script ou acessar a internet, libere.

---

## Receber no Telegram (opcional)

1. No Telegram, procure **@BotFather** e mande `/newbot`. Escolha um nome e um usuário terminado em "bot". Ele responde com um **token**.
2. Copie o arquivo `.env.example` para `.env` (na mesma pasta) e cole o token depois de `TELEGRAM_BOT_TOKEN=`.
3. Abra o bot que você criou e mande `/start`.
4. Descubra o seu chat_id:
   - Windows: `.venv\Scripts\python.exe scripts\plano_do_dia.py --descobrir-chat`
   - Mac: `.venv/bin/python scripts/plano_do_dia.py --descobrir-chat`

   Coloque o número em `TELEGRAM_CHAT_ID=` no `.env`.
5. Teste:
   - Windows: `.venv\Scripts\python.exe scripts\plano_do_dia.py --telegram-teste`
   - Mac: `.venv/bin/python scripts/plano_do_dia.py --telegram-teste`

A partir daí, toda vez que o agente rodar sem `--sem-envio`, ele manda o plano para o seu Telegram.

**E o WhatsApp?** O envio oficial por WhatsApp exige a API do WhatsApp Business da Meta, com cadastro e aprovação. Por isso este presente usa o Telegram, que é gratuito e leva 2 minutos para configurar.

---

## Agendar às 7h

**Windows** — no PowerShell, dentro da pasta:
```
powershell -ExecutionPolicy Bypass -File .\agendar\windows-agendar.ps1
```
Isso cria a tarefa **Agente Forex da Manha** no Agendador de Tarefas, de segunda a sexta, às 7h. Para testar na hora: `Start-ScheduledTask -TaskName "Agente Forex da Manha"`. Para remover: `Unregister-ScheduledTask -TaskName "Agente Forex da Manha"`.

**Mac** — no Terminal, dentro da pasta:
```
bash agendar/mac-agendar.sh
```
Isso adiciona uma linha no cron, de segunda a sexta, às 7h. Se o Mac pedir permissão para o Terminal, autorize. Para ver: `crontab -l`.

O computador precisa estar ligado no horário. O horário segue o relógio do computador; deixe no horário de Brasília.

---

## Como o regime é calculado

Pontuação simples com sinais públicos (positivo = risk-on, negativo = risk-off):

| Sinal | Condição | Pontos |
|---|---|---|
| VIX | acima de 25 | −2 |
| VIX | entre 20 e 25 | −1 |
| VIX | abaixo de 15 | +1 |
| VIX | subiu 10% ou mais no dia / caiu 10% ou mais | −1 / +1 |
| DXY | subiu 0,30% ou mais / caiu 0,30% ou mais | −1 / +1 |
| Juro de 10 anos dos EUA | subiu 8 pb ou mais / caiu 8 pb ou mais | −1 / +1 |
| Ouro | subiu 1% ou mais junto com o dólar | −1 |

Total **+2 ou mais = RISK-ON** · **−2 ou menos = RISK-OFF** · **entre isso = MISTO**.

---

## Exemplo de saída

Gerado em 29/12/2026, com a agenda de quarta, 30/12/2026:

```
☀️ PLANO DO DIA · AGENTE FOREX DA MANHÃ
quarta-feira, 30/12/2026 · gerado às 10:34 (horário de Brasília)

REGIME DO DIA: MISTO  (pontuação +0)
Os sinais públicos não apontam um lado claro hoje.

SINAIS PÚBLICOS
• VIX em 15,81 (entre 15 e 20): zona neutra
• DXY variou +0,07%: dólar sem movimento relevante
• Juro de 10 anos dos EUA em 5,04% (+1 pb): estável

OS 4 ATIVOS (último fechamento diário disponível)
• EURUSD: 1,0670 (-0,26% no dia · 5 pregões -0,10%)
   Sinais mistos: o par tende a reagir mais aos dados e falas do dia do que ao humor geral.
• GBPUSD: 1,2782 (-0,03% no dia · 5 pregões -0,01%)
   Sinais mistos: observe os dados do Reino Unido e dos EUA na agenda.
• USDJPY: 162,73 (+0,51% no dia · 5 pregões +0,64%)
   Sinais mistos: juros dos EUA e do Japão e falas de bancos centrais pesam mais.
• XAUUSD (ouro): 3603,2 (+0,00% no dia · 5 pregões -0,90%)
   Sinais mistos: o ouro tende a seguir dólar e juros de 10 anos dos EUA.

AGENDA DE HOJE (USD, EUR, GBP, JPY · horário de Brasília)
• 16:00 · USD · impacto alto · FOMC Meeting Minutes
• Feriado bancário: JPY (Bank Holiday)
• Mais 6 evento(s) de impacto baixo.

PONTOS DE ATENÇÃO
• Evento(s) de impacto alto às 16:00: o mercado pode ficar mais volátil perto desses horários.
• Com feriado bancário, a liquidez pode ser menor e os movimentos, mais irregulares.
• Defina antes o seu limite de risco por operação e respeite o seu plano.

COMO LER: risk-on = mercado com apetite a risco; risk-off = mercado buscando proteção.
A pontuação soma votos simples de VIX, DXY, juros de 10 anos dos EUA e ouro.
FONTES: calendário público da semana (Forex Factory) · preços: Yahoo Finance (DXY até 29/12, VIX até 29/12, US10Y até 28/12)
O ouro usa o futuro GC=F como referência do XAUUSD.

Conteúdo educacional. Não é recomendação individual de investimento.
```

---

## Problemas comuns

- **"python não é reconhecido" (Windows):** reinstale o Python marcando *Add python.exe to PATH* e abra um terminal novo.
- **Erro ao instalar as bibliotecas:** confira a internet e rode de novo o comando do `pip install`.
- **"Não consegui ler o calendário econômico agora":** a fonte pública pode estar fora do ar ou limitar acessos. O resto do plano continua saindo; tente de novo mais tarde.
- **O comando não aparece no Claude Code:** abra o Claude dentro da pasta `agente-forex-da-manha`. A pasta `.claude` é oculta: no Windows, marque **Exibir > Itens ocultos**; no Mac, use **Cmd + Shift + .** no Finder.
- **O Telegram não recebe:** confira se mandou `/start` para o bot e se o token e o chat_id estão no `.env` sem espaços.

---

Fontes: calendário público da semana (Forex Factory) e Yahoo Finance (via biblioteca yfinance). O ouro usa o futuro GC=F como referência do XAUUSD.

Feito por Carlos Veiga · @ocarlosveiga · Prompt responde. Agente trabalha.

> Conteúdo educacional. Não é recomendação individual de investimento.
