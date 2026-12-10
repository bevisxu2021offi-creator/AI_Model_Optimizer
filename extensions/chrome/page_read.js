// Runs once in the open chat page when the person clicks the extension icon (activeTab), after shared_data.js and
// draft_sites.js. Returns what the popup needs to suggest a model; nothing is kept on the page or on disk:
// the question typed in the input box, the model open on the page, attachment metadata (type, size, pixels,
// pages; never the file content) and, if the site says an allowance is used up, that model's ID and reset time.
(() => {
  const host = location.hostname;
  const site = globalThis.optimizerDraftSites[host];
  if (!site) return null;
  const visible = node => node.getClientRects().length > 0 && getComputedStyle(node).visibility === "visible"
    && !node.closest("[hidden],[aria-hidden=true],[inert]");
  const matches = [...document.querySelectorAll(site.composer)].filter(visible);
  const composer = matches.length === 1 ? matches[0]
    : matches.find(node => node === document.activeElement || node.contains(document.activeElement));
  const text = (composer ? composer.value ?? composer.innerText : "").trim().slice(0, 6000);

  const number = (node, name) => {
    const value = Number(node.getAttribute(name));
    return Number.isSafeInteger(value) && value > 0 && value <= 512000000 ? value : null;
  };
  const cards = [...document.querySelectorAll(site.attachments)].filter(visible).map(node => {
    const type = node.getAttribute("data-mime-type") || node.getAttribute("data-file-type") || "";
    const kind = /^image\/(png|jpeg)$/i.test(type) || node.querySelector("img") ? "image"
      : /^(application\/)?pdf$/i.test(type) ? "pdf" : "unknown";
    return {kind, size:number(node, "data-file-size"), width:number(node, "data-image-width"),
      height:number(node, "data-image-height"), pages:number(node, "data-page-count")};
  });
  const scope = composer?.closest("form") || composer?.parentElement?.parentElement || document;
  const files = [...scope.querySelectorAll('input[type="file"]')].flatMap(node => [...node.files]).map(file => ({
    kind:/^image\/(png|jpeg)$/.test(file.type) ? "image" : file.type === "application/pdf" ? "pdf" : "unknown",
    size:file.size || null}));

  // U19 ①: the site's own "limit reached" notice. Only the open model's ID and the reset time leave the page.
  const limits = globalThis.optimizerSharedData.task_rules.limit_notice;
  const hit = new RegExp(limits.hit, "i");
  const notice = [...document.querySelectorAll(limits.selector)].filter(visible)
    .map(node => node.innerText.slice(0, 400)).find(line => hit.test(line));
  function resetAt(line) {
    for (const pattern of limits.reset) {
      const found = line.match(new RegExp(pattern, "i"));
      if (!found) continue;
      const pm = /^p/i.test(found[3] || ""), am = /^a/i.test(found[3] || "");
      const when = new Date();
      when.setHours(Number(found[1]) % (pm || am ? 12 : 24) + (pm ? 12 : 0), Number(found[2] || 0), 0, 0);
      return when.getTime() > Date.now() ? when.getTime() : when.getTime() + 86400000;
    }
    return Date.now() + limits.default_hours * 3600000;
  }
  const model = globalThis.optimizerPageModel;
  const id = model.id(host);
  return {host, text, current_model:model.current(host), model_id:id,
    attachments:(cards.length ? cards : files).slice(0, 6),
    limit:notice && id ? {model:id, until:resetAt(notice)} : null};
})();
