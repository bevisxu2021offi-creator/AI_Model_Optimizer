// Read drafts only after site consent. No send interception and no draft persistence.
(() => {
  const host = location.hostname;
  const site = globalThis.optimizerDraftSites[host];
  if (!site || globalThis.optimizerDraftLoaded) return;
  globalThis.optimizerDraftLoaded = true;
  const msg = (key, values) => chrome.i18n.getMessage(key, values);
  const names = Object.fromEntries(globalThis.optimizerSharedData.api_catalog.models.map(m => [m.model_id, m.display_name]));
  let enabled = false;
  let enhanced = false;
  let snapshot;
  let timer;
  let revision = 0;
  let composer;
  let url = location.href;
  let signature;
  let mounted;
  let hidden = false;
  let manualAttachment;
  let highlighted = false;
  // O5: per task type, how many times in a row the tag was closed or marked "not useful". From QUIET_AFTER on,
  // that type shows only a dot (which still opens the details); "useful" brings the full tag back.
  let fatigue = {};
  const QUIET_AFTER = 3;
  const PAUSE = 200;  // O6: ms without typing that count as "stopped typing"
  const tired = (category, more) => chrome.storage.local.set(
    {tagFatigue:{...fatigue, [category]:more ? (fatigue[category] || 0) + 1 : 0}}).catch(() => {});
  let attachmentDirty = false;
  let round = 0;
  let previousText = false;

  function visible(node) {
    return node.getClientRects().length > 0 && getComputedStyle(node).visibility === "visible" &&
      !node.closest("[hidden],[aria-hidden=true],[inert]");
  }

  function findComposer() {
    const matches = [...document.querySelectorAll(site.composer)].filter(visible);
    if (matches.length === 1) return matches[0];
    const focused = matches.find(node => node === document.activeElement || node.contains(document.activeElement));
    if (focused) return focused;
    return matches.includes(composer) && mounted?.contains(document.activeElement) ? composer : null;
  }

  function number(node, name) {
    const value = Number(node.getAttribute(name));
    return Number.isSafeInteger(value) && value > 0 && value <= 512000000 ? value : null;
  }

  function metadata(input) {
    const scope = input.closest("form") || input.parentElement?.parentElement || document;
    const cards = [...document.querySelectorAll(site.attachments)].filter(visible);
    const displayed = cards.map(node => {
      const type = node.getAttribute("data-mime-type") || node.getAttribute("data-file-type") || "";
      const kind = /^image\/(png|jpeg)$/i.test(type) || node.querySelector("img") ? "image"
        : /^(application\/)?pdf$/i.test(type) ? "pdf" : "unknown";
      return {kind, size:number(node,"data-file-size"),
        width:number(node,"data-image-width"), height:number(node,"data-image-height"), pages:number(node,"data-page-count")};
    });
    const files = [...scope.querySelectorAll('input[type="file"]')].flatMap(node => [...node.files]);
    if (!displayed.length && files.length) {
      if (files.length === 1 && manualAttachment) return [manualAttachment];
      return files.slice(0, 6).map(file => ({kind: /^image\/(png|jpeg)$/.test(file.type) ? "image"
        : file.type === "application/pdf" ? "pdf" : "unknown", size:file.size || null}));
    }
    if (displayed.length) {
      if (displayed.length === 1 && manualAttachment) return [{...displayed[0], ...manualAttachment}];
      return displayed.slice(0, 6);
    }
    return attachmentDirty ? [manualAttachment || {kind:"unknown"}] : [];
  }

  function clear() {
    clearTimeout(timer);
    revision++;
    mounted?.remove();
    mounted = null;
  }

  // O4: follow the site's own theme (ChatGPT, Claude and Gemini can be dark while the system is light).
  function darkPage(node) {
    for (let at = node; at && at.nodeType === 1; at = at.parentElement) {
      const [r, g, b, a = 1] = (getComputedStyle(at).backgroundColor.match(/[\d.]+/g) || []).map(Number);
      if (a > 0.5) return 0.2126 * r + 0.7152 * g + 0.0722 * b < 128;
    }
    return matchMedia("(prefers-color-scheme: dark)").matches;
  }

  function panel(input) {
    mounted?.remove();  // a newer answer replaces the tag, never stacks under it
    mounted = document.createElement("span");
    mounted.setAttribute("data-optimizer-draft", "");
    mounted.style.colorScheme = darkPage(input) ? "dark" : "light";
    const root = mounted.attachShadow({mode:"closed"});
    const styles = document.createElement("style");
    styles.textContent = `
      :host { display:block; margin:6px 0; font:12px system-ui,sans-serif; }
      div { color:CanvasText; background:Canvas; max-width:34rem; }
      button, select { font:inherit; margin:2px 6px 2px 0; padding:3px 7px; border:1px solid GrayText;
        border-radius:5px; color:CanvasText; background:Canvas; cursor:pointer; }
      button:first-child { border-color:transparent; }
      button.attention { border-color:currentColor; font-weight:600; }
      label { display:block; margin:.3rem 0; }
      input { max-width:9rem; margin-left:.4rem; }
      section { border:1px solid GrayText; margin-top:4px; border-radius:6px; padding:8px; }
      p { margin:3px 0 6px; }
      a { color:LinkText; }
    `;
    root.append(styles);
    const wrapper = document.createElement("div");
    wrapper.setAttribute("role", "status");       // O7: read out politely, never moves the focus
    wrapper.setAttribute("aria-live", "polite");
    root.append(wrapper);
    const insert = input.closest("form") || input.parentElement;
    insert?.after(mounted);
    return wrapper;
  }

  function button(parent, key, click) {
    const control = document.createElement("button");
    control.type = "button";
    control.textContent = msg(key);
    control.addEventListener("click", click);
    parent.append(control);
    return control;
  }

  function line(parent, key, values) {
    const p = document.createElement("p");
    p.textContent = msg(key, values);
    parent.append(p);
  }

  const currentModel = () => globalThis.optimizerPageModel.current(host);
  const modelId = () => globalThis.optimizerPageModel.id(host);

  // U19 ①: the site's own "limit reached" notice. Only the open model's ID and the reset time are kept.
  const limits = globalThis.optimizerSharedData.task_rules.limit_notice;
  let limitHits = {};
  const activeHits = () => Object.keys(limitHits).filter(model => limitHits[model] > Date.now());

  function resetAt(text) {
    for (const pattern of limits.reset) {
      const found = text.match(new RegExp(pattern, "i"));
      if (!found) continue;
      const pm = /^p/i.test(found[3] || ""), am = /^a/i.test(found[3] || "");
      const hour = Number(found[1]) % (pm || am ? 12 : 24) + (pm ? 12 : 0);
      const when = new Date();
      when.setHours(hour, Number(found[2] || 0), 0, 0);
      return when.getTime() > Date.now() ? when.getTime() : when.getTime() + 86400000;
    }
    return Date.now() + limits.default_hours * 3600000;
  }

  async function seeLimit() {
    const hit = new RegExp(limits.hit, "i");
    const notice = [...document.querySelectorAll(limits.selector)].filter(visible)
      .map(node => node.innerText.slice(0, 400)).find(text => hit.test(text));
    const model = notice && modelId();
    if (!model || limitHits[model] > Date.now()) return;
    const kept = Object.fromEntries(Object.entries(limitHits).filter(([, until]) => until > Date.now()));
    await chrome.storage.local.set({limitHits:{...kept, [model]:resetAt(notice)}});
  }

  function show(input, result, task, token) {
    if (hidden || token !== revision) return;
    const wrapper = panel(input);
    const pick = result.recommendation;
    const model = currentModel();
    const key = pick?.host === host ? "draftStay" : pick ? "draftAlternative" : "draftCheck";
    const toggle = button(wrapper, key, () => {
      details.hidden = !details.hidden;
      toggle.setAttribute("aria-expanded", String(!details.hidden));
    });
    toggle.setAttribute("aria-expanded", "false");
    const knownUnsupported = globalThis.optimizerSharedData.web_entries.sites[host]?.unsupported_formats ?? [];
    if (!highlighted && result.attachment_needs?.some(kind => knownUnsupported.includes(kind))) {
      toggle.classList.add("attention");
      toggle.textContent = msg("draftUnsupported");
      highlighted = true;
    }
    if (!highlighted && pick && result.vs_current === "switch") {
      toggle.classList.add("attention");
      toggle.textContent = msg("draftSwitchSuggested", [pick.family || pick.label]);
      highlighted = true;
    }
    const quiet = (fatigue[result.category] || 0) >= QUIET_AFTER;
    if (quiet) {
      toggle.setAttribute("aria-label", toggle.textContent);
      toggle.textContent = "•";
      toggle.classList.remove("attention");
    }
    button(wrapper, "draftDismiss", () => { tired(result.category, true); hidden = true; clear(); }).hidden = quiet;
    wrapper.addEventListener("keydown", event => {  // O7: Esc closes the details, then the tag
      if (event.key !== "Escape") return;
      event.stopPropagation();
      if (!details.hidden) toggle.click();
      else { tired(result.category, true); hidden = true; clear(); input.focus(); }
    });
    const details = document.createElement("section");
    details.hidden = true;
    wrapper.append(details);
    if (!pick) {
      line(details, "entry_" + (result.reason_code || "no_candidates"));
    } else {
      line(details, "draftPick", [pick.site, pick.label]);
      line(details, pick.kind === "free" ? "entryFree" : pick.kind === "subscription" ? "entrySubscription" : "entryApi");
      if (pick.kind === "api") {
        const source = document.createElement("a");
        source.href = pick.source;
        source.target = "_blank";
        source.rel = "noopener noreferrer";
        source.textContent = msg("entryApi");
        details.append(source);
        line(details, "draftApiRange", [pick.cost.toFixed(4), pick.cost_upper.toFixed(4)]);
      }
      if (pick.host === host && pick.family && model && !model.toLowerCase().includes(pick.family.toLowerCase())) {
        line(details, "draftSwitch", [pick.family]);
      } else if (pick.host === host) {
        line(details, "draftCurrent");
      }
      if (pick.destination && pick.host !== host) {
        button(details, "draftOpen", () => {
          if (token !== revision || !enabled) return;
          navigator.clipboard.writeText(task).catch(() => line(details, "copyFailed"));
          window.open(pick.destination, "_blank", "noopener,noreferrer");
        });
        if (result.attachments?.length) line(details, "draftReattach");
      }
      if (result.feedback_id) {
        for (const [label, value] of [["draftUseful","useful"], ["draftNotUseful","not_useful"], ["draftUsed","used"]]) {
          const control = button(details, label, async () => {
            const saved = await chrome.runtime.sendMessage({type:"draft-feedback",
              payload:{identifier:result.feedback_id, entry_id:pick.entry_id, value}}).catch(() => null);
            if (saved?.saved) control.disabled = true;
            if (value !== "used") tired(result.category, value === "not_useful");
          });
        }
      }
      if (pick.tier) line(details, pick.tier === "lighter" ? "draftTierLighter" : "draftTierSpared");
      for (const gone of (result.quota_blocked || []).filter(item => item.source === "page"))
        line(details, "draftQuotaPage", [names[gone.model] || gone.model]);
      line(details, "confidence", [msg("conf" + pick.confidence[0].toUpperCase() + pick.confidence.slice(1))]);
    }
    if (!result.configured) line(details, "entry_setup");
    line(details, result.mode === "local" ? "draftLocal" : "draftOffline", [result.catalog_date]);
    if (result.catalog_stale) line(details, "draftStale");
    if (result.attachments?.length) line(details, "draftAttachments", [String(result.attachments.length)]);
    if (result.attachments?.length === 1) {
      const item = result.attachments[0];
      const select = document.createElement("select");
      select.setAttribute("aria-label", msg("draftAttachmentType"));
      for (const [value, key] of [["","draftAttachmentType"], ["image","draftImage"], ["pdf","draftPdf"]])
        select.add(new Option(msg(key), value, false, item.kind === value));
      const field = (key, value, max, step = 1) => {
        const label = document.createElement("label");
        label.textContent = msg(key);
        const control = document.createElement("input");
        control.type = "number";
        control.min = step;
        control.max = max;
        control.step = step;
        if (value != null) control.value = String(value);
        label.append(control);
        details.append(label);
        return control;
      };
      details.append(select);
      const size = field("draftSize", item.size == null ? null : item.size / 1000000, 512, "any");
      size.min = ".000001";
      const pages = field("draftPages", item.pages, 1000);
      const width = field("draftWidth", item.width, 50000);
      const height = field("draftHeight", item.height, 50000);
      const text = document.createElement("label");
      const readable = document.createElement("input");
      readable.type = "checkbox";
      readable.checked = item.text_layer === true;
      text.append(readable, msg("draftTextLayer"));
      details.append(text);
      button(details, "draftAttachmentConfirm", () => {
        if (!select.value || ![size, pages, width, height].every(control => control.checkValidity())) return;
        manualAttachment = {kind:select.value, size:size.value ? Math.round(Number(size.value) * 1000000) : null,
          pages:pages.valueAsNumber || null, width:width.valueAsNumber || null, height:height.valueAsNumber || null,
          text_layer:select.value === "pdf" ? readable.checked : null, state:"manual"};
        signature = null;
        check();
      });
      if (attachmentDirty) button(details, "draftAttachmentRemoved", () => {
        manualAttachment = null;
        attachmentDirty = false;
        signature = null;
        check();
      });
    }

  }

  async function evaluate(input, payload, token) {
    if (token !== revision || !enabled || !input.isConnected || location.href !== url) return;
    payload = {...payload, limit_hits:activeHits()};
    // O6: the in-browser answer shows at once; the paired app's fuller answer replaces it when it arrives.
    const current = () => token === revision && enabled && input === composer;
    const base = globalThis.optimizerEntryRoutes.route({...payload, host}, snapshot);
    check();
    const flagged = highlighted;
    if (current()) show(input, base, payload.task, token);
    if (!enhanced) return;
    const reply = await chrome.runtime.sendMessage({type:"draft-recommend", payload}).catch(() => null);
    check();
    if (reply && current()) {
      highlighted = flagged;  // the replacement may carry the same highlight
      show(input, reply, payload.task, token);
    }
  }

  function check() {
    if (!enabled) return;
    const next = findComposer();
    if (location.href !== url || next !== composer) {
      clear();
      url = location.href;
      composer = next;
      hidden = false;
      attachmentDirty = false;
      manualAttachment = null;
      highlighted = false;
      signature = null;
      round++;
    }
    if (!next) return;
    const task = (typeof next.value === "string" ? next.value : next.innerText || "").trim();
    const attachments = metadata(next);
    const current_model = currentModel();
    const key = JSON.stringify([round, task, attachments, current_model]);
    if (key === signature) return;
    signature = key;
    clear();
    if (!task && !attachments.length) {
      hidden = false;
      previousText = false;
      highlighted = false;
      manualAttachment = null;
      return;
    }
    if (!task && previousText) {
      attachmentDirty = false;
      previousText = false;
      return;
    }
    previousText = Boolean(task);
    if (task.length > 6000 || attachments.length > 5 || hidden) return;
    const token = revision;
    timer = setTimeout(() => evaluate(next, {task, attachments, current_model,
      ...(task ? {} : {intent:"summarize"})}, token), PAUSE);
  }

  async function refresh() {
    const state = await chrome.storage.local.get(["draftEnabled", "localEnhancement", "entrySnapshot", "limitHits",
      "tagFatigue"]);
    limitHits = state.limitHits || {};
    fatigue = state.tagFatigue || {};
    enabled = !!state.draftEnabled?.[host];
    enhanced = !!state.localEnhancement;
    snapshot = state.entrySnapshot;
    signature = null;
    if (!enabled) clear();
    else check();
  }

  refresh().catch(() => {});
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && ["draftEnabled","localEnhancement","entrySnapshot","limitHits","tagFatigue"].some(key => key in changes))
      refresh().catch(() => { enabled = false; clear(); });
  });
  document.addEventListener("input", check, true);
  document.addEventListener("focusin", check, true);
  document.addEventListener("compositionend", check, true);
  for (const event of ["change","drop","paste"]) {
    document.addEventListener(event, e => {
      if (!enabled) return;
      const files = e.target.matches?.('input[type="file"]') && e.target.files?.length ||
        e.dataTransfer?.files?.length || e.clipboardData?.files?.length;
      if (files) { attachmentDirty = true; manualAttachment = null; }
      check();
    }, true);
  }
  setInterval(() => {
    if (!chrome.runtime?.id) { enabled = false; clear(); }
    else check();
  }, 400);
  setInterval(() => { if (enabled && chrome.runtime?.id) seeLimit().catch(() => {}); }, 5000);
})();
