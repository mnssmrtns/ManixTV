import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import customtkinter as ctk
from constants import *
from widgets import botao_primario, entry_padrao, label_titulo


class Screen_Login(ctk.CTkFrame):
    def __init__(self, master, on_login_ok, on_register):
        super().__init__(master, fg_color=FUNDO)
        self._on_login_ok = on_login_ok
        self._on_register = on_register
        self._build()

    def _build(self):
        # ── Container central ──────────────────────────────────────────
        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        # Logo
        ctk.CTkLabel(
            wrapper,
            text="Manix TV",
            font=ctk.CTkFont(family="Helvetica", size=46, weight="bold"),
            text_color=TEXTO_P
        ).pack(pady=(0, 4))

        ctk.CTkLabel(
            wrapper,
            text="🏆  Streaming Copa do Mundo 2026",
            font=ctk.CTkFont(size=13),
            text_color=VERDE
        ).pack(pady=(0, 32))

        # Card de login
        card = ctk.CTkFrame(wrapper, fg_color=CARD, corner_radius=14,
                            border_width=1, border_color=BORDA, width=380)
        card.pack(padx=20)
        card.pack_propagate(False)
        card.configure(height=360)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.88)

        ctk.CTkLabel(inner, text="Entrar na sua conta",
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color=TEXTO_P).pack(anchor="w", pady=(0, 20))

        # E-mail
        ctk.CTkLabel(inner, text="E-mail", font=ctk.CTkFont(size=12),
                     text_color=TEXTO_S).pack(anchor="w")
        self._email = entry_padrao(inner, "seu@email.com")
        self._email.pack(fill="x", pady=(2, 12))

        # Senha
        ctk.CTkLabel(inner, text="Senha", font=ctk.CTkFont(size=12),
                     text_color=TEXTO_S).pack(anchor="w")

        senha_row = ctk.CTkFrame(inner, fg_color="transparent")
        senha_row.pack(fill="x", pady=(2, 4))
        self._senha = entry_padrao(senha_row, "••••••••", show="•")
        self._senha.pack(side="left", fill="x", expand=True)
        self._mostrar_btn = ctk.CTkButton(
            senha_row, text="👁", width=40, height=40,
            fg_color="#111", hover_color=CARD_HOVER,
            text_color=TEXTO_S, command=self._toggle_senha
        )
        self._mostrar_btn.pack(side="left", padx=(4, 0))
        self._senha_visivel = False

        # Erro
        self._erro = ctk.CTkLabel(inner, text="", font=ctk.CTkFont(size=12),
                                   text_color="#ff4444")
        self._erro.pack(pady=(4, 0))

        # Botão entrar
        botao_primario(inner, "Entrar", self._autenticar).pack(fill="x", pady=(12, 0))

        # Link registro
        ctk.CTkButton(
            inner, text="Não tem conta? Criar agora",
            fg_color=CARD, hover_color=CARD_HOVER,
            text_color=VERDE, font=ctk.CTkFont(size=12),
            command=self._on_register
        ).pack(pady=(10, 0))

        # Bind Enter
        self._email.bind("<Return>", lambda e: self._senha.focus())
        self._senha.bind("<Return>", lambda e: self._autenticar())

    def _toggle_senha(self):
        self._senha_visivel = not self._senha_visivel
        self._senha.configure(show="" if self._senha_visivel else "•")

    def _autenticar(self):
        from Controller.LoginController import LoginController
        ctrl = LoginController()
        ok, res = ctrl.autenticar(self._email.get(), self._senha.get())
        if ok:
            self._on_login_ok(res)
        else:
            self._erro.configure(text=res)

    def limpar(self):
        self._email.delete(0, "end")
        self._senha.delete(0, "end")
        self._erro.configure(text="")
