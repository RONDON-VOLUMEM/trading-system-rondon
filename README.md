# Sistema Autónomo de Trading – Arquimedes Rondon

Sistema diario que analiza:
- S&P 500 (^GSPC) con volumen real
- Índice del Dólar (DXY)
- Calendario económico de EE.UU. (Finnhub)
- Solo opera si hay impulso confirmado + sin noticias de alto impacto

Envía señales por Telegram con gestión de riesgo ($1 en cuenta de $100).

## 🛠️ Configuración

1. Clona este repositorio
2. Crea un archivo `.env` con tus claves (usa `.env.example` como plantilla)
3. Instala dependencias: `pip install -r requirements.txt`
4. Ejecuta: `python trading_system_autonomo.py`

## ⚠️ Importante
- No subas tu archivo `.env` a GitHub.
- El sistema está diseñado para ejecutarse una vez al día (idealmente tras el cierre del SP500).
