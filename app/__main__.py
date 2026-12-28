"""CLI: python -m app run suite.json"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .schemas import Suite
from .service import run_suite


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 2 or args[0] != "run":
        print("usage: python -m app run <suite.json>", file=sys.stderr)
        return 2
    suite = Suite.model_validate_json(Path(args[1]).read_text(encoding="utf-8"))
    result = run_suite(suite)
    print(json.dumps(result.model_dump(), indent=2))
    return 0 if result.passed == result.total else 1


if __name__ == "__main__":
    raise SystemExit(main())
