#!/usr/bin/env python3
"""Agente Forex da Manhã — plano do dia (conteúdo educacional).

Lê o calendário econômico público da semana, o índice do dólar (DXY), o VIX,
os juros de 10 anos dos EUA e os 4 ativos principais (EURUSD, GBPUSD, USDJPY,
XAUUSD), classifica o dia como risk-on, risk-off ou misto e monta o plano do
dia. Se TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID estiverem configurados no .env,
envia o plano pelo Telegram. Sem isso, só mostra o plano na tela.

Uso:
  python scripts/plano_do_dia.py                 # plano de hoje
  python scripts/plano_do_dia.py --sem-envio     # nunca envia, só mostra
  python scripts/plano_do_dia.py --telegram-teste  # confere o bot do Telegram
  python scripts/plano_do_dia.py --descobrir-chat  # mostra o chat_id do seu Telegram
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parent.parent
FUSO = ZoneInfo("America/Sao_Paulo")
DISCLAIMER = "Conteúdo educacional. Não é recomendação individual de investimento."

CALENDARIO_URLS = [
    "https://nfs.faireconomy.media/ff_calendar_thisweek.json",
    "https://cdn-nfs.faireconomy.media/ff_calendar_thisweek.json",
]
MOEDAS = {"USD", "EUR", "GBP", "JPY"}

ATIVOS = [
    ("EURUSD", "EURUSD=X", 4),
    ("GBPUSD", "GBPUSD=X", 4),
    ("USDJPY", "USDJPY=X", 2),
    ("XAUUSD", "GC=F", 1),
]
SINAIS = [
    ("DXY", "DX-Y.NYB"),
    ("VIX", "^VIX"),
    ("US10Y", "^TNX"),
]

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
IMPACTO_PT = {"High": "alto", "Medium": "médio", "Low": "baixo", "Holiday": "feriado"}


# ---------------------------------------------------------------- utilidades
def carregar_env() -> None:
    arq = RAIZ / ".env"
    if not arq.exists():
        return
    for linha in arq.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        chave, valor = chave.strip(), valor.strip().strip('"').strip("'")
        if chave and chave not in os.environ:
            os.environ[chave] = valor


def num(v: float | None, casas: int = 2, sinal: bool = False) -> str:
    if v is None:
        return "s/ dado"
    txt = f"{v:+.{casas}f}" if sinal else f"{v:.{casas}f}"
    return txt.replace(".", ",")


def pct(v: float | None) -> str:
    return "s/ dado" if v is None else f"{v:+.2f}%".replace(".", ",")


# ---------------------------------------------------------------- dados
def baixar_calendario() -> tuple[list[dict], str | None]:
    erro = None
    for url in CALENDARIO_URLS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (agente-forex-da-manha)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                dados = json.loads(r.read().decode("utf-8"))
            eventos = []
            for e in dados:
                try:
                    quando = dt.datetime.fromisoformat(e["date"]).astimezone(FUSO)
                except Exception:
                    continue
                eventos.append({**e, "quando": quando})
            return eventos, None
        except Exception as exc:  # tenta a próxima URL
            erro = f"{type(exc).__name__}: {exc}"
    return [], erro


def baixar_precos() -> dict[str, dict]:
    import yfinance as yf

    saida: dict[str, dict] = {}
    for nome, ticker, casas in ATIVOS + [(n, t, 2) for n, t in SINAIS]:
        info = {"ticker": ticker, "casas": casas, "ultimo": None, "var": None, "var5": None, "data": None}
        try:
            h = yf.Ticker(ticker).history(period="1mo", interval="1d", auto_adjust=False)
            fech = h["Close"].dropna()
            if len(fech) >= 2:
                info["ultimo"] = float(fech.iloc[-1])
                info["anterior"] = float(fech.iloc[-2])
                info["var"] = (float(fech.iloc[-1]) / float(fech.iloc[-2]) - 1) * 100
                if len(fech) >= 6:
                    info["var5"] = (float(fech.iloc[-1]) / float(fech.iloc[-6]) - 1) * 100
                info["data"] = fech.index[-1].date()
                if nome == "US10Y":
                    # variação em pontos-base (0,01 ponto percentual)
                    info["pb"] = (float(fech.iloc[-1]) - float(fech.iloc[-2])) * 100
        except Exception as exc:
            info["erro"] = str(exc)
        saida[nome] = info
    return saida


# ---------------------------------------------------------------- regime
def classificar(p: dict[str, dict]) -> tuple[str, int, list[str]]:
    """Pontuação simples com sinais públicos. Positivo = apetite a risco (risk-on)."""
    pontos = 0
    votos: list[str] = []

    vix = p["VIX"]
    if vix["ultimo"] is not None:
        if vix["ultimo"] >= 25:
            pontos -= 2
            votos.append(f"VIX em {num(vix['ultimo'])} (acima de 25): medo alto no mercado → risk-off")
        elif vix["ultimo"] >= 20:
            pontos -= 1
            votos.append(f"VIX em {num(vix['ultimo'])} (entre 20 e 25): cautela → risk-off")
        elif vix["ultimo"] < 15:
            pontos += 1
            votos.append(f"VIX em {num(vix['ultimo'])} (abaixo de 15): mercado calmo → risk-on")
        else:
            votos.append(f"VIX em {num(vix['ultimo'])} (entre 15 e 20): zona neutra")
        if vix["var"] is not None and vix["var"] >= 10:
            pontos -= 1
            votos.append(f"VIX subiu {pct(vix['var'])} no último pregão: aversão a risco aumentando")
        elif vix["var"] is not None and vix["var"] <= -10:
            pontos += 1
            votos.append(f"VIX caiu {pct(vix['var'])} no último pregão: aversão a risco diminuindo")

    dxy = p["DXY"]
    if dxy["var"] is not None:
        if dxy["var"] >= 0.30:
            pontos -= 1
            votos.append(f"DXY subiu {pct(dxy['var'])}: dólar forte costuma acompanhar busca por proteção")
        elif dxy["var"] <= -0.30:
            pontos += 1
            votos.append(f"DXY caiu {pct(dxy['var'])}: dólar fraco costuma acompanhar apetite a risco")
        else:
            votos.append(f"DXY variou {pct(dxy['var'])}: dólar sem movimento relevante")

    juro = p["US10Y"]
    if juro.get("pb") is not None:
        if juro["pb"] >= 8:
            pontos -= 1
            votos.append(f"Juro de 10 anos dos EUA subiu {num(juro['pb'], 0, True)} pontos-base: aperto nas condições financeiras")
        elif juro["pb"] <= -8:
            pontos += 1
            votos.append(f"Juro de 10 anos dos EUA caiu {num(juro['pb'], 0, True)} pontos-base: alívio nas condições financeiras")
        else:
            votos.append(f"Juro de 10 anos dos EUA em {num(juro['ultimo'])}% ({num(juro['pb'], 0, True)} pb): estável")

    ouro = p["XAUUSD"]
    if ouro["var"] is not None and ouro["var"] >= 1.0 and dxy["var"] is not None and dxy["var"] > 0:
        pontos -= 1
        votos.append(f"Ouro subiu {pct(ouro['var'])} junto com o dólar: procura por proteção")

    if pontos >= 2:
        regime = "RISK-ON"
    elif pontos <= -2:
        regime = "RISK-OFF"
    else:
        regime = "MISTO"
    return regime, pontos, votos


LEITURA_PAR = {
    "RISK-ON": {
        "EURUSD": "Em risk-on, o dólar costuma perder força contra moedas ligadas a crescimento; observe se o euro acompanha.",
        "GBPUSD": "Em risk-on, a libra costuma se beneficiar de dólar mais fraco; confira se o movimento confirma.",
        "USDJPY": "Em risk-on, o iene costuma enfraquecer (USDJPY tende a subir); juros dos EUA também pesam.",
        "XAUUSD": "Em risk-on, o ouro perde parte da procura por proteção; juros reais e dólar seguem no radar.",
    },
    "RISK-OFF": {
        "EURUSD": "Em risk-off, o dólar costuma ganhar força como proteção; observe se o euro perde terreno.",
        "GBPUSD": "Em risk-off, a libra costuma sofrer mais por ser moeda ligada a risco.",
        "USDJPY": "Em risk-off, o iene costuma se valorizar como proteção (USDJPY tende a cair).",
        "XAUUSD": "Em risk-off, o ouro costuma atrair procura por proteção, salvo se o dólar e os juros subirem muito.",
    },
    "MISTO": {
        "EURUSD": "Sinais mistos: o par tende a reagir mais aos dados e falas do dia do que ao humor geral.",
        "GBPUSD": "Sinais mistos: observe os dados do Reino Unido e dos EUA na agenda.",
        "USDJPY": "Sinais mistos: juros dos EUA e do Japão e falas de bancos centrais pesam mais.",
        "XAUUSD": "Sinais mistos: o ouro tende a seguir dólar e juros de 10 anos dos EUA.",
    },
}


# ---------------------------------------------------------------- plano
def montar_plano(hoje: dt.date | None = None) -> str:
    agora = dt.datetime.now(FUSO)
    hoje = hoje or agora.date()
    eventos, erro_cal = baixar_calendario()
    p = baixar_precos()
    regime, pontos, votos = classificar(p)

    L: list[str] = []
    L.append("☀️ PLANO DO DIA · AGENTE FOREX DA MANHÃ")
    L.append(f"{DIAS[hoje.weekday()]}, {hoje:%d/%m/%Y} · gerado às {agora:%H:%M} (horário de Brasília)")
    L.append("")
    L.append(f"REGIME DO DIA: {regime}  (pontuação {pontos:+d})".replace("+", "+"))
    desc = {
        "RISK-ON": "Predomina o apetite a risco nos sinais públicos de hoje.",
        "RISK-OFF": "Predomina a busca por proteção nos sinais públicos de hoje.",
        "MISTO": "Os sinais públicos não apontam um lado claro hoje.",
    }[regime]
    L.append(desc)
    L.append("")
    L.append("SINAIS PÚBLICOS")
    for v in votos:
        L.append(f"• {v}")
    if not votos:
        L.append("• Não consegui ler os sinais públicos agora.")
    L.append("")
    L.append("OS 4 ATIVOS (último fechamento diário disponível)")
    for nome, _, casas in ATIVOS:
        a = p[nome]
        rotulo = "XAUUSD (ouro)" if nome == "XAUUSD" else nome
        extra = f" · 5 pregões {pct(a['var5'])}" if a.get("var5") is not None else ""
        L.append(f"• {rotulo}: {num(a['ultimo'], casas)} ({pct(a['var'])} no dia{extra})")
        L.append(f"   {LEITURA_PAR[regime][nome]}")
    L.append("")

    do_dia = [e for e in eventos if e["quando"].date() == hoje and e.get("country") in MOEDAS]
    relevantes = [e for e in do_dia if e.get("impact") in ("High", "Medium")]
    feriados = [e for e in do_dia if e.get("impact") == "Holiday"]
    baixos = [e for e in do_dia if e.get("impact") == "Low"]
    L.append("AGENDA DE HOJE (USD, EUR, GBP, JPY · horário de Brasília)")
    if erro_cal:
        L.append("• Não consegui ler o calendário econômico agora. Confira a agenda manualmente.")
    elif not relevantes and not feriados:
        L.append("• Nenhum evento de impacto alto ou médio hoje para essas moedas.")
    for e in sorted(relevantes, key=lambda x: x["quando"]):
        det = []
        if e.get("forecast"):
            det.append(f"projeção {e['forecast']}")
        if e.get("previous"):
            det.append(f"anterior {e['previous']}")
        sufixo = f" ({', '.join(det)})" if det else ""
        L.append(f"• {e['quando']:%H:%M} · {e['country']} · impacto {IMPACTO_PT.get(e['impact'], e['impact'])} · {e['title']}{sufixo}")
    for e in feriados:
        L.append(f"• Feriado bancário: {e['country']} ({e['title']})")
    if baixos:
        L.append(f"• Mais {len(baixos)} evento(s) de impacto baixo.")
    L.append("")

    L.append("PONTOS DE ATENÇÃO")
    altos = [e for e in relevantes if e.get("impact") == "High"]
    if altos:
        horarios = ", ".join(f"{e['quando']:%H:%M}" for e in altos)
        L.append(f"• Evento(s) de impacto alto às {horarios}: o mercado pode ficar mais volátil perto desses horários.")
    if hoje.weekday() == 0:
        L.append("• Segunda-feira: o preço pode abrir com diferença (gap) em relação ao fechamento de sexta.")
    if hoje.weekday() == 4:
        L.append("• Sexta-feira: parte do mercado reduz posições antes do fim de semana.")
    if feriados:
        L.append("• Com feriado bancário, a liquidez pode ser menor e os movimentos, mais irregulares.")
    L.append("• Defina antes o seu limite de risco por operação e respeite o seu plano.")
    L.append("")
    L.append("COMO LER: risk-on = mercado com apetite a risco; risk-off = mercado buscando proteção.")
    L.append("A pontuação soma votos simples de VIX, DXY, juros de 10 anos dos EUA e ouro.")
    fontes = []
    for nome in ("DXY", "VIX", "US10Y"):
        if p[nome]["data"]:
            fontes.append(f"{nome} até {p[nome]['data']:%d/%m}")
    L.append("FONTES: calendário público da semana (Forex Factory) · preços: Yahoo Finance" + (f" ({', '.join(fontes)})" if fontes else ""))
    L.append("O ouro usa o futuro GC=F como referência do XAUUSD.")
    L.append("")
    L.append(DISCLAIMER)
    return "\n".join(L)


# ---------------------------------------------------------------- telegram
def telegram(metodo: str, dados: dict | None = None) -> dict:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    url = f"https://api.telegram.org/bot{token}/{metodo}"
    body = urllib.parse.urlencode(dados or {}).encode()
    req = urllib.request.Request(url, data=body if dados else None)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def enviar_telegram(texto: str) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat:
        return False
    # Telegram aceita até 4096 caracteres por mensagem.
    partes = [texto[i : i + 4000] for i in range(0, len(texto), 4000)]
    for parte in partes:
        resp = telegram("sendMessage", {"chat_id": chat, "text": parte, "disable_web_page_preview": "true"})
        if not resp.get("ok"):
            raise RuntimeError(f"Telegram recusou a mensagem: {resp}")
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description="Agente Forex da Manhã")
    ap.add_argument("--sem-envio", action="store_true", help="só mostra o plano, não envia ao Telegram")
    ap.add_argument("--telegram-teste", action="store_true", help="envia uma mensagem de teste ao Telegram")
    ap.add_argument("--descobrir-chat", action="store_true", help="mostra o chat_id das conversas recentes com o bot")
    ap.add_argument("--data", help="data do plano (AAAA-MM-DD), para testar outro dia da agenda")
    args = ap.parse_args()
    carregar_env()

    if args.descobrir_chat:
        if not os.environ.get("TELEGRAM_BOT_TOKEN"):
            print("Coloque o TELEGRAM_BOT_TOKEN no arquivo .env primeiro.")
            return 1
        resp = telegram("getUpdates")
        vistos = {}
        for u in resp.get("result", []):
            msg = u.get("message") or u.get("channel_post") or {}
            c = msg.get("chat")
            if c:
                vistos[c["id"]] = c.get("title") or c.get("username") or c.get("first_name") or ""
        if not vistos:
            print("Nenhuma conversa encontrada. Abra o seu bot no Telegram, mande /start e rode de novo.")
        for cid, nome in vistos.items():
            print(f"TELEGRAM_CHAT_ID={cid}   ({nome})")
        return 0

    if args.telegram_teste:
        ok = enviar_telegram("✅ Agente Forex da Manhã conectado.\n\n" + DISCLAIMER)
        print("Mensagem de teste enviada." if ok else "Configure TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID no .env.")
        return 0 if ok else 1

    hoje = dt.date.fromisoformat(args.data) if args.data else None
    plano = montar_plano(hoje)
    print(plano)

    pasta = RAIZ / "saidas"
    pasta.mkdir(exist_ok=True)
    nome = (hoje or dt.datetime.now(FUSO).date()).isoformat()
    (pasta / f"plano-{nome}.txt").write_text(plano + "\n", encoding="utf-8")

    if not args.sem_envio:
        try:
            if enviar_telegram(plano):
                print("\n[Telegram] Plano enviado.")
            else:
                print("\n[Telegram] Não configurado: o plano ficou só aqui e em saidas/.")
        except Exception as exc:
            print(f"\n[Telegram] Falha ao enviar: {exc}")
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
