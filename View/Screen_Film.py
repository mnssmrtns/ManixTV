import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import customtkinter as ctk
from constants import *
from widgets import (load_image, label_titulo, card_frame, entry_padrao,
                     botao_primario, botao_secundario, estrelas_widget, CardConteudo)


class Screen_Film(ctk.CTkFrame):
    def __init__(self, master, filme_id: int, on_back, on_open_content):
        super().__init__(master, fg_color=FUNDO)
        self._filme_id = filme_id
        self._on_back = on_back
        self._on_open = on_open_content
        self._ctrl = None
        self._filme = None
        self._favorito = False
        self._build()

    def _build(self):
        from Controller.Film_controller import FilmController
        self._ctrl = FilmController()
        self._filme = self._ctrl.carregar_filme(self._filme_id)
        if not self._filme:
            ctk.CTkLabel(self, text="Filme não encontrado.",
                         text_color=TEXTO_S).pack(expand=True)
            return
        self._ctrl.registrar_visualizacao(self._filme_id)
        self._favorito = self._ctrl.eh_favorito(self._filme_id)
        self._render()

    def _render(self):
        f = self._filme

        # ── Top bar ────────────────────────────────────────────────────────
        topbar = ctk.CTkFrame(self, fg_color=CARD, height=48, corner_radius=0)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        ctk.CTkButton(topbar, text="← Voltar", fg_color=CARD,
                      hover_color=CARD_HOVER, text_color=VERDE,
                      command=self._on_back, width=90).pack(side="left", padx=12)
        ctk.CTkLabel(topbar, text=f["titulo"],
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXTO_P).pack(side="left", padx=8)

        # ── Scroll principal ───────────────────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color=FUNDO,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        # ── Linha principal: capa + detalhes ─────────────────────────────
        main = ctk.CTkFrame(scroll, fg_color="transparent")
        main.pack(fill="x", padx=24, pady=20)

        # Capa
        capa_img = load_image(f.get("capa_path", ""), size=(220, 315))
        ctk.CTkLabel(main, image=capa_img, text="",
                     width=220, height=315).pack(side="left", anchor="n")

        # Detalhes
        det = ctk.CTkFrame(main, fg_color="transparent")
        det.pack(side="left", fill="both", expand=True, padx=20)

        label_titulo(det, f["titulo"]).pack(anchor="w")

        meta = f"  {f.get('ano','')}   •   {f.get('genero','')}   •   {f.get('duracao','')}"
        ctk.CTkLabel(det, text=meta, font=ctk.CTkFont(size=12),
                     text_color=TEXTO_S).pack(anchor="w", pady=4)

        # IMDB
        imdb_row = ctk.CTkFrame(det, fg_color="transparent")
        imdb_row.pack(anchor="w", pady=4)
        ctk.CTkLabel(imdb_row, text="⭐", font=ctk.CTkFont(size=16)).pack(side="left")
        ctk.CTkLabel(imdb_row, text=f" {f.get('nota_imdb', 0):.1f}  IMDB",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=AMARELO).pack(side="left")

        # Avaliação usuário
        ctk.CTkLabel(det, text="Sua avaliação:",
                     font=ctk.CTkFont(size=12), text_color=TEXTO_S).pack(anchor="w", pady=(8, 2))
        nota_inicial = self._ctrl.nota_usuario(self._filme_id)
        self._estrelas = estrelas_widget(det, nota_inicial,
                                         callback=self._salvar_avaliacao, size=24)
        self._estrelas.pack(anchor="w")

        # Média usuários
        media = self._ctrl.media_avaliacoes(self._filme_id)
        self._media_lbl = ctk.CTkLabel(
            det, text=f"Média dos usuários: ★ {(media['media'] or 0):.1f} ({media['total']} avaliações)",
            font=ctk.CTkFont(size=11), text_color=TEXTO_T
        )
        self._media_lbl.pack(anchor="w", pady=(2, 12))

        # Botões de ação
        btn_row = ctk.CTkFrame(det, fg_color="transparent")
        btn_row.pack(anchor="w", fill="x")

        botao_primario(btn_row, "▶  Assistir",
                       lambda: self._ctrl.abrir_video(f.get("link_video", "")),
                       width=140).pack(side="left", padx=(0, 8))

        self._fav_btn = ctk.CTkButton(
            btn_row,
            text="♥  Favorito" if self._favorito else "♡  Favoritar",
            fg_color=VERDE if self._favorito else CARD,
            hover_color=VERDE_DARK, border_color=BORDA, border_width=1,
            text_color=TEXTO_P if self._favorito else TEXTO_S,
            command=self._toggle_fav, height=38, corner_radius=8, width=130
        )
        self._fav_btn.pack(side="left")

        # ── Abas: Informações / Comentários ───────────────────────────────
        self._aba_var = ctk.StringVar(value="info")
        aba_row = ctk.CTkFrame(scroll, fg_color="transparent")
        aba_row.pack(fill="x", padx=24, pady=(4, 0))

        for texto, val in [("ℹ️  Informações", "info"), ("💬  Comentários", "comentarios")]:
            ctk.CTkButton(
                aba_row, text=texto, command=lambda v=val: self._trocar_aba(v),
                fg_color=VERDE if val == "info" else CARD,
                hover_color=VERDE_DARK, border_color=BORDA, border_width=1,
                text_color=TEXTO_P, height=34, corner_radius=8, width=150
            ).pack(side="left", padx=(0, 8))

        # Container de abas
        self._aba_container = ctk.CTkFrame(scroll, fg_color="transparent")
        self._aba_container.pack(fill="x", padx=24, pady=8)
        self._renderizar_aba("info")

        # ── Recomendações ─────────────────────────────────────────────────
        recs = self._ctrl.recomendacoes(f.get("genero", ""), self._filme_id)
        if recs:
            ctk.CTkLabel(scroll, text="Você também pode gostar",
                         font=ctk.CTkFont(size=15, weight="bold"),
                         text_color=TEXTO_P).pack(anchor="w", padx=24, pady=(16, 8))
            rec_row = ctk.CTkFrame(scroll, fg_color="transparent")
            rec_row.pack(fill="x", padx=24, pady=(0, 24))
            for rec in recs:
                CardConteudo(rec_row, rec, "filme",
                             on_click=lambda item, tipo: self._on_open(item["id"], tipo)
                             ).pack(side="left", padx=6)

    def _trocar_aba(self, val):
        self._aba_var.set(val)
        for w in self._aba_container.winfo_children():
            w.destroy()
        self._renderizar_aba(val)

    def _renderizar_aba(self, val):
        if val == "info":
            sinopse = self._filme.get("sinopse", "Sem sinopse disponível.")
            ctk.CTkLabel(self._aba_container, text=sinopse,
                         font=ctk.CTkFont(size=13), text_color=TEXTO_S,
                         wraplength=800, justify="left").pack(anchor="w", pady=8)
        else:
            self._render_comentarios()

    def _render_comentarios(self):
        c = self._aba_container
        # Campo novo comentário
        row = ctk.CTkFrame(c, fg_color="transparent")
        row.pack(fill="x", pady=(0, 12))
        self._campo_coment = ctk.CTkEntry(row, placeholder_text="Escreva um comentário...",
                                           fg_color="#111", border_color=BORDA,
                                           text_color=TEXTO_P, height=38, corner_radius=8)
        self._campo_coment.pack(side="left", fill="x", expand=True, padx=(0, 8))
        botao_primario(row, "Enviar", self._enviar_comentario, width=90).pack(side="left")

        # Lista
        self._lista_coment = ctk.CTkScrollableFrame(c, fg_color="transparent",
                                                     height=260,
                                                     scrollbar_button_color=BORDA)
        self._lista_coment.pack(fill="x")
        self._carregar_comentarios()

    def _carregar_comentarios(self):
        for w in self._lista_coment.winfo_children():
            w.destroy()
        for cm in self._ctrl.buscar_comentarios(self._filme_id):
            item = ctk.CTkFrame(self._lista_coment, fg_color=CARD,
                                corner_radius=8, border_width=1, border_color=BORDA)
            item.pack(fill="x", pady=3)
            ctk.CTkLabel(item, text=f"  {cm['nome']}",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=VERDE).pack(anchor="w", padx=10, pady=(6, 0))
            ctk.CTkLabel(item, text=f"  {cm['texto']}",
                         font=ctk.CTkFont(size=12), text_color=TEXTO_S,
                         wraplength=700, justify="left").pack(anchor="w", padx=10, pady=(0, 6))

    def _enviar_comentario(self):
        texto = self._campo_coment.get()
        if self._ctrl.salvar_comentario(self._filme_id, texto):
            self._campo_coment.delete(0, "end")
            self._carregar_comentarios()

    def _salvar_avaliacao(self, nota):
        self._ctrl.salvar_avaliacao(self._filme_id, nota)
        media = self._ctrl.media_avaliacoes(self._filme_id)
        self._media_lbl.configure(
            text=f"Média dos usuários: ★ {(media['media'] or 0):.1f} ({media['total']} avaliações)"
        )

    def _toggle_fav(self):
        self._favorito = self._ctrl.alternar_favorito(self._filme_id)
        if self._favorito:
            self._fav_btn.configure(text="♥  Favorito",
                                    fg_color=VERDE, text_color=TEXTO_P)
        else:
            self._fav_btn.configure(text="♡  Favoritar",
                                    fg_color=CARD, text_color=TEXTO_S)
