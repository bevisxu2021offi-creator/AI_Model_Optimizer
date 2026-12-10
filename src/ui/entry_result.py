"""Recommendation inputs and results for consumer-web and API entries."""
import html
from pathlib import Path

import streamlit as st

from src import entry_feedback
from src.entry_recommend import recommend_entry
from src.web_routes import NAMES, free_name
from src.attachments import MAX_BYTES, MAX_FILES, TEXT_ACTIONS, describe_image, describe_pdf, page_hint
from src.config import CATEGORIES
from src.frame import go
from src.plan import get_plan
from src.access import plans
from src.i18n import label, lang, t
from src.ui import access_form
from src.ui.copy_open import copy_and_open


def shown(pick):
    """U17: a plan whose exact model is not established is named as the plan, and the site has the final word."""
    if not pick.get("model_on_page"):
        return pick["label"]
    return t("v36.model_on_page", name=plans().get(pick["plan"], {}).get("name", {}).get(lang(), pick["site"]))


def inputs(hosted):
    if hosted:
        st.caption(t("v35.hosted"))
        manual = st.selectbox(t("v35.metadata"), (None, "image", "pdf_text", "pdf_visual"),
                              format_func=lambda key: t("v35." + (key or "unknown")))
        if manual == "image":
            return [dict(kind="image", size=200_000, width=1000, height=700, state="manual")], None
        if manual:
            return [dict(kind="pdf", size=300_000, pages=5, text_layer=manual == "pdf_text", state="manual")], None
        return [], None
    # U6: Streamlit writes its own English inside the drop zone; the label above already says the limits.
    st.html(f"""<style>
      [data-testid="stFileUploaderDropzoneInstructions"] {{ display:none; }}
      [data-testid="stFileUploaderDropzone"] button > * {{ display:none; }}
      [data-testid="stFileUploaderDropzone"] button::after {{ content:"{t('v36.choose_files')}"; font-size:.875rem; }}
    </style>""")
    files = st.file_uploader(t("v35.upload"), type=["png", "jpeg", "jpg", "pdf"], accept_multiple_files=True,
                             max_upload_size=12, key="quick_attachments")
    if not files:
        return [], None
    st.caption(t("v35.privacy"))
    parse = st.checkbox(t("v35.pdf"))
    intent = st.selectbox(t("v35.intent"), TEXT_ACTIONS, format_func=lambda value: t("v35." + value))
    if len(files) > MAX_FILES or sum(file.size for file in files) > MAX_BYTES:
        raise ValueError("Attachment limit exceeded.")
    metadata = []
    for i, file in enumerate(files):
        raw = file.getvalue()
        item = describe_pdf(raw, parse) if file.name.lower().endswith(".pdf") else describe_image(raw)
        hint = page_hint(raw) if item["kind"] == "pdf" and item.get("pages") is None else None
        if hint:
            # Never used until the user confirms it below: the byte scan can miss or repeat pages.
            st.caption(t("v35.page_hint", i=i + 1, n=hint))
        if item["kind"] == "pdf" and st.checkbox(f"{i + 1}. {t('v35.metadata')}", key=f"pdf-manual-{i}-{file.file_id}"):
            item["pages"] = st.number_input(t("v35.pages"), min_value=1, max_value=1000,
                                            value=item.get("pages") or hint, key=f"pdf-pages-{i}-{file.file_id}")
            item["text_layer"] = st.checkbox(t("v35.text_layer"), value=bool(item.get("text_layer")),
                                             key=f"pdf-text-{i}-{file.file_id}")
            item["state"] = "manual"
        metadata.append(item)
    return metadata, intent


def _api_cost(pick):
    estimate = pick["estimate"]
    st.write(t("v35.api_cost", low=f"${pick['cost']:.4f}", high=f"${pick['cost_upper']:.4f}"))
    st.caption(t("v35.api_scenario", n=estimate["total_output_cap"]))
    if estimate["cache_write_multiplier"] > 1:
        st.caption(t("v35.cache_write"))
    search = estimate.get("web_search")
    if search:
        st.caption(t("v36.search_cost", low=f"${search['fees'][0]:.3f}", high=f"${search['fees'][1]:.3f}",
                     calls=search["calls"][1]))
    if estimate["reasoning"] == "unverified":
        st.caption(t("v36.reasoning_unverified"))
    if estimate.get("media_input"):
        _media_cost(estimate)
    scenario = estimate["multi_turn"]
    if scenario["upper"] is not None:
        key = "v35.multi_turn_media" if scenario["attachments_replayed"] else "v35.multi_turn"
        st.caption(t(key, n=scenario["rounds"], cost=f"${scenario['upper']:.4f}"))
        if scenario["cache_hit"]:
            cached = scenario["cache_hit"]
            st.caption(t("v35.cache_hit", n=cached["tokens_per_hit"], cost=f"${cached['upper']:.4f}"))
            st.link_button(t("v35.cache_source"), cached["source"])
    st.link_button(pick["site"], estimate["source"])


