import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import customtkinter as ctk
from tkinter import filedialog, messagebox
from constants import *
from widgets import (load_image, load_image_preview, avatar_image, card_frame, label_secao,
                     botao_primario, botao_secundario, entry_padrao, CardConteudo)
import session


class Screen_Home(ctk.CTkFrame):
    def __init__(self, master, on_logout, on_open_content):
        super().__init__(master, fg_color=FUNDO)
        self._on_logout = on_logout
        self._on_open = on_open_content   # on_open(id, tipo)
        self._ctrl = None
        self._sidebar_aberta = True
        self._dados_home = {}
        self._usuario = {}
        self._build()

    # ─────────────────────────────────────────────────────────────────────
    def _build(self):
        from Controller.HomeController import HomeController
        self._ctrl = HomeController()
        self._usuario = self._ctrl.dados_usuario() or {}

        # Layout raiz: sidebar | conteúdo
        self._container = ctk.CTkFrame(self, fg_color=FUNDO)
        self._container.pack(fill="both", expand=True)

        self._sidebar = self._criar_sidebar()
        self._main_area = ctk.CTkFrame(self._container, fg_color=FUNDO)
        self._main_area.pack(side="left", fill="both", expand=True)

        self._topbar = self._criar_topbar()
        self._content_frame = ctk.CTkFrame(self._main_area, fg_color=FUNDO)
        self._content_frame.pack(fill="both", expand=True)

        self._ir_para("home")

    # ─────────────────────────────────────────────────────────────────────
    # SIDEBAR
    # ─────────────────────────────────────────────────────────────────────
    def _criar_sidebar(self):
        sb = ctk.CTkFrame(self._container, fg_color=CARD, width=SIDEBAR_W,
                          corner_radius=0, border_width=0)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        # Logo
        logo_row = ctk.CTkFrame(sb, fg_color="transparent")
        logo_row.pack(fill="x", padx=14, pady=(14, 4))
        ctk.CTkLabel(logo_row,
                     text="Manix ",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=TEXTO_P).pack(side="left")
        ctk.CTkLabel(logo_row, text="TV",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=AMARELO).pack(side="left")

        ctk.CTkFrame(sb, height=1, fg_color=BORDA).pack(fill="x", pady=8)

        # Itens de menu
        itens = [
            ("🏠  Início",      "home"),
            ("🎬  Filmes",      "filmes"),
            ("📺  Séries",      "series"),
            ("❤️  Favoritos",   "favoritos"),
            ("🕐  Histórico",   "historico"),
        ]
        if session.is_admin():
            itens.append(("⚙️  Admin",      "admin"))

        self._nav_btns = {}
        for label, key in itens:
            btn = ctk.CTkButton(
                sb, text=label, anchor="w",
                fg_color=CARD, hover_color=CARD_HOVER,
                text_color=TEXTO_S, font=ctk.CTkFont(size=13),
                height=38, corner_radius=8,
                command=lambda k=key: self._ir_para(k)
            )
            btn.pack(fill="x", padx=10, pady=2)
            self._nav_btns[key] = btn

        # Sair — na base
        ctk.CTkFrame(sb, height=1, fg_color=BORDA).pack(fill="x", side="bottom", pady=8)
        ctk.CTkButton(
            sb, text="🚪  Sair", anchor="w",
            fg_color=CARD, hover_color="#330000",
            text_color="#ff4444", font=ctk.CTkFont(size=13),
            height=38, corner_radius=8,
            command=self._fazer_logout
        ).pack(fill="x", padx=10, side="bottom", pady=(0, 4))

        return sb

    # ─────────────────────────────────────────────────────────────────────
    # TOPBAR
    # ─────────────────────────────────────────────────────────────────────
    def _criar_topbar(self):
        bar = ctk.CTkFrame(self._main_area, fg_color=CARD, height=54, corner_radius=0)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        # Hambúrguer
        ctk.CTkButton(bar, text="☰", width=44, height=44,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      text_color=TEXTO_P, font=ctk.CTkFont(size=18),
                      command=self._toggle_sidebar).pack(side="left", padx=8)

        # Busca
        self._busca_entry = ctk.CTkEntry(
            bar, placeholder_text="🔍  Buscar filmes e séries...",
            fg_color="#111", border_color=BORDA, text_color=TEXTO_P,
            placeholder_text_color=TEXTO_T, height=36, corner_radius=20, width=340
        )
        self._busca_entry.pack(side="left", padx=8)
        self._busca_entry.bind("<Return>", lambda e: self._buscar())
        ctk.CTkButton(bar, text="Buscar", fg_color=VERDE, hover_color=VERDE_DARK,
                      text_color=TEXTO_P, height=36, corner_radius=20, width=80,
                      command=self._buscar).pack(side="left", padx=(0, 8))

        # Perfil (direita)
        perfil_row = ctk.CTkFrame(bar, fg_color="transparent")
        perfil_row.pack(side="right", padx=16)

        foto_path = self._usuario.get("foto_path", "")
        av_img = avatar_image(foto_path, size=36)
        ctk.CTkLabel(perfil_row, image=av_img, text="").pack(side="left", padx=(0, 8))
        nome = self._usuario.get("nome", session.nome())
        plano = self._usuario.get("plano", "gratuito").capitalize()
        info_col = ctk.CTkFrame(perfil_row, fg_color="transparent")
        info_col.pack(side="left")
        ctk.CTkLabel(info_col, text=nome,
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXTO_P).pack(anchor="w")
        ctk.CTkLabel(info_col, text=plano,
                     font=ctk.CTkFont(size=10), text_color=VERDE).pack(anchor="w")

        return bar

    # ─────────────────────────────────────────────────────────────────────
    def _toggle_sidebar(self):
        self._sidebar_aberta = not self._sidebar_aberta
        if self._sidebar_aberta:
            self._sidebar.configure(width=SIDEBAR_W)
        else:
            self._sidebar.configure(width=0)

    def _ir_para(self, destino: str):
        # Destacar botão ativo
        for k, b in self._nav_btns.items():
            b.configure(fg_color=VERDE if k == destino else CARD,
                        text_color=TEXTO_P if k == destino else TEXTO_S)

        # Limpar conteúdo
        for w in self._content_frame.winfo_children():
            w.destroy()

        mapa = {
            "home":      self._tela_home,
            "filmes":    self._tela_catalogo_filmes,
            "series":    self._tela_catalogo_series,
            "favoritos": self._tela_favoritos,
            "historico": self._tela_historico,
            "admin":     self._tela_admin,
        }
        mapa.get(destino, self._tela_home)()

    # ─────────────────────────────────────────────────────────────────────
    # TELAS INTERNAS
    # ─────────────────────────────────────────────────────────────────────
    def _tela_home(self):
        dados = self._ctrl.carregar_home()
        scroll = ctk.CTkScrollableFrame(self._content_frame, fg_color=FUNDO,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True)

        # Banner destaque
        if dados.get("destaque"):
            self._banner_destaque(scroll, dados["destaque"])

        # Seções de cards
        secoes = [
            ("🕐 Continue assistindo", dados.get("historico", []), True),
            ("🎬 Filmes populares",    dados.get("filmes_pop", []), False),
            ("📺 Séries populares",    dados.get("series_pop", []), False),
            ("❤️ Meus favoritos",      dados.get("favoritos", []), True),
        ]
        for titulo, itens, tem_tipo in secoes:
            if not itens:
                continue
            label_secao(scroll, titulo).pack(anchor="w", padx=20, pady=(18, 8))
            row = ctk.CTkFrame(scroll, fg_color="transparent")
            row.pack(fill="x", padx=20)
            for item in itens[:8]:
                tipo = item.get("_tipo", "filme")
                CardConteudo(row, item, tipo,
                             on_click=lambda it, tp: self._on_open(it["id"], tp)
                             ).pack(side="left", padx=5, pady=4)

    def _banner_destaque(self, parent, itens):
        frame = ctk.CTkFrame(parent, fg_color="#111", corner_radius=12,
                             border_width=1, border_color=BORDA, height=160)
        frame.pack(fill="x", padx=20, pady=(16, 0))
        frame.pack_propagate(False)
        ctk.CTkLabel(frame, text="🏆  EM DESTAQUE — Copa do Mundo 2026",
                     font=ctk.CTkFont(size=11), text_color=AMARELO).pack(anchor="w", padx=16, pady=(10, 4))
        row = ctk.CTkFrame(frame, fg_color="transparent")
        row.pack(fill="x", padx=12)
        for item in itens[:4]:
            typ = item.get("_tipo", "filme") if "_tipo" in item else "filme"
            btn = ctk.CTkButton(
                row, text=item.get("titulo", "")[:24],
                fg_color=CARD, hover_color=VERDE_DARK,
                text_color=TEXTO_P, corner_radius=8, height=56, width=180,
                font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda it=item, tp=typ: self._on_open(it["id"], tp)
            )
            btn.pack(side="left", padx=6)

    def _tela_catalogo_filmes(self):
        from Model.filmDatabase import FilmDatabase
        filmes = FilmDatabase().listar_todos()
        self._tela_grid("Filmes", filmes, "filme")

    def _tela_catalogo_series(self):
        from Model.serieDatabase import SerieDatabase
        series = SerieDatabase().listar_todas()
        self._tela_grid("Séries", series, "serie")

    def _tela_grid(self, titulo, itens, tipo):
        scroll = ctk.CTkScrollableFrame(self._content_frame, fg_color=FUNDO,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True)
        label_secao(scroll, titulo).pack(anchor="w", padx=20, pady=(18, 12))

        if not itens:
            ctk.CTkLabel(scroll, text="Nenhum conteúdo disponível ainda.",
                         text_color=TEXTO_T, font=ctk.CTkFont(size=13)).pack(pady=40)
            return

        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="x", padx=20)
        for i, item in enumerate(itens):
            CardConteudo(grid, item, tipo,
                         on_click=lambda it, tp: self._on_open(it["id"], tp)
                         ).pack(side="left", padx=5, pady=5)
            if (i + 1) % 6 == 0:
                grid = ctk.CTkFrame(scroll, fg_color="transparent")
                grid.pack(fill="x", padx=20)

    def _tela_favoritos(self):
        dados = self._ctrl.carregar_home()
        favs = dados.get("favoritos", [])
        scroll = ctk.CTkScrollableFrame(self._content_frame, fg_color=FUNDO,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True)
        label_secao(scroll, "❤️  Meus Favoritos").pack(anchor="w", padx=20, pady=(18, 12))
        if not favs:
            ctk.CTkLabel(scroll, text="Você ainda não adicionou favoritos.",
                         text_color=TEXTO_T, font=ctk.CTkFont(size=13)).pack(pady=40)
            return
        row = ctk.CTkFrame(scroll, fg_color="transparent")
        row.pack(fill="x", padx=20)
        for item in favs:
            CardConteudo(row, item, item.get("_tipo", "filme"),
                         on_click=lambda it, tp: self._on_open(it["id"], tp)
                         ).pack(side="left", padx=5)

    def _tela_historico(self):
        dados = self._ctrl.carregar_home()
        hist = dados.get("historico", [])
        scroll = ctk.CTkScrollableFrame(self._content_frame, fg_color=FUNDO,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True)
        label_secao(scroll, "🕐  Histórico de Visualizações").pack(anchor="w", padx=20, pady=(18, 12))
        if not hist:
            ctk.CTkLabel(scroll, text="Seu histórico está vazio.",
                         text_color=TEXTO_T, font=ctk.CTkFont(size=13)).pack(pady=40)
            return
        row = ctk.CTkFrame(scroll, fg_color="transparent")
        row.pack(fill="x", padx=20)
        for item in hist:
            CardConteudo(row, item, item.get("_tipo", "filme"),
                         on_click=lambda it, tp: self._on_open(it["id"], tp)
                         ).pack(side="left", padx=5)

    # ─────────────────────────────────────────────────────────────────────
    # ADMIN PANEL
    # ─────────────────────────────────────────────────────────────────────
    def _tela_admin(self):
        if not session.is_admin():
            return
        scroll = ctk.CTkScrollableFrame(self._content_frame, fg_color=FUNDO,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True)
        label_secao(scroll, "⚙️  Painel Administrativo").pack(anchor="w", padx=20, pady=(18, 4))
        ctk.CTkLabel(scroll, text="Bem-vindo, Administrador.",
                     text_color=TEXTO_T, font=ctk.CTkFont(size=12)).pack(anchor="w", padx=20, pady=(0, 16))
        abas = ctk.CTkTabview(scroll, fg_color=CARD, segmented_button_fg_color=CARD,
                              segmented_button_selected_color=VERDE,
                              segmented_button_selected_hover_color=VERDE_DARK,
                              text_color=TEXTO_P, border_width=1, border_color=BORDA)
        abas.pack(fill="both", padx=20, pady=8, expand=True)
        abas.add("Adicionar Filme")
        abas.add("Editar Catálogo")
        abas.add("Adicionar Série")
        abas.add("Usuários")
        abas.add("Comentários")
        self._form_adicionar_filme(abas.tab("Adicionar Filme"))
        self._tab_editar_catalogo(abas.tab("Editar Catálogo"))
        self._form_adicionar_serie(abas.tab("Adicionar Série"))
        self._tab_usuarios(abas.tab("Usuários"))
        self._tab_comentarios(abas.tab("Comentários"))

    # ── Helpers ─────────────────────────────────────────────────────────
    def _copiar_capa(self, src_path: str) -> str:
        """Copia imagem para assets/capas/ e retorna caminho absoluto."""
        if not src_path or not os.path.isfile(src_path):
            return ""
        import shutil
        ext = os.path.splitext(src_path)[1].lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"):
            return ""
        nome = f"{os.path.splitext(os.path.basename(src_path))[0]}_{id(src_path)}{ext}"
        dest = os.path.join(CAPAS_DIR, nome)
        os.makedirs(CAPAS_DIR, exist_ok=True)
        shutil.copy2(src_path, dest)
        return os.path.abspath(dest)

    def _buscar_imdb_auto(self, titulo: str, campos: dict, preview_lbl, capa_path_var, err_lbl):
        """Busca dados no IMDB e preenche o formulário."""
        if not titulo.strip():
            err_lbl.configure(text="Digite o título antes de buscar.", text_color="#ff9900")
            return
        err_lbl.configure(text="🔍 Buscando no IMDB...", text_color=AMARELO)
        self.update()
        try:
            from imdb_fetch import buscar_por_titulo, baixar_capa
            dados = buscar_por_titulo(titulo.strip())
            if not dados:
                err_lbl.configure(text="Não encontrado no IMDB.", text_color="#ff4444")
                return
            if "erro" in dados:
                err_lbl.configure(text=dados["erro"], text_color="#ff9900")
                return
            # Preencher campos
            for key, val in [
                ("titulo",    dados.get("titulo", "")),
                ("ano",       str(dados.get("ano", ""))),
                ("genero",    dados.get("genero", "")),
                ("duracao",   dados.get("duracao", "")),
                ("nota_imdb", str(dados.get("nota", ""))),
            ]:
                if key in campos:
                    campos[key].delete(0, "end")
                    campos[key].insert(0, val)
            # Baixar capa automaticamente
            capa_url = dados.get("capa_url", "")
            if capa_url and capa_url != "N/A":
                import time
                nome = f"imdb_{titulo[:20].replace(' ','_')}_{int(time.time())}.jpg"
                dest = os.path.join(CAPAS_DIR, nome)
                if baixar_capa(capa_url, dest):
                    abs_path = os.path.abspath(dest)
                    capa_path_var.set(abs_path)
                    img = load_image_preview(abs_path, size=(80, 115))
                    preview_lbl.configure(image=img, text="")
                    preview_lbl._img_ref = img
            err_lbl.configure(text=f"✅ Dados preenchidos! Nota IMDB: {dados.get('nota', 0)}", text_color=VERDE)
        except Exception as e:
            err_lbl.configure(text=f"Erro IMDB: {e}", text_color="#ff4444")

    def _form_adicionar_filme(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color=CARD,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True)
        campos = {}
        capa_path_var = ctk.StringVar(value="")

        # ── Linha: preview + campos principais ────────────────────────────
        top_row = ctk.CTkFrame(scroll, fg_color="transparent")
        top_row.pack(fill="x", pady=(8, 4))

        # Preview da capa
        preview_col = ctk.CTkFrame(top_row, fg_color="transparent", width=100)
        preview_col.pack(side="left", anchor="n", padx=(4, 12))
        preview_col.pack_propagate(False)
        preview_lbl = ctk.CTkLabel(preview_col, text="Sem\ncapa",
                                   width=90, height=128,
                                   fg_color="#111", corner_radius=6,
                                   text_color=TEXTO_T, font=ctk.CTkFont(size=11))
        preview_lbl.pack()

        campos_col = ctk.CTkFrame(top_row, fg_color="transparent")
        campos_col.pack(side="left", fill="both", expand=True)

        def row(lbl, key, ph="", parent_w=None):
            w = parent_w or campos_col
            ctk.CTkLabel(w, text=lbl, font=ctk.CTkFont(size=12),
                         text_color=TEXTO_S).pack(anchor="w", pady=(4, 0))
            e = entry_padrao(w, ph)
            e.pack(fill="x", pady=(2, 0))
            campos[key] = e

        row("Título", "titulo", "Nome do filme")

        # Linha IMDB fetch
        imdb_row = ctk.CTkFrame(campos_col, fg_color="transparent")
        imdb_row.pack(fill="x", pady=(4, 0))
        err_imdb = ctk.CTkLabel(imdb_row, text="", font=ctk.CTkFont(size=11),
                                text_color=TEXTO_T, wraplength=380)
        ctk.CTkButton(
            imdb_row, text="🎬 Buscar no IMDB",
            fg_color=AMARELO_DK, hover_color="#a07800",
            text_color="#000", height=32, corner_radius=8, width=160,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._buscar_imdb_auto(
                campos["titulo"].get(), campos, preview_lbl, capa_path_var, err_imdb)
        ).pack(side="left", padx=(0, 8))
        err_imdb.pack(side="left", fill="x", expand=True)

        row("Gênero",   "genero",    "Ação, Drama, Comédia...")
        row("Ano",      "ano",       "2026")
        row("Duração",  "duracao",   "2h 10min")
        row("Nota IMDB","nota_imdb", "8.5")
        row("Link vídeo (YouTube URL ou caminho local)", "link_video",
            "https://youtube.com/watch?v=...")

        # Sinopse
        ctk.CTkLabel(scroll, text="Sinopse", font=ctk.CTkFont(size=12),
                     text_color=TEXTO_S).pack(anchor="w", pady=(8, 0))
        sinopse_box = ctk.CTkTextbox(scroll, height=70, fg_color="#111",
                                     border_color=BORDA, border_width=1,
                                     text_color=TEXTO_P, corner_radius=8)
        sinopse_box.pack(fill="x", pady=(2, 8))

        # Formato
        fmt_var = ctk.StringVar(value="youtube")
        fmt_row = ctk.CTkFrame(scroll, fg_color="transparent")
        fmt_row.pack(anchor="w", pady=(0, 8))
        ctk.CTkLabel(fmt_row, text="Formato:", text_color=TEXTO_S,
                     font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 8))
        for fmt in ["youtube", "mp4", "mkv"]:
            ctk.CTkRadioButton(fmt_row, text=fmt, variable=fmt_var, value=fmt,
                               fg_color=VERDE, text_color=TEXTO_S).pack(side="left", padx=4)

        # Capa manual
        capa_row = ctk.CTkFrame(scroll, fg_color="transparent")
        capa_row.pack(fill="x", pady=(4, 0))
        capa_nome_lbl = ctk.CTkLabel(capa_row, text="Nenhuma capa selecionada",
                                     text_color=TEXTO_T, font=ctk.CTkFont(size=11))

        def escolher_capa():
            p = filedialog.askopenfilename(
                title="Selecionar capa",
                filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp *.bmp *.gif"),
                           ("Todos os arquivos", "*.*")]
            )
            if not p:
                return
            dest = self._copiar_capa(p)
            if dest:
                capa_path_var.set(dest)
                capa_nome_lbl.configure(text=os.path.basename(dest), text_color=VERDE)
                img = load_image_preview(dest, size=(90, 128))
                preview_lbl.configure(image=img, text="")
                preview_lbl._img_ref = img
            else:
                capa_nome_lbl.configure(text="Formato não suportado.", text_color="#ff4444")

        ctk.CTkButton(capa_row, text="📁 Selecionar capa",
                      fg_color=CARD, hover_color=CARD_HOVER,
                      border_color=BORDA, border_width=1,
                      text_color=TEXTO_S, height=32, corner_radius=8, width=160,
                      command=escolher_capa).pack(side="left", padx=(0, 8))
        capa_nome_lbl.pack(side="left")

        # Status e salvar
        status_lbl = ctk.CTkLabel(scroll, text="", font=ctk.CTkFont(size=12),
                                  text_color="#ff4444", wraplength=500)
        status_lbl.pack(pady=(8, 0))

        def salvar():
            try:
                nota = float(campos["nota_imdb"].get() or 0)
                ano  = int(campos["ano"].get() or 0)
            except ValueError:
                status_lbl.configure(text="Nota e ano devem ser números.", text_color="#ff4444")
                return
            if not campos["titulo"].get().strip():
                status_lbl.configure(text="Título é obrigatório.", text_color="#ff4444")
                return
            fid = self._ctrl.adicionar_filme(
                titulo=campos["titulo"].get().strip(),
                capa_path=capa_path_var.get(),
                sinopse=sinopse_box.get("1.0", "end").strip(),
                ano=ano, genero=campos["genero"].get(),
                duracao=campos["duracao"].get(),
                nota_imdb=nota,
                link_video=campos["link_video"].get(),
                formato=fmt_var.get()
            )
            status_lbl.configure(text=f"✅ Filme #{fid} adicionado com sucesso!", text_color=VERDE)
            for e in campos.values():
                e.delete(0, "end")
            sinopse_box.delete("1.0", "end")
            capa_path_var.set("")
            capa_nome_lbl.configure(text="Nenhuma capa selecionada", text_color=TEXTO_T)
            preview_lbl.configure(image=None, text="Sem\ncapa")

        ctk.CTkButton(scroll, text="💾  Salvar Filme",
                      fg_color=VERDE, hover_color=VERDE_DARK,
                      text_color=TEXTO_P, height=40, corner_radius=8,
                      font=ctk.CTkFont(size=14, weight="bold"),
                      command=salvar).pack(fill="x", pady=10)

    def _tab_editar_catalogo(self, parent):
        """Aba para listar, editar e excluir filmes do catálogo."""
        main = ctk.CTkFrame(parent, fg_color=CARD)
        main.pack(fill="both", expand=True)

        # Painel esquerdo: lista de filmes
        lista_frame = ctk.CTkFrame(main, fg_color="#111", width=240,
                                   corner_radius=0, border_width=1, border_color=BORDA)
        lista_frame.pack(side="left", fill="y")
        lista_frame.pack_propagate(False)

        ctk.CTkLabel(lista_frame, text="Filmes no catálogo",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=TEXTO_P).pack(padx=12, pady=(10, 4), anchor="w")

        lista_scroll = ctk.CTkScrollableFrame(lista_frame, fg_color="transparent",
                                              scrollbar_button_color=BORDA)
        lista_scroll.pack(fill="both", expand=True, padx=4)

        # Painel direito: formulário de edição
        edit_frame = ctk.CTkScrollableFrame(main, fg_color="transparent",
                                            scrollbar_button_color=BORDA)
        edit_frame.pack(side="left", fill="both", expand=True, padx=16, pady=8)

        instrucao = ctk.CTkLabel(edit_frame,
                                 text="← Selecione um filme para editar",
                                 text_color=TEXTO_T, font=ctk.CTkFont(size=13))
        instrucao.pack(expand=True, pady=60)

        def abrir_edicao(filme):
            for w in edit_frame.winfo_children():
                w.destroy()
            self._form_editar_filme(edit_frame, filme, lambda: _recarregar())

        def _recarregar():
            for w in lista_scroll.winfo_children():
                w.destroy()
            _popular_lista()

        def _popular_lista():
            filmes = self._ctrl.listar_filmes()
            if not filmes:
                ctk.CTkLabel(lista_scroll, text="Nenhum filme.",
                             text_color=TEXTO_T, font=ctk.CTkFont(size=11)).pack(pady=20)
                return
            for f in filmes:
                btn = ctk.CTkButton(
                    lista_scroll,
                    text=f"  {f['titulo'][:26]}",
                    anchor="w", height=34, corner_radius=6,
                    fg_color=CARD, hover_color=VERDE_DARK,
                    text_color=TEXTO_S, font=ctk.CTkFont(size=11),
                    command=lambda fi=f: abrir_edicao(fi)
                )
                btn.pack(fill="x", pady=2)

        _popular_lista()

    def _form_editar_filme(self, parent, filme: dict, on_save):
        """Formulário de edição inline para um filme existente."""
        campos = {}
        capa_path_var = ctk.StringVar(value=filme.get("capa_path", ""))

        ctk.CTkLabel(parent, text=f"Editando: {filme['titulo']}",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=VERDE).pack(anchor="w", pady=(0, 12))

        # Preview atual
        top_row = ctk.CTkFrame(parent, fg_color="transparent")
        top_row.pack(fill="x")

        preview_lbl = ctk.CTkLabel(top_row, text="", width=90, height=128)
        img = load_image_preview(filme.get("capa_path", ""), size=(90, 128))
        preview_lbl.configure(image=img)
        preview_lbl._img_ref = img
        preview_lbl.pack(side="left", anchor="n", padx=(0, 12))

        f_col = ctk.CTkFrame(top_row, fg_color="transparent")
        f_col.pack(side="left", fill="both", expand=True)

        def row(lbl, key, val=""):
            ctk.CTkLabel(f_col, text=lbl, font=ctk.CTkFont(size=11),
                         text_color=TEXTO_S).pack(anchor="w", pady=(4, 0))
            e = entry_padrao(f_col, "")
            e.insert(0, str(val) if val else "")
            e.pack(fill="x", pady=(1, 0))
            campos[key] = e

        row("Título",    "titulo",    filme.get("titulo", ""))
        row("Gênero",    "genero",    filme.get("genero", ""))
        row("Ano",       "ano",       filme.get("ano", ""))
        row("Duração",   "duracao",   filme.get("duracao", ""))
        row("Nota IMDB", "nota_imdb", filme.get("nota_imdb", ""))
        row("Link vídeo","link_video",filme.get("link_video", ""))

        # IMDB fetch
        imdb_err = ctk.CTkLabel(parent, text="", font=ctk.CTkFont(size=11), text_color=TEXTO_T)
        ctk.CTkButton(parent, text="🎬 Atualizar dados do IMDB",
                      fg_color=AMARELO_DK, hover_color="#a07800",
                      text_color="#000", height=32, corner_radius=8,
                      font=ctk.CTkFont(size=11, weight="bold"),
                      command=lambda: self._buscar_imdb_auto(
                          campos["titulo"].get(), campos, preview_lbl, capa_path_var, imdb_err)
                      ).pack(anchor="w", pady=(8, 0))
        imdb_err.pack(anchor="w")

        # Capa
        capa_nome = ctk.CTkLabel(parent,
                                 text=os.path.basename(capa_path_var.get()) or "Sem capa",
                                 text_color=TEXTO_T, font=ctk.CTkFont(size=11))
        def escolher_capa():
            p = filedialog.askopenfilename(
                filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp *.bmp"),
                           ("Todos", "*.*")]
            )
            if p:
                dest = self._copiar_capa(p)
                if dest:
                    capa_path_var.set(dest)
                    capa_nome.configure(text=os.path.basename(dest), text_color=VERDE)
                    img2 = load_image_preview(dest, size=(90, 128))
                    preview_lbl.configure(image=img2)
                    preview_lbl._img_ref = img2

        ctk.CTkButton(parent, text="📁 Trocar capa",
                      fg_color=CARD, hover_color=CARD_HOVER,
                      border_color=BORDA, border_width=1,
                      text_color=TEXTO_S, height=30, corner_radius=8,
                      command=escolher_capa).pack(anchor="w", pady=(6, 0))
        capa_nome.pack(anchor="w")

        # Sinopse
        ctk.CTkLabel(parent, text="Sinopse", font=ctk.CTkFont(size=11),
                     text_color=TEXTO_S).pack(anchor="w", pady=(8, 0))
        sinopse_box = ctk.CTkTextbox(parent, height=65, fg_color="#111",
                                     border_color=BORDA, border_width=1,
                                     text_color=TEXTO_P, corner_radius=8)
        sinopse_box.insert("1.0", filme.get("sinopse", ""))
        sinopse_box.pack(fill="x", pady=(2, 8))

        status_lbl = ctk.CTkLabel(parent, text="", font=ctk.CTkFont(size=12),
                                  text_color=VERDE)
        status_lbl.pack()

        btn_row = ctk.CTkFrame(parent, fg_color="transparent")
        btn_row.pack(fill="x", pady=4)

        def salvar_edicao():
            from Model.filmDatabase import FilmDatabase
            try:
                nota = float(campos["nota_imdb"].get() or 0)
                ano  = int(campos["ano"].get() or 0)
            except ValueError:
                status_lbl.configure(text="Nota e ano devem ser números.", text_color="#ff4444")
                return
            FilmDatabase().atualizar_filme(
                filme_id=filme["id"],
                titulo=campos["titulo"].get(),
                capa_path=capa_path_var.get(),
                sinopse=sinopse_box.get("1.0", "end").strip(),
                ano=ano, genero=campos["genero"].get(),
                duracao=campos["duracao"].get(),
                nota_imdb=nota,
                link_video=campos["link_video"].get(),
                formato=filme.get("formato", "youtube")
            )
            status_lbl.configure(text="✅ Salvo com sucesso!", text_color=VERDE)
            on_save()

        def excluir():
            if messagebox.askyesno("Confirmar exclusao",
                                   f"Excluir '{filme['titulo']}'? Esta acao nao pode ser desfeita."):
                self._ctrl.excluir_filme(filme["id"])
                on_save()
                for w in parent.winfo_children():
                    w.destroy()
                ctk.CTkLabel(parent, text="Filme excluído.",
                             text_color=TEXTO_T, font=ctk.CTkFont(size=13)).pack(pady=40)

        ctk.CTkButton(btn_row, text="💾 Salvar alterações",
                      fg_color=VERDE, hover_color=VERDE_DARK,
                      text_color=TEXTO_P, height=36, corner_radius=8,
                      command=salvar_edicao).pack(side="left", padx=(0, 8))
        ctk.CTkButton(btn_row, text="🗑 Excluir filme",
                      fg_color="#330000", hover_color="#550000",
                      text_color="#ff4444", height=36, corner_radius=8,
                      command=excluir).pack(side="left")

    def _form_adicionar_serie(self, parent):
        campos = {}

        def row(lbl, key, ph=""):
            ctk.CTkLabel(parent, text=lbl, font=ctk.CTkFont(size=12),
                         text_color=TEXTO_S).pack(anchor="w", pady=(4, 0))
            e = entry_padrao(parent, ph)
            e.pack(fill="x", pady=(2, 6))
            campos[key] = e

        row("Título", "titulo", "Nome da série")
        row("Gênero", "genero", "Drama, Ficção...")
        row("Ano", "ano", "2024")
        row("Nota IMDB", "nota_imdb", "9.0")

        ctk.CTkLabel(parent, text="Sinopse", font=ctk.CTkFont(size=12),
                     text_color=TEXTO_S).pack(anchor="w")
        sinopse_box = ctk.CTkTextbox(parent, height=60, fg_color="#111",
                                     border_color=BORDA, border_width=1,
                                     text_color=TEXTO_P, corner_radius=8)
        sinopse_box.pack(fill="x", pady=(2, 8))

        capa_path_var = ctk.StringVar(value="")
        capa_lbl = ctk.CTkLabel(parent, text="Nenhuma capa",
                                text_color=TEXTO_T, font=ctk.CTkFont(size=11))
        capa_lbl.pack(anchor="w")

        def escolher_capa():
            p = filedialog.askopenfilename(filetypes=[("Imagens", "*.jpg *.jpeg *.png *.webp")])
            if p:
                import shutil
                dest = os.path.join(os.path.dirname(__file__), "..", "assets", "capas",
                                    os.path.basename(p))
                shutil.copy2(p, dest)
                capa_path_var.set(dest)
                capa_lbl.configure(text=os.path.basename(p), text_color=VERDE)

        botao_secundario(parent, "📁 Selecionar capa", escolher_capa).pack(anchor="w", pady=4)

        serie_id_var = ctk.IntVar(value=0)
        erro_lbl = ctk.CTkLabel(parent, text="", text_color="#ff4444",
                                font=ctk.CTkFont(size=12))
        erro_lbl.pack()

        def criar_serie():
            try:
                sid = self._ctrl.adicionar_serie(
                    titulo=campos["titulo"].get(),
                    capa_path=capa_path_var.get(),
                    sinopse=sinopse_box.get("1.0", "end").strip(),
                    ano=int(campos["ano"].get() or 0),
                    genero=campos["genero"].get(),
                    nota_imdb=float(campos["nota_imdb"].get() or 0),
                )
                serie_id_var.set(sid)
                erro_lbl.configure(text=f"✅ Série #{sid} criada! Agora adicione episódios abaixo.",
                                   text_color=VERDE)
            except Exception as ex:
                erro_lbl.configure(text=str(ex))

        botao_primario(parent, "Criar Série", criar_serie).pack(fill="x", pady=6)

        # ── Episódio ──────────────────────────────────────────────────────
        ctk.CTkFrame(parent, height=1, fg_color=BORDA).pack(fill="x", pady=10)
        ctk.CTkLabel(parent, text="Adicionar Episódio",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=TEXTO_P).pack(anchor="w")

        ep_campos = {}
        for lbl, key, ph in [
            ("Temporada", "temp", "1"), ("Número", "num", "1"),
            ("Título", "ep_titulo", "Título do episódio"),
            ("Link/URL", "ep_link", "https://youtube.com/..."),
            ("Duração", "ep_dur", "45min"),
        ]:
            ctk.CTkLabel(parent, text=lbl, font=ctk.CTkFont(size=11),
                         text_color=TEXTO_S).pack(anchor="w", pady=(3, 0))
            e = entry_padrao(parent, ph)
            e.pack(fill="x", pady=(1, 4))
            ep_campos[key] = e

        ep_fmt_var = ctk.StringVar(value="youtube")
        ep_fmt_row = ctk.CTkFrame(parent, fg_color="transparent")
        ep_fmt_row.pack(anchor="w")
        for fmt in ["youtube", "mp4", "mkv"]:
            ctk.CTkRadioButton(ep_fmt_row, text=fmt, variable=ep_fmt_var, value=fmt,
                               fg_color=VERDE, text_color=TEXTO_S).pack(side="left", padx=4)
        ep_err = ctk.CTkLabel(parent, text="", text_color="#ff4444",
                              font=ctk.CTkFont(size=11))
        ep_err.pack()

        def add_ep():
            sid = serie_id_var.get()
            if not sid:
                ep_err.configure(text="Crie a série primeiro.")
                return
            try:
                self._ctrl.adicionar_episodio(
                    serie_id=sid,
                    temporada=int(ep_campos["temp"].get() or 1),
                    numero=int(ep_campos["num"].get() or 1),
                    titulo=ep_campos["ep_titulo"].get(),
                    link_video=ep_campos["ep_link"].get(),
                    formato=ep_fmt_var.get(),
                    duracao=ep_campos["ep_dur"].get(),
                )
                ep_err.configure(text="✅ Episódio adicionado!", text_color=VERDE)
                try:
                    ep_campos["num"].delete(0, "end")
                    ep_campos["num"].insert(0, str(int(ep_campos["num"].get() or 1) + 1))
                except Exception:
                    pass
            except Exception as ex:
                ep_err.configure(text=str(ex))

        botao_primario(parent, "+ Adicionar Episódio", add_ep).pack(fill="x", pady=6)

    def _tab_usuarios(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent",
                                        scrollbar_button_color=BORDA, height=400)
        scroll.pack(fill="both", expand=True)
        usuarios = self._ctrl.listar_usuarios()
        for u in usuarios:
            row = ctk.CTkFrame(scroll, fg_color=CARD, corner_radius=8,
                               border_width=1, border_color=BORDA)
            row.pack(fill="x", pady=3)
            info = f"  #{u['id']}  {u['nome']}  —  {u['email']}  [{u['role']}] [{u['plano']}]"
            ctk.CTkLabel(row, text=info, font=ctk.CTkFont(size=12),
                         text_color=TEXTO_S).pack(side="left", padx=10, pady=8)
            if u["role"] != "admin":
                ctk.CTkButton(
                    row, text="Excluir", fg_color="#330000", hover_color="#550000",
                    text_color="#ff4444", width=80, height=30, corner_radius=6,
                    command=lambda uid=u["id"]: self._excluir_usuario(uid, scroll)
                ).pack(side="right", padx=8)

    def _excluir_usuario(self, uid, scroll):
        if messagebox.askyesno("Confirmar", f"Excluir usuário #{uid}?"):
            self._ctrl.excluir_usuario(uid)
            for w in scroll.winfo_children():
                w.destroy()
            for u in self._ctrl.listar_usuarios():
                row = ctk.CTkFrame(scroll, fg_color=CARD, corner_radius=8,
                                   border_width=1, border_color=BORDA)
                row.pack(fill="x", pady=3)
                ctk.CTkLabel(row, text=f"  #{u['id']}  {u['nome']}  —  {u['email']}",
                             text_color=TEXTO_S, font=ctk.CTkFont(size=12)).pack(side="left", padx=10)

    def _tab_comentarios(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent",
                                        scrollbar_button_color=BORDA, height=400)
        scroll.pack(fill="both", expand=True)
        self._renderizar_comentarios_admin(scroll)

    def _renderizar_comentarios_admin(self, scroll):
        for w in scroll.winfo_children():
            w.destroy()
        for cm in self._ctrl.listar_comentarios():
            row = ctk.CTkFrame(scroll, fg_color=CARD, corner_radius=8,
                               border_width=1, border_color=BORDA)
            row.pack(fill="x", pady=3)
            txt = f"  [{cm.get('tipo','?')}#{cm.get('conteudo_id','')}]  {cm.get('autor','?')}:  {cm.get('texto','')[:80]}"
            ctk.CTkLabel(row, text=txt, font=ctk.CTkFont(size=11),
                         text_color=TEXTO_S).pack(side="left", padx=10, pady=6)
            ctk.CTkButton(
                row, text="Excluir", fg_color="#330000", hover_color="#550000",
                text_color="#ff4444", width=70, height=28, corner_radius=6,
                command=lambda cid=cm["id"], s=scroll: self._del_coment(cid, s)
            ).pack(side="right", padx=8)

    def _del_coment(self, cid, scroll):
        self._ctrl.excluir_comentario(cid)
        self._renderizar_comentarios_admin(scroll)

    # ─────────────────────────────────────────────────────────────────────
    def _buscar(self):
        query = self._busca_entry.get().strip()
        if not query:
            return
        resultados = self._ctrl.buscar(query)
        for w in self._content_frame.winfo_children():
            w.destroy()
        scroll = ctk.CTkScrollableFrame(self._content_frame, fg_color=FUNDO,
                                        scrollbar_button_color=BORDA)
        scroll.pack(fill="both", expand=True)
        label_secao(scroll, f'🔍  Resultados para "{query}" ({len(resultados)})').pack(
            anchor="w", padx=20, pady=(18, 12))
        if not resultados:
            ctk.CTkLabel(scroll, text="Nenhum resultado encontrado.",
                         text_color=TEXTO_T).pack(pady=40)
            return
        row = ctk.CTkFrame(scroll, fg_color="transparent")
        row.pack(fill="x", padx=20)
        for item in resultados:
            CardConteudo(row, item, item.get("_tipo", "filme"),
                         on_click=lambda it, tp: self._on_open(it["id"], tp)
                         ).pack(side="left", padx=5)

    def _fazer_logout(self):
        from Controller.LoginController import LoginController
        LoginController().logout()
        self._on_logout()
