""""Copy prompt and open <site>": Streamlit has no clipboard button, so this is a tiny HTML component.

The primary button writes the prompt to the clipboard, then opens the site in a new tab. A text button copies
only. If the browser refuses the clipboard, a read-only text box with the prompt appears for manual copying.
"""
import html
import json

import streamlit.components.v1 as components

from src.ui.tokens import css_variables

_TEMPLATE = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
{variables}
body {{ margin: 0; font-family: "IBM Plex Sans", "PingFang SC", "Microsoft YaHei", sans-serif; font-size: 16px;
        color: var(--ink); background: transparent; }}
[hidden] {{ display: none !important; }}
.row {{ display: flex; align-items: center; gap: 16px; flex-wrap: wrap; padding: 2px; }}
button {{ font: inherit; cursor: pointer; border-radius: 8px; }}
.primary {{ min-height: 44px; padding: 0 20px; background: var(--brand); color: #fff; border: 1px solid var(--brand);
            font-weight: 600; }}
.primary:hover {{ filter: brightness(1.08); }}
.text {{ background: none; border: none; color: var(--brand); padding: 8px 4px; text-decoration: underline;
         text-underline-offset: 3px; min-height: 24px; }}
button:focus-visible {{ outline: 2px solid var(--brand); outline-offset: 2px; }}
.status {{ font-size: 14px; color: var(--ink-muted); min-height: 20px; margin: 8px 2px 0; }}
textarea {{ width: 100%; box-sizing: border-box; margin-top: 0; font: inherit; font-size: 14px; padding: 8px;
            border: 1px solid var(--control-border); border-radius: 8px; color: var(--ink); }}
</style></head><body>
<div class="row">
  {primary}
  <button class="text" id="copy" type="button">{copy_only}</button>
</div>
<p class="status" id="status" role="status" aria-live="polite"></p>
<textarea id="manual" rows="2" readonly hidden aria-label="{copy_only}">{prompt_html}</textarea>
<script>
const data = {data};
const status = document.getElementById("status");
async function copy() {{
  for (const clip of [window.parent && window.parent.navigator.clipboard, navigator.clipboard]) {{
    try {{ if (clip) {{ await clip.writeText(data.prompt); return true; }} }} catch (e) {{}}
  }}
  // The site may already be open; what is left is copying by hand, so the text box takes the buttons' place.
  const manual = document.getElementById("manual");
  document.querySelector(".row").hidden = true;
  manual.hidden = false; manual.focus(); manual.select();
  status.textContent = data.failed;
  return false;
}}
const open = document.getElementById("open");
if (open) open.addEventListener("click", async () => {{
  // Copy first: once the new tab has focus, this page may no longer write to the clipboard.
  const copied = await copy();
  window.open(data.url, "_blank", "noopener");
  if (copied) status.textContent = data.copied;
}});
document.getElementById("copy").addEventListener("click", async () => {{
  if (await copy()) status.textContent = data.copiedOnly;
}});
</script></body></html>"""


def copy_and_open(prompt, url, labels):
    """labels: cta, copied, copy_only, copied_only, failed (already translated)."""
    primary = (f'<button class="primary" id="open" type="button">{html.escape(labels["cta"])}</button>'
               if url else "")
    data = json.dumps({"prompt": prompt, "url": url, "copied": labels["copied"], "copiedOnly": labels["copied_only"],
                       "failed": labels["failed"]}).replace("</", "<\\/")
    page = _TEMPLATE.format(variables=css_variables(), primary=primary, copy_only=html.escape(labels["copy_only"]),
                            prompt_html=html.escape(prompt), data=data)
    components.html(page, height=100)
