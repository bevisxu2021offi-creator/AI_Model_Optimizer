"""Recommend page (spec 4.1) and its result (4.2), the connect-browser tip (4.5) and next-visit feedback.

Top to bottom: last time's question (if any) → title → task field → examples → priority → "Recommend a model"
→ more options → result card → alternatives → why → connect tip.
"""
import html
import sqlite3
import time
from datetime import datetime, timezone

import streamlit as st

from src import browser_pairing, entry_feedback
from src.collectors.base import database
from src.config import CATEGORIES, DEFAULT_QUALITY_FLOOR, RATING_SCORES
from src.decisions import migrate_decisions, save_recommendation
from src.frame import go
from src.access import plans
from src.i18n import error, label, lang, t
from src.quick_recommend import PRIORITIES, recommendation
from src.entry_recommend import recommend_entry
from src.plan import get_plan
from src.ui import entry_result
from src.ui.copy_open import copy_and_open

EXAMPLES = ("email", "code", "math", "summary")
ANSWERS = (*RATING_SCORES, "Unused")
# Lucide icons (stroke 2): check-circle, circle-dot, alert-circle.
ICONS = {"high": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/>',
         "medium": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="3"/>',
         "low": '<circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/>'
                '<line x1="12" x2="12.01" y1="16" y2="16"/>'}
CHIP = {"high": "aio-chip-high", "medium": "aio-chip-mid", "low": "aio-chip-low"}


# ---------------------------------------------------------------------------- state and callbacks

def _defaults():
    for key, value in (("quick_task", ""), ("quick_priority", PRIORITIES[0]),
                       ("quick_floor", DEFAULT_QUALITY_FLOOR), ("quick_session_tasks", []), ("quick_entry_ids", [])):
        st.session_state.setdefault(key, value)


def _example():
    name = st.session_state.get("quick_example")
    if name:
        st.session_state.quick_task = t(f"home.ex.{name}.text")


def _submit():
    if not st.session_state.quick_task.strip() and not st.session_state.get("quick_has_attachments"):
        st.session_state.quick_empty = True
        return
    st.session_state.quick_empty = False
    st.session_state.quick_running = True
    st.session_state.pop("quick_category_override", None)
    st.session_state.pop("quick_choose", None)


def _choose(model):
    st.session_state.quick_choose = model
    st.session_state.quick_refresh = True


def _category():
    st.session_state.quick_category_override = st.session_state.quick_category
    st.session_state.quick_choose = None
    st.session_state.quick_refresh = True


