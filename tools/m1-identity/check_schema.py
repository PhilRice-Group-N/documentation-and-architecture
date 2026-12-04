#!/usr/bin/env python3
"""Compare the M1 model summaries and parse embedded OpenAPI examples."""

import json
import re
from pathlib import Path

import yaml

repo = Path(__file__).resolve().parents[2]
backend = repo / "api-server"
plan = (backend / "plans/022-m1-identity-design-reconciliation.md").read_text()
dictionary = (backend / "database/data-dictionary.md").read_text()
erd = (backend / "database/entity-relationship-diagram.md").read_text()
block = re.search(r"```mermaid\n(.*?)```", plan, re.S)[1]
assert block in erd, "Plan and consolidated M1 ERD differ."
canonical_types = {
    "Uuid": "uuid", "UtcDateTime": "timestamptz", "Boolean": "boolean",
    "SmallInteger": "smallint", "Integer": "int", "Text": "text",
    "JSON (JSONB on PostgreSQL)": "json",
}
for table, fields in re.findall(r"^    (\w+) \{\n(.*?)^    \}", block, re.M | re.S):
    section = dictionary.split(f"#### `{table.lower()}`", 1)[1]
    section = re.split(r"^#{2,4} ", section, maxsplit=1, flags=re.M)[0]
    expected = [
        [canonical_types[kind.strip().strip("`")], name]
        for name, kind in re.findall(r"^\| `(\w+)` \| ([^|]+?) \|", section, re.M)
    ]
    observed = [line.split()[:2] for line in fields.splitlines() if line.strip()]
    for datatype in observed:
        if datatype[0] == "bool":
            datatype[0] = "boolean"
    assert expected == observed, (table, expected, observed)
    print(f"PASS: {table}, {len(observed)} types and columns.")

notes = (repo / "shared/contracts/m1-identity/openapi-compatibility-notes.md").read_text()
security = yaml.safe_load(re.search(r"```yaml\n(.*?)```", notes, re.S)[1])
assert security["components"]["securitySchemes"]["bearerAuth"]["scheme"] == "bearer"
nullable = json.loads(re.search(r"```json\n(.*?)```", notes, re.S)[1])
assert nullable["anyOf"][1] == {"type": "null"}
print("PASS: proposed OpenAPI snippets.")
