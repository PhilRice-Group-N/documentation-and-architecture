"""Validate synthetic examples against the proposed text in plan 022 §§8–11."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from jsonschema import Draft202012Validator, FormatChecker
from collections import Counter

repository = Path(__file__).resolve().parents[2]
root = repository / "shared/contracts/m1-identity"
status_label = "PROPOSED — provisional, not frozen"
version = "m1-identity/0.3.0-proposed"

def no_duplicate_keys(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError(f"Duplicate JSON key: {key}")
        data[key] = value
    return data

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)

fixtures = {p.stem: read_json(p) for p in sorted((root / "fixtures").glob("*.json"))}
manifest = read_json(root / "manifest.json")
assert manifest["status"] == status_label
assert manifest["contract_version"] == version
paths = {"README.md", "openapi-compatibility-notes.md"} | {
    f"fixtures/{name}.json" for name in fixtures
}
assert len(manifest["files"]) == len(paths)
assert {entry["path"] for entry in manifest["files"]} == paths
for entry in manifest["files"]:
    assert hashlib.sha256((root / entry["path"]).read_bytes()).hexdigest() == entry["sha256"], entry["path"]

uuid = {"type": "string", "format": "uuid", "pattern": "^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"}
stamp = {"type": "string", "format": "date-time", "pattern": r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$"}
string = {"type": "string"}
boolean = {"type": "boolean"}
positive = {"type": "integer", "minimum": 1}
role = {"enum": ["admin", "researcher", "operator", "evaluator"]}
name = {"type": "string", "minLength": 1, "maxLength": 120, "pattern": r"^\S(?:.*\S)?$"}
email = {"type": "string", "format": "email", "maxLength": 254, "pattern": r"@[^@]+\.invalid$"}
def maybe(schema):
    return {"anyOf": [schema, {"type": "null"}]}
def obj(properties, required=None):
    return {"type": "object", "properties": properties, "required": list(properties if required is None else required),
            "additionalProperties": False}
def arr(items):
    return {"type": "array", "items": items}
def verify(schema, data):
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(data)
me = dict(id=uuid, display_name=name, role=role, is_active=boolean)
user = obj(dict(me, created_at=stamp, updated_at=stamp, created_by_user_id=maybe(uuid),
                deactivated_at=maybe(stamp), version=positive))
link = obj(dict(auth_user_id=uuid, expected_email=email, display_name=name, role=role))
provision = obj(dict(idempotency_key=uuid, email=email, display_name=name, role=role))
patch = obj(dict(expected_version=positive, display_name=name, role=role, is_active=boolean), ["expected_version"])
patch["minProperties"] = 2
validation_item = obj(dict(type=string, loc=arr({"type": ["string", "integer"]}), msg=string))
empty = obj({})
codes = {
    "not_authenticated": (401, obj(dict(reason={"enum":["missing","malformed","expired","invalid"]}))),
    **{code: (403, empty) for code in ("forbidden", "account_not_provisioned", "account_inactive")},
    "not_found": (404, empty),
    "version_conflict": (409, obj(dict(expected_version=positive, current_version=positive))),
    "last_admin": (409, empty),
    "account_already_exists": (409, obj(dict(user_id=uuid))),
    "idempotency_key_reuse": (409, empty),
    **{code: (409, obj(dict(operation_id=uuid))) for code in ("provisioning_in_progress", "auth_identity_exists_unlinked", "provisioning_abandoned", "provisioning_needs_attention")},
    "validation_error": (422, obj(dict(errors={**arr(validation_item), "minItems":1}))),
    "identity_verification_failed": (422, obj(dict(reason={"enum":["not_found","email_mismatch","email_unconfirmed","banned","anonymous"]}))),
    "provisioning_rejected": (422, obj(dict(operation_id=uuid))),
    **{code: (503, empty) for code in ("auth_keys_unavailable", "auth_provider_unavailable", "database_unavailable")},
}
plan_path = repository / "api-server/plans/022-m1-identity-design-reconciliation.md"
catalogue = plan_path.read_text().split("### 11.4 Error catalogue", 1)[1]
catalogue = catalogue.split("### 11.5", 1)[0]
assert {code: int(http) for http, code in re.findall(
    r"^\| (\d{3}) \| (?:\*\*)?`(\w+)`", catalogue, re.M
)} == {code: status for code, (status, _) in codes.items()}, "Error catalogue differs from plan 022."
routes = Counter()
observed = set()
request_ids = set()
locations = {
    ("body",), ("body", "display_name"), ("body", "role"),
    ("path", "user_id"), ("query", "limit"),
}
safe_messages = {
    "String should have at most 120 characters",
    "Input should be 'admin', 'researcher', 'operator' or 'evaluator'",
    "Extra inputs are not permitted",
    "Malformed JSON.",
    "Invalid user identifier.",
    "Invalid page limit.",
}

for key, fixture in fixtures.items():
    try:
        assert fixture["status"] == status_label and fixture["contract_version"] == version
        assert fixture["fixture_id"] == key and fixture["package"] in {"common", "L", "P"}
        expected_keys = {"fixture_id", "description", "covers", "contract_version",
                         "status", "package", "request", "response"}
        if key == "audit-correlation":
            expected_keys.add("expected_audit_event")
        assert set(fixture) == expected_keys
        assert fixture["description"] and fixture["covers"]
        request, response = (fixture[k] for k in ("request", "response"))
        assert set(request) == {"method","path","headers","body"}
        assert set(response) == {"status","headers","body"}
        method, body = request["method"], request["body"]
        url = urlsplit(request["path"])
        headers, payload, status = (response[k] for k in ("headers","body","status"))
        request_id = headers["X-Request-ID"]
        assert re.fullmatch(r"req_[0-9a-f]{32}", request_id) and request_id not in request_ids
        request_ids.add(request_id)
        serialized = json.dumps(response)
        # 022 §11.3 exception (ADR7-3): only a 200 pending-account page carries auth_user_id and email.
        pending_page = url.path == "/v1/pending-accounts" and response["status"] == 200
        assert pending_page or not re.search(r'["](auth_user_id|email|creation_source|bootstrap_slot|deactivated_by_user_id)["]\s*:', serialized)
        assert pending_page or not re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', serialized)
        assert not re.search(r'eyJ[\w-]+\.[\w-]+\.[\w-]+', json.dumps(fixture))
        token = request["headers"].get("Authorization")
        if token is not None:
            assert re.fullmatch(r"Bearer <synthetic-access-token:[a-z0-9-]+>", token), token
        assert "Cookie" not in request["headers"] and "Idempotency-Key" not in request["headers"]
        if method == "OPTIONS":
            assert body is None and isinstance(payload, str)
            assert "Access-Control-Allow-Credentials" not in headers
            if status == 200:
                assert headers["Access-Control-Allow-Origin"] == request["headers"]["Origin"]
                assert set(headers["Access-Control-Allow-Methods"].split(", ")) == {"GET","POST","PATCH"}
                allowed = {h.lower() for h in headers["Access-Control-Allow-Headers"].split(", ")}
                assert {"authorization","content-type"} <= allowed
                assert headers["Access-Control-Max-Age"] == "600" and "Origin" in headers["Vary"].split(", ")
            else:
                assert status == 400 and payload == "Disallowed CORS origin"
                assert "Access-Control-Allow-Origin" not in headers
            continue
        if url.path.startswith("/v1/users/"):
            if not key.endswith("-invalid-uuid"):
                verify(uuid, url.path.rsplit("/", 1)[1])
            route = "/v1/users/{id}"
        else:
            route = url.path
        routes[(method, route)] += 1
        if key.endswith("-malformed-json"):
            assert isinstance(body, str)
            try:
                json.loads(body)
            except json.JSONDecodeError:
                pass
            else:
                raise AssertionError("Malformed example decoded successfully")
        elif method == "PATCH":
            verify(patch, body)
        elif method == "POST":
            if key == "users-create-422-validation-safe":
                invalid = list(Draft202012Validator(link).iter_errors(body))
                assert {error.validator for error in invalid} == {"maxLength", "enum", "additionalProperties"}
            else:
                verify(link if fixture["package"] == "L" else provision, body)
        else:
            assert body is None
        if status >= 400:
            code = payload["error"]
            if code == "validation_error":
                for item in payload["details"]["errors"]:
                    assert tuple(item["loc"]) in locations and item["msg"] in safe_messages
                    if item["type"] in {"extra_forbidden", "json_invalid"}:
                        assert item["loc"] == ["body"]
                for value in ("is_admin", "superuser", "SYNTHETIC-SENSITIVE-VALUE",
                              "synthetic-malformed-property", "synthetic-invalid-id", "synthetic-invalid-limit"):
                    assert value not in serialized, value
            expected, details = codes[code]
            assert status == expected
            observed.add(code)
            verify(obj(dict(error={"const":code}, message=string, request_id={"const":headers["X-Request-ID"]},
                            details=details)), payload)
            if status == 401:
                assert headers["WWW-Authenticate"] == "Bearer"
            if status == 503:
                assert int(headers["Retry-After"]) >= 1
        elif method == "POST":
            if status == 202:
                assert fixture["package"] == "P"
                verify(obj(dict(operation_id=uuid, state={"enum":["requested","auth_created"]},
                                pending_reason={"enum":["provider_outcome", "email_verification"]},
                                retry_after_seconds=positive)), payload)
                assert int(headers["Retry-After"]) == payload["retry_after_seconds"]
            else:
                assert status in (200, 201)
                operation = uuid if fixture["package"] == "P" else {"type":"null"}
                verify(obj(dict(user=user, operation_id=operation)), payload)
                if status == 201:
                    assert headers["Location"] == f"/v1/users/{payload['user']['id']}"
        elif route == "/v1/auth/me":
            verify(obj(dict(me, is_active={"const":True})), payload)
        elif route == "/v1/pending-accounts":
            pending = obj(dict(auth_user_id=uuid, email=email, provider={"enum":["email","google"]}, created_at=stamp))
            verify(obj(dict(items=arr(pending), next_after=maybe({"type":"string","pattern":"^[A-Za-z0-9_-]+$"}))), payload)
            assert headers["Cache-Control"] == "no-store"
            assert 1 <= len(payload["items"]) <= int(parse_qs(url.query)["limit"][0]) <= 100
            order = [(item["created_at"],item["auth_user_id"]) for item in payload["items"]]
            assert order == sorted(set(order))
        elif route == "/v1/users":
            verify(obj(dict(items=arr(user), next_after=maybe({"type":"string","pattern":"^[A-Za-z0-9_-]+$"}))), payload)
            params = parse_qs(url.query)
            assert 1 <= len(payload["items"]) <= int(params["limit"][0]) <= 1000
            order = [(item["created_at"],item["id"]) for item in payload["items"]]
            assert order == sorted(set(order))
        else:
            verify(user, payload)
    except Exception as error:
        raise AssertionError(f"{key}: {error}") from error
assert set(codes) == observed
assert set(routes) == {("GET","/v1/auth/me"), ("GET","/v1/users"), ("POST","/v1/users"),
                       ("GET","/v1/users/{id}"), ("PATCH","/v1/users/{id}"), ("GET","/v1/pending-accounts")}
for created, replay in [("L-201","L-200-replay"), ("P-201","P-200-replay-completed"),
                        ("P-202-pending","P-202-replay-pending")]:
    first, second = (fixtures[f"users-create-{suffix}"] for suffix in (created,replay))
    assert first["request"] == second["request"]
    if not created.startswith("P-202"):
        assert first["response"]["body"] == second["response"]["body"]
pair = fixtures["users-create-P-200-replay-completed-edited"]
original = fixtures["users-create-P-201"]
assert pair["request"] == original["request"]
assert pair["response"]["body"]["operation_id"] == original["response"]["body"]["operation_id"]
assert pair["response"]["body"]["user"]["version"] > original["response"]["body"]["user"]["version"]
audit = fixtures["audit-correlation"]
event = audit["expected_audit_event"]
assert event["action"] == "user.deactivated" and event["outcome"] == "success"
assert event["detail_json"] == {"version": audit["response"]["body"]["version"]}
assert event["entity_id"] == audit["response"]["body"]["id"]
assert event["request_id"] == audit["response"]["headers"]["X-Request-ID"]
assert "client-supplied-123" not in json.dumps((event, audit["response"]))
print(f"PASS: {len(fixtures)} mock exchanges; {len(routes)} routes; {len(observed)} distinct error codes; "
      "request/response DTOs, fault examples, replay, CORS and audit sample checked.")
print(f"PASS: {len(manifest['files'])} manifest digests and {len(request_ids)} unique request IDs.")
