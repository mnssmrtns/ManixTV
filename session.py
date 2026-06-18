import json, os

SESSION_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "session.json")

_session: dict = {}


def salvar(user_id: int, role: str, nome: str):
    global _session
    _session = {"user_id": user_id, "role": role, "nome": nome}
    with open(SESSION_FILE, "w") as f:
        json.dump(_session, f)


def carregar() -> dict:
    global _session
    if _session:
        return _session
    if os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE) as f:
                _session = json.load(f)
            return _session
        except Exception:
            pass
    return {}


def limpar():
    global _session
    _session = {}
    if os.path.exists(SESSION_FILE):
        os.remove(SESSION_FILE)


def logado() -> bool:
    return bool(carregar())


def user_id() -> int:
    return carregar().get("user_id", 0)


def role() -> str:
    return carregar().get("role", "user")


def nome() -> str:
    return carregar().get("nome", "")


def is_admin() -> bool:
    return role() == "admin"
