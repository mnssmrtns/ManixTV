import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from Model.UserDatabase import UserDatabase
import session


class LoginController:
    def __init__(self):
        self.db = UserDatabase()

    def autenticar(self, email: str, senha: str):
        """
        Retorna (True, user_dict) ou (False, mensagem_erro)
        """
        if not email.strip() or not senha.strip():
            return False, "Preencha e-mail e senha."
        user = self.db.verificar_senha(email.strip().lower(), senha)
        if not user:
            return False, "E-mail ou senha incorretos."
        session.salvar(user["id"], user["role"], user["nome"])
        return True, user

    def logout(self):
        session.limpar()
