#!/bin/bash
# Agenda o agente de segunda a sexta, às 7h, pelo cron do Mac.
# Rode no Terminal, dentro da pasta do agente:  bash agendar/mac-agendar.sh
PASTA="$(cd "$(dirname "$0")/.." && pwd)"
if [ ! -x "$PASTA/.venv/bin/python" ]; then echo "Pasta .venv não encontrada. Faça a instalação do README primeiro."; exit 1; fi
LINHA="0 7 * * 1-5 cd \"$PASTA\" && \"$PASTA/.venv/bin/python\" scripts/plano_do_dia.py >> \"$PASTA/saidas/agendador.log\" 2>&1"
mkdir -p "$PASTA/saidas"
( crontab -l 2>/dev/null | grep -v "Agente Forex da Manha" | grep -v "scripts/plano_do_dia.py" ; echo "# Agente Forex da Manha"; echo "$LINHA" ) | crontab -
echo "Pronto: o agente vai rodar de segunda a sexta, às 7h. O Mac precisa estar ligado (não só com a tampa fechada)."
