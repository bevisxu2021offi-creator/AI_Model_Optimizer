"""Edit src/strings.json from the command line: set or remove interface text in both languages.

    python scripts/strings.py set KEY "中文" "English"
    python scripts/strings.py remove KEY [KEY ...]
"""
import json
from pathlib import Path
import sys

PATH = Path(__file__).resolve().parents[1] / "src/strings.json"


def main(argv):
    data = json.loads(PATH.read_text(encoding="utf-8"))
    if argv[:1] == ["set"] and len(argv) == 4:
        data["strings"][argv[1]] = {"zh": argv[2], "en": argv[3]}
    elif argv[:1] == ["remove"] and len(argv) > 1:
        for key in argv[1:]:
            data["strings"].pop(key)
    else:
        print(__doc__)
        return 2
    PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
