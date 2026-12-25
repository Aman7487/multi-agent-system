from fastapi.testclient import TestClient


def test_health():
    # Import inside the test so missing env vars don't break collection.
    from main import app

    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
