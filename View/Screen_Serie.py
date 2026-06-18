import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import customtkinter as ctk
from constants import *
from widgets import (load_image, label_titulo, botao_primario, botao_secundario,
                     estrelas_widget, CardConteudo)


class Screen_Serie(ctk.CTkFrame):
    def __init__(self, master, serie_id: int, on_back, on_open_content):
        super().__init__(master, fg_color=FUNDO)
        self._serie_id = serie_id
        self._on_back = on_back
        self._on_open = on_open_content
        self._ctrl = None
        self._serie = None
        self._temporadas = {}
        self._ep_atual = None
        self._favorito = False
        self._build()

    def _build(self):
        from Controller.Serie_controller import SerieController
        self._ctrl = SerieController()
        self._serie, self._temporadas = self._ctrl.carregar_serie(self._serie_id)
        if not self._serie:
            ctk.CTkLabel(self, text="Série não encontrada.",
                         text_color=TEXTO_S).pack(expand=True)
            return
        self._favorito = self._ctrl.eh_favorito(self._serie_id)
        self._ep_atual = self._ctrl.primeiro_episodio(self._serie_id)
        self._render()

    def _render(self):
        s = self._serie

        # ── Topbar ────────────────────────────────────────────────────────
        topbar = ctk.CTkFrame(self, fg_color=CARD, height=48, corner_radius=0)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        ctk.CTkButton(topbar, text="← Voltar", fg_color=CARD,
                      hover_color=CARD_HOVER, text_color=VERDE,
                      command=self._on_back, width=90).pack(side="left", padx=12)
        ctk.CTkLabel(topbar, text=s["titulo"],
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXTO_P).pack(side="left", padx=8)

        # ── Scroll ────────────────────────────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color=FUNDO,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True)

        # ── Linha topo: capa | info | episódios ───────────────────────────
        main = ctk.CTkFrame(scroll, fg_color="transparent")
        main.pack(fill="x", padx=24, pady=20)

        # Capa
        capa = load_image(s.get("capa_path", ""), size=(200, 285))
        ctk.CTkLabel(main, image=capa, text="",
                     width=200, height=285).pack(side="left", anchor="n")

        # Info central
        info = ctk.CTkFrame(main, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=16)

        label_titulo(info, s["titulo"]).pack(anchor="w")
        ctk.CTkLabel(info, text=f"  {s.get('ano','')}  •  {s.get('genero','')}",
                     font=ctk.CTkFont(size=12), text_color=TEXTO_S).pack(anchor="w", pady=4)

        # IMDB
        row_imdb = ctk.CTkFrame(info, fg_color="transparent")
        row_imdb.pack(anchor="w", pady=4)
        ctk.CTkLabel(row_imdb, text="⭐",
                     font=ctk.CTkFont(size=15)).pack(side="left")
        ctk.CTkLabel(row_imdb, text=f" {s.get('nota_imdb', 0):.1f}  IMDB",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=AMARELO).pack(side="left")

        # Avaliação
        ctk.CTkLabel(info, text="Sua avaliação:",
                     font=ctk.CTkFont(size=12), text_color=TEXTO_S).pack(anchor="w", pady=(8, 2))
        nota_ini = self._ctrl.nota_usuario(self._serie_id)
        estrelas_widget(info, nota_ini,
                        callback=lambda n: self._ctrl.salvar_avaliacao(self._serie_id, n),
                        size=22).pack(anchor="w")

        # Botões
        btn_row = ctk.CTkFrame(info, fg_color="transparent")
        btn_row.pack(anchor="w", fill="x", pady=10)
        botao_primario(btn_row, "▶  Assistir", self._assistir, width=130).pack(side="left", padx=(0, 8))

        self._fav_btn = ctk.CTkButton(
            btn_row,
            text="♥  Favorito" if self._favorito else "♡  Favoritar",
            fg_color=VERDE if self._favorito else CARD,
            hover_color=VERDE_DARK, border_color=BORDA, border_width=1,
            text_color=TEXTO_P if self._favorito else TEXTO_S,
            command=self._toggle_fav, height=38, corner_radius=8, width=130
        )
        self._fav_btn.pack(side="left")

        # ── Painel de episódios (lateral) ─────────────────────────────────
        ep_panel = ctk.CTkFrame(main, fg_color=CARD, corner_radius=10,
                                border_width=1, border_color=BORDA, width=230)
        ep_panel.pack(side="left", anchor="n", padx=(16, 0))
        ep_panel.pack_propagate(False)

        ctk.CTkLabel(ep_panel, text="Episódios",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=TEXTO_P).pack(anchor="w", padx=12, pady=(10, 4))

        ep_scroll = ctk.CTkScrollableFrame(ep_panel, fg_color="transparent",
                                           height=240, scrollbar_button_color=BORDA)
        ep_scroll.pack(fill="x", padx=4, pady=4)
        self._ep_scroll = ep_scroll
        self._renderizar_lista_eps()

        # ── Player / controles ───────────────────────────────────────────
        self._ep_info_lbl = ctk.CTkLabel(
            scroll,
            text=self._ep_label(),
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=VERDE
        )
        self._ep_info_lbl.pack(anchor="w", padx=24, pady=(8, 4))

        nav_row = ctk.CTkFrame(scroll, fg_color="transparent")
        nav_row.pack(anchor="w", padx=24, pady=(0, 12))

        ctk.CTkButton(nav_row, text="⏮ Anterior",
                      fg_color=CARD, border_color=BORDA, border_width=1,
                      hover_color=CARD_HOVER, text_color=TEXTO_S,
                      command=self._ep_anterior, height=34, corner_radius=8
                      ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(nav_row, text="Lista de episódios",
                      fg_color=CARD, border_color=BORDA, border_width=1,
                      hover_color=CARD_HOVER, text_color=TEXTO_S,
                      command=lambda: ep_scroll.yview_moveto(0),
                      height=34, corner_radius=8).pack(side="left", padx=(0, 8))

        ctk.CTkButton(nav_row, text="Próximo ⏭",
                      fg_color=CARD, border_color=BORDA, border_width=1,
                      hover_color=CARD_HOVER, text_color=TEXTO_S,
                      command=self._ep_proximo, height=34, corner_radius=8
                      ).pack(side="left")

        # ── Abas: sinopse / comentários ───────────────────────────────────
        aba_row = ctk.CTkFrame(scroll, fg_color="transparent")
        aba_row.pack(fill="x", padx=24, pady=(4, 0))
        self._aba_var = ctk.StringVar(value="info")
        for texto, val in [("ℹ️  Sinopse", "info"), ("💬  Comentários", "coment")]:
            ctk.CTkButton(
                aba_row, text=texto, command=lambda v=val: self._trocar_aba(v),
                fg_color=VERDE if val == "info" else CARD,
                hover_color=VERDE_DARK, border_color=BORDA, border_width=1,
                text_color=TEXTO_P, height=34, corner_radius=8, width=150
            ).pack(side="left", padx=(0, 8))

        self._aba_container = ctk.CTkFrame(scroll, fg_color="transparent")
        self._aba_container.pack(fill="x", padx=24, pady=8)
        self._renderizar_aba("info")

        # ── Recomendações ─────────────────────────────────────────────────
        recs = self._ctrl.recomendacoes(s.get("genero", ""), self._serie_id)
        if recs:
            ctk.CTkLabel(scroll, text="Séries similares",
                         font=ctk.CTkFont(size=15, weight="bold"),
                         text_color=TEXTO_P).pack(anchor="w", padx=24, pady=(16, 8))
            rec_row = ctk.CTkFrame(scroll, fg_color="transparent")
            rec_row.pack(fill="x", padx=24, pady=(0, 24))
            for rec in recs:
                CardConteudo(rec_row, rec, "serie",
                             on_click=lambda item, t: self._on_open(item["id"], t)
                             ).pack(side="left", padx=6)

    # ── Episódios ─────────────────────────────────────────────────────────
    def _renderizar_lista_eps(self):
        for w in self._ep_scroll.winfo_children():
            w.destroy()
        for temp, eps in sorted(self._temporadas.items()):
            ctk.CTkLabel(self._ep_scroll,
                         text=f"Temporada {temp}",
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=AMARELO).pack(anchor="w", padx=8, pady=(6, 2))
            for ep in eps:
                is_atual = self._ep_atual and ep["id"] == self._ep_atual["id"]
                btn = ctk.CTkButton(
                    self._ep_scroll,
                    text=f"  E{ep['numero']}  {ep.get('titulo','')[:22]}",
                    fg_color=VERDE if is_atual else CARD,
                    hover_color=VERDE_DARK,
                    text_color=TEXTO_P, anchor="w",
                    height=30, font=ctk.CTkFont(size=11), corner_radius=6,
                    command=lambda e=ep: self._selecionar_ep(e)
                )
                btn.pack(fill="x", padx=4, pady=1)

    def _selecionar_ep(self, ep):
        self._ep_atual = ep
        self._ep_info_lbl.configure(text=self._ep_label())
        self._renderizar_lista_eps()
        self._ctrl.salvar_progresso(self._serie_id, ep["id"])

    def _ep_label(self):
        if not self._ep_atual:
            return "Nenhum episódio disponível"
        t = self._ep_atual.get("temporada", 1)
        n = self._ep_atual.get("numero", 1)
        titulo = self._ep_atual.get("titulo", "")
        return f"T{t} E{n} — {titulo}"

    def _ep_proximo(self):
        if not self._ep_atual:
            return
        prox = self._ctrl.proximo_episodio(self._serie_id, self._ep_atual["id"])
        if prox:
            self._selecionar_ep(prox)

    def _ep_anterior(self):
        if not self._ep_atual:
            return
        ant = self._ctrl.episodio_anterior(self._serie_id, self._ep_atual["id"])
        if ant:
            self._selecionar_ep(ant)

    def _assistir(self):
        link = self._ep_atual.get("link_video", "") if self._ep_atual else ""
        if not link:
            link = ""
        self._ctrl.abrir_video(link)

    # ── Abas ──────────────────────────────────────────────────────────────
    def _trocar_aba(self, val):
        for w in self._aba_container.winfo_children():
            w.destroy()
        self._renderizar_aba(val)

    def _renderizar_aba(self, val):
        if val == "info":
            ctk.CTkLabel(self._aba_container,
                         text=self._serie.get("sinopse", "Sem sinopse."),
                         font=ctk.CTkFont(size=13), text_color=TEXTO_S,
                         wraplength=800, justify="left").pack(anchor="w", pady=8)
        else:
            row = ctk.CTkFrame(self._aba_container, fg_color="transparent")
            row.pack(fill="x", pady=(0, 10))
            self._campo_coment = ctk.CTkEntry(
                row, placeholder_text="Escreva um comentário...",
                fg_color="#111", border_color=BORDA,
                text_color=TEXTO_P, height=38, corner_radius=8
            )
            self._campo_coment.pack(side="left", fill="x", expand=True, padx=(0, 8))
            botao_primario(row, "Enviar", self._enviar_coment, width=90).pack(side="left")

            self._lista_coment = ctk.CTkScrollableFrame(
                self._aba_container, fg_color="transparent",
                height=240, scrollbar_button_color=BORDA
            )
            self._lista_coment.pack(fill="x")
            self._carregar_coments()

    def _carregar_coments(self):
        for w in self._lista_coment.winfo_children():
            w.destroy()
        for cm in self._ctrl.buscar_comentarios(self._serie_id):
            item = ctk.CTkFrame(self._lista_coment, fg_color=CARD,
                                corner_radius=8, border_width=1, border_color=BORDA)
            item.pack(fill="x", pady=3)
            ctk.CTkLabel(item, text=f"  {cm['nome']}",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=VERDE).pack(anchor="w", padx=10, pady=(6, 0))
            ctk.CTkLabel(item, text=f"  {cm['texto']}",
                         font=ctk.CTkFont(size=12), text_color=TEXTO_S,
                         wraplength=700, justify="left").pack(anchor="w", padx=10, pady=(0, 6))

    def _enviar_coment(self):
        if self._ctrl.salvar_comentario(self._serie_id, self._campo_coment.get()):
            self._campo_coment.delete(0, "end")
            self._carregar_coments()

    def _toggle_fav(self):
        self._favorito = self._ctrl.alternar_favorito(self._serie_id)
        if self._favorito:
            self._fav_btn.configure(text="♥  Favorito",
                                    fg_color=VERDE, text_color=TEXTO_P)
        else:
            self._fav_btn.configure(text="♡  Favoritar",
                                    fg_color=CARD, text_color=TEXTO_S)
