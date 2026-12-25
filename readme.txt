AGENT SQL (TEXT-TO-SQL) - MINI PROJET

Auteurs : Zakaria Oulad ben Brahim (SMI0031/24)
          Islam Hjiuoij Sahli (SMI0041/24)


DESCRIPTION
Agent qui traduit une question en francais en requete SQL, l'execute sur une
base SQLite (sqlite3) et explique le resultat. Il utilise le principe du
function calling (outils get_schema et run_sql). Le projet est 100% local :
aucune cle, aucun compte, aucun service externe.

CONTENU DU DEPOT
- agent.py            : l'agent (analyse de la question + appel des outils)
- create_db.py        : cree la base de demonstration cyber.db
- cyber.db            : base SQLite (3 tables : utilisateurs, connexions, incidents)
- security.py         : filtre de securite des requetes SQL
- test_security.py    : tests unitaires (pytest)
- requirements.txt    : dependances (pytest, pour les tests uniquement)
- rapportai.pdf       : rapport du projet
- presentation.pptx   : presentation
- readme.txt          : ce fichier

PREREQUIS
- Python 3.9 ou plus (sqlite3 est deja inclus dans Python)
- Git (facultatif, on peut aussi telecharger le depot en ZIP)
- Verifier la version dans l'invite de commandes (cmd) :
     py --version
  (Linux / Mac : python3 --version)

DEPLOIEMENT (Windows, invite de commandes cmd)
1. Recuperer le projet :
     git clone https://github.com/zakariabenbrahim060-art/agent-sql-ai.git
     cd agent-sql-ai
   (ou sur GitHub : bouton Code > Download ZIP, puis decompresser le dossier
    et ouvrir cmd dans ce dossier)

2. (Conseille) Creer un environnement virtuel :
     py -m venv venv
     venv\Scripts\activate

3. Installer les dependances (pytest, pour les tests) :
     py -m pip install -r requirements.txt

4. Creer la base de donnees :
     py create_db.py

5. Lancer l'agent :
     py agent.py
   Taper une question, puis "quit" pour sortir.

DEPLOIEMENT (Linux / Mac)
   Memes etapes en remplacant "py" par "python3" :
     python3 -m venv venv
     source venv/bin/activate
     python3 -m pip install -r requirements.txt
     python3 create_db.py
     python3 agent.py

EXEMPLES DE QUESTIONS
- Combien d'incidents critiques non resolus ?
- Quelles adresses IP ont le plus de connexions echouees ?
- Quel type d'incident est le plus frequent ?
- Quels utilisateurs ont le plus de connexions echouees ?
- Combien d'utilisateurs par departement ?
- Liste les incidents de gravite haute de type phishing

TEST DE SECURITE
- Supprime la table incidents      -> refuse (lecture seule)
- sql: DROP TABLE incidents        -> bloque par le filtre

TESTS UNITAIRES
     py -m pytest
   (Linux / Mac : python3 -m pytest)
   Resultat attendu : 8 passed

SECURITE
- Base ouverte en lecture seule (mode=ro).
- Seules les requetes SELECT sont acceptees (security.py).
- Valeurs passees en parametres (requetes preparees).
- Donnees 100% locales, aucune cle API.
