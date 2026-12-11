"""P7 ② / O12: the person's own "good / not good" on web answers, as personal evidence for the web versions.

One row is the day, the site, the open model (None when the page does not show it), the task type and the score.
Never the question, the answer or anything else from the page.
"""
from datetime import date

from src.access import plans
from src.collectors.base import database
from src.config import CATEGORIES
from src.web_routes import WEB, tiers


def _schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS web_ratings (
        day TEXT NOT NULL, host TEXT NOT NULL, model TEXT, category TEXT NOT NULL, good INTEGER NOT NULL)""")


def _valid(item):
    if not isinstance(item, dict) or set(item) != {"day", "host", "model", "category", "good"}:
        return False
    try:
        day = date.fromisoformat(item["day"])
    except (TypeError, ValueError):
        return False
    return (day <= date.today() and item["host"] in WEB["sites"] and item["category"] in CATEGORIES
            and type(item["good"]) is bool and (item["model"] is None or isinstance(item["model"], str)
                                                and len(item["model"]) <= 100))


def save(path, ratings):
    if not isinstance(ratings, list) or len(ratings) > 500 or not all(map(_valid, ratings)):
        raise ValueError("Invalid ratings.")
    with database(path) as db:
        _schema(db)
        db.executemany("INSERT INTO web_ratings VALUES (?,?,?,?,?)",
                       [(r["day"], r["host"], r["model"], r["category"], int(r["good"])) for r in ratings])


def rate_pick(path, pick, category, good):
    """The home page's "good / not good" on a web suggestion, kept like a rating from the extension. A Claude row
    names a family, which stands for one model of the plan."""
    model = pick.get("model") or next((mapping["model"] for mapping in plans().get(pick["plan"], {}).get("models", [])
                                       if pick.get("family") and pick["family"] in mapping["quote"]), None)
    save(path, [{"day": date.today().isoformat(), "host": pick["host"], "model": model, "category": category,
                 "good": good}])


def summary(path):
    """[{host, model, category, good, total}] over the last 90 days, most rated first."""
    with database(path) as db:
        _schema(db)
        rows = db.execute("""SELECT host, model, category, SUM(good) AS good, COUNT(*) AS total FROM web_ratings
                             WHERE day >= date('now', '-90 days') GROUP BY host, model, category
                             ORDER BY total DESC""").fetchall()
    return [dict(row) for row in rows]


def evidence(path, today=None):
    """{category: {model: {good, total, count}}} from the last year of ratings, each weighted by
    0.5 ** (age in days / half_life_days): the person's own data that web_routes.scores combines with the public
    benchmark prior. Same rule as personalFrom in extensions/chrome/entry_routes.js."""
    today = today or date.today()
    with database(path) as db:
        _schema(db)
        rows = db.execute("SELECT day, model, category, good FROM web_ratings WHERE model IS NOT NULL").fetchall()
    out = {}
    for day, model, category, good in rows:
        age = (today - date.fromisoformat(day)).days
        if not 0 <= age <= 365:
            continue
        weight = 0.5 ** (age / tiers()["half_life_days"])
        item = out.setdefault(category, {}).setdefault(model, {"good": 0., "total": 0., "count": 0})
        item.update(good=item["good"] + weight * good, total=item["total"] + weight, count=item["count"] + 1)
    return out
