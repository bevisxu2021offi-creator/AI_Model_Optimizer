"""Small, strict helpers shared by the vendor parsers. Anything unexpected raises ParseError, never a guess."""
import re
from datetime import datetime


class ParseError(ValueError):
    """The official page no longer looks the way the parser expects: someone has to check it by hand."""


def section(text, start, end=None):
    """Text from the line that starts with `start` up to the next line starting with `end` (or the end)."""
    index = text.find(start)
    if index < 0:
        raise ParseError(f"section {start!r} not found")
    rest = text[index + len(start):]
    if end is not None:
        stop = rest.find(end)
        rest = rest if stop < 0 else rest[:stop]
    return rest


def pipe_tables(text):
    """Every markdown pipe table in text as a list of rows (lists of stripped cells), header first."""
    tables, current = [], []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [cell.strip() for cell in stripped[1:-1].split("|")]
            if all(re.fullmatch(r":?-+:?", cell) for cell in cells if cell):
                continue
            current.append(cells)
        elif current:
            tables.append(current)
            current = []
    if current:
        tables.append(current)
    return tables


def table_with(text, *headers):
    """The one pipe table whose header row contains all `headers`."""
    found = [t for t in pipe_tables(text) if all(h in t[0] for h in headers)]
    if len(found) != 1:
        raise ParseError(f"expected one table with columns {headers}, found {len(found)}")
    return found[0]


def rows_by(table, key_column=0):
    header = table[0]
    return {row[key_column]: dict(zip(header, row)) for row in table[1:]}


def money(text):
    """'$1.25', '\\$0.3', '$0.10 / MTok', '¥2' → 1.25 ...; '-' or 'Free' → None. Anything else is an error."""
    if text is None:
        return None
    value = text.replace("\\", "").replace(",", "").strip()
    if value in {"-", "", "—"} or value.lower().startswith("free") or value.lower() == "not available":
        return None
    match = re.match(r"^[$¥€]\s?(\d+(?:\.\d+)?)", value)
    if not match:
        raise ParseError(f"not a price: {text!r}")
    return float(match[1])


def tokens(text):
    """'1M' '200K' '1,048,576' '128K tokens' '384K' → int."""
    value = str(text).replace(",", "").replace("tokens", "").strip().upper()
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([KM]?)", value)
    if not match:
        raise ParseError(f"not a token count: {text!r}")
    return int(round(float(match[1]) * {"": 1, "K": 1_000, "M": 1_000_000}[match[2]]))


def day(text):
    """'Dec 11, 2026', 'December 11, 2026', '2026-12-11' → '2026-12-11'."""
    value = re.sub(r"[*`]", "", text).strip()
    for pattern in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, pattern).date().isoformat()
        except ValueError:
            continue
    raise ParseError(f"not a date: {text!r}")


def one(pattern, text, flags=re.MULTILINE):
    matches = re.findall(pattern, text, flags)
    if len(matches) != 1:
        raise ParseError(f"expected one match for {pattern!r}, found {len(matches)}")
    return matches[0]


def maybe(pattern, text, flags=re.MULTILINE):
    match = re.search(pattern, text, flags)
    return match[1] if match else None


def needs_review(record, why):
    """Mark a record as not verified; it stays out of the current catalog and goes on the review list."""
    record["verification"] = "needs_review"
    record["notes"].append(why)
    return record
