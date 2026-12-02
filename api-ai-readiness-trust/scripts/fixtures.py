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
    "server-url-uses-https": ("url: https://pets.example.com/v1", "url: http://pets.example.com/v1"),
    "server-url-no-credentials": (
        "url: https://pets.example.com/v1", "url: https://svc:s3cret@pets.example.com/v1"),
    "mutating-operation-has-security": (
        "      security:\n        - oauth: [adoptions:write]\n        - partnerKey: []\n",
        "      security: []\n"),
    "http-auth-scheme-not-weak": ("scheme: bearer\n      bearerFormat: JWT\n", "scheme: basic\n"),
    "api-key-not-in-query": ("in: header", "in: query"),
    "oauth-flow-not-deprecated": ("        clientCredentials:\n", "        password:\n"),
    "operation-has-tags": ("      tags: [adoptions]\n", ""),
    "api-has-external-docs": (
        "externalDocs:\n  description: Integration guide\n  url: https://docs.example.com/pets\n", ""),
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
