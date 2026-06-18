import sys, os, shutil
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from Model.UserDatabase import UserDatabase
from constants import PLANOS
import session

FOTOS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "fotos")


class RegisterUserController:
    def __init__(self):
        self.db = UserDatabase()
        os.makedirs(FOTOS_DIR, exist_ok=True)

    def registrar(self, nome, email, foto_src, senha, confirmar_senha, plano,
                  dados_cartao=None):
        # ── Validações ──────────────────────────────────────────────────
        if not nome.strip():
            return False, "Nome obrigatório."
        if not email.strip() or "@" not in email:
            return False, "E-mail inválido."
        if len(senha) < 8:
            return False, "Senha deve ter ao menos 8 caracteres."
        if senha != confirmar_senha:
            return False, "As senhas não coincidem."
        if plano not in PLANOS:
            return False, "Plano inválido."
        if self.db.buscar_por_email(email.strip().lower()):
            return False, "E-mail já cadastrado."

        # ── Foto de perfil ──────────────────────────────────────────────
        foto_path = ""
        if foto_src and os.path.exists(foto_src):
            ext = os.path.splitext(foto_src)[1].lower() or ".jpg"
            # temporário: id 0 — atualiza depois
            dest = os.path.join(FOTOS_DIR, f"temp_{nome[:8]}{ext}")
            shutil.copy2(foto_src, dest)
            foto_path = dest

        # ── Pagamento fictício ──────────────────────────────────────────
        user_id = self.db.criar_usuario(
            nome.strip(), email.strip().lower(), foto_path, senha, plano
        )

        # Renomear foto com user_id real
        if foto_path:
            novo_dest = os.path.join(FOTOS_DIR, f"{user_id}{os.path.splitext(foto_path)[1]}")
            os.rename(foto_path, novo_dest)
            self.db.atualizar_foto(user_id, novo_dest)
            foto_path = novo_dest

        if plano != "gratuito":
            self.db.registrar_pagamento(user_id, plano)

        user = self.db.buscar_por_id(user_id)
        session.salvar(user["id"], user["role"], user["nome"])
        return True, user

    def validar_cartao(self, numero, validade, cvv):
        """Simulação — sempre aprovado."""
        if len(numero.replace(" ", "")) < 13:
            return False, "Número de cartão inválido."
        if len(cvv) < 3:
            return False, "CVV inválido."
        return True, "Aprovado (demonstração)"
