import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from database import Database


class FilmDatabase(Database):
    def __init__(self):
        super().__init__("filmDatabase.db")
        self._create_tables()

    def _create_tables(self):
        self.connect()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS filmes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                capa_path TEXT DEFAULT '',
                sinopse TEXT DEFAULT '',
                ano INTEGER,
                genero TEXT DEFAULT '',
                duracao TEXT DEFAULT '',
                nota_imdb REAL DEFAULT 0.0,
                link_video TEXT DEFAULT '',
                formato TEXT DEFAULT 'youtube',
                adicionado_por INTEGER DEFAULT 1
            )
        """)
        self.conn.commit()
        self.close()

    # ── CRUD ───────────────────────────────────────────────────────────────
    def adicionar_filme(self, titulo, capa_path, sinopse, ano, genero,
                        duracao, nota_imdb, link_video, formato, adicionado_por):
        return self.insert(
            """INSERT INTO filmes(titulo,capa_path,sinopse,ano,genero,duracao,
               nota_imdb,link_video,formato,adicionado_por)
               VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (titulo, capa_path, sinopse, ano, genero, duracao,
             nota_imdb, link_video, formato, adicionado_por)
        )

    def buscar_por_id(self, filme_id):
        return self.fetchone("SELECT * FROM filmes WHERE id=?", (filme_id,))

    def listar_todos(self):
        return self.fetchall("SELECT * FROM filmes ORDER BY id DESC")

    def buscar_por_genero(self, genero, excluir_id=None, limite=4):
        if excluir_id:
            return self.fetchall(
                "SELECT * FROM filmes WHERE genero=? AND id!=? ORDER BY nota_imdb DESC LIMIT ?",
                (genero, excluir_id, limite)
            )
        return self.fetchall(
            "SELECT * FROM filmes WHERE genero=? ORDER BY nota_imdb DESC LIMIT ?",
            (genero, limite)
        )

    def buscar_por_titulo(self, query):
        return self.fetchall(
            "SELECT * FROM filmes WHERE titulo LIKE ? ORDER BY titulo",
            (f"%{query}%",)
        )

    def atualizar_filme(self, filme_id, titulo, capa_path, sinopse, ano,
                        genero, duracao, nota_imdb, link_video, formato):
        self.update_delete(
            """UPDATE filmes SET titulo=?,capa_path=?,sinopse=?,ano=?,genero=?,
               duracao=?,nota_imdb=?,link_video=?,formato=? WHERE id=?""",
            (titulo, capa_path, sinopse, ano, genero, duracao,
             nota_imdb, link_video, formato, filme_id)
        )

    def excluir_filme(self, filme_id):
        self.update_delete("DELETE FROM filmes WHERE id=?", (filme_id,))

    def populares(self, limite=8):
        return self.fetchall(
            "SELECT * FROM filmes ORDER BY nota_imdb DESC LIMIT ?", (limite,)
        )

    def recentes(self, limite=3):
        return self.fetchall(
            "SELECT * FROM filmes ORDER BY id DESC LIMIT ?", (limite,)
        )
