"""
imdb_fetch.py — Busca dados no IMDB via OMDb API (gratuito)
Obtenha sua chave grátis em: https://www.omdbapi.com/apikey.aspx
Cole a chave no campo OMDB_API_KEY abaixo ou no arquivo config.py
"""
import os

# ── Chave da API OMDb ─────────────────────────────────────────────────────
# Registre grátis em https://www.omdbapi.com/apikey.aspx
# Depois substitua aqui ou defina em config.py
try:
    from config import OMDB_API_KEY
except ImportError:
    OMDB_API_KEY = ""   # ← cole sua chave aqui se não quiser usar config.py


def buscar_por_titulo(titulo: str) -> dict | None:
    """
    Busca filme/série pelo título no OMDb.
    Retorna dict com: titulo, ano, nota, genero, duracao, sinopse, capa_url
    Retorna None se não encontrar ou se não houver chave/conexão.
    """
    if not OMDB_API_KEY:
        return {"erro": "Chave OMDb não configurada. Veja imdb_fetch.py."}
    try:
        import requests
        resp = requests.get(
            "https://www.omdbapi.com/",
            params={"t": titulo, "apikey": OMDB_API_KEY, "plot": "full"},
            timeout=6
        )
        data = resp.json()
        if data.get("Response") == "False":
            # Tenta busca por search
            resp2 = requests.get(
                "https://www.omdbapi.com/",
                params={"s": titulo, "apikey": OMDB_API_KEY, "type": "movie"},
                timeout=6
            )
            data2 = resp2.json()
            if data2.get("Search"):
                imdb_id = data2["Search"][0]["imdbID"]
                resp3 = requests.get(
                    "https://www.omdbapi.com/",
                    params={"i": imdb_id, "apikey": OMDB_API_KEY, "plot": "full"},
                    timeout=6
                )
                data = resp3.json()
            else:
                return {"erro": f"Título '{titulo}' não encontrado no IMDB."}

        def limpa(val, fallback=""):
            return val if val and val != "N/A" else fallback

        nota_str = limpa(data.get("imdbRating"), "0")
        try:
            nota = float(nota_str)
        except ValueError:
            nota = 0.0

        return {
            "titulo":    limpa(data.get("Title"), titulo),
            "ano":       limpa(data.get("Year", "")[:4], ""),
            "nota":      nota,
            "genero":    limpa(data.get("Genre"), ""),
            "duracao":   limpa(data.get("Runtime"), ""),
            "sinopse":   limpa(data.get("Plot"), ""),
            "capa_url":  limpa(data.get("Poster"), ""),
            "diretor":   limpa(data.get("Director"), ""),
            "elenco":    limpa(data.get("Actors"), ""),
        }
    except ImportError:
        return {"erro": "Instale 'requests': pip install requests"}
    except Exception as e:
        return {"erro": f"Erro ao conectar ao IMDB: {e}"}


def baixar_capa(url: str, destino: str) -> bool:
    """Baixa a imagem de capa do IMDB e salva em destino. Retorna True se ok."""
    if not url or url == "N/A":
        return False
    try:
        import requests
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            with open(destino, "wb") as f:
                f.write(r.content)
            return True
    except Exception:
        pass
    return False
