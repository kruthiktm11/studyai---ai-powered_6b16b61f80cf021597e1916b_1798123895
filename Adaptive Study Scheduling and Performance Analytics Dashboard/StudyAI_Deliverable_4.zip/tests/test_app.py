import os, tempfile
import app as module

def test_health():
    client = module.app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"

def test_plan_builder():
    plan = module.make_plan(["Networks", "DBMS"], 2, weak_topics=["DBMS"])
    assert len(plan) == 7
    assert plan[0]["focus"] == "DBMS"
    assert plan[0]["hours"] == 2
