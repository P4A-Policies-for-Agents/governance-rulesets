#!/usr/bin/env python3
"""Generate fixtures/bad/<rule-id>/ from fixtures/good.

Each bad fixture is the good OpenAPI project with exactly one response removed, so it must
trigger only the rule that owns that response. Run from anywhere: scripts/fixtures.py
"""
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOOD = ROOT / "fixtures" / "good"
BAD = ROOT / "fixtures" / "bad"

# rule-id -> response key removed from the good spec (keys are written at 8-space indent)
MUTATIONS = {
    "operation-has-success-response": "'200'",
    "operation-has-client-error-response": "'400'",
    "operation-has-server-error-response": "'500'",
    "operation-has-default-response": "default",
}


def drop_response(text: str, key: str) -> str:
    out, skipping = [], False
    for line in text.splitlines(keepends=True):
        if re.match(r"^        \S", line):  # a response key line
            skipping = line.strip().startswith(key + ":")
        elif re.match(r"^\S|^  \S", line):  # back to a shallower level
            skipping = False
        if not skipping:
            out.append(line)
    return "".join(out)


def main() -> None:
    good_text = (GOOD / "api.yaml").read_text()
    if BAD.exists():
        shutil.rmtree(BAD)
    for rule_id, key in MUTATIONS.items():
        dest = BAD / rule_id
        dest.mkdir(parents=True)
        mutated = drop_response(good_text, key)
        assert mutated != good_text, f"{rule_id}: response {key} not found in good spec"
        (dest / "api.yaml").write_text(mutated)
        shutil.copy(GOOD / "exchange.json", dest / "exchange.json")
        print(f"wrote fixtures/bad/{rule_id} (without response {key})")


if __name__ == "__main__":
    main()
