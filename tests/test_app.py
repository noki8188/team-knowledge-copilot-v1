from io import BytesIO


def test_upload_and_list_document(client):
    response = client.post(
        "/documents/upload",
        files={"file": ("guide.md", b"# Handbook\nThis system handles customer support escalation and inventory checks." , "text/markdown")},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["filename"] == "guide.md"
    assert payload["chunk_count"] >= 1

    list_response = client.get("/documents")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


def test_empty_upload_rejected(client):
    response = client.post("/documents/upload", files={"file": ("empty.txt", b"", "text/plain")})
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_invalid_file_rejected(client):
    response = client.post("/documents/upload", files={"file": ("notes.csv", b"a,b,c", "text/csv")})
    assert response.status_code == 400


def test_chat_returns_citations(client):
    client.post(
        "/documents/upload",
        files={"file": ("runbook.txt", b"The deployment runbook says to verify staging logs before production release.", "text/plain")},
    )
    response = client.post("/chat", json={"question": "What does the deployment runbook say?"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["grounded"] is True
    assert len(payload["citations"]) >= 1


def test_chat_without_match_is_safe(client):
    response = client.post("/chat", json={"question": "What is our compensation policy?"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["grounded"] is False
    assert "could not find enough grounded evidence" in payload["answer"].lower()


def test_daily_report_generated_from_same_day_history(client):
    client.post(
        "/documents/upload",
        files={"file": ("ops.txt", b"Incident response steps include checking alerts and reviewing on-call notes.", "text/plain")},
    )
    client.post("/chat", json={"question": "How should I respond to an incident?"})
    response = client.post("/reports/daily", json={})
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "generated"
    assert payload["source_count"] >= 1


def test_daily_report_empty_state(client):
    response = client.post("/reports/daily", json={})
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "empty"


def test_history_returns_chat_and_reports(client):
    client.post(
        "/documents/upload",
        files={"file": ("policy.txt", b"Employees should create a daily report before leaving for the day.", "text/plain")},
    )
    client.post("/chat", json={"question": "What should employees do before leaving?"})
    client.post("/reports/daily", json={})
    response = client.get("/history")
    assert response.status_code == 200
    payload = response.json()
    assert any(item["type"] == "chat" for item in payload)
    assert any(item["type"] == "report" for item in payload)
