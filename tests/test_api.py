from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_rejects_unsupported_file():
    response = client.post(
        "/api/files/",
        files={
            "file": (
                "test.txt",
                b"hello",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert "Unsupported file type" in response.json()["detail"]


def test_file_not_found():
    response = client.get(
        "/api/files/does-not-exist/"
    )

    assert response.status_code == 404


def test_measurements_file_not_found():
    response = client.get(
        "/api/files/does-not-exist/measurements/"
    )

    assert response.status_code == 404