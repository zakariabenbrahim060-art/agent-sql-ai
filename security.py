"""Verification de securite des requetes SQL generees par le LLM."""
import re

INTERDITS = ["insert", "update", "delete", "drop", "alter", "create", "replace",
             "attach", "detach", "pragma", "vacuum", "truncate"]

def verifier_requete(sql: str) -> str:
    """Retourne la requete nettoyee ou leve ValueError si elle est dangereuse."""
    s = sql.strip().rstrip(";").strip()
    if ";" in s:
        raise ValueError("Plusieurs requetes interdites")
    if "--" in s or "/*" in s:
        raise ValueError("Commentaires SQL interdits")
    if not re.match(r"^select\b", s, re.IGNORECASE):
        raise ValueError("Seules les requetes SELECT sont autorisees")
    for mot in INTERDITS:
        if re.search(r"\b" + mot + r"\b", s, re.IGNORECASE):
            raise ValueError("Mot-cle interdit : " + mot)
    return s
