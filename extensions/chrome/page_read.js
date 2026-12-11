// Reads the chat box while the extension's side panel is open, and stops the moment it closes. The side panel
// injects this (after shared_data.js and draft_sites.js) only on chat sites the person allowed. It opens a port to
// the extension; only the side panel answers it, so when the panel closes the port disconnects and every listener
// here is removed. Nothing is kept on the page or on disk, and nothing is added to the page. What is sent, and only
// to the side panel: the question typed in the input box, the model open on the page, attachment metadata (type,
// size, pixels, pages; never the file content) and, if the site says an allowance is used up, that model's ID and
// reset time. Messages: "open" (first read), "draft" (typing paused 200 ms, or the model changed), "attach" (the
// attachments changed: sent at once) and "sent" (the box was emptied by sending: carries the question just sent).
(() => {
  const host = location.hostname;
  const site = globalThis.optimizerDraftSites?.[host];
  if (!site) return;
  if (globalThis.optimizerReader?.alive()) return globalThis.optimizerReader.send("open");
  const PAUSE = 200;          // O6: ms without typing that count as "stopped typing"
  const SEND_WINDOW = 1500;   // an Enter or a click this recent explains an emptied box as a send
  const visible = node => node.getClientRects().length > 0 && getComputedStyle(node).visibility === "visible"
    && !node.closest("[hidden],[aria-hidden=true],[inert]");
  const number = (node, name) => {
    const value = Number(node.getAttribute(name));
    return Number.isSafeInteger(value) && value > 0 && value <= 512000000 ? value : null;
  };
  let port = chrome.runtime.connect({name:"reader"});
  let timer = null;
  let pending = 0;
  let armed = 0;
  let typedAt = 0;
  let last = {text:"", files:"[]", model:null, attachments:[]};

  function composer() {
    const matches = [...document.querySelectorAll(site.composer)].filter(visible);
    return matches.length === 1 ? matches[0]
      : matches.find(node => node === document.activeElement || node.contains(document.activeElement)) || null;
  }
  const inComposer = target => target instanceof Element && target.closest(site.composer);

  function attachments(box) {
    const cards = [...document.querySelectorAll(site.attachments)].filter(visible).map(node => {
      const type = node.getAttribute("data-mime-type") || node.getAttribute("data-file-type") || "";
      const kind = /^image\/(png|jpeg)$/i.test(type) || node.querySelector("img") ? "image"
        : /^(application\/)?pdf$/i.test(type) ? "pdf" : "unknown";
      return {kind, size:number(node, "data-file-size"), width:number(node, "data-image-width"),
        height:number(node, "data-image-height"), pages:number(node, "data-page-count")};
    });
    const scope = box?.closest("form") || box?.parentElement?.parentElement || document;
    const files = [...scope.querySelectorAll('input[type="file"]')].flatMap(node => [...node.files]).map(file => ({
      kind:/^image\/(png|jpeg)$/.test(file.type) ? "image" : file.type === "application/pdf" ? "pdf" : "unknown",
      size:file.size || null}));
    return (cards.length ? cards : files).slice(0, 6);
  }

  // U19 ①: the site's own "limit reached" notice. Only the open model's ID and the reset time leave the page.
  function limit(id) {
    const rules = globalThis.optimizerSharedData.task_rules.limit_notice;
    const hit = new RegExp(rules.hit, "i");
    const notice = [...document.querySelectorAll(rules.selector)].filter(visible)
      .map(node => node.innerText.slice(0, 400)).find(line => hit.test(line));
    if (!notice || !id) return null;
    for (const pattern of rules.reset) {
      const found = notice.match(new RegExp(pattern, "i"));
      if (!found) continue;
      const pm = /^p/i.test(found[3] || ""), am = /^a/i.test(found[3] || "");
      const when = new Date();
      when.setHours(Number(found[1]) % (pm || am ? 12 : 24) + (pm ? 12 : 0), Number(found[2] || 0), 0, 0);
      return {model:id, until:when.getTime() > Date.now() ? when.getTime() : when.getTime() + 86400000};
    }
    return {model:id, until:Date.now() + rules.default_hours * 3600000};
  }

  function read() {
    const box = composer();
    const model = globalThis.optimizerPageModel;
    const id = model.id(host);
    const files = attachments(box);
    return {host, text:(box ? box.value ?? box.innerText : "").trim().slice(0, 6000), current_model:model.current(host),
      model_id:id, attachments:files, files:JSON.stringify(files), found:Boolean(box), limit:limit(id)};
  }

  function post(kind, now) {
    const {files, ...message} = now;
    try {
      port.postMessage({kind, ...message, at:Date.now()});
    } catch {
      stop();
    }
    // after a send the box is empty: the next question starts from nothing
    last = {text:kind === "sent" ? "" : now.text, files, model:now.current_model, attachments:now.attachments};
  }

  function send(kind) {
    post(kind, read());
  }

  // Typing pauses, attachment cards, the model menu and a send all change the page; this sorts out which. Text
  // changes count only after a typing pause (typed); a box emptied without typing, or right after Enter or a click
  // in its form, was sent. Rich-text boxes change the page while typing, so recent typing is never a send.
  function check(typed) {
    pending = 0;
    const now = read();
    const typing = Date.now() - typedAt < PAUSE + 100;
    // a send empties the box and usually removes the attachment cards too: check it before attachment changes
    if (!now.text && last.text && (Date.now() - armed < SEND_WINDOW || !typed && !typing))
      return post("sent", {...now, text:last.text, attachments:last.attachments, files:now.files});
    if (now.files !== last.files) return post("attach", now);
    if (!now.text && last.text) {
      if (typed) post("draft", now);   // the person cleared the box
      return;
    }
    if (now.current_model !== last.model || typed && now.text !== last.text) post("draft", now);
  }

  function onInput(event) {
    if (!inComposer(event.target)) return;
    typedAt = Date.now();
    clearTimeout(timer);
    timer = setTimeout(() => check(true), PAUSE);
  }
  function onKey(event) {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing && inComposer(event.target)) armed = Date.now();
  }
  function onClick(event) {
    const button = event.target instanceof Element && event.target.closest("button");
    if (button && composer()?.closest("form")?.contains(button)) armed = Date.now();
  }
  function onChange() {   // attachments, the model menu, or the site emptying the box after a send
    if (!pending) pending = setTimeout(() => check(false), 50);
  }
  const observer = new MutationObserver(onChange);

  function stop() {
    clearTimeout(timer);
    clearTimeout(pending);
    observer.disconnect();
    document.removeEventListener("input", onInput, true);
    document.removeEventListener("keydown", onKey, true);
    document.removeEventListener("click", onClick, true);
    document.removeEventListener("change", onChange, true);
    port = null;
    globalThis.optimizerReader = null;
  }

  document.addEventListener("input", onInput, true);
  document.addEventListener("keydown", onKey, true);
  document.addEventListener("click", onClick, true);
  document.addEventListener("change", onChange, true);   // a file picked with the site's own file input
  observer.observe(document.body, {childList:true, subtree:true});
  port.onDisconnect.addListener(stop);
  port.onMessage.addListener(message => message === "read" && send("open"));
  globalThis.optimizerReader = {alive:() => port !== null, send};
  send("open");
})();
