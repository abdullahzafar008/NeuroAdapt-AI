"""Convert an exported cohort JSON into a Markdown results table, without identifiers."""

import json
import sys
from pathlib import Path


def table(payload):
    rows = payload["participant macro F1"]
    keys = (
        ["participant", "training"]
        + (["pooled_training"] if all("pooled_training" in r for r in rows) else [])
        + [
            "test",
            "A pooled",
            "B pooled with deviation",
            "C personal with task",
            "D personal",
        ]
    )
    lines = ["| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    for row in rows:
        lines.append("| " + " | ".join(str(round(row[k], 4)) for k in keys) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    source = Path(sys.argv[1])
    with source.with_suffix(".results.md").open("x", encoding="utf8") as output:
        output.write(table(json.loads(source.read_text(encoding="utf8"))))
