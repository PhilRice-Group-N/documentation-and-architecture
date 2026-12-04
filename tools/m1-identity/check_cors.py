"""Exercise pinned Starlette middleware with the proposed CORS configuration and a fake ASGI app."""
import json
from pathlib import Path
import starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from starlette.testclient import TestClient

directory = Path(__file__).resolve().parents[2] / "shared/contracts/m1-identity/fixtures"

async def fake_app(scope, receive, send):
    await JSONResponse({})(scope, receive, send)

client = TestClient(CORSMiddleware(
    fake_app, allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["X-Request-ID", "Retry-After", "Location"],
    allow_credentials=False, max_age=600,
))
for name in ("cors-preflight-allowed", "cors-preflight-disallowed", "cors-actual-response-headers"):
    data = json.loads((directory / (name + ".json")).read_text())
    request, expected = data["request"], data["response"]
    seen = client.request(request["method"], request["path"], headers=request["headers"])
    assert seen.status_code == expected["status"], name
    assert "Access-Control-Allow-Credentials" not in seen.headers
    for header, value in expected["headers"].items():
        if header == "Access-Control-Allow-Headers":
            required = {part.strip().lower() for part in value.split(",")}
            offered = {part.strip().lower() for part in seen.headers[header].split(",")}
            assert required <= offered
        elif header.lower().startswith("access-control-") or header in {"Vary", "Content-Type"}:
            assert seen.headers[header] == value, name
    if expected["status"] == 400:
        assert "Access-Control-Allow-Origin" not in seen.headers
    if request["method"] == "OPTIONS":
        assert seen.text == expected["body"]
    print(f"PASS: Starlette {starlette.__version__} {name} status and CORS headers")
print("Request-ID middleware ordering remains an M1 integration check.")
