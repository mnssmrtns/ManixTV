# ── Manix TV — Constantes globais ──────────────────────────────────────────
APP_NAME   = "Manix TV"
APP_W      = 1280
APP_H      = 780
APP_MIN_W  = 900
APP_MIN_H  = 600

# ── Paleta Copa do Mundo 2026 ──────────────────────────────────────────────
VERDE      = "#009C3B"
VERDE_DARK = "#007a2f"
VERDE_SOFT = "#00c44a"
AMARELO    = "#FFDF00"
AMARELO_DK = "#c8a800"

FUNDO      = "#0d0d0d"
CARD       = "#1a1a1a"
CARD_HOVER = "#222222"
BORDA      = "#2a2a2a"
TEXTO_P    = "#FFFFFF"
TEXTO_S    = "#AAAAAA"
TEXTO_T    = "#666666"

# ── Sidebar ────────────────────────────────────────────────────────────────
SIDEBAR_W       = 220
SIDEBAR_W_MINI  = 60

# ── Planos fictícios ───────────────────────────────────────────────────────
PLANOS = {
    "gratuito": {"label": "Gratuito",  "valor": 0.00,  "desc": "Acesso básico"},
    "basic":    {"label": "Basic",     "valor": 9.90,  "desc": "Sem anúncios"},
    "premium":  {"label": "Premium",   "valor": 19.90, "desc": "4K + Downloads"},
}

# ── Admin padrão ───────────────────────────────────────────────────────────
ADMIN_EMAIL = "admin@manixtv.com"
ADMIN_SENHA = "admin123"
ADMIN_NOME  = "Admin"

# ── Diretórios de assets (absolutos) ───────────────────────────────────────
import os as _os
ROOT_DIR   = _os.path.dirname(_os.path.abspath(__file__))
ASSETS_DIR = _os.path.join(ROOT_DIR, "assets")
CAPAS_DIR  = _os.path.join(ASSETS_DIR, "capas")
FOTOS_DIR  = _os.path.join(ASSETS_DIR, "fotos")
