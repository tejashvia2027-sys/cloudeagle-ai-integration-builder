
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend import api
from ai_engine.code_generator import validate_generated_code
from documentation.parser import validate_url


client = TestClient(api.app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_generate_endpoint(monkeypatch):
    monkeypatch.setattr(
        api,
        "generate_integration_code",
        lambda blueprint, context: "class CalendlyIntegrationClient: pass"
    )

    response = client.post(
        "/generate",
        json={
            "blueprint": {"integration_name": "Calendly"},
            "code_generation_context": {"api_title": "Calendly API"}
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["language"] == "python"


def test_generate_endpoint_rejects_missing_fields():
    response = client.post("/generate", json={})

    assert response.status_code == 422


def test_generated_client_passes_validator():
    code_path = (
        Path(__file__).resolve().parents[1]
        / "generated_integrations"
        / "calendly_integration_client.py"
    )

    code = code_path.read_text(encoding="utf-8")

    assert validate_generated_code(code) is True


def test_documentation_parser_rejects_http():
    with pytest.raises(ValueError):
        validate_url("http://example.com/openapi.json")


def test_documentation_parser_rejects_localhost():
    with pytest.raises(ValueError):
        validate_url("https://localhost/openapi.json")
