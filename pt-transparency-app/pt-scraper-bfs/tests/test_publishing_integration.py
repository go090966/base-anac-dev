import json
from pathlib import Path
import importlib.util

import pytest
from fastapi.testclient import TestClient

def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ROOT = Path(__file__).resolve().parents[1]
api_mod = _load("api_dyn", ROOT / "api.py")
ai_service_mod = _load("ai_service_dyn", ROOT / "ai_service.py")
ipa_mod = _load("ipa_dyn", ROOT / "ipa.py")
IPAService = ipa_mod.IPAService


def _write_art13_schema(dir_path: Path) -> None:
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "$id": "urn:test:art13",
        "title": "Art. 13 - Pubbliche amministrazioni",
        "type": "object",
        "properties": {"denominazione": {"type": "string"}},
        "required": ["denominazione"],
        "additionalProperties": False,
    }
    (dir_path / "art13-v1.0.0.schema.json").write_text(json.dumps(schema), encoding="utf-8")


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    _write_art13_schema(tmp_path)
    monkeypatch.setenv("PUBLISHING_SCHEMAS_DIR", str(tmp_path))
    monkeypatch.setenv("GROQ_API_KEY", "local")
    app = api_mod.create_app(IPAService())
    return TestClient(app)


def test_evaluate_batch_marks_eligible(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    async def fake_fetch(self, url: str):
        return {"url": url, "kind": "pdf", "content_type": "application/pdf", "text": "Denominazione: Comune di Test", "meta": {}}

    monkeypatch.setattr(api_mod.DocumentExtractor, "fetch_and_extract", fake_fetch, raising=True)

    payload = {"branch_hint": "Art. 13", "files": [{"url": "https://example.com/file.pdf", "title": "Elenco pubbliche amministrazioni"}]}
    r = client.post("/api/publishing/evaluate-batch", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == 1
    res = data["results"][0]
    assert res["eligible"] is True
    assert res["best"]["schema_key"] == "art13"


def test_extract_returns_validated_json(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    async def fake_fetch(self, url: str):
        return {"url": url, "kind": "pdf", "content_type": "application/pdf", "text": "Denominazione: Comune di Test", "meta": {}}

    monkeypatch.setattr(api_mod.DocumentExtractor, "fetch_and_extract", fake_fetch, raising=True)

    class FakeClient:
        def __init__(self):
            self.calls = 0

        async def chat_completion(self, *, prompt: str, max_tokens: int):
            self.calls += 1
            if self.calls == 1:
                return ('{"denominazione":"Comune di Test"}', {"model": "llama-3.3-70b-versatile"})
            return ("## Dati\n- Denominazione: Comune di Test", {"model": "llama-3.3-70b-versatile"})

    monkeypatch.setattr(api_mod.GroqClient, "from_env", staticmethod(lambda api_key: FakeClient()), raising=True)

    schemas = client.get("/api/publishing/schemas").json()["schemas"]
    schema_id = schemas[0]["id"]
    r = client.post("/api/publishing/extract", json={"url": "https://example.com/file.pdf", "title": "x", "branch_hint": "Art. 13", "schema_id": schema_id})
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    assert data["data"]["denominazione"] == "Comune di Test"
    assert "schema" in data
    assert "report" in data


def test_upload_chain_upload_to_extraction(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    class FakeClient:
        def __init__(self):
            self.calls = 0

        async def chat_completion(self, *, prompt: str, max_tokens: int):
            self.calls += 1
            if self.calls == 1:
                return ('{"denominazione":"Comune Upload"}', {"model": "llama-3.3-70b-versatile"})
            return ("## Dati\n- Denominazione: Comune Upload", {"model": "llama-3.3-70b-versatile"})

    monkeypatch.setattr(api_mod.GroqClient, "from_env", staticmethod(lambda api_key: FakeClient()), raising=True)

    files = {"file": ("test.txt", b"Denominazione: Comune Upload", "text/plain")}
    data = {"branch_hint": "Art. 13"}
    r = client.post("/api/publishing/upload", files=files, data=data)
    assert r.status_code == 200
    obj = r.json()
    assert obj["status"] == "success"
    assert obj["data"]["denominazione"] == "Comune Upload"


def test_evaluate_batch_unsupported_type(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    """Unsupported file types should return eligible=False with error unsupported_type."""
    payload = {"branch_hint": "Art. 13", "files": [{"url": "https://example.com/file.zip", "title": "Archivio"}]}
    r = client.post("/api/publishing/evaluate-batch", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == 1
    res = data["results"][0]
    assert res["eligible"] is False
    assert res["error"] == "unsupported_type"


def test_evaluate_batch_non_classificabile(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    """Documents without matching article keywords should be non-classificabile."""
    async def fake_fetch(self, url: str):
        return {"url": url, "kind": "pdf", "content_type": "application/pdf", "text": "Un testo generico senza alcun riferimento normativo", "meta": {}}

    monkeypatch.setattr(api_mod.DocumentExtractor, "fetch_and_extract", fake_fetch, raising=True)

    payload = {"branch_hint": "", "files": [{"url": "https://example.com/generic.pdf", "title": "Documento generico"}]}
    r = client.post("/api/publishing/evaluate-batch", json=payload)
    assert r.status_code == 200
    data = r.json()
    res = data["results"][0]
    assert res["eligible"] is False
    assert res["error"] == "documento_non_classificabile"


def test_extract_repair_loop_invalid_then_valid(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    """Test that the repair loop recovers from invalid JSON on first attempt."""
    async def fake_fetch(self, url: str):
        return {"url": url, "kind": "pdf", "content_type": "application/pdf", "text": "Denominazione: Comune di Repair Test", "meta": {}}

    monkeypatch.setattr(api_mod.DocumentExtractor, "fetch_and_extract", fake_fetch, raising=True)

    class FakeClientWithRepair:
        def __init__(self):
            self.calls = 0

        async def chat_completion(self, *, prompt: str, max_tokens: int):
            self.calls += 1
            if self.calls == 1:
                # First attempt: return invalid JSON
                return ('INVALID JSON {{{', {"model": "test"})
            if self.calls == 2:
                # Second attempt (repair): return valid JSON
                return ('{"denominazione":"Comune di Repair Test"}', {"model": "test"})
            # Report generation
            return ("## Report\nDenominazione: Comune di Repair Test", {"model": "test"})

    monkeypatch.setattr(api_mod.GroqClient, "from_env", staticmethod(lambda api_key: FakeClientWithRepair()), raising=True)

    schemas = client.get("/api/publishing/schemas").json()["schemas"]
    schema_id = schemas[0]["id"]
    r = client.post("/api/publishing/extract", json={"url": "https://example.com/file.pdf", "title": "x", "branch_hint": "Art. 13", "schema_id": schema_id})
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    assert data["data"]["denominazione"] == "Comune di Repair Test"


def test_extract_repair_loop_validation_then_valid(client: TestClient, monkeypatch: pytest.MonkeyPatch):
    """Test that the repair loop recovers from schema validation failure on first attempt."""
    async def fake_fetch(self, url: str):
        return {"url": url, "kind": "pdf", "content_type": "application/pdf", "text": "Denominazione: Comune Validazione", "meta": {}}

    monkeypatch.setattr(api_mod.DocumentExtractor, "fetch_and_extract", fake_fetch, raising=True)

    class FakeClientWithValidation:
        def __init__(self):
            self.calls = 0

        async def chat_completion(self, *, prompt: str, max_tokens: int):
            self.calls += 1
            if self.calls == 1:
                # First attempt: valid JSON but fails additionalProperties (extra field)
                return ('{"denominazione":"Test","extra_field":"bad"}', {"model": "test"})
            if self.calls == 2:
                # Repair attempt: correct JSON
                return ('{"denominazione":"Comune Validazione"}', {"model": "test"})
            return ("## Report", {"model": "test"})

    monkeypatch.setattr(api_mod.GroqClient, "from_env", staticmethod(lambda api_key: FakeClientWithValidation()), raising=True)

    schemas = client.get("/api/publishing/schemas").json()["schemas"]
    schema_id = schemas[0]["id"]
    r = client.post("/api/publishing/extract", json={"url": "https://example.com/file.pdf", "title": "x", "branch_hint": "Art. 13", "schema_id": schema_id})
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "success"
    assert data["data"]["denominazione"] == "Comune Validazione"