def _media_cost(estimate):
    media = estimate["media_input"]
    low, high = estimate["attachment_cost"]
    st.caption(t("v35.media_cost", low=f"${low:.6f}", high=f"${high:.6f}", tokens=media["upper_tokens"]))
    if media.get("pdf_content_layer"):
        st.caption(t("v35.pdf_page_images"))
        st.link_button(t("v35.pdf_params"), media["pdf_source"])
    st.caption(t("v35.media_setting", name="detail" if "detail" in media else "resolution",
                 value=media.get("detail") or media["resolution"]))
    st.link_button(t("v35.media_source"), media["source"])


def _entry(pick):
    if pick["model"] is None and not pick.get("family"):
        st.caption(t("v35.model_unknown"))
    if pick["kind"] == "api":
        _api_cost(pick)
    else:
        st.write(t("v35.free_cost" if pick["kind"] == "free" else "v35.subscription"))
        st.caption(free_name(pick["plan"], lang()))
        st.caption(t("v35.web_basis"))
        if pick.get("tier"):
            st.caption(t("v35.tier_lighter" if pick["tier"] == "lighter" else "v36.tier_spared"))
        if pick.get("region_verified") is False:
            st.caption(t("v36.region_unverified"))
        if pick.get("tools_unverified"):
            st.caption(t("v36.tool_unverified"))
    st.caption(t("result.confidence", level=t("conf." + pick["confidence"])))
    st.link_button(t("v35.source"), pick["source"])


