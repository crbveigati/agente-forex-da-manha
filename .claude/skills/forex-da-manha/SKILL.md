---
name: forex-da-manha
description: Monta o plano do dia de Forex com calendário econômico, DXY, VIX, juros de 10 anos dos EUA e os pares EURUSD, GBPUSD, USDJPY e XAUUSD, classificando o dia como risk-on, risk-off ou misto. Use quando pedirem "plano do dia", "plano da manhã", "como está o Forex hoje" ou "regime do dia".
---

# Agente Forex da Manhã

1. Rode o script com o Python da pasta `.venv`:
   - Mac/Linux: `.venv/bin/python scripts/plano_do_dia.py --sem-envio`
   - Windows: `.venv\Scripts\python.exe scripts\plano_do_dia.py --sem-envio`
2. Mostre o plano e explique em linguagem simples.
3. Siga as regras do CLAUDE.md: nada de compra/venda, nada de promessa de lucro, sempre a fonte e a hora.
4. Termine com: "Conteúdo educacional. Não é recomendação individual de investimento."
