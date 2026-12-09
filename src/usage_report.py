"""Aggregate usage by calendar period without conflating inferred and billed data."""
from datetime import datetime, time, timedelta
from html import escape
import pandas as pd

PERIODS = {"Today": 1, "Last 7 days": 7, "Last 30 days": 30}


def window(usage, period, now=None):
    if period == "All time":
        return usage.copy()
    current = datetime.now().astimezone() if now is None else pd.Timestamp(now).to_pydatetime()
    tomorrow = current.date() + timedelta(days=1)
    day = current.date().replace(day=1) if period == "This month" else tomorrow - timedelta(days=PERIODS[period])
    if now is None or current.tzinfo is None:
        start = datetime.combine(day, time.min).astimezone()
        end = datetime.combine(tomorrow, time.min).astimezone()
    else:
        start = datetime.combine(day, time.min, current.tzinfo)
        end = datetime.combine(tomorrow, time.min, current.tzinfo)
    timestamps = pd.to_datetime(usage.timestamp, utc=True, format="mixed", errors="coerce")
    return usage[timestamps.ge(start) & timestamps.lt(end)].copy()


def metrics(data):
    measured = data.loc[data.token_measurement.eq("measured"), "total_tokens"].sum(min_count=1)
    estimated = data.loc[data.token_measurement.eq("estimated"), "total_tokens"].sum(min_count=1)
    return {"Recorded activities":len(data), "Measured tokens":measured, "Estimated tokens":estimated,
            "Actual cost":data.actual_cost.sum(min_count=1), "Estimated cost":data.estimated_cost.sum(min_count=1)}


def display(label, value):
    if pd.isna(value):
        return "Unavailable"
    return f"${value:,.4f}" if "cost" in label else f"{value:,.0f}"


def html_report(data, period, demo=False):
    counts = "".join(f"<dt>{escape(label)}</dt><dd>{display(label,value)}</dd>" for label,value in metrics(data).items())
    models = data.model_id.fillna("Unknown").value_counts()
    table = "".join(f"<tr><td>{escape(str(model))}</td><td>{count}</td></tr>" for model,count in models.items())
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>AI usage report</title>
<style>body{{font:16px system-ui;max-width:760px;margin:3rem auto;padding:0 1rem;color:#18252e}}
dt{{font-weight:600}}dd{{margin:0 0 .8rem}}td,th{{padding:.6rem;text-align:left;border-bottom:1px solid #ddd}}</style>
<h1>AI usage report</h1><p>{escape(period)}{' · Demo data' if demo else ''}</p>
<h2>Usage overview</h2><dl>{counts}</dl>
<h2>Activity by model</h2><table><thead><tr><th>Model</th><th>Activities</th></tr></thead><tbody>{table}</tbody></table>
<h2>What to review</h2><p>Compare measured usage across periods and use ratings to assess model quality.</p>
<h2>Data limitations</h2><p>Missing data is shown as unavailable. Estimated browser tokens and estimated costs are separate from measured usage and billed costs.</p></html>"""
