// Read drafts only after site consent. No send interception and no draft persistence.
(() => {
  const host = location.hostname;
  const site = globalThis.optimizerDraftSites[host];
  if (!site || globalThis.optimizerDraftLoaded) return;
  globalThis.optimizerDraftLoaded = true;
  const msg = (key, values) => chrome.i18n.getMessage(key, values);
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
  let attachmentDirty = false;
  let round = 0;
  let previousText = false;
  let readFiles = null;   // W3: details read from the files themselves
  let urgent = false;     // W4: a new file is evaluated at once
  let carded = false;     // W5: at most one card per conversation
  let muted = [];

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
    if (readFiles?.length) return readFiles.length === 1 && manualAttachment
      ? [{...readFiles[0], ...manualAttachment}] : readFiles.slice(0, 6);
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

  function panel(input, floating = false) {
    const element = document.createElement("span");
    element.setAttribute(floating ? "data-optimizer-card" : "data-optimizer-draft", "");
    if (!floating) mounted = element;
    const root = element.attachShadow({mode:"closed"});
    const styles = document.createElement("style");
    styles.textContent = `
      :host { display:block; margin:6px 0; font:12px system-ui,sans-serif; color-scheme:light dark; }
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
      .card { border-color:currentColor; max-width:30rem; }
    `;
    root.append(styles);
    const wrapper = document.createElement("div");
    root.append(wrapper);
    const insert = input.closest("form") || input.parentElement;
    insert?.after(element);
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

  function currentModel() {
    const model = site.model && document.querySelector(site.model)?.textContent?.trim().slice(0, 60);
    if (!model) return null;
    const exact = model.toLowerCase().replace(/\s+/g, "-");
    const catalog = globalThis.optimizerSharedData;
    const entries = catalog.web_entries.sites[host]?.plans.flatMap(plan => catalog.subscriptions[plan]?.models || []) || [];
    const found = entries.find(entry => exact === entry.model);
    if (found?.match === "name") return found.model;
    const family = model.match(/\b(Opus|Sonnet|Haiku|Fable)\b/)?.[0];
    return entries.some(entry => family && entry.match === "family" && entry.quote.includes(family)) ? family : null;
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
    if (!highlighted && pick && result.vs_current === "switch" && !muted.includes(result.category)) {
      toggle.classList.add("attention");
      toggle.textContent = msg("draftSwitchSuggested", [pick.family || pick.label]);
      highlighted = true;
    }
    button(wrapper, "draftDismiss", () => { hidden = true; clear(); });
    if (toggle.classList.contains("attention") && result.vs_current === "switch" && !carded) card(wrapper, result);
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
          });
        }
      }
      if (pick.tier === "lighter") line(details, "draftTierLighter");
      line(details, "confidence", [msg("conf" + pick.confidence[0].toUpperCase() + pick.confidence.slice(1))]);
    }
    if (!result.configured) line(details, "entry_setup");
    line(details, result.mode === "local" ? "draftLocal" : "draftOffline", [result.catalog_date]);
    if (result.catalog_stale) line(details, "draftStale");
    if (result.attachments?.length) line(details, "draftAttachments", [String(result.attachments.length)]);
    const read = result.attachments?.[0];
    if (read?.state === "read" && read.pages) line(details, "draftPagesRead", [String(read.pages)]);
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

  function card(parent, result, onClose = null) {
    carded = true;
    const box = globalThis.optimizerDraftCard.render(parent, result, currentModel(), async (action, control) => {
      if (action === "mute") {
        const {mutedKinds = []} = await chrome.storage.local.get("mutedKinds");
        await chrome.storage.local.set({mutedKinds:[...new Set([...mutedKinds, result.category])]});
      }
      if (action === "useful" || action === "not_useful") {
        control.disabled = true;
        if (result.feedback_id) chrome.runtime.sendMessage({type:"draft-feedback", payload:{identifier:result.feedback_id,
          entry_id:result.recommendation.entry_id, value:action}}).catch(() => null);
        return;
      }
      box.remove();
      onClose?.();
    }, Boolean(onClose));
  }

  // W4: on send, a conversation that has not had its card gets it now, beside the box, for about 6 seconds.
  function sending() {
    if (!enabled || hidden || carded || !composer) return;
    const task = (typeof composer.value === "string" ? composer.value : composer.innerText || "").trim();
    if (!task) return;
    const result = globalThis.optimizerEntryRoutes.route({task, attachments:metadata(composer), host,
      current_model:currentModel()}, snapshot);
    if (result.vs_current !== "switch" || muted.includes(result.category)) return;
    const wrapper = panel(composer, true);
    const element = wrapper.getRootNode().host;
    const close = () => element.remove();
    card(wrapper, result, close);
    setTimeout(close, 6000);
  }

  async function evaluate(input, payload, token) {
    if (token !== revision || !enabled || !input.isConnected || location.href !== url) return;
    const base = globalThis.optimizerEntryRoutes.route({...payload, host}, snapshot);
    let reply = null;
    if (enhanced) {
      reply = await chrome.runtime.sendMessage({type:"draft-recommend", payload}).catch(() => null);
    }
    check();
    if (token === revision && enabled && input === composer) show(input, reply || base, payload.task, token);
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
      readFiles = null;
      carded = false;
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
      readFiles = null;
      previousText = false;
      return;
    }
    previousText = Boolean(task);
    if (task.length > 6000 || attachments.length > 5 || hidden) return;
    const token = revision;
    const delay = urgent ? 0 : 1000;
    urgent = false;
    timer = setTimeout(() => evaluate(next, {task, attachments, current_model,
      ...(task ? {} : {intent:"summarize"})}, token), delay);
  }

  async function refresh() {
    const state = await chrome.storage.local.get(["draftEnabled", "localEnhancement", "entrySnapshot", "mutedKinds"]);
    muted = state.mutedKinds || [];
    enabled = !!state.draftEnabled?.[host];
    enhanced = !!state.localEnhancement;
    snapshot = state.entrySnapshot;
    signature = null;
    if (!enabled) clear();
    else check();
  }

  refresh().catch(() => {});
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && ["draftEnabled","localEnhancement","entrySnapshot","mutedKinds"].some(key => key in changes))
      refresh().catch(() => { enabled = false; clear(); });
  });
  document.addEventListener("input", check, true);
  document.addEventListener("focusin", check, true);
  document.addEventListener("compositionend", check, true);
  for (const event of ["change","drop","paste"]) {
    document.addEventListener(event, e => {
      if (!enabled) return;
      const list = e.target.matches?.('input[type="file"]') && e.target.files?.length ? e.target.files
        : e.dataTransfer?.files?.length ? e.dataTransfer.files : e.clipboardData?.files?.length ? e.clipboardData.files : null;
      if (list) {
        attachmentDirty = true;
        manualAttachment = null;
        globalThis.optimizerFileMeta.describe(list).then(items => {
          readFiles = items;
          urgent = true;
          signature = null;
          check();
        });
      }
      check();
    }, true);
  }
  document.addEventListener("keydown", e => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing && composer?.contains(e.target)) sending();
  }, true);
  document.addEventListener("click", e => {
    if (e.target.closest?.('button[type="submit"], [data-testid="send-button"], button[aria-label*="Send" i]')) sending();
  }, true);
  setInterval(() => {
    if (!chrome.runtime?.id) { enabled = false; clear(); }
    else check();
  }, 400);
})();
