"""X-Gateway-Degraded tells a client that a low-quality last resort answered (P4 invalidates such evaluation runs)."""

import tempfile
from pathlib import Path

import yaml
from fastapi.testclient import TestClient
from helpers import FULL_KEY, make_app

from llm_gateway.routing.config import load_routes

MSG = [{"role": "user", "content": "hola"}]


def client(**overrides) -> TestClient:
    c = TestClient(make_app(**overrides))
    c.headers["Authorization"] = f"Bearer {FULL_KEY}"
    return c


def test_a_degraded_link_answers_with_the_header_set():
    r = client().post("/v1/chat/completions", json={"model": "fast", "messages": MSG})
    assert r.status_code == 200 and r.headers["x-gateway-provider"] == "mock:mock-fast"
    assert r.headers["x-gateway-degraded"] == "true"          # mock-fast is marked degraded in routes.yaml


def test_a_regular_link_answers_with_the_header_clear():
    routes = yaml.safe_load(Path("config/routes.yaml").read_text(encoding="utf-8"))
    routes["aliases"]["fast"]["chain"] = [{"provider": "mock", "model": "mock-fast"}]   # not degraded
    path = Path(tempfile.mkdtemp(prefix="gw-routes-")) / "routes.yaml"
    path.write_text(yaml.safe_dump(routes), encoding="utf-8")
    r = client(routes_file=path).post("/v1/chat/completions", json={"model": "fast", "messages": MSG})
    assert r.status_code == 200 and r.headers["x-gateway-degraded"] == "false"


def test_the_header_is_also_sent_on_streams():
    body = {"model": "fast", "messages": MSG, "stream": True}
    with client().stream("POST", "/v1/chat/completions", json=body) as r:
        assert r.headers["x-gateway-degraded"] == "true"


def test_smart_local_runs_only_local_providers():
    chain = load_routes(Path("config/routes.yaml")).aliases["smart_local"].chain
    assert {link.provider for link in chain} <= {"ollama", "mock"}
    assert chain[-1].provider == "mock" and chain[-1].degraded


def test_agents_p4_may_use_smart_local():
    clients = yaml.safe_load(Path("config/clients.example.yaml").read_text(encoding="utf-8"))["clients"]
    assert "smart_local" in clients["agents-p4"]["allowed_aliases"]
