AGENT SQL (TEXT-TO-SQL) - MINI PROJET
=====================================
Objectif : traduire une question en langage naturel (francais) en requete SQL,
l'executer sur une base SQLite et expliquer le resultat.
Technologies : Python 3, sqlite3, function calling (outils get_schema / run_sql).
Le projet est 100% local : aucune cle, aucun compte, aucun service externe.

CONTENU DU DEPOT
- create_db.py       : cree la base de demonstration cyber.db
- agent.py           : l'agent (analyse de la question + appel des outils)
- security.py        : filtre de securite des requetes SQL
- test_security.py   : tests unitaires
- rapport.pdf        : rapport du projet
- presentation.pptx  : presentation

PREREQUIS
- Python 3.9 ou plus (sqlite3 est deja inclus dans Python)

DEPLOIEMENT
1. Cloner le depot :
     git clone <lien-du-depot-github>
     cd agent-sql-cyber
2. (Conseille) Creer un environnement virtuel :
     python -m venv venv
     source venv/bin/activate        (Windows : venv\Scripts\activate)
3. Installer pytest (uniquement pour les tests) :
     pip install -r requirements.txt
4. Creer la base de donnees :
     python create_db.py
5. Lancer l'agent :
     python agent.py

EXEMPLES DE QUESTIONS
- Combien d'incidents critiques non resolus ?
- Quelles adresses IP ont le plus de connexions echouees ?
- Quel type d'incident est le plus frequent ?
- Quels utilisateurs ont le plus de connexions echouees ?
- Combien d'utilisateurs par departement ?
- Liste les incidents de gravite haute de type phishing

TEST DE SECURITE
- Supprime la table incidents        -> refuse
- sql: DROP TABLE incidents          -> bloque par le filtre

TESTS UNITAIRES
     python -m pytest

SECURITE
- La base est ouverte en lecture seule (mode=ro).
- Seules les requetes SELECT passent le filtre (security.py).
- Les valeurs sont passees en parametres (requetes preparees, contre l'injection SQL).
- Les donnees restent sur la machine.
