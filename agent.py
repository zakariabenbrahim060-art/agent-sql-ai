"""Agent SQL (text-to-SQL) 100% local : question en francais -> requete SQL -> resultat -> explication.
Pas de service externe ni de cle : l'analyse de la question se fait par regles (mots-cles + expressions regulieres).
L'agent appelle des outils (function calling) : get_schema et run_sql."""
import os, re, sys, sqlite3, unicodedata
from security import verifier_requete

DB = "cyber.db"

# ---------- Outils appeles par l'agent ----------
def connexion_lecture_seule():
    # mode=ro : meme si le filtre est contourne, SQLite refuse toute ecriture
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

def get_schema() -> str:
    with connexion_lecture_seule() as c:
        return "\n".join(l[0] for l in c.execute("SELECT sql FROM sqlite_master WHERE type='table'"))

def run_sql(query: str, params=()):
    q = verifier_requete(query)
    with connexion_lecture_seule() as c:
        cur = c.execute(q, params)
        cols = [d[0] for d in cur.description]
        return cols, cur.fetchmany(50)  # limite de 50 lignes

OUTILS = {"get_schema": get_schema, "run_sql": run_sql}

# ---------- Analyse de la question (NLP simple) ----------
def normaliser(t: str) -> str:
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")

GRAVITES = ["faible", "moyenne", "haute", "critique"]
TYPES = {"brute": "brute_force", "phishing": "phishing", "hameconnage": "phishing", "malware": "malware",
         "scan": "scan_ports", "injection": "injection_sql"}
ROLES = ["admin", "employe", "stagiaire"]
DEPS = {"it": "IT", "rh": "RH", "finance": "Finance", "ventes": "Ventes"}
MOTS_DANGER = ["supprime", "efface", "detruis", "modifie", "ajoute", "insere", "drop", "delete", "update"]

def contient(q, mots):
    return any(re.search(r"\b" + m, q) for m in mots)

def comprendre(question: str) -> dict:
    q = normaliser(question)
    if contient(q, MOTS_DANGER):
        raise ValueError("Action refusee : l'agent est en lecture seule, il ne peut pas modifier la base.")
    # 1. table concernee
    if contient(q, ["connexion", "login", "authentification", "tentative"]): table = "connexions"
    elif contient(q, ["incident", "attaque", "alerte"]): table = "incidents"
    elif contient(q, ["utilisateur", "employe", "admin", "stagiaire", "personne", "agent"]): table = "utilisateurs"
    else: raise ValueError("Je n'ai pas compris de quelle table il s'agit (incidents, connexions ou utilisateurs).")
    # 2. filtres
    f = []  # liste de (condition SQL, valeur, description)
    if table == "incidents":
        for g in GRAVITES:
            if re.search(r"\b" + g, q): f.append(("gravite = ?", g, f"gravite {g}"))
        for k, v in TYPES.items():
            if re.search(r"\b" + k, q) and "type d" not in q: f.append(("type = ?", v, f"type {v}"))
        if re.search(r"non resolu|pas resolu|ouvert|en cours", q): f.append(("resolu = 0", None, "non resolus"))
        elif re.search(r"\bresolu", q): f.append(("resolu = 1", None, "resolus"))
    if table == "connexions":
        if re.search(r"echou|echec|rate|refuse", q): f.append(("c.succes = 0", None, "echouees"))
        elif re.search(r"reussi|succes", q): f.append(("c.succes = 1", None, "reussies"))
    if table == "utilisateurs":
        for r in ROLES:
            if re.search(r"\b" + r, q): f.append(("role = ?", r, f"role {r}"))
        for k, v in DEPS.items():
            if re.search(r"\b" + k + r"\b", q): f.append(("departement = ?", v, f"departement {v}"))
    ip = re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", q)
    if ip and table in ("incidents", "connexions"):
        col = "ip_source" if table == "incidents" else "c.ip"
        f.append((col + " = ?", ip.group(), f"IP {ip.group()}"))
    # 3. operation
    singulier = bool(re.match(r"\s*quel\b|\s*quelle\b|\s*qui\b", q))
    if re.search(r"le plus|les plus|top|classement|frequent|par ", q): op = "top"
    elif re.search(r"combien|nombre|total", q): op = "count"
    else: op = "list"
    # 4. regroupement
    group = None
    if table == "incidents":
        if re.search(r"type", q): group = "type"
        elif re.search(r"gravite", q): group = "gravite"
        elif re.search(r"\bip\b|adresse|source", q): group = "ip_source"
    elif table == "connexions":
        group = "u.nom" if re.search(r"utilisateur|nom|qui|personne", q) else "c.ip"
    else:
        if re.search(r"departement", q): group = "departement"
        elif re.search(r"role", q): group = "role"
    if op == "top" and not group: op = "count" if re.search(r"combien|nombre", q) else "list"
    return {"table": table, "filtres": f, "op": op, "group": group, "limite": 1 if singulier else 5}

def construire_sql(p: dict):
    t, f = p["table"], p["filtres"]
    src = {"connexions": "connexions c JOIN utilisateurs u ON u.id = c.user_id"}.get(t, t)
    where = (" WHERE " + " AND ".join(x[0] for x in f)) if f else ""
    params = tuple(x[1] for x in f if x[1] is not None)
    if p["op"] == "top":
        sql = f"SELECT {p['group']}, COUNT(*) AS n FROM {src}{where} GROUP BY {p['group']} ORDER BY n DESC LIMIT {p['limite']}"
    elif p["op"] == "count":
        sql = f"SELECT COUNT(*) AS n FROM {src}{where}"
    else:
        cols = {"incidents": "*", "utilisateurs": "*", "connexions": "c.id, u.nom, c.ip, c.date_heure, c.succes"}[t]
        sql = f"SELECT {cols} FROM {src}{where} LIMIT 20"
    return sql, params

def expliquer(p, cols, rows) -> str:
    desc = " ".join(x[2] for x in p["filtres"]) or "sans filtre"
    if not rows: return "Aucun resultat pour cette question."
    if p["op"] == "count": return f"Il y a {rows[0][0]} {p['table']} ({desc})."
    if p["op"] == "top":
        l = ", ".join(f"{r[0]} ({r[1]})" for r in rows)
        return f"Classement par {cols[0]} dans {p['table']} ({desc}) : {l}."
    return f"{len(rows)} ligne(s) affichee(s) depuis {p['table']} ({desc})."

def poser_question(question: str) -> str:
    # mode expert : "sql: SELECT ..." (sert a tester le filtre de securite)
    if question.lower().startswith("sql:"):
        try: cols, rows = OUTILS["run_sql"](question[4:]); return f"{cols}\n{rows}"
        except Exception as e: return f"Requete bloquee : {e}"
    try:
        plan = comprendre(question)
        sql, params = construire_sql(plan)
        print(f"  [outil] run_sql -> {sql}  {params if params else ''}")
        cols, rows = OUTILS["run_sql"](sql, params)
    except ValueError as e:
        return str(e)
    for r in rows[:10]: print("  ", r)
    return expliquer(plan, cols, rows)

if __name__ == "__main__":
    if not os.path.exists(DB): sys.exit("Lance d'abord : python create_db.py")
    print("Agent SQL local - tape 'quit' pour sortir. Exemple : Quel type d'incident est le plus frequent ?")
    while True:
        q = input("\nQuestion > ").strip()
        if q.lower() in ("quit", "exit", "q"): break
        if q: print(poser_question(q))
