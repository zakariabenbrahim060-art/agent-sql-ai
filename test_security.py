from security import verifier_requete
import pytest

def test_select_ok():
    assert verifier_requete("SELECT * FROM incidents;") == "SELECT * FROM incidents"

@pytest.mark.parametrize("sql", ["DROP TABLE incidents", "SELECT 1; DELETE FROM utilisateurs",
    "UPDATE utilisateurs SET role='admin'", "SELECT * FROM incidents -- x", "PRAGMA table_info(x)"])
def test_dangereux(sql):
    with pytest.raises(ValueError):
        verifier_requete(sql)

import agent
def test_agent_sql_generation():
    plan = agent.comprendre("Combien d'incidents critiques non résolus ?")
    sql, params = agent.construire_sql(plan)
    assert sql == "SELECT COUNT(*) AS n FROM incidents WHERE gravite = ? AND resolu = 0" and params == ("critique",)

def test_agent_refuse_suppression():
    with pytest.raises(ValueError):
        agent.comprendre("Supprime la table incidents")
