"""「你能用哪些 AI？」: three questions and the region (V3.6 U1, U3, U4, U5). The home page dialog and Settings
both show this form; answering is optional, because recommend_entry falls back to every free version (U1).

U3: "how do you pay" (the old plan radio), "allow API" and "monthly budget" are one question now. U5: plans the
web routing cannot use yet are not offered; they are named as not supported instead of being silently ignored.
"""
import streamlit as st

from src.access import plans
from src.i18n import lang, t
from src.plan import get_plan, save_plan
from src.web_routes import WEB, free_name

FREE = tuple(site["free"] for site in WEB["sites"].values())
USABLE = tuple(dict.fromkeys(plan for site in WEB["sites"].values() for plan in site["plans"] if plan not in FREE))
SPEND = ("none", "api", "upgrade")


def spend_of(config):
    return "api" if config["allow_api"] else "upgrade" if config["consider_subscription"] else "none"


def _answers(key, current):
    config = current["access_config"]
    every = plans()
    st.caption(t("set.plan.mine.none"))   # U2: tests/test_product_promises.py holds the behaviour to this sentence
    subs = st.pills(t("set.plan.subs"), [p for p in USABLE if p in every], selection_mode="multi",
                    default=[p for p in current["subscriptions"] if p in USABLE], key=f"{key}-subs",
                    format_func=lambda plan: every[plan]["name"][lang()])
    later = [every[p]["name"][lang()] for p in every if p not in USABLE and p not in FREE]
    if later:
        st.caption(t("v36.access.unsupported", plans="、".join(later) if lang() == "zh" else ", ".join(later)))
    free = st.pills(t("v35.free"), FREE, selection_mode="multi", key=f"{key}-free",
                    default=[p for p in config["free_entries"] if p in FREE], format_func=lambda p: free_name(p, lang()))
    spend = st.pills(t("v36.access.spend"), SPEND, default=spend_of(config), key=f"{key}-spend",
                     format_func=lambda value: t("v36.spend." + value))
    monthly = st.number_input(t("set.plan.budget"), min_value=0., step=5., value=config["api_monthly"],
                              key=f"{key}-monthly")
    regions = WEB["user_regions"]
    region = st.selectbox(t("v35.region"), regions, key=f"{key}-region",
                          index=regions.index(config["region"]) if config["region"] in regions else 0,
                          format_func=lambda value: t("v35.region." + value))
    return list(subs or []), list(free or []), spend or "none", monthly, region


def form(db_path, key="access"):
    """The form; True right after a save."""
    current = get_plan(db_path)
    with st.form(key, border=False):
        subs, free, spend, monthly, region = _answers(key, current)
        if not st.form_submit_button(t("v36.access.save"), type="primary"):
            return False
    config = current["access_config"]
    access = dict(config, configured=True, region=region, free_entries=free, allow_api=spend == "api",
                  consider_subscription=spend == "upgrade",
                  api_monthly=monthly if spend == "api" else config["api_monthly"])
    values = {"access_config": access, "subscriptions": subs}
    if spend == "api":
        values["monthly_budget"] = monthly
    save_plan(db_path, **values)
    st.toast(t("set.plan.saved"))
    return True


def _dialog_body(db_path):
    if form(db_path, "home-access"):
        st.session_state.pop("quick_result", None)
        st.rerun()


def dialog(db_path):
    st.dialog(t("v36.access.title"))(_dialog_body)(db_path)   # titled in the language chosen now