def render(path, task, result, choose, category, hosted):
    pick = result["recommendation"]
    st.caption(t("v35.catalog", date=result["catalog_date"]))
    if result["catalog_stale"]:
        st.caption(t("v35.catalog_stale"))
    if result["attachments"]:
        for i, (item, kind) in enumerate(zip(result["attachments"], result["attachment_needs"], strict=True), 1):
            detail = [t("v35." + kind)]
            if item.get("pages"):
                detail.append(f"{t('v35.pages')} {item['pages']}")
            if item.get("width") and item.get("height"):
                detail.append(f"{item['width']} × {item['height']}")
            st.caption(f"{i}. " + " · ".join(detail))
    if not pick:
        st.warning(t("v35." + result["reason_code"]))
        if not hosted:
            st.button(t("v35.settings"), on_click=go, args=("Settings",))
    else:
        with st.container(border=True):
            st.html(f'<section class="aio-result" aria-live="polite">'
                    f'<p class="aio-eyebrow">{html.escape(t("result.eyebrow"))}</p>'
                    f'<p class="aio-model">{html.escape(shown(pick))}</p></section>')
            _entry(pick)
            if not result["configured"]:
                st.caption(t("v36.answer_more"))
                if not hosted and st.button(t("v36.access.title"), key="answer-more"):
                    access_form.dialog(path)
            for quota in result["quota_blocked"]:
                if quota.get("source") == "page":   # U19: the site said this model's allowance is used up
                    st.caption(t("v36.quota_page", model=NAMES.get(quota["model"], quota["model"])))
                else:
                    st.caption(t("v35.quota_detail", hours=quota["hours"], used=quota["used"], limit=quota["limit"]))
            pace = result.get("pacing")
            if pace and pace["lambda"] > 0:
                st.caption(t("result.pacing", spent=f"${pace['spent']:.2f}", target=f"${pace['target']:.2f}",
                             budget=f"${pace['budget']:.2f}"))
            if pick["destination"]:
                copy_and_open(task, pick["destination"], {
                    "cta": t("result.cta", site=pick["site"]), "copied": t("result.copied", site=pick["site"]),
                    "copy_only": t("result.copy_only"), "copied_only": t("result.copied_only"), "failed": t("result.copy_failed")})
            identifier = result.get("feedback_id")
            if identifier and not hosted:
                for column, value in zip(st.columns(3), ("useful", "not_useful", "used"), strict=True):
                    if column.button(t("v35." + value), key=f"v35-{identifier}-{value}"):
                        entry_feedback.feedback(path, identifier, pick["entry_id"], value)
                        st.toast(t("v35.recorded"))
                first, second = st.columns(2)
                if first.button(t("v35.unavailable"), key=f"unavailable-{identifier}"):
                    entry_feedback.feedback(path, identifier, pick["entry_id"], "unavailable")
                    st.toast(t("v35.recorded"))
                if second.button(t("v35.redone"), key=f"redo-{identifier}"):
                    entry_feedback.feedback(path, identifier, pick["entry_id"], "redone")
                    st.toast(t("v35.recorded"))
        # U8: the difficulty lives on the card; changing it re-runs the same task (recommend.page reads quick_level)
        st.segmented_control(t("v36.demand", level=t("v35.demand." + result["demand"])), ("low", "normal", "high"),
                             key="quick_level", format_func=lambda value: t("v35.demand." + value))
        if result["alternatives"]:
            st.subheader(t("result.alts"), anchor=False)
            for column, entry in zip(st.columns(len(result["alternatives"])), result["alternatives"], strict=True):
                with column.container(border=True):
                    st.markdown(f"**{shown(entry)}**")
                    if entry.get("elsewhere"):   # U16: why another site is worth a look
                        st.caption(t("v36.elsewhere." + entry["elsewhere"]))
                    _entry(entry)
                    st.caption(t("alt.quality." + entry["quality_change"]))
                    st.button(t("v35.select"), key="choose-" + entry["entry_id"],
                              on_click=choose, args=(entry["entry_id"],))
    option = result.get("api_option")
    if option:
        st.subheader(t("v35.api_option"), anchor=False)
        with st.container(border=True):
            st.markdown(f"**{option['label']}**")
            st.caption(t("v35.api_option_why", model=option["label"], against=", ".join(option["evidence_labels"])))
            _entry(option)
    with st.expander(t("result.why")):
        st.selectbox(t("route.task_category", i=1), CATEGORIES, format_func=lambda value: label("cat", value),
                     key="quick_category", on_change=category)
        limits = result["budget"]
        if limits["manual"] is not None:
            st.caption(t("why.cap.manual", budget=f"${limits['manual']:.4f}"))
        if limits["monthly"] is not None:
            st.markdown(t("v35.month_explain", amount=f"${limits['monthly']:g}"))
        for key, count in result["excluded"].items():
            st.caption(f"{count} · {t('v35.' + key)}")


SAMPLES = {
    "traceback": ("sample-traceback.png", "image", None, None),
    "graph": ("sample-graph.png", "image", None, None),
    "memo": ("sample-memo.pdf", "pdf", 3, True),
    "scan": ("sample-scan.pdf", "pdf", 40, False),
}
SAMPLE_PATH = Path(__file__).resolve().parents[2] / "demo/fixtures/v3_5"


def sample_downloads():
    for key, (name, kind, *_metadata) in SAMPLES.items():
        st.download_button(t("v35.sample." + key), (SAMPLE_PATH / name).read_bytes(),
                           name, "application/pdf" if kind == "pdf" else "image/png",
                           key="v35-sample-" + key)


def demo(path):
    with st.expander(t("v35.samples")):
        sample_downloads()
        key = st.selectbox(t("v35.sample_action"), tuple(SAMPLES), format_func=lambda k: t("v35.sample." + k))
        task = t("v35.task." + key)
        st.caption(task)
        if st.button(t("v35.try_sample")):
            filename, kind, pages, layer = SAMPLES[key]
            raw = (SAMPLE_PATH / filename).read_bytes()
            attachment = (describe_image(raw) if kind == "image" else
                          dict(kind="pdf", size=len(raw), pages=pages, text_layer=layer, state="manual"))
            settings = get_plan(path)
            settings["subscriptions"] = []
            settings["access_config"].update(configured=True, region="US", free_entries=["claude-free", "chatgpt-free"])
            result = recommend_entry(path, task, attachments=[attachment], settings=settings, api=False)
            pick = result["recommendation"]
            if pick:
                st.write(pick["site"], pick["label"])
                _entry(pick)
                st.caption(t("v35." + result["attachment_needs"][0]))
            else:
                st.warning(t("v35." + result["reason_code"]))
