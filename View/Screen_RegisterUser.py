import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import customtkinter as ctk
from tkinter import filedialog
from constants import *
from widgets import botao_primario, botao_secundario, entry_padrao, load_image, avatar_image


class Screen_RegisterUser(ctk.CTkFrame):
    def __init__(self, master, on_sucesso, on_voltar):
        super().__init__(master, fg_color=FUNDO)
        self._on_sucesso = on_sucesso
        self._on_voltar = on_voltar
        self._foto_src = ""
        self._plano_var = ctk.StringVar(value="gratuito")
        self._build()

    def _build(self):
        # Scroll container
        scroll = ctk.CTkScrollableFrame(self, fg_color=FUNDO, scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        wrapper = ctk.CTkFrame(scroll, fg_color="transparent", width=460)
        wrapper.pack(anchor="center", pady=24, padx=20)

        # Título
        ctk.CTkLabel(wrapper, text="Manix TV",
                     font=ctk.CTkFont(size=30, weight="bold"),
                     text_color=TEXTO_P).pack()
        ctk.CTkLabel(wrapper, text="Criar nova conta",
                     font=ctk.CTkFont(size=14), text_color=VERDE).pack(pady=(2, 20))

        card = ctk.CTkFrame(wrapper, fg_color=CARD, corner_radius=14,
                            border_width=1, border_color=BORDA)
        card.pack(fill="x")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=28, pady=24)

        # ── Foto ──────────────────────────────────────────────────────────
        foto_row = ctk.CTkFrame(inner, fg_color="transparent")
        foto_row.pack(fill="x", pady=(0, 16))
        self._avatar_lbl = ctk.CTkLabel(foto_row, text="", width=72, height=72)
        self._avatar_lbl.pack(side="left")
        self._atualizar_avatar()
        ctk.CTkButton(
            foto_row, text="Escolher foto de perfil",
            fg_color=CARD, border_color=BORDA, border_width=1,
            hover_color=CARD_HOVER, text_color=TEXTO_S,
            command=self._escolher_foto, height=36, corner_radius=8
        ).pack(side="left", padx=14)

        # ── Campos ────────────────────────────────────────────────────────
        campos = [
            ("Nome completo", "nome", "Seu nome", ""),
            ("E-mail",        "email", "seu@email.com", ""),
            ("Senha",         "senha", "Mínimo 8 caracteres", "•"),
            ("Confirmar senha","conf",  "Repita a senha", "•"),
        ]
        self._entries = {}
        for label, key, ph, show in campos:
            ctk.CTkLabel(inner, text=label, font=ctk.CTkFont(size=12),
                         text_color=TEXTO_S).pack(anchor="w", pady=(4, 0))
            e = entry_padrao(inner, ph, show=show)
            e.pack(fill="x", pady=(2, 8))
            self._entries[key] = e

        # ── Planos ────────────────────────────────────────────────────────
        ctk.CTkLabel(inner, text="Escolha seu plano",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=TEXTO_P).pack(anchor="w", pady=(8, 8))

        planos_frame = ctk.CTkFrame(inner, fg_color="transparent")
        planos_frame.pack(fill="x", pady=(0, 12))

        plano_info = [
            ("gratuito", "Gratuito\nR$ 0,00\nAcesso básico"),
            ("basic",    "Basic\nR$ 9,90/mês\nSem anúncios"),
            ("premium",  "Premium\nR$ 19,90/mês\n4K + Downloads"),
        ]
        for val, txt in plano_info:
            rb = ctk.CTkRadioButton(
                planos_frame, text=txt, variable=self._plano_var, value=val,
                fg_color=VERDE, border_color=BORDA,
                text_color=TEXTO_P, font=ctk.CTkFont(size=11),
                command=self._toggle_cartao
            )
            rb.pack(side="left", padx=8, expand=True)

        # ── Cartão fictício ───────────────────────────────────────────────
        self._cartao_frame = ctk.CTkFrame(inner, fg_color="#0d0d0d",
                                          corner_radius=8, border_width=1,
                                          border_color=AMARELO)
        ctk.CTkLabel(self._cartao_frame,
                     text="⚠️  AMBIENTE DE DEMONSTRAÇÃO — Dados fictícios",
                     font=ctk.CTkFont(size=11), text_color=AMARELO).pack(pady=(8, 4))

        cartao_campos = [
            ("Número do cartão", "cartao_num", "1234 5678 9012 3456", ""),
            ("Validade (MM/AA)", "cartao_val", "12/28", ""),
            ("CVV",              "cartao_cvv", "123", "•"),
        ]
        for label, key, ph, show in cartao_campos:
            ctk.CTkLabel(self._cartao_frame, text=label, font=ctk.CTkFont(size=11),
                         text_color=TEXTO_S).pack(anchor="w", padx=16)
            e = entry_padrao(self._cartao_frame, ph, show=show)
            e.pack(fill="x", padx=16, pady=(2, 6))
            self._entries[key] = e

        # ── Erro / botões ─────────────────────────────────────────────────
        self._erro = ctk.CTkLabel(inner, text="", font=ctk.CTkFont(size=12),
                                   text_color="#ff4444", wraplength=400)
        self._erro.pack(pady=(4, 0))

        botao_primario(inner, "Cadastrar", self._cadastrar).pack(fill="x", pady=(12, 4))
        botao_secundario(inner, "← Voltar para login", self._on_voltar).pack(fill="x")

        self._toggle_cartao()

    def _toggle_cartao(self):
        if self._plano_var.get() != "gratuito":
            self._cartao_frame.pack(fill="x", pady=8)
        else:
            self._cartao_frame.pack_forget()

    def _escolher_foto(self):
        path = filedialog.askopenfilename(
            title="Selecionar foto de perfil",
            filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp")]
        )
        if path:
            self._foto_src = path
            self._atualizar_avatar()

    def _atualizar_avatar(self):
        img = avatar_image(self._foto_src, size=70)
        self._avatar_lbl.configure(image=img)

    def _cadastrar(self):
        from Controller.RegisterUserController import RegisterUserController
        ctrl = RegisterUserController()

        dados_cartao = None
        plano = self._plano_var.get()
        if plano != "gratuito":
            ok, msg = ctrl.validar_cartao(
                self._entries.get("cartao_num", ctk.CTkEntry(self)).get(),
                self._entries.get("cartao_val", ctk.CTkEntry(self)).get(),
                self._entries.get("cartao_cvv", ctk.CTkEntry(self)).get(),
            )
            if not ok:
                self._erro.configure(text=msg)
                return
            dados_cartao = True

        ok, res = ctrl.registrar(
            nome=self._entries["nome"].get(),
            email=self._entries["email"].get(),
            foto_src=self._foto_src,
            senha=self._entries["senha"].get(),
            confirmar_senha=self._entries["conf"].get(),
            plano=plano,
            dados_cartao=dados_cartao,
        )
        if ok:
            self._on_sucesso(res)
        else:
            self._erro.configure(text=res)
