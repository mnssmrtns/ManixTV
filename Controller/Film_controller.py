import sys, os, webbrowser
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from Model.filmDatabase import FilmDatabase
from Model.UserDatabase import UserDatabase
import session


class FilmController:
    def __init__(self):
        self.fdb = FilmDatabase()
        self.udb = UserDatabase()

    def carregar_filme(self, filme_id):
        return self.fdb.buscar_por_id(filme_id)

    def recomendacoes(self, genero, excluir_id):
        return self.fdb.buscar_por_genero(genero, excluir_id, limite=4)

    def salvar_avaliacao(self, filme_id, nota):
        self.udb.avaliar(session.user_id(), filme_id, "filme", nota)

    def nota_usuario(self, filme_id):
        return self.udb.nota_usuario(session.user_id(), filme_id, "filme")

    def media_avaliacoes(self, filme_id):
        return self.udb.media_avaliacoes(filme_id, "filme")

    def salvar_comentario(self, filme_id, texto):
        if not texto.strip():
            return False
        self.udb.adicionar_comentario(session.user_id(), filme_id, "filme", texto.strip())
        self.udb.registrar_historico(session.user_id(), filme_id, "filme")
        return True

    def buscar_comentarios(self, filme_id):
        return self.udb.buscar_comentarios(filme_id, "filme")

    def registrar_visualizacao(self, filme_id):
        self.udb.registrar_historico(session.user_id(), filme_id, "filme")

    def alternar_favorito(self, filme_id):
        uid = session.user_id()
        if self.udb.eh_favorito(uid, filme_id, "filme"):
            self.udb.remover_favorito(uid, filme_id, "filme")
            return False
        self.udb.adicionar_favorito(uid, filme_id, "filme")
        return True

    def eh_favorito(self, filme_id):
        return self.udb.eh_favorito(session.user_id(), filme_id, "filme")

    def abrir_video(self, link):
        if not link:
            return False
        try:
            webbrowser.open(link)
            return True
        except Exception:
            return False
