"""Creation d'une base SQLite de demonstration (theme : securite informatique)."""
import sqlite3, random
from datetime import datetime, timedelta

random.seed(42)
conn = sqlite3.connect("cyber.db")
cur = conn.cursor()
cur.executescript("""
DROP TABLE IF EXISTS incidents; DROP TABLE IF EXISTS connexions; DROP TABLE IF EXISTS utilisateurs;
CREATE TABLE utilisateurs (id INTEGER PRIMARY KEY, nom TEXT, role TEXT, departement TEXT);
CREATE TABLE connexions (id INTEGER PRIMARY KEY, user_id INTEGER, ip TEXT, date_heure TEXT,
                         succes INTEGER, FOREIGN KEY(user_id) REFERENCES utilisateurs(id));
CREATE TABLE incidents (id INTEGER PRIMARY KEY, type TEXT, gravite TEXT, ip_source TEXT,
                        date_incident TEXT, resolu INTEGER);
""")
noms = ["Amine","Sara","Youssef","Imane","Omar","Salma","Hamza","Nada","Karim","Lina"]
roles = ["admin","employe","employe","employe","stagiaire"]
deps = ["IT","RH","Finance","Ventes"]
for i, n in enumerate(noms, 1):
    cur.execute("INSERT INTO utilisateurs VALUES (?,?,?,?)", (i, n, random.choice(roles), random.choice(deps)))
ips = ["192.168.1.%d" % i for i in range(10, 20)] + ["185.220.101.5", "45.155.205.9"]
debut = datetime(2026, 11, 1)
for _ in range(300):
    ip = random.choice(ips)
    ok = 0 if ip.startswith(("185.", "45.")) and random.random() < 0.9 else int(random.random() < 0.85)
    d = debut + timedelta(minutes=random.randint(0, 40*24*60))
    cur.execute("INSERT INTO connexions (user_id,ip,date_heure,succes) VALUES (?,?,?,?)",
                (random.randint(1, 10), ip, d.strftime("%Y-%m-%d %H:%M:%S"), ok))
types = ["brute_force", "phishing", "malware", "scan_ports", "injection_sql"]
for _ in range(40):
    d = debut + timedelta(hours=random.randint(0, 40*24))
    cur.execute("INSERT INTO incidents (type,gravite,ip_source,date_incident,resolu) VALUES (?,?,?,?,?)",
                (random.choice(types), random.choice(["faible","moyenne","haute","critique"]),
                 random.choice(ips), d.strftime("%Y-%m-%d"), random.randint(0, 1)))
conn.commit(); conn.close()
print("Base cyber.db creee.")