def _dismiss_tip(path):
    with database(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS ux_preferences(key TEXT PRIMARY KEY,value TEXT)")
        db.execute("INSERT OR REPLACE INTO ux_preferences VALUES('connect_tip','dismissed')")


def _tip_dismissed(path):
    with database(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS ux_preferences(key TEXT PRIMARY KEY,value TEXT)")
        return bool(db.execute("SELECT 1 FROM ux_preferences WHERE key='connect_tip'").fetchone())


# ---------------------------------------------------------------------------- next-visit feedback

def pending_feedback(path, exclude=()):
    """The latest saved recommendation from an earlier visit that has no answer yet, or None."""
    with database(path) as db:
        migrate_decisions(db)
        rows = db.execute("""SELECT r.task_id, r.recommended_model, t.category FROM recommendations r
                             JOIN tasks t USING(task_id)
                             WHERE r.task_id NOT IN (SELECT task_id FROM history WHERE task_id IS NOT NULL)
                             ORDER BY r.created_at DESC LIMIT 5""").fetchall()
    return next((dict(row) for row in rows if row["task_id"] not in exclude), None)


def save_answer(path, pending, answer):
    """Good/Okay/Poor become a rating for that model and task type; Unused is recorded without a score."""
    used = None if answer == "Unused" else pending["recommended_model"]
    with database(path) as db:
        db.execute("""INSERT OR REPLACE INTO history(task_id,timestamp,task_category,model_recommended,model_used,
                      quality_score,feedback) VALUES(?,?,?,?,?,?,?)""",
                   (pending["task_id"], datetime.now(timezone.utc).isoformat(), pending["category"],
                    pending["recommended_model"], used, RATING_SCORES.get(answer), answer.lower()))


def _answer(path, pending, answer):
    save_answer(path, pending, answer)
    st.session_state.feedback_done = True
    st.toast(t("fb.thanks"))


def feedback_question(path, registry_labels):
    if st.session_state.get("feedback_done"):
        return
    pending = pending_feedback(path, exclude=st.session_state.quick_session_tasks)
    if not pending:
        return
    with st.container(border=True, key="feedback-box"):
        model = registry_labels.get(pending["recommended_model"], pending["recommended_model"])
        st.markdown(t("fb.ask", model=model, category=label("cat", pending["category"])))
        for column, answer in zip(st.columns(len(ANSWERS)), ANSWERS):
            column.button(t(f"fb.{answer}"), key=f"fb-{answer}", on_click=_answer, args=(path, pending, answer))


# ---------------------------------------------------------------------------- page

def _answer_entry(path, pending, answer):
    entry_feedback.feedback(path, pending["id"], pending["entry_id"], answer.lower())
    st.session_state.feedback_done = True
    st.toast(t("fb.thanks"))


def _entry_question(path):
    if st.session_state.get("feedback_done"):
        return
    pending = entry_feedback.pending(path, st.session_state.quick_entry_ids)
    if pending:
        with st.container(border=True, key="entry-feedback-box"):
            st.markdown(t("fb.ask", model=pending["entry_id"].rsplit(":", 1)[-1],
                          category=label("cat", pending["category"])))
            for column, answer in zip(st.columns(len(ANSWERS)), ANSWERS, strict=True):
                column.button(t(f"fb.{answer}"), key=f"entry-fb-{answer}",
                              on_click=_answer_entry, args=(path, pending, answer))


def page(path, demo=False, hosted=False):
    _defaults()
    from src.state import load_registry
    feedback_question(path, load_registry().display_name.to_dict())
    if not demo and not hosted:
        _entry_question(path)
    st.title(t("home.title"), anchor=False)
    st.caption(t("home.subtitle"))
    if demo:
        entry_result.demo(path)
    elif not hosted:
        with st.expander(t("v35.samples")):
            entry_result.sample_downloads()
    # Only the button is disabled while recommending: a disabled input loses its value in the browser.
    running = st.session_state.get("quick_running", False)
    if not hosted:
        st.text_area(t("home.input.label"), key="quick_task", placeholder=t("home.placeholder"), max_chars=6000,
                     height=120)
    if not demo:
        try:
            attachments, intent = entry_result.inputs(hosted)
        except ValueError:
            st.error(t("v35.bad_attachment"))
            st.session_state.pop("quick_result", None)
            st.session_state.quick_running = False
            return
        st.session_state.quick_metadata = attachments
        st.session_state.quick_intent = intent
        st.session_state.quick_has_attachments = bool(attachments)

    if st.session_state.get("quick_empty"):
        st.error(t("home.empty_error"))
        _focus_task()
    elif not hosted and not st.session_state.quick_task and "quick_result" not in st.session_state:
        _focus_task()  # the field gets focus on arrival
    st.pills(t("home.examples"), EXAMPLES, key="quick_example", on_change=_example,
             format_func=lambda name: t(f"home.ex.{name}"))
    st.segmented_control(t("home.priority"), PRIORITIES, key="quick_priority",
                         format_func=lambda value: label("prio", value))
    st.button(t("home.running") if running else t("home.cta"), type="primary", on_click=_submit, disabled=running,
              key="quick_submit")
    with st.expander(t("home.more")):
        st.number_input(t("home.budget"), min_value=0., step=.005, format="%.4f", key="quick_budget",
                        value=None, placeholder=t("home.budget.empty"), help=t("home.budget.help"))
        st.slider(t("home.floor"), 0., 1., step=.05, key="quick_floor", help=t("home.floor.help"))
        st.caption(t("home.lab_hint"))
    if not demo:
        level = st.selectbox(t("v35.demand"), (None, "low", "normal", "high"), key="quick_level",
                             format_func=lambda value: t("v35.demand." + (value or "auto")))
        signature = (st.session_state.quick_task, st.session_state.quick_metadata, st.session_state.quick_intent, level)
        old = st.session_state.get("quick_signature")
        if old != signature and "quick_result" in st.session_state and not running:
            st.session_state.pop("quick_result", None)
            if old and old[0] == signature[0]:
                st.session_state.quick_refresh = True
        st.session_state.quick_signature = signature
    if running:
        _run(path, demo, hosted)
    elif st.session_state.pop("quick_refresh", False):
        _run(path, demo, hosted)
    if st.session_state.get("quick_error"):
        st.error(st.session_state.pop("quick_error"))
    if "quick_result" in st.session_state:
        _result(path, demo, hosted)


def _focus_task():
    st.html("<script>setTimeout(() => document.querySelector('textarea')?.focus(), 50)</script>",
            unsafe_allow_javascript=True)


def _compute(path, demo, hosted=False):
    task = st.session_state.quick_task
    budget, floor = st.session_state.get("quick_budget"), float(st.session_state.quick_floor)
    if not demo:
        settings = None
        if hosted:
            settings = get_plan(path)
            settings["api_vendors"] = []
            settings["subscriptions"] = []
            settings["access_config"].update(configured=True, region="US", free_entries=["claude-free"])
        started = time.perf_counter()
        result = recommend_entry(path, task, st.session_state.quick_priority or PRIORITIES[0], budget,
                                 None if abs(floor - DEFAULT_QUALITY_FLOOR) < 1e-9 else floor,
                                 attachments=st.session_state.quick_metadata, intent=st.session_state.quick_intent,
                                 category=st.session_state.get("quick_category_override"),
                                 level=st.session_state.get("quick_level"), choose=st.session_state.get("quick_choose"),
                                 settings=settings, api=not hosted)
        if not hosted:
            entry_feedback.note_gap(path, result)
            # Actions: this request plus earlier ones for the same draft (corrections, alternatives, retries).
            same = st.session_state.get("quick_attempt_task") == task
            actions = st.session_state.get("quick_attempt_actions", 0) + 1 if same else 1
            st.session_state.quick_attempt_task, st.session_state.quick_attempt_actions = task, actions
            entry_feedback.attempt(path, result, (time.perf_counter() - started) * 1000, actions)
        if result["recommendation"] and not hosted:
            result["feedback_id"] = entry_feedback.record(path, result)
            st.session_state.quick_entry_ids = [*st.session_state.quick_entry_ids, result["feedback_id"]]
            st.session_state.quick_scroll = True
        st.session_state.quick_result = (task, result)
        st.session_state.quick_category = result["category"]
        return result

    # An empty budget field means "no cap of my own"; the default floor is passed as None so the page can call it
    # a default requirement rather than the user's limit.
    result = recommendation(path, task, st.session_state.quick_priority or PRIORITIES[0],
                            None if budget is None else float(budget),
                            None if abs(floor - DEFAULT_QUALITY_FLOOR) < 1e-9 else floor, demo,
                            category=st.session_state.get("quick_category_override"),
                            choose=st.session_state.get("quick_choose"))
    st.session_state.quick_result = (task, result)
    st.session_state.quick_scroll = True
    st.session_state.quick_category = result["category"]
    pick = result["recommendation"]
    if pick is not None:
        # Saved automatically, so the next visit can ask how it went. The prompt text itself is not stored.
        with database(path) as db:
            migrate_decisions(db)
            task_id = save_recommendation(db, result["category"], result["difficulty"], len(task), pick["model"],
                                          pick["cost"], pick["quality"], pick["environment"], None)
        st.session_state.quick_session_tasks = [*st.session_state.quick_session_tasks, task_id]
    return result


def _run(path, demo, hosted=False):
    try:
        with st.status(t("status.understand"), expanded=False) as status:
            from src.state import load_registry
            status.update(label=t("status.compare", n=len(load_registry())))
            _compute(path, demo, hosted)
            status.update(label=t("status.done"), state="complete")
    except (ValueError, OSError, sqlite3.Error) as problem:
        st.session_state.pop("quick_result", None)
        st.session_state.quick_error = error(problem)
    finally:
        st.session_state.quick_running = False
    st.rerun()


def _result(path, demo, hosted):
    task, result = st.session_state.quick_result
    if not demo:
        entry_result.render(path, task, result, _choose, _category, hosted)
        _scroll()
        if result["recommendation"]:
            _connect_tip(path, demo, hosted)
        return
    pick = result["recommendation"]
    if pick is None:
        st.warning(t(f"none.{result['reason_code']}", tools=", ".join(result["tools"])))
        st.button(t("retry.models"), on_click=go, args=("Settings",))
        return
    card(pick, result)
    _scroll()
    copy_and_open(task, pick["destination"], {
        "cta": t("result.cta", site=pick["site"]), "copied": t("result.copied", site=pick["site"]),
        "copy_only": t("result.copy_only"), "copied_only": t("result.copied_only"), "failed": t("result.copy_failed")})
    if not pick["destination"]:
        st.caption(t("result.no_site"))
    access_hint(result, demo)
    alternatives(result)
    why(result, pick)
    _connect_tip(path, demo, hosted)


def _scroll():
    if st.session_state.pop("quick_scroll", False):
        # Bring the new result to the top of the screen; no smooth scrolling for people who turned motion off.
        st.html("""<script>setTimeout(() => {
          const smooth = !matchMedia('(prefers-reduced-motion: reduce)').matches;
          document.querySelector('.aio-result')?.scrollIntoView({behavior: smooth ? 'smooth' : 'auto', block: 'start'});
        }, 100)</script>""", unsafe_allow_javascript=True)


def _connect_tip(path, demo, hosted):
    if not hosted and not demo and not browser_pairing.pairing(path) and not _tip_dismissed(path):
        with st.container(border=True, key="connect-tip"):
            st.write(t("tip.connect"))
            buttons = st.container(horizontal=True, gap="small")
            buttons.button(t("tip.connect.button"), on_click=go, args=("Settings",), key="tip-connect")
            buttons.button(t("tip.close"), on_click=_dismiss_tip, args=(path,), key="tip-close")


def _cap_line(facts):
    if facts["budget_source"] == "none":
        return t("why.cap.none")
    if facts["budget_source"] == "monthly":
        return t("why.cap.monthly", budget=_money(facts["budget"]), monthly=f"${facts['monthly_budget']:g}")
    return t("why.cap.manual", budget=_money(facts["budget"]))


def _money(value):
    return f"${value:.4f}" if value >= 0.0001 else "< $0.0001"


def basis_text(basis):
    """'LMArena coding rating (2026-11-22), Artificial Analysis Intelligence Index (2026-12-09)'."""
    parts = []
    for item in basis or []:
        if item["source"] == "price":
            continue
        metrics = t("basis.and").join(t(f"basis.metric.{m}") for m in item["metrics"])
        parts.append(t("basis.item", source=t(f"basis.source.{item['source']}"), metrics=metrics, date=item["date"]))
    return t("basis.join").join(parts)


def _explain(pick):
    if pick["confidence_reason"] == "benchmark":
        reasons = "".join(t(f"basis.lower.{r}") for r in pick.get("prior_reasons", []))
        return t("result.conf.benchmark", basis=basis_text(pick["prior_basis"])) + reasons
    text = t(f"result.conf.{pick['confidence_reason']}", n=pick["ratings"] or pick["public_samples"])
    if pick.get("prior_basis") == [{"source": "price"}] and pick["confidence_reason"] in ("prior_only", "embeddings_off"):
        text += t("basis.no_benchmark")
    return text


def card(pick, result):
    level = pick["confidence"]
    reason = t(f"result.reason.{result['reason']}", **result["reason_values"])
    explain = _explain(pick)
    chip = t("result.confidence", level=t("conf." + level))
    if pick["confidence_reason"] == "embeddings_off" and result.get("matching") != "off":
        # P6: one short line on the card; the reason and the fix are under "Why"
        chip, explain = t("result.confidence.matching", level=t("conf." + level)), ""
    notes = []
    if result.get("exploring"):
        notes.append(t("result.exploring"))
    if result["relaxed"]:
        facts = result["why"]
        key = "result.relaxed." + result["relaxed"] + (".nocap" if facts["budget"] is None else "")
        notes.append(t(key, budget=_money(facts["budget"] or 0),
                       floor=t("floor.user") if facts["floor_set"] else t("floor.default")))
    for gone in result.get("quota_blocked") or []:
        notes.append(t("result.quota", label=gone["label"], hours=gone["hours"], used=gone["used"], limit=gone["limit"]))
    pace = result.get("pacing")
    if pace and pace["lambda"] > 0:
        notes.append(t("result.pacing", spent=_money(pace["spent"]), target=_money(pace["target"]),
                       budget=_money(pace["budget"])))
    relaxed = "".join(f'<p class="aio-reason aio-note">{html.escape(note)}</p>' for note in notes)
    icon = (f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[level]}</svg>')
    st.html(f"""<section class="aio-result" aria-live="polite">
      <p class="aio-eyebrow">{html.escape(t("result.eyebrow"))}</p>
      <p class="aio-model">{html.escape(pick["label"])}</p>
      <p class="aio-reason">{html.escape(reason)}</p>
      {relaxed}
      <p class="aio-facts">
        <span class="aio-chip {CHIP[level]}" title="{html.escape(explain)}">{icon}{html.escape(chip)}</span>
        <span>{html.escape(t("result.cost", cost=_money(pick["cost"])))}</span>
        <span>{html.escape(t("result.provider", provider=pick["provider"]))}</span>
      </p>
      {_access_line(pick)}
      {f'<p class="aio-explain">{html.escape(explain)}</p>' if explain else ""}
    </section>""")


def _access_line(pick):
    """How the user can use the pick, from Settings → Models I can use (nothing when they have not said)."""
    ways = pick.get("access") or []
    if not ways:
        return ""
    kind, value = ways[0]  # a subscription first: it is already paid for
    text = (t("result.access.subscription", plan=plans()[value]["name"][lang()]) if kind == "subscription"
            else t("result.access.api", vendor=value))
    return f'<p class="aio-reason">{html.escape(text)}</p>'


def access_hint(result, demo):
    if demo or result.get("access", {}).get("set", True):
        return
    with st.container(horizontal=True, gap="small", vertical_alignment="center", key="access-hint"):
        st.caption(t("access.hint"))
        st.button(t("access.hint.button"), on_click=go, args=("Settings",), key="access-hint-go")


def _cost_change(ratio):
    return t("alt.cost.more", ratio=ratio) if ratio >= 1 else t("alt.cost.less", pct=1 - ratio)


def alternatives(result):
    if not result["alternatives"]:
        return
    st.subheader(t("result.alts"), anchor=False)
    for column, alt in zip(st.columns(len(result["alternatives"])), result["alternatives"]):
        with column.container(border=True):
            st.markdown(f"**{alt['label']}**")
            st.caption(t("alt.quality." + alt["quality_change"]))  # two lines, no middle dot (P7)
            if alt["cost_ratio"] is not None:
                st.caption(_cost_change(alt["cost_ratio"]))
            if alt.get("below_floor") and result["why"]["floor_set"]:  # quiet while the floor is the default
                st.caption(t("alt.below_floor"))
            st.button(t("alt.choose"), key=f"choose-{alt['model']}", on_click=_choose, args=(alt["model"],))


def why(result, pick):
    facts = result["why"]
    with st.expander(t("result.why")):
        st.selectbox(t("why.category"), CATEGORIES, key="quick_category", on_change=_category,
                     format_func=lambda value: label("cat", value), help=t("why.category.change"))
        if result.get("category_uncertain") and "quick_category_override" not in st.session_state:
            st.caption(t("why.category.unsure"))
        lines = [t("why.compared", n=facts["catalog_size"]),
                 (t("why.prior.benchmark", basis=basis_text(pick["prior_basis"]))
                  if pick.get("prior_basis") and pick["prior_basis"][0]["source"] != "price"
                  else t("why.prior", models=facts["reference_models"], r=facts["price_correlation"])),
                 t("why.updates", ratings=pick["ratings"]),
                 t("why.conf", width=pick["half_width"], pct=1 - facts["alpha"]),
                 _cap_line(facts),
                 t("why.floor.user" if facts["floor_set"] else "why.floor.default", floor=facts["floor"]),
                 t("why.cost_basis"),
                 (t("why.reserve", tokens=facts["reserve"]["output_tokens"], records=facts["reserve"]["records"],
                    pct=1 - facts["reserve"]["alpha"], upper=_money(pick["cost_upper"]))
                  if facts.get("reserve") else t("why.reserve.none")),
                 t("why.price", source=pick["price_source"], date=pick["price_checked"])]
        if pick["public_samples"]:
            lines.insert(3, t("why.public", n=pick["public_samples"]))
        if result.get("nearest_similarity") is not None:
            lines.insert(2, t("why.similar", similarity=result["nearest_similarity"]))
        st.markdown("\n".join(f"- {line}" for line in lines))
        matching(result)


def _install_matching():
    from src.ml import embedding
    embedding.warm(retry=True)


def matching(result):
    """P6: why a non-English task could not be matched, and a one-click install."""
    state = result.get("matching")
    if not state or state == "ready":
        return
    if state == "failed":
        from src.ml.embedding_install import last_attempt
        errors = (last_attempt() or {}).get("errors") or {}
        st.caption(t("why.matching.failed", error="; ".join(f"{k}: {v.split(':')[0]}" for k, v in errors.items()) or "?"))
    else:
        st.caption(t(f"why.matching.{state}"))
    if state in ("missing", "failed"):
        st.button(t("why.matching.fix"), key="matching-fix", on_click=_install_matching)
