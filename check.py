"""Check the examples and optionally validate receipts from stdin."""
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, FormatChecker

root = Path(__file__).resolve().parent


def validator(name):
    schema = json.loads((root / (name + ".schema.json")).read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


decisions = validator("decision")
receipts = validator("receipt")
for example in (root / "examples/demo.ndjson").read_text().splitlines():
    decisions.validate(json.loads(example))
if "--receipts" in sys.argv:
    count = 0
    for line in sys.stdin:
        receipts.validate(json.loads(line))
        count += 1
    assert count > 0
print("MARP examples and schemas checked")
