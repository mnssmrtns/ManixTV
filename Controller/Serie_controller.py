import sys, os, webbrowser
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from Model.serieDatabase import SerieDatabase
from Model.UserDatabase import UserDatabase
import session


class SerieController:
    def __init__(self):
        self.sdb = SerieDatabase()
        self.udb = UserDatabase()

    def carregar_serie(self, serie_id):
        serie = self.sdb.buscar_por_id(serie_id)
        if not serie:
            return None, []
        eps = self.sdb.listar_episodios(serie_id)
        # Agrupar por temporada
        temporadas = {}
        for ep in eps:
            t = ep["temporada"]
            temporadas.setdefault(t, []).append(ep)
        return serie, temporadas

    def carregar_episodio(self, episodio_id):
        return self.sdb.buscar_episodio(episodio_id)

    def proximo_episodio(self, serie_id, episodio_id):
        return self.sdb.proximo_episodio(serie_id, episodio_id)

    def episodio_anterior(self, serie_id, episodio_id):
        return self.sdb.episodio_anterior(serie_id, episodio_id)

    def primeiro_episodio(self, serie_id):
        return self.sdb.primeiro_episodio(serie_id)

    def salvar_progresso(self, serie_id, episodio_id):
        self.udb.registrar_historico(session.user_id(), serie_id, "serie")

    def salvar_avaliacao(self, serie_id, nota):
        self.udb.avaliar(session.user_id(), serie_id, "serie", nota)

    def nota_usuario(self, serie_id):
        return self.udb.nota_usuario(session.user_id(), serie_id, "serie")

    def media_avaliacoes(self, serie_id):
        return self.udb.media_avaliacoes(serie_id, "serie")

    def salvar_comentario(self, serie_id, texto):
        if not texto.strip():
            return False
        self.udb.adicionar_comentario(session.user_id(), serie_id, "serie", texto.strip())
        return True

    def buscar_comentarios(self, serie_id):
        return self.udb.buscar_comentarios(serie_id, "serie")

    def alternar_favorito(self, serie_id):
        uid = session.user_id()
        if self.udb.eh_favorito(uid, serie_id, "serie"):
            self.udb.remover_favorito(uid, serie_id, "serie")
            return False
        self.udb.adicionar_favorito(uid, serie_id, "serie")
        return True

    def eh_favorito(self, serie_id):
        return self.udb.eh_favorito(session.user_id(), serie_id, "serie")

    def recomendacoes(self, genero, excluir_id):
        return self.sdb.buscar_por_genero(genero, excluir_id, limite=4)

    def abrir_video(self, link):
        if not link:
            return False
        try:
            webbrowser.open(link)
            return True
        except Exception:
            return False
