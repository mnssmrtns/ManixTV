"""
Manix TV — app.py
Entry point do aplicativo de streaming Copa do Mundo 2026.
"""
import os, sys, random

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import customtkinter as ctk
from constants import *
import session

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


# ─────────────────────────────────────────────────────────────────────────────
# Bootstrap: admin
# ─────────────────────────────────────────────────────────────────────────────
def bootstrap_admin():
    from Model.UserDatabase import UserDatabase
    db = UserDatabase()
    if not db.buscar_por_email(ADMIN_EMAIL):
        db.criar_usuario(ADMIN_NOME, ADMIN_EMAIL, "", ADMIN_SENHA, "premium", "admin")
        print(f"[ManixTV] Admin criado: {ADMIN_EMAIL} / {ADMIN_SENHA}")


# ─────────────────────────────────────────────────────────────────────────────
# Bootstrap: usuários fictícios
# ─────────────────────────────────────────────────────────────────────────────
_USUARIOS_FICTICIOS = [
    ("Carlos Silva",    "carlos@email.com",  "basic"),
    ("Ana Oliveira",    "ana@email.com",     "premium"),
    ("Pedro Santos",    "pedro@email.com",   "gratuito"),
    ("Maria Costa",     "maria@email.com",   "premium"),
    ("João Ferreira",   "joao@email.com",    "basic"),
    ("Luísa Barbosa",   "luisa@email.com",   "basic"),
]

def bootstrap_usuarios():
    from Model.UserDatabase import UserDatabase
    db = UserDatabase()
    ids = []
    for nome, email, plano in _USUARIOS_FICTICIOS:
        u = db.buscar_por_email(email)
        if not u:
            uid = db.criar_usuario(nome, email, "", "senha@123", plano)
        else:
            uid = u["id"]
        ids.append(uid)
    return ids


