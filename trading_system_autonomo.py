# trading_system_autonomo.py
# Sistema autónomo para Rondon - Octubre 2025
# SP500 + DXY + Calendario económico + Telegram + Protección de $100
# ✅ Lógica de pares CORREGIDA + ✅ URL de Telegram arreglada

import yfinance as yf
import pandas as pd
import requests
import os
from datetime import datetime, timezone
import pytz
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# === 🔑 CONFIGURACIÓN SEGURA ===
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
FINNHUB_TOKEN = os.getenv("FINNHUB_TOKEN")

if not all([TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, FINNHUB_TOKEN]):
    raise EnvironmentError("❌ Faltan variables en .env: TELEGRAM_TOKEN, TELEGRAM_CHAT_ID o FINNHUB_TOKEN")

NOTIFY_ONLY_ON_SIGNAL = True

# === 📅 CALENDARIO ECONÓMICO (Finnhub) ===
def is_high_impact_today():
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    url = f"https://finnhub.io/api/v1/calendar/economic?from={today}&to={today}&token={FINNHUB_TOKEN}"
    try:
        res = requests.get(url, timeout=5).json()
        events = res.get('economicCalendar', [])
        for e in events:
            if e.get('country') == 'US' and e.get('impact') == 'High':
                return True
    except Exception as e:
        print(f"⚠️ Error al consultar Finnhub: {e}")
    return False

# === 🧠 MOTOR DE SEÑALES (LÓGICA CORREGIDA) ===
def get_trading_signal():
    if is_high_impact_today():
        return {
            "safe_to_trade": False,
            "reason": "📅 Hoy hay noticia de ALTO impacto en EE.UU. (NFP, FOMC, CPI) → NO OPERAR"
        }

    try:
        sp500 = yf.download("^GSPC", period="30d", interval="1d", timeout=10)
        dxy = yf.download("DX-Y.NYB", period="30d", interval="1d", timeout=10)
        
        if sp500.empty or dxy.empty or len(sp500) < 20:
            return {"safe_to_trade": False, "reason": "❌ Error: datos del SP500 o DXY incompletos"}

        close = sp500['Close']
        volume = sp500['Volume']
        price_change_pct = (close.iloc[-1] - close.iloc[-2]) / close.iloc[-2] * 100
        avg_volume = volume.iloc[-21:-1].mean()
        high_volume = volume.iloc[-1] > avg_volume
        strong_move = abs(price_change_pct) >= 0.3

        if not (high_volume and strong_move):
            return {"safe_to_trade": False, "reason": "⏸️ SP500: sin impulso confirmado por volumen real"}

        dxy_close = dxy['Close']
        dxy_change = (dxy_close.iloc[-1] - dxy_close.iloc[-5]) / dxy_close.iloc[-5] * 100
        dxy_trend = 0
        if dxy_change > 0.3:
            dxy_trend = 1      # Dólar fuerte
        elif dxy_change < -0.3:
            dxy_trend = -1     # Dólar débil

        # ✅ LÓGICA CORREGIDA: coherente con el mercado real
        if price_change_pct >= 0.3:  # SP500 sube → apetito por riesgo
            if dxy_trend == -1:      # Dólar débil → EUR/USD sube
                pair, direction = "EUR/USD", "BUY"
            else:                    # Dólar fuerte → USD/JPY sube
                pair, direction = "USD/JPY", "BUY"
        else:  # SP500 baja → aversión al riesgo
            if dxy_trend == 1:       # Dólar fuerte → EUR/USD baja → ¡SELL!
                pair, direction = "EUR/USD", "SELL"
            else:                    # Dólar débil → USD/JPY baja → SELL
                pair, direction = "USD/JPY", "SELL"

        return {
            "safe_to_trade": True,
            "pair": pair,
            "direction": direction,
            "reason": f"✅ SP500 {price_change_pct:+.2f}% con volumen real + DXY → {direction} {pair}",
            "stop_pips": 15,
            "take_profit_pips": 30
        }

    except Exception as e:
        return {"safe_to_trade": False, "reason": f"⚠️ Error técnico: {str(e)}"}

# === 📲 TELEGRAM (URL CORREGIDA ✅) ===
def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"  # ← ¡SIN ESPACIOS!
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    try:
        requests.post(url, data=payload, timeout=5)
    except Exception as e:
        print(f"❌ Error al enviar Telegram: {e}")

# === 🚀 EJECUCIÓN DIARIA ÚNICA ===
def main():
    now = datetime.now(pytz.utc)
    print(f"\n🕒 Ejecutando análisis diario: {now.strftime('%Y-%m-%d %H:%M UTC')}")
    signal = get_trading_signal()
    
    if signal["safe_to_trade"]:
        msg = (
            f"🧠 <b>SP500 VIP SIGNAL — RONDON</b>\n"
            f"📅 {now.strftime('%Y-%m-%d %H:%M UTC')}\n"
            f"📊 {signal['reason']}\n"
            f"🎯 <b>Operar:</b> {signal['direction']} {signal['pair']}\n"
            f"💰 <b>Riesgo:</b> $1 (1% de $100)\n"
            f"🛑 <b>Stop Loss:</b> {signal['stop_pips']} pips\n"
            f"🎯 <b>Take Profit:</b> {signal['take_profit_pips']} pips\n"
            f"💡 <i>Solo 1 operación al día. Si no estás seguro, espera.</i>"
        )
        send_telegram_message(msg)
        print("✅ Señal enviada.")
    else:
        if not NOTIFY_ONLY_ON_SIGNAL:
            send_telegram_message(f"🛡️ {signal['reason']}")
        print(f"ℹ️ {signal['reason']}")

if __name__ == "__main__":
    main()