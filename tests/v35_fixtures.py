"""Configured accounts for product acceptance tests. No real credentials are used."""
from datetime import date

from src.plan import save_plan
from src.recommend_settings import default_access


def access(path, *, subs=(), free=(), allowed=(), **overrides):
    config = {**default_access(), "configured": True, "region": "US", "free_entries": list(free), **overrides}
    save_plan(path, subscriptions=list(subs), api_vendors=list(allowed), access_config=config)
    return config


def api_access(path, *, monthly=10., billed=0., per_task=None):
    return access(path, allowed=("OpenAI",), allow_api=True, api_monthly=monthly, api_billed=billed,
                  api_per_task=per_task, api_billed_on=date.today().isoformat())
