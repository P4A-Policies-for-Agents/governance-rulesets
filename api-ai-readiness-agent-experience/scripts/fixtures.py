#!/usr/bin/env python3
"""Generate fixtures/bad/<rule-id>/ from fixtures/good.

Each bad fixture is the good OpenAPI project with one exact text replacement, so it must
trigger only the rule named by its directory. Run from anywhere: scripts/fixtures.py
"""
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOOD = ROOT / "fixtures" / "good"
BAD = ROOT / "fixtures" / "bad"

# rule-id -> (text in the good spec, replacement); each `old` must occur exactly once.
MUTATIONS = {
    "api-has-description": (
        "  description: Manage pets in a store. Every operation is described so AI agents can choose it.\n", ""),
    "operation-has-summary": ("      summary: List pets\n", ""),
    "operation-has-description": ("      description: Returns pets, newest first.\n", ""),
    "parameter-has-description": ("          description: Maximum number of pets to return.\n", ""),
    "operation-id-present": ("      operationId: listPets\n", ""),
    "operation-id-camel-case": ("operationId: listPets", "operationId: list_pets"),
    "string-schema-constrained": ("                  maxLength: 64\n", ""),
    "error-response-uses-problem-json": ("application/problem+json:", "application/json:"),
    "operation-declares-rate-limit-response": ("'429':", "'400':"),
}


def main() -> None:
    good_text = (GOOD / "api.yaml").read_text()
    if BAD.exists():
        shutil.rmtree(BAD)
    for rule_id, (old, new) in MUTATIONS.items():
        count = good_text.count(old)
        assert count == 1, f"{rule_id}: expected 1 occurrence of {old!r} in the good spec, found {count}"
        dest = BAD / rule_id
        dest.mkdir(parents=True)
        (dest / "api.yaml").write_text(good_text.replace(old, new))
        shutil.copy(GOOD / "exchange.json", dest / "exchange.json")
        print(f"wrote fixtures/bad/{rule_id}")


if __name__ == "__main__":
    main()
