"""
widgets.py — componentes reutilizáveis Manix TV
"""
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps
import os
from constants import *

# Garante que os diretórios existam
os.makedirs(CAPAS_DIR, exist_ok=True)
os.makedirs(FOTOS_DIR, exist_ok=True)


def _safe_open(path: str, size: tuple) -> Image.Image | None:
    """Abre imagem de forma segura, tentando caminhos alternativos."""
    if not path:
        return None
    # Normaliza separadores (Windows usa \\)
    path = os.path.normpath(path)
    if os.path.isfile(path):
        try:
            return Image.open(path).convert("RGB").resize(size, Image.LANCZOS)
        except Exception:
            pass
    # Tenta relativo à raiz do projeto
    alt = os.path.join(ROOT_DIR, path.lstrip(os.sep))
    if os.path.isfile(alt):
        try:
            return Image.open(alt).convert("RGB").resize(size, Image.LANCZOS)
        except Exception:
            pass
    # Tenta apenas pelo nome do arquivo em assets/capas
    basename = os.path.basename(path)
    for folder in [CAPAS_DIR, FOTOS_DIR, ASSETS_DIR]:
        candidate = os.path.join(folder, basename)
        if os.path.isfile(candidate):
            try:
                return Image.open(candidate).convert("RGB").resize(size, Image.LANCZOS)
            except Exception:
                pass
    return None


def placeholder_image(w=180, h=260, text="Sem capa") -> ctk.CTkImage:
    img = Image.new("RGB", (w, h), color="#1a1a1a")
    draw = ImageDraw.Draw(img)
    draw.rectangle([2, 2, w-2, h-2], outline=VERDE, width=2)
    # Ícone simples
    draw.rectangle([w//2-20, h//2-30, w//2+20, h//2+10], outline=VERDE, width=1)
    draw.polygon([(w//2-8, h//2-20), (w//2+12, h//2-10), (w//2-8, h//2)], fill=VERDE)
    return ctk.CTkImage(img, size=(w, h))


def load_image(path: str, size=(180, 260)) -> ctk.CTkImage:
    img = _safe_open(path, size)
    if img:
        return ctk.CTkImage(img, size=size)
    return placeholder_image(*size)


def load_image_preview(path: str, size=(100, 140)) -> ctk.CTkImage:
    """Versão pequena para preview em formulários."""
    return load_image(path, size)


def avatar_image(path: str, size=40) -> ctk.CTkImage:
    """Retorna avatar circular."""
    try:
        pil = _safe_open(path, (size, size))
        if pil:
            pil = pil.convert("RGBA")
            mask = Image.new("L", (size, size), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, size, size), fill=255)
            pil.putalpha(mask)
            return ctk.CTkImage(pil, size=(size, size))
    except Exception:
        pass
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse((0, 0, size, size), fill=VERDE)
    return ctk.CTkImage(img, size=(size, size))


def separador(master, padx=16):
    return ctk.CTkFrame(master, height=1, fg_color=BORDA)


def botao_primario(master, texto, comando, **kw):
    return ctk.CTkButton(
        master, text=texto, command=comando,
        fg_color=VERDE, hover_color=VERDE_DARK,
        text_color=TEXTO_P, font=ctk.CTkFont(size=13, weight="bold"),
        corner_radius=8, height=38, **kw
    )


def botao_secundario(master, texto, comando, **kw):
    return ctk.CTkButton(
        master, text=texto, command=comando,
        fg_color=CARD, border_color=BORDA, border_width=1,
        hover_color=CARD_HOVER, text_color=TEXTO_S,
        font=ctk.CTkFont(size=13), corner_radius=8, height=36, **kw
    )


def label_titulo(master, texto, **kw):
    return ctk.CTkLabel(
        master, text=texto,
        font=ctk.CTkFont(size=22, weight="bold"),
        text_color=TEXTO_P, **kw
    )


def label_secao(master, texto, **kw):
    return ctk.CTkLabel(
        master, text=texto,
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=TEXTO_P, **kw
    )


def card_frame(master, **kw):
    return ctk.CTkFrame(master, fg_color=CARD, corner_radius=10,
                        border_width=1, border_color=BORDA, **kw)


def entry_padrao(master, placeholder="", show="", **kw):
    return ctk.CTkEntry(
        master, placeholder_text=placeholder, show=show,
        fg_color="#111111", border_color=BORDA,
        text_color=TEXTO_P, placeholder_text_color=TEXTO_T,
        height=40, corner_radius=8, **kw
    )


def estrelas_widget(master, nota_inicial=0, callback=None, readonly=False, size=20):
    frame = ctk.CTkFrame(master, fg_color="transparent")
    botoes = []
    nota_var = ctk.IntVar(value=nota_inicial)

    def atualizar(n):
        for i, b in enumerate(botoes):
            b.configure(text_color=AMARELO if i < n else TEXTO_T)

    def clicar(n):
        nota_var.set(n)
        atualizar(n)
        if callback:
            callback(n)

    for i in range(1, 6):
        b = ctk.CTkButton(
            frame, text="★", width=size, height=size,
            fg_color=CARD, hover_color=CARD_HOVER,
            text_color=AMARELO if i <= nota_inicial else TEXTO_T,
            font=ctk.CTkFont(size=size),
            command=(lambda x=i: clicar(x)) if not readonly else lambda: None
        )
        b.pack(side="left", padx=1)
        botoes.append(b)

    frame._nota_var = nota_var
    frame._atualizar = atualizar
    return frame


class CardConteudo(ctk.CTkFrame):
    """Card genérico de filme/série para grids."""
    def __init__(self, master, item: dict, tipo: str, on_click=None, **kw):
        super().__init__(master, fg_color=CARD, corner_radius=10,
                         border_width=1, border_color=BORDA,
                         width=160, **kw)
        self.item = item
        self.tipo = tipo
        self._img_ref = None  # manter referência para não ser garbage-collected
        self._build(on_click)

    def _build(self, on_click):
        capa = load_image(self.item.get("capa_path", ""), size=(150, 215))
        self._img_ref = capa
        img_lbl = ctk.CTkLabel(self, image=capa, text="")
        img_lbl.pack(padx=5, pady=(5, 2))

        titulo = self.item.get("titulo", "")
        if len(titulo) > 18:
            titulo = titulo[:16] + "…"
        ctk.CTkLabel(self, text=titulo, font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXTO_P, wraplength=150).pack(padx=5)

        nota = self.item.get("nota_imdb", 0)
        ctk.CTkLabel(self, text=f"★ {nota:.1f} IMDB",
                     font=ctk.CTkFont(size=11), text_color=AMARELO).pack()

        if on_click:
            for w in [self, img_lbl]:
                w.bind("<Button-1>", lambda e: on_click(self.item, self.tipo))
                w.configure(cursor="hand2")
