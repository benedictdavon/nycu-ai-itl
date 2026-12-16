"""Serving the built frontend (scaffold, Part D): real files, SPA fallback, /api 404, traversal."""

from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import _serve_frontend

INDEX = "<html>spa</html>"
SECRET = "outside dist"


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    """An app serving a small dist folder, with a file next to dist that must stay private."""
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text(INDEX)
    (dist / "assets" / "app.js").write_text("console.log('app')")
    (tmp_path / "secret.txt").write_text(SECRET)
    app = FastAPI()
    _serve_frontend(app, dist)
    return TestClient(app)


def test_real_file_is_served(client: TestClient) -> None:
    response = client.get("/assets/app.js")
    assert response.status_code == 200
    assert response.text == "console.log('app')"


@pytest.mark.parametrize("path", ["/", "/requester/ask", "/assets/missing.js"])
def test_unknown_path_returns_index(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert response.text == INDEX


@pytest.mark.parametrize("path", ["/api", "/api/nope"])
def test_unknown_api_path_is_json_404(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


@pytest.mark.parametrize("path", ["/..%2Fsecret.txt", "/assets/..%2F..%2Fsecret.txt"])
def test_path_traversal_does_not_leave_dist(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert SECRET not in response.text
    assert response.text == INDEX
