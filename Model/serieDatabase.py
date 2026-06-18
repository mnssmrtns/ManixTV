import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from database import Database


class SerieDatabase(Database):
    def __init__(self):
        super().__init__("serieDatabase.db")
        self._create_tables()

    def _create_tables(self):
        self.connect()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS series (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                capa_path TEXT DEFAULT '',
                sinopse TEXT DEFAULT '',
                ano INTEGER,
                genero TEXT DEFAULT '',
                nota_imdb REAL DEFAULT 0.0,
                adicionado_por INTEGER DEFAULT 1
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS episodios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                serie_id INTEGER REFERENCES series(id) ON DELETE CASCADE,
                temporada INTEGER DEFAULT 1,
                numero INTEGER DEFAULT 1,
                titulo TEXT DEFAULT '',
                link_video TEXT DEFAULT '',
                formato TEXT DEFAULT 'youtube',
                duracao TEXT DEFAULT ''
            )
        """)
        self.conn.commit()
        self.close()

    # ── Séries ─────────────────────────────────────────────────────────────
    def adicionar_serie(self, titulo, capa_path, sinopse, ano, genero,
                        nota_imdb, adicionado_por):
        return self.insert(
            """INSERT INTO series(titulo,capa_path,sinopse,ano,genero,nota_imdb,adicionado_por)
               VALUES(?,?,?,?,?,?,?)""",
            (titulo, capa_path, sinopse, ano, genero, nota_imdb, adicionado_por)
        )

    def buscar_por_id(self, serie_id):
        return self.fetchone("SELECT * FROM series WHERE id=?", (serie_id,))

    def listar_todas(self):
        return self.fetchall("SELECT * FROM series ORDER BY id DESC")

    def buscar_por_titulo(self, query):
        return self.fetchall(
            "SELECT * FROM series WHERE titulo LIKE ? ORDER BY titulo",
            (f"%{query}%",)
        )

    def buscar_por_genero(self, genero, excluir_id=None, limite=4):
        if excluir_id:
            return self.fetchall(
                "SELECT * FROM series WHERE genero=? AND id!=? ORDER BY nota_imdb DESC LIMIT ?",
                (genero, excluir_id, limite)
            )
        return self.fetchall(
            "SELECT * FROM series WHERE genero=? ORDER BY nota_imdb DESC LIMIT ?",
            (genero, limite)
        )

    def atualizar_serie(self, serie_id, titulo, capa_path, sinopse, ano, genero, nota_imdb):
        self.update_delete(
            "UPDATE series SET titulo=?,capa_path=?,sinopse=?,ano=?,genero=?,nota_imdb=? WHERE id=?",
            (titulo, capa_path, sinopse, ano, genero, nota_imdb, serie_id)
        )

    def excluir_serie(self, serie_id):
        self.update_delete("DELETE FROM series WHERE id=?", (serie_id,))

    def populares(self, limite=8):
        return self.fetchall(
            "SELECT * FROM series ORDER BY nota_imdb DESC LIMIT ?", (limite,)
        )

    def recentes(self, limite=3):
        return self.fetchall(
            "SELECT * FROM series ORDER BY id DESC LIMIT ?", (limite,)
        )

    # ── Episódios ──────────────────────────────────────────────────────────
    def adicionar_episodio(self, serie_id, temporada, numero, titulo,
                           link_video, formato, duracao):
        return self.insert(
            """INSERT INTO episodios(serie_id,temporada,numero,titulo,link_video,formato,duracao)
               VALUES(?,?,?,?,?,?,?)""",
            (serie_id, temporada, numero, titulo, link_video, formato, duracao)
        )

    def listar_episodios(self, serie_id):
        return self.fetchall(
            "SELECT * FROM episodios WHERE serie_id=? ORDER BY temporada,numero",
            (serie_id,)
        )

    def buscar_episodio(self, episodio_id):
        return self.fetchone("SELECT * FROM episodios WHERE id=?", (episodio_id,))

    def proximo_episodio(self, serie_id, episodio_id):
        ep = self.buscar_episodio(episodio_id)
        if not ep:
            return None
        return self.fetchone(
            """SELECT * FROM episodios WHERE serie_id=?
               AND (temporada > ? OR (temporada=? AND numero > ?))
               ORDER BY temporada,numero LIMIT 1""",
            (serie_id, ep["temporada"], ep["temporada"], ep["numero"])
        )

    def episodio_anterior(self, serie_id, episodio_id):
        ep = self.buscar_episodio(episodio_id)
        if not ep:
            return None
        return self.fetchone(
            """SELECT * FROM episodios WHERE serie_id=?
               AND (temporada < ? OR (temporada=? AND numero < ?))
               ORDER BY temporada DESC, numero DESC LIMIT 1""",
            (serie_id, ep["temporada"], ep["temporada"], ep["numero"])
        )

    def excluir_episodio(self, episodio_id):
        self.update_delete("DELETE FROM episodios WHERE id=?", (episodio_id,))

    def primeiro_episodio(self, serie_id):
        return self.fetchone(
            "SELECT * FROM episodios WHERE serie_id=? ORDER BY temporada,numero LIMIT 1",
            (serie_id,)
        )