# ─────────────────────────────────────────────────────────────────────────────
# Bootstrap: conteúdo de demonstração
# ─────────────────────────────────────────────────────────────────────────────
_FILMES_DEMO = [
    {
        "titulo": "Gol do Brasil",
        "sinopse": "A emocionante jornada da Seleção Brasileira rumo à glória máxima. Um time, um sonho, uma Copa. "
                   "Com jogadas memoráveis e momentos que ficaram para sempre na história do futebol mundial.",
        "ano": 2026, "genero": "Esporte",
        "duracao": "2h 05min", "nota_imdb": 8.7,
        "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    },
    {
        "titulo": "Verde Amarelo",
        "sinopse": "A jornada que o mundo esperava. Documentário íntimo sobre os bastidores da seleção, "
                   "revelando as histórias humanas por trás dos maiores craques do planeta.",
        "ano": 2026, "genero": "Drama",
        "duracao": "1h 58min", "nota_imdb": 9.1,
        "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    },
    {
        "titulo": "Campeões da Copa",
        "sinopse": "Os bastidores da conquista mais esperada em décadas. "
                   "Acesso exclusivo ao vestiário, treinos e decisões que moldaram o time campeão.",
        "ano": 2026, "genero": "Documentário",
        "duracao": "1h 30min", "nota_imdb": 8.3,
        "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    },
    {
        "titulo": "A Final",
        "sinopse": "Tensão, emoção e glória. A decisão mais aguardada da história recente do futebol, "
                   "narrada minuto a minuto com depoimentos exclusivos dos protagonistas.",
        "ano": 2026, "genero": "Esporte",
        "duracao": "2h 15min", "nota_imdb": 9.5,
        "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    },
    {
        "titulo": "Neymar: O Retorno",
        "sinopse": "A história de superação de um dos maiores jogadores de todos os tempos, "
                   "voltando contra tudo e contra todos para disputar sua última Copa do Mundo.",
        "ano": 2026, "genero": "Drama",
        "duracao": "1h 45min", "nota_imdb": 8.9,
        "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    },
    {
        "titulo": "América em Chamas",
        "sinopse": "Uma Copa realizada em três países, três culturas e milhões de histórias. "
                   "O torneio mais grandioso já organizado, visto de dentro para fora.",
        "ano": 2026, "genero": "Documentário",
        "duracao": "1h 20min", "nota_imdb": 7.8,
        "link": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    },
]

_COMENTARIOS_FILMES = {
    "Gol do Brasil": [
        ("Carlos Silva",  "Que jogo incrível! Brasil mostrando toda sua magia. Esse time é histórico!", 5),
        ("Ana Oliveira",  "Emocionante demais, chorei do começo ao fim. Obrigado por essa Copa maravilhosa!", 5),
        ("Pedro Santos",  "Melhor Copa que já assisti na vida. O Brasil mereceu demais!", 4),
        ("Maria Costa",   "Jogadores incríveis, tática perfeita. Esse treinador é um gênio!", 5),
        ("João Ferreira", "Assisti 3 vezes e cada vez emociona mais. Cinema puro.", 4),
    ],
    "Verde Amarelo": [
        ("Ana Oliveira",  "Documentário incrível! Nunca imaginei que tinha tanta história por trás.", 5),
        ("Luísa Barbosa", "Me fez amar ainda mais o futebol. Produção impecável.", 5),
        ("Carlos Silva",  "Os bastidores mostram o quanto esses atletas se dedicam. Respeito total.", 4),
        ("Maria Costa",   "Emocionante ver a família dos jogadores. Futebol é paixão e família.", 5),
    ],
    "Campeões da Copa": [
        ("João Ferreira", "Acesso exclusivo ao vestiário valeu cada segundo. Imperdível!", 5),
        ("Pedro Santos",  "Fiquei com a sensação de estar lá com eles. Documentário excepcional.", 4),
        ("Carlos Silva",  "O treinador explicando as táticas é de outro nível. Aprendi muito.", 4),
    ],
    "A Final": [
        ("Luísa Barbosa", "Revivi cada minuto dessa final histórica. Ainda dá arrepio!", 5),
        ("Ana Oliveira",  "A narração é perfeita, dá aquela sensação de estar no estádio.", 5),
        ("Maria Costa",   "Brasil campeão! Esse filme captura tudo que sentimos naquele dia.", 5),
        ("Pedro Santos",  "Os depoimentos pós-jogo dos jogadores adversários são muito honestos.", 4),
        ("Carlos Silva",  "Final perfeita para uma Copa perfeita. 10/10.", 5),
    ],
    "Neymar: O Retorno": [
        ("João Ferreira", "Independente do que pensam, essa história de superação é inspiradora.", 4),
        ("Ana Oliveira",  "Chorei em vários momentos. A determinação dele é impressionante.", 5),
        ("Luísa Barbosa", "Melhor filme de esporte que vi em anos. O Ney é um fenômeno.", 5),
    ],
    "América em Chamas": [
        ("Carlos Silva",  "Ver as três culturas juntas foi lindo. Copa mais diversa da história.", 4),
        ("Maria Costa",   "A organização foi impecável. Esse documentário mostra os bastidores disso.", 4),
        ("Pedro Santos",  "Interessante ver como EUA, México e Canadá se uniram por um sonho.", 3),
    ],
}


def bootstrap_conteudo_demo(user_ids: list):
    from Model.filmDatabase import FilmDatabase
    from Model.serieDatabase import SerieDatabase
    from Model.UserDatabase import UserDatabase
    udb = UserDatabase()
    fdb = FilmDatabase()
    sdb = SerieDatabase()

    # ── Filmes ────────────────────────────────────────────────────────────
    if not fdb.listar_todos():
        # Mapear nome → user_id para comentários
        nome_para_uid = {}
        for uid in user_ids:
            u = udb.buscar_por_id(uid)
            if u:
                nome_para_uid[u["nome"]] = uid

        for f in _FILMES_DEMO:
            fid = fdb.adicionar_filme(
                titulo=f["titulo"], capa_path="",
                sinopse=f["sinopse"], ano=f["ano"],
                genero=f["genero"], duracao=f["duracao"],
                nota_imdb=f["nota_imdb"],
                link_video=f["link"], formato="youtube",
                adicionado_por=1
            )
            # Comentários e avaliações fictícias
            coments = _COMENTARIOS_FILMES.get(f["titulo"], [])
            for nome, texto, nota in coments:
                uid = nome_para_uid.get(nome)
                if uid:
                    try:
                        udb.adicionar_comentario(uid, fid, "filme", texto)
                        udb.avaliar(uid, fid, "filme", nota)
                    except Exception:
                        pass

    # ── Séries ────────────────────────────────────────────────────────────
    if not sdb.listar_todas():
        series_demo = [
            {
                "titulo": "Copa 2026: Nos Bastidores",
                "sinopse": "A série documental definitiva sobre a Copa do Mundo 2026. "
                           "Câmeras acompanham as delegações, árbitros, torcidas e organizadores "
                           "ao longo de todo o torneio, revelando o que nenhuma transmissão ao vivo mostrou.",
                "ano": 2026, "genero": "Documentário", "nota_imdb": 9.2,
                "eps": [
                    ("O Começo da Jornada", "T1E1 — As seleções chegam à América do Norte"),
                    ("Treinos e Superação",  "T1E2 — Os segredos dos treinos nos bastidores"),
                    ("A Virada",             "T1E3 — Os jogos que definiram os favoritos"),
                    ("A Grande Final",       "T1E4 — Minuto a minuto da decisão histórica"),
                    ("Campeões Eternos",     "T1E5 — A celebração que parou o Brasil"),
                ]
            },
            {
                "titulo": "Lendas do Futebol",
                "sinopse": "Série de entrevistas exclusivas com os maiores nomes da história do futebol, "
                           "falando sobre suas carreiras, conquistas e o que o esporte significa para eles.",
                "ano": 2025, "genero": "Esporte", "nota_imdb": 8.6,
                "eps": [
                    ("Pelé: O Rei Eterno",    "T1E1 — O legado do maior de todos"),
                    ("Ronaldo: O Fenômeno",   "T1E2 — De Bento Ribeiro para o mundo"),
                    ("Zidane: A Elegância",   "T1E3 — O futebol como arte"),
                    ("Messi vs Cristiano",    "T1E4 — A rivalidade que dividiu gerações"),
                ]
            },
        ]

        for s in series_demo:
            sid = sdb.adicionar_serie(
                titulo=s["titulo"], capa_path="",
                sinopse=s["sinopse"], ano=s["ano"],
                genero=s["genero"], nota_imdb=s["nota_imdb"],
                adicionado_por=1
            )
            for i, (titulo_ep, _desc) in enumerate(s["eps"], 1):
                sdb.adicionar_episodio(
                    serie_id=sid, temporada=1, numero=i,
                    titulo=titulo_ep,
                    link_video="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    formato="youtube", duracao="45min"
                )
            # Comentários e avaliações para séries
            if user_ids:
                comentarios_serie = [
                    "Série imperdível! Cada episódio melhor que o anterior.",
                    "Produção de altíssima qualidade. Vale cada minuto.",
                    "Já maratonei tudo em um fim de semana. Incrível!",
                    "Emocionou demais. Série perfeita para quem ama futebol.",
                ]
                for j, uid in enumerate(user_ids[:4]):
                    try:
                        udb.adicionar_comentario(uid, sid, "serie", comentarios_serie[j])
                        udb.avaliar(uid, sid, "serie", random.randint(4, 5))
                    except Exception:
                        pass

    print("[ManixTV] Conteúdo demo carregado.")


# ─────────────────────────────────────────────────────────────────────────────
# App principal
# ─────────────────────────────────────────────────────────────────────────────
class ManixApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} — Streaming Copa do Mundo 2026")
        self.geometry(f"{APP_W}x{APP_H}")
        self.minsize(APP_MIN_W, APP_MIN_H)
        self.configure(fg_color=FUNDO)
        self._tela_atual = None
        self._iniciar_tela()

    def _iniciar_tela(self):
        if session.logado():
            self._mostrar_home()
        else:
            self._mostrar_login()

    def _limpar(self):
        if self._tela_atual:
            self._tela_atual.destroy()
            self._tela_atual = None

    def _mostrar_login(self):
        self._limpar()
        from View.Screen_Login import Screen_Login
        self._tela_atual = Screen_Login(
            self,
            on_login_ok=lambda u: self._mostrar_home(),
            on_register=self._mostrar_registro
        )
        self._tela_atual.pack(fill="both", expand=True)

    def _mostrar_registro(self):
        self._limpar()
        from View.Screen_RegisterUser import Screen_RegisterUser
        self._tela_atual = Screen_RegisterUser(
            self,
            on_sucesso=lambda u: self._mostrar_home(),
            on_voltar=self._mostrar_login
        )
        self._tela_atual.pack(fill="both", expand=True)

    def _mostrar_home(self):
        self._limpar()
        from View.Screen_Home import Screen_Home
        self._tela_atual = Screen_Home(
            self,
            on_logout=self._mostrar_login,
            on_open_content=self._abrir_conteudo
        )
        self._tela_atual.pack(fill="both", expand=True)

    def _mostrar_filme(self, filme_id):
        self._limpar()
        from View.Screen_Film import Screen_Film
        self._tela_atual = Screen_Film(
            self, filme_id,
            on_back=self._mostrar_home,
            on_open_content=self._abrir_conteudo
        )
        self._tela_atual.pack(fill="both", expand=True)

    def _mostrar_serie(self, serie_id):
        self._limpar()
        from View.Screen_Serie import Screen_Serie
        self._tela_atual = Screen_Serie(
            self, serie_id,
            on_back=self._mostrar_home,
            on_open_content=self._abrir_conteudo
        )
        self._tela_atual.pack(fill="both", expand=True)

    def _abrir_conteudo(self, conteudo_id: int, tipo: str):
        if tipo == "filme":
            self._mostrar_filme(conteudo_id)
        else:
            self._mostrar_serie(conteudo_id)


if __name__ == "__main__":
    bootstrap_admin()
    user_ids = bootstrap_usuarios()
    bootstrap_conteudo_demo(user_ids)
    app = ManixApp()
    app.mainloop()
