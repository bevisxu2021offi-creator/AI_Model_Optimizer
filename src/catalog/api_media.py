"""Estimate media inputs for explicit vendor settings, using local metadata only."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULES = json.loads((ROOT / "data/catalog/api_media.json").read_text(encoding="utf-8"))


def _patches(width, height, size):
    return math.ceil(width / size) * math.ceil(height / size)


def _image_patches(base, model, files, detail):
    """Images counted in fixed-size patches, capped per model group (OpenAI's documented rule)."""
    group = next((group for group in base["groups"] if model in group["models"]), None)
    if group is None or any(item["kind"] != "image" for item in files):
        return None, "api_capability_unknown"
    if len(files) > base["max_images"]:
        return None, "attachment_limit"
    size = base["patch_px"]
    limit = group[f"{detail}_px"]
    patch_limit = group[f"{detail}_patches"]
    estimate, upper = 0, 0
    for item in files:
        if not item.get("width") or not item.get("height"):
            return None, "attachment_unknown"
        width, height = item["width"], item["height"]
        largest = max(width, height)
        if largest > limit:
            width, height = max(1, round(width * limit / largest)), max(1, round(height * limit / largest))
        patches = _patches(width, height, size)
        ceiling = min(patches, patch_limit) if patch_limit else patches
        if ceiling > base["patch_rejection_limit"]:
            return None, "attachment_limit"
        if patches > ceiling:
            scale = math.sqrt(size * size * ceiling / (width * height))
            scaled = [side * scale / size for side in (width, height)]
            scale *= min(math.floor(side) / side for side in scaled)
            # Extreme aspect ratios can round a side to zero. Use the documented cap for that estimate.
            patches = _patches(math.floor(width * scale), math.floor(height * scale), size) if scale else ceiling
        multiplier = group["multiplier_percent"] / 100
        # OpenAI documents a possible one-token difference due to billing rounding.
        estimate += math.ceil(min(patches, ceiling) * multiplier)
        upper += math.ceil(ceiling * multiplier) + 1
    return {"estimate_tokens": estimate, "upper_tokens": upper, "detail": detail, "source": base["source"]}, None


def _page_tokens(base, model, files, needs):
    """A fixed token count per image and per PDF page (Google's documented rule)."""
    if model not in base["models"]:
        return None, "api_capability_unknown"
    pages = 0
    images = 0
    for item, need in zip(files, needs, strict=True):
        if need == "image":
            images += 1
        elif need == "pdf_visual":
            if not item.get("pages") or item.get("text_layer") is None:
                return None, "attachment_unknown"
            if item["pages"] > base["pdf_max_pages"] or item["size"] > base["pdf_max_file_bytes"]:
                return None, "attachment_limit"
            pages += item["pages"]
        else:
            # The page-image-only scenario is for vision tasks. It does not stand in for a text-layer extract.
            return None, "api_capability_unknown"
    upper = images * base["high_max_image_tokens"] + pages * base["high_max_pdf_page_image_tokens"]
    result = {"estimate_tokens": upper, "upper_tokens": upper, "resolution": "high", "source": base["source"]}
    if pages:
        result.update(pdf_content_layer="page_image", pdf_source=base["pdf_source"])
    return result, None


def media_input(provider, model, profile):
    """Return a bounded scenario and exclusion code. Empty files contribute no tokens."""
    files = profile["attachments"]
    if not files:
        return None, None
    if any(item["kind"] == "unknown" or not item.get("size") for item in files):
        return None, "attachment_unknown"
    # Inline base64 grows by 4/3. The headroom covers JSON framing and the small text request.
    encoded_bytes = sum(4 * math.ceil(item["size"] / 3) for item in files) + 64_000
    base = RULES.get(provider)
    if not isinstance(base, dict) or base.get("method") not in METHODS:
        return None, "api_capability_unknown"
    if encoded_bytes > base["request_byte_limit"]:
        return None, "attachment_limit"
    if base["method"] == "image_patches":
        return _image_patches(base, model, files, "original" if profile["visual_detail"] else "high")
    return _page_tokens(base, model, files, profile["attachment_needs"])


METHODS = {"image_patches", "page_tokens"}
