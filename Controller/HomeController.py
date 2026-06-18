import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from Model.UserDatabase import UserDatabase
from Model.filmDatabase import FilmDatabase
from Model.serieDatabase import SerieDatabase
import session


class HomeController:
    def __init__(self):
        self.udb = UserDatabase()
        self.fdb = FilmDatabase()
        self.sdb = SerieDatabase()

    def carregar_home(self):
        uid = session.user_id()
        historico_raw = self.udb.buscar_historico(uid, limite=8)
        historico = self._resolver_historico(historico_raw)

        favoritos_raw = self.udb.listar_favoritos(uid)
        favoritos = self._resolver_historico(favoritos_raw)

        filmes_pop   = self.fdb.populares(8)
        series_pop   = self.sdb.populares(8)
        filmes_rec   = self.fdb.recentes(3)
        series_rec   = self.sdb.recentes(3)
        destaque = (filmes_rec + series_rec)[:4]

        return {
            "historico":   historico,
            "favoritos":   favoritos,
            "filmes_pop":  filmes_pop,
            "series_pop":  series_pop,
            "destaque":    destaque,
        }

    def _resolver_historico(self, itens):
        resultado = []
        for h in itens:
            tipo = h.get("tipo") or h.get("tipo", "filme")
            cid  = h.get("conteudo_id")
            if tipo == "filme":
                obj = self.fdb.buscar_por_id(cid)
            else:
                obj = self.sdb.buscar_por_id(cid)
            if obj:
                obj["_tipo"] = tipo
                resultado.append(obj)
        return resultado

    def buscar(self, query: str):
        filmes = self.fdb.buscar_por_titulo(query)
        series = self.sdb.buscar_por_titulo(query)
        for f in filmes:
            f["_tipo"] = "filme"
        for s in series:
            s["_tipo"] = "serie"
        return filmes + series

    def alternar_favorito(self, conteudo_id, tipo):
        uid = session.user_id()
        if self.udb.eh_favorito(uid, conteudo_id, tipo):
            self.udb.remover_favorito(uid, conteudo_id, tipo)
            return False
        else:
            self.udb.adicionar_favorito(uid, conteudo_id, tipo)
            return True

    def dados_usuario(self):
        return self.udb.buscar_por_id(session.user_id())

    # ── Admin ──────────────────────────────────────────────────────────────
    def listar_usuarios(self):
        return self.udb.listar_usuarios()

    def excluir_usuario(self, uid):
        self.udb.excluir_usuario(uid)

    def listar_comentarios(self):
        return self.udb.listar_todos_comentarios()

    def excluir_comentario(self, cid):
        self.udb.excluir_comentario(cid)

    # Filmes admin
    def adicionar_filme(self, **kw):
        return self.fdb.adicionar_filme(**kw, adicionado_por=session.user_id())

    def excluir_filme(self, fid):
        self.fdb.excluir_filme(fid)

    def listar_filmes(self):
        return self.fdb.listar_todos()

    # Séries admin
    def adicionar_serie(self, **kw):
        return self.sdb.adicionar_serie(**kw, adicionado_por=session.user_id())

    def adicionar_episodio(self, **kw):
        return self.sdb.adicionar_episodio(**kw)

    def excluir_serie(self, sid):
        self.sdb.excluir_serie(sid)

    def listar_series(self):
        return self.sdb.listar_todas()
