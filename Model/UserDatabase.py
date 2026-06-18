import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from database import Database
import bcrypt


class UserDatabase(Database):
    def __init__(self):
        super().__init__("UserDatabase.db")
        self._create_tables()

    def _create_tables(self):
        queries = [
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                foto_path TEXT DEFAULT '',
                senha_hash TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                plano TEXT DEFAULT 'gratuito',
                data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            """CREATE TABLE IF NOT EXISTS pagamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                plano TEXT,
                valor REAL,
                status TEXT DEFAULT 'aprovado',
                data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            """CREATE TABLE IF NOT EXISTS historico (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                conteudo_id INTEGER,
                tipo TEXT,
                assistido_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            """CREATE TABLE IF NOT EXISTS favoritos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                conteudo_id INTEGER,
                tipo TEXT,
                UNIQUE(user_id, conteudo_id, tipo)
            )""",
            """CREATE TABLE IF NOT EXISTS comentarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                conteudo_id INTEGER,
                tipo TEXT,
                texto TEXT,
                data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""",
            """CREATE TABLE IF NOT EXISTS avaliacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                conteudo_id INTEGER,
                tipo TEXT,
                nota INTEGER CHECK(nota BETWEEN 1 AND 5),
                UNIQUE(user_id, conteudo_id, tipo)
            )""",
        ]
        self.connect()
        for q in queries:
            self.cursor.execute(q)
        self.conn.commit()
        self.close()

    # ── Users ─────────────────────────────────────────────────────────────
    def criar_usuario(self, nome, email, foto_path, senha, plano="gratuito", role="user"):
        h = bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()
        return self.insert(
            "INSERT INTO users(nome,email,foto_path,senha_hash,plano,role) VALUES(?,?,?,?,?,?)",
            (nome, email, foto_path, h, plano, role)
        )

    def buscar_por_email(self, email):
        return self.fetchone("SELECT * FROM users WHERE email=?", (email,))

    def buscar_por_id(self, user_id):
        return self.fetchone("SELECT * FROM users WHERE id=?", (user_id,))

    def listar_usuarios(self):
        return self.fetchall("SELECT id,nome,email,role,plano,data_cadastro FROM users ORDER BY id")

    def excluir_usuario(self, user_id):
        self.update_delete("DELETE FROM users WHERE id=?", (user_id,))

    def atualizar_foto(self, user_id, foto_path):
        self.update_delete("UPDATE users SET foto_path=? WHERE id=?", (foto_path, user_id))

    def verificar_senha(self, email, senha):
        user = self.buscar_por_email(email)
        if not user:
            return None
        if bcrypt.checkpw(senha.encode(), user["senha_hash"].encode()):
            return user
        return None

    # ── Pagamentos ─────────────────────────────────────────────────────────
    PLANO_VALORES = {"gratuito": 0.0, "basic": 9.90, "premium": 19.90}

    def registrar_pagamento(self, user_id, plano):
        valor = self.PLANO_VALORES.get(plano, 0.0)
        self.insert(
            "INSERT INTO pagamentos(user_id,plano,valor,status) VALUES(?,?,?,'aprovado')",
            (user_id, plano, valor)
        )
        self.update_delete("UPDATE users SET plano=? WHERE id=?", (plano, user_id))

    # ── Histórico ──────────────────────────────────────────────────────────
    def registrar_historico(self, user_id, conteudo_id, tipo):
        # Remove duplicata antes de inserir para manter histórico atualizado
        self.update_delete(
            "DELETE FROM historico WHERE user_id=? AND conteudo_id=? AND tipo=?",
            (user_id, conteudo_id, tipo)
        )
        self.insert(
            "INSERT INTO historico(user_id,conteudo_id,tipo) VALUES(?,?,?)",
            (user_id, conteudo_id, tipo)
        )

    def buscar_historico(self, user_id, limite=12):
        return self.fetchall(
            "SELECT * FROM historico WHERE user_id=? ORDER BY assistido_em DESC LIMIT ?",
            (user_id, limite)
        )

    def limpar_historico(self, user_id):
        self.update_delete("DELETE FROM historico WHERE user_id=?", (user_id,))

    # ── Favoritos ──────────────────────────────────────────────────────────
    def adicionar_favorito(self, user_id, conteudo_id, tipo):
        try:
            self.insert(
                "INSERT INTO favoritos(user_id,conteudo_id,tipo) VALUES(?,?,?)",
                (user_id, conteudo_id, tipo)
            )
            return True
        except Exception:
            return False

    def remover_favorito(self, user_id, conteudo_id, tipo):
        self.update_delete(
            "DELETE FROM favoritos WHERE user_id=? AND conteudo_id=? AND tipo=?",
            (user_id, conteudo_id, tipo)
        )

    def eh_favorito(self, user_id, conteudo_id, tipo):
        r = self.fetchone(
            "SELECT id FROM favoritos WHERE user_id=? AND conteudo_id=? AND tipo=?",
            (user_id, conteudo_id, tipo)
        )
        return r is not None

    def listar_favoritos(self, user_id):
        return self.fetchall(
            "SELECT * FROM favoritos WHERE user_id=? ORDER BY id DESC",
            (user_id,)
        )

    # ── Comentários ────────────────────────────────────────────────────────
    def adicionar_comentario(self, user_id, conteudo_id, tipo, texto):
        return self.insert(
            "INSERT INTO comentarios(user_id,conteudo_id,tipo,texto) VALUES(?,?,?,?)",
            (user_id, conteudo_id, tipo, texto)
        )

    def buscar_comentarios(self, conteudo_id, tipo):
        return self.fetchall(
            """SELECT c.*, u.nome, u.foto_path
               FROM comentarios c JOIN users u ON c.user_id=u.id
               WHERE c.conteudo_id=? AND c.tipo=?
               ORDER BY c.data DESC""",
            (conteudo_id, tipo)
        )

    def listar_todos_comentarios(self):
        return self.fetchall(
            """SELECT c.*, u.nome as autor
               FROM comentarios c JOIN users u ON c.user_id=u.id
               ORDER BY c.data DESC"""
        )

    def excluir_comentario(self, comentario_id):
        self.update_delete("DELETE FROM comentarios WHERE id=?", (comentario_id,))

    # ── Avaliações ─────────────────────────────────────────────────────────
    def avaliar(self, user_id, conteudo_id, tipo, nota):
        existing = self.fetchone(
            "SELECT id FROM avaliacoes WHERE user_id=? AND conteudo_id=? AND tipo=?",
            (user_id, conteudo_id, tipo)
        )
        if existing:
            self.update_delete(
                "UPDATE avaliacoes SET nota=? WHERE user_id=? AND conteudo_id=? AND tipo=?",
                (nota, user_id, conteudo_id, tipo)
            )
        else:
            self.insert(
                "INSERT INTO avaliacoes(user_id,conteudo_id,tipo,nota) VALUES(?,?,?,?)",
                (user_id, conteudo_id, tipo, nota)
            )

    def nota_usuario(self, user_id, conteudo_id, tipo):
        r = self.fetchone(
            "SELECT nota FROM avaliacoes WHERE user_id=? AND conteudo_id=? AND tipo=?",
            (user_id, conteudo_id, tipo)
        )
        return r["nota"] if r else 0

    def media_avaliacoes(self, conteudo_id, tipo):
        r = self.fetchone(
            "SELECT AVG(nota) as media, COUNT(*) as total FROM avaliacoes WHERE conteudo_id=? AND tipo=?",
            (conteudo_id, tipo)
        )
        return r if r else {"media": 0, "total": 0}
