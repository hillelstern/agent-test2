from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_upload_and_chat(monkeypatch):
    monkeypatch.setattr(
        "app.main.extract_text_from_pdf",
        lambda _: "Transformer architecture improves performance. loss = cross_entropy(logits, y).",
    )

    files = {"file": ("paper.pdf", b"%PDF-1.4 fake", "application/pdf")}
    upload_resp = client.post("/papers", files=files)
    assert upload_resp.status_code == 200

    payload = upload_resp.json()
    assert payload["summary"]
    assert payload["equations"]

    chat_resp = client.post(f"/papers/{payload['paper_id']}/chat", json={"question": "What improves performance?"})
    assert chat_resp.status_code == 200
    body = chat_resp.json()
    assert body["evidence"]
