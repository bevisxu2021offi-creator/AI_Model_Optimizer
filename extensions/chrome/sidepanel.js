// The side panel. While it is open on a chat site the person allowed, it follows the question in the chat box
// (page_watch.js, page_read.js) and says whether the model open on the page suits it, and if not which one to
// switch to, why and how. Nothing ever appears on the page itself. Elsewhere the person types the question here.
// Works without the app (the same rules run here); connected, the app's saved plans and every rating are used,
// and its answer replaces the one worked out here. All text comes from _locales: the language follows the browser.
const get = id => document.getElementById(id);
const msg = (key, ...values) => chrome.i18n.getMessage(key, values.map(String)) || key;
const routes = globalThis.optimizerEntryRoutes;
const names = Object.fromEntries(optimizerSharedData.api_catalog.models.map(m => [m.model_id, m.display_name]));

document.documentElement.lang = chrome.i18n.getUILanguage();
for (const node of document.querySelectorAll("[data-i18n]")) node.textContent = msg(node.dataset.i18n);
for (const node of document.querySelectorAll("[data-i18n-placeholder]")) node.placeholder = msg(node.dataset.i18nPlaceholder);

let reachable = null;      // null: not checked yet; true/false after /status
let checking = false;
let site = "offsite";      // what page_watch.js says about the active tab
let tab = null;            // {id, host} of the active tab
let manual = false;        // the person chose to type a question here
let result = null;         // the suggestion on screen: {tab, task, response, sent, card}
let seq = 0;               // only the newest evaluation may draw
const shownByTab = new Map();   // the last suggestion per tab, in memory only

async function stored() {
  return chrome.storage.local.get(["token", "port", "appPort", "pairState", "queue", "enabled", "lastRecommendation",
                                   "entrySnapshot", "entrySyncedAt", "limitHits", "myRatings"]);
}

async function call(endpoint, body = {}) {
  const {token, port} = await stored();
  let response;
  try {
    response = await fetch("http://127.0.0.1:" + (port || 8515) + "/" + endpoint, {
      method:"POST", headers:{Authorization:"Bearer " + token, "Content-Type":"application/json"},
      body:JSON.stringify(body), signal:AbortSignal.timeout(8000)});
  } catch {
    reachable = false;
    throw new Error(msg("appClosed"));
  }
  if (response.status === 403) {
    await chrome.storage.local.remove("token");
    await chrome.storage.local.set({pairState:"expired"});
    throw new Error(msg("expired"));
  }
  if (!response.ok) throw new Error(msg("failed"));
  reachable = true;
  return response.json();
}

const appUrl = state => "http://127.0.0.1:" + (state.appPort || 8512) + "/";
const chatHost = () => site === "offsite" ? null : tab?.host ?? null;
const setText = (id, text) => { if (get(id).textContent !== text) get(id).textContent = text; };   // no flicker

function connectionLine(state) {
  const line = get("connection");
  line.className = "";
  line.replaceChildren();
  if (state.token && reachable) {
    line.className = "ok";
    line.textContent = msg("connected");
  } else if (state.token && reachable === false) {
    const open = document.createElement("button");
    open.className = "text";
    open.textContent = msg("appClosed");
    open.onclick = () => chrome.tabs.create({url:appUrl(state)});
    line.append(open);
  }
  if (state.queue?.length) line.append(document.createElement("br"), msg("pending", state.queue.length));
}

function pageStatus() {
  const following = site === "reading" && !manual;
  const key = {offsite:"pageOffsite", ask:tab?.host ? "pageAsk" : "pageAskAll", reading:"pageWaiting",
               unreadable:"pageUnreadable"}[site];
  get("page-status").hidden = Boolean(result) || manual;
  setText("page-status-text", msg(key, optimizerSharedData.web_entries.sites[tab?.host]?.site || tab?.host || ""));
  get("allow-site").hidden = site !== "ask";
  setText("allow-site", msg(tab?.host ? "allowSite" : "allowSites"));
  get("view-b").hidden = Boolean(result) || following;
}

async function render() {
  const state = await stored();
  get("open-app").href = appUrl(state);
  get("what-i-use").href = appUrl(state) + "settings";
  const catalog = state.entrySnapshot?.api_catalog || optimizerSharedData.api_catalog;
  get("settings-source").textContent = state.entrySnapshot && state.entrySyncedAt
    ? msg("settingsSource", routes.localDay(new Date(state.entrySyncedAt))) : msg("settingsNotSynced");
  get("catalog-version").textContent = msg("apiCatalog", catalog.ref, catalog.checked_on || "–", catalog.models.length);
  if (document.activeElement !== get("port")) get("port").value = state.port || 8515;
  for (const box of document.querySelectorAll("[data-host]")) box.checked = Boolean(state.enabled?.[box.dataset.host]);
  if (!state.token) reachable = null;
  if (state.token && reachable === null && !checking) {   // just paired, or just opened: check once
    checking = true;
    call("status").catch(() => {}).finally(() => { checking = false; render(); });
  }
  connectionLine(state);
  const shipped = state.token && state.entrySnapshot?.extension_version;
  const mine = chrome.runtime.getManifest().version;
  get("version-gap").hidden = !shipped || shipped === mine;
  if (shipped && shipped !== mine) {
    get("version-gap-text").textContent = msg("versionGap", mine, shipped);
    get("update-command").textContent = "python run.py update";  // a command: the same in every language
  }
  get("view-a").hidden = Boolean(state.token);
  const notes = {searching:"searching", waiting:"waiting", denied:"denied", expired:"expired"};
  get("a-note").textContent = notes[state.pairState] ? msg(notes[state.pairState]) : "";
  get("connect").hidden = ["searching", "waiting"].includes(state.pairState);
  get("cancel").hidden = state.pairState !== "waiting";
  get("advanced").hidden = !state.token;
  feedbackBanner(state);
  get("view-c").hidden = !result;
  pageStatus();
}

// ------------------------------------------------------------------ connecting (optional)
get("connect").onclick = async () => {
  await chrome.storage.local.set({pairState:"searching"});
  await chrome.runtime.sendMessage({type:"pair"});
};
get("cancel").onclick = () => chrome.storage.local.set({pairState:null, requestId:null});

// ------------------------------------------------------------------ working out the suggestion
// The rules here answer at once (with the ratings kept in this browser); the app's fuller answer replaces it (O6).
async function evaluate(task, page = null, sent = false) {
  const id = ++seq;
  const state = await stored();
  const hits = Object.keys(state.limitHits || {}).filter(model => state.limitHits[model] > Date.now());   // U19
  const payload = {task, limit_hits:hits, ...(chatHost() ? {host:chatHost()} : {}),
    ...(page?.current_model ? {current_model:page.current_model} : {}),
    ...(page?.attachments?.length ? {attachments:page.attachments} : {})};
  const offline = routes.route(payload, {...state.entrySnapshot, ratings:state.myRatings || []});
  if (id !== seq) return;
  const draw = response => show({tab:tab?.id, task, response, sent, current:page?.current_model ?? null});
  if (offline.recommendation) draw(offline);
  if (state.token && task) {
    const local = await call("entry-recommend", payload).catch(() => null);
    if (id === seq && local?.recommendation) return draw(local);
  }
  if (!offline.recommendation) throw new Error(msg("entry_" + offline.reason_code));
}

// A message from the chat page. Typing and attachments ask again; a send keeps the suggestion, marked as being for
// the question just sent, until the next question starts. An emptied box (not a send) clears it.
async function onPage(message) {
  if (message.limit) {   // U19: keep only the model ID and when its allowance comes back
    const {limitHits = {}} = await stored();
    const kept = Object.fromEntries(Object.entries(limitHits).filter(([, until]) => until > Date.now()));
    await chrome.storage.local.set({limitHits:{...kept, [message.limit.model]:message.limit.until}});
  }
  if (manual && !message.text) return;
  manual = false;   // typing on the page again: the panel follows the page
  if (message.kind === "sent") {
    if (result?.task === message.text) return markSent();
    return evaluate(message.text, message, true).then(markSent).catch(() => {});
  }
  if (!message.text && !message.attachments.length) {
    if (result?.sent || message.kind === "open" && result) return;
    seq++;
    result = null;
    shownByTab.delete(tab?.id);
    return render();
  }
  await evaluate(message.text, message).catch(() => {});
}

function markSent() {
  if (!result) return;
  result.sent = true;
  remember();
  drawCard();
}

// Asked about later (the banner), once the next question starts. Only the model, site and task type are kept.
function remember() {
  const pick = result.response.recommendation;
  chrome.storage.local.set({lastRecommendation:{at:Date.now(), card:result.card, label:shown(pick), model:modelId(pick),
    host:pick.kind === "api" ? null : pick.host, category:result.response.category, entry_id:pick.entry_id,
    feedback_id:result.response.feedback_id ?? null}});
}

get("ask").onclick = async () => {
  const task = get("task").value.trim();
  get("task-error").hidden = Boolean(task);
  get("ask-error").hidden = true;
  if (!task) return get("task").focus();
  get("ask").disabled = true;
  get("ask").textContent = msg("recommending");
  try {
    await evaluate(task);
    if (result) remember();
  } catch (error) {
    get("ask-error").textContent = error.message;
    get("ask-error").hidden = false;
  } finally {
    get("ask").disabled = false;
    get("ask").textContent = msg("recommend");
  }
};

// ------------------------------------------------------------------ the card
// U17: a plan whose exact model is not established is named as the plan; the site has the final word. The plan
// name follows the message file Chrome picked (planLanguage), which can differ from getUILanguage().
const shown = pick => pick.model_on_page
  ? msg("modelOnPage", optimizerSharedData.subscriptions[pick.plan]?.name[msg("planLanguage")] || pick.site)
  : pick.label;
// The catalog model ID a rating is kept under: Claude rows name a family, which stands for one model of the plan.
const modelId = pick => pick.model || (pick.family && optimizerSharedData.subscriptions[pick.plan]?.models
  .find(mapping => mapping.quote.includes(pick.family))?.model) || null;

// First line: does the model open on the page suit this question? Quiet when it does, prominent when not.
function verdict(pick, response, current) {
  const here = chatHost() && pick.host === chatHost();
  if (here && ["same", "fits"].includes(response.vs_current))
    return [msg("fitsNow", names[current] || current || shown(pick)), "quiet"];
  if (chatHost() && pick.host !== chatHost()) return [msg("goTo", shown(pick), pick.site), "loud"];
  if (here && response.vs_current === "switch") return [msg("switchTo", shown(pick)), "loud"];
  return [msg("useModel", shown(pick)), ""];
}

function reasonLine(pick, response) {
  if (pick.kind === "api") return msg("draftApiRange", pick.cost.toFixed(4), pick.cost_upper.toFixed(4));
  if (pick.tier) return msg(pick.tier === "lighter" ? "tierLighter" : "tierSpared");
  if (pick.elsewhere) return msg(pick.elsewhere === "web" ? "whyWeb" : "whyBetter", pick.site);
  if (["same", "fits"].includes(response.vs_current)) return msg("whyFits");
  if (response.vs_current === "switch") return msg("whyStronger");
  return msg(pick.kind === "free" ? "entryFree" : "entrySubscription");
}

// What the suggestion rests on: the person's own ratings and public benchmarks (research data).
function basisLine(pick, response) {
  if (pick.kind === "api")
    return msg(response.evidence_status === "out_of_distribution" || pick.confidence === "low" ? "evidenceLow" : "basisApi");
  if (pick.ratings > 0) return msg("basisMine", pick.ratings);
  return msg(pick.prior !== null && pick.prior !== undefined ? "basisPublic" : "basisPlan");
}

function show(next) {
  const same = result && result.tab === next.tab && result.task === next.task;
  result = {...next, host:tab?.host, sent:next.sent || same && result.sent, card:same ? result.card : `${Date.now()}-${seq}`};
  shownByTab.set(next.tab, result);
  drawCard();
}

function drawCard() {
  const {task, response, sent, current} = result;
  const pick = response.recommendation;
  setText("question-label", msg(sent ? "questionSent" : "yourQuestion"));
  setText("question", task.length > 120 ? task.slice(0, 120) + "…" : task || msg("attachmentsOnly"));
  const [line, tone] = verdict(pick, response, current);
  setText("verdict", line);
  get("verdict").className = "verdict " + tone;
  setText("reason", reasonLine(pick, response));
  // Only when the page showed which model is open: a page without a model menu (ChatGPT signed out) has none to use.
  const switchHere = chatHost() && pick.host === chatHost() && !["same", "fits"].includes(response.vs_current)
    && !pick.model_on_page && Boolean(current);
  get("how").hidden = !switchHere;
  setText("how", switchHere ? msg("switchHere", shown(pick)) : "");
  get("tool-unverified").hidden = !pick.tools_unverified?.length;   // U12
  const gone = (response.quota_blocked || []).filter(item => item.source === "page").map(item => item.model);   // U19
  get("quota-page").hidden = !gone.length;
  setText("quota-page", gone.length ? msg("draftQuotaPage", gone.map(model => names[model] || model).join("、")) : "");
  setText("basis", basisLine(pick, response));
  const away = pick.destination && new URL(pick.destination).hostname !== tab?.host;
  get("open-site").hidden = !away || !task;
  setText("open-site", msg("openWith", pick.site));
  document.body.dataset.drawnAt = String(Date.now());   // when the card last changed (the speed check reads it)
  render();
}

get("open-site").onclick = async () => {
  if (get("manual").hidden) {
    try {
      await navigator.clipboard.writeText(result.task);
    } catch {
      get("manual").value = result.task;
      get("manual").hidden = false;
      get("manual").select();
      get("copy-status").textContent = msg("copyFailed");
      return;   // the next click opens the site
    }
  }
  chrome.tabs.create({url:result.response.recommendation.destination});
};
get("again").onclick = async () => {
  result = null;
  manual = true;
  await render();
  get("task").focus();
};
get("allow-site").onclick = () => optimizerPageWatch.allow();

// ------------------------------------------------------------------ "was it good?" (the person's own data)
function feedbackBanner(state) {
  const last = state.lastRecommendation;
  const asking = last && last.card !== result?.card;
  get("feedback").hidden = !asking && get("feedback-question").textContent !== msg("thanks");
  if (asking) {
    get("feedback-question").textContent = msg("feedbackAsk", last.label);
    for (const id of ["rate-good", "rate-bad"]) get(id).hidden = false;
  }
}

async function rate(good) {
  const {lastRecommendation:last, token} = await stored();
  await chrome.storage.local.remove("lastRecommendation");
  if (!last) return;
  if (last.host && last.category)
    await chrome.runtime.sendMessage({type:"rate", rating:{day:routes.localDay(),
      host:last.host, model:last.model, category:last.category, good}});
  if (token && last.feedback_id)
    await call("entry-feedback", {identifier:last.feedback_id, entry_id:last.entry_id, value:good ? "good" : "poor"}).catch(() => {});
  else if (token && !last.host && last.model)
    await call("feedback", {model:last.model, category:last.category, rating:good ? "Good" : "Poor"}).catch(() => {});
  get("feedback").hidden = false;
  get("feedback-question").textContent = msg("thanks");
  for (const id of ["rate-good", "rate-bad"]) get(id).hidden = true;
}
get("rate-good").onclick = () => rate(true);
get("rate-bad").onclick = () => rate(false);

get("copy-update").onclick = async () => {
  try {
    await navigator.clipboard.writeText(get("update-command").textContent);
    get("copy-update").textContent = msg("copiedCommand");
  } catch {
    getSelection().selectAllChildren(get("update-command"));  // the person copies it with Ctrl+C
  }
};

// ------------------------------------------------------------------ advanced
get("save-port").onclick = async () => {
  const port = Number(get("port").value);
  if (Number.isInteger(port) && port >= 1024 && port <= 65535) await chrome.storage.local.set({port});
};
for (const box of document.querySelectorAll("[data-host]")) {
  box.addEventListener("change", async () => {
    const host = box.dataset.host;
    if (box.checked && !await chrome.permissions.request({origins:["https://" + host + "/*"]})) {
      box.checked = false;
      return;
    }
    await chrome.runtime.sendMessage({type:"configure", host, enabled:box.checked});
  });
}
get("sync").onclick = () => chrome.runtime.sendMessage({type:"sync"});
get("disconnect").onclick = () => chrome.runtime.sendMessage({type:"disconnect"});

// ------------------------------------------------------------------ start
// `run.py update` rewrites this folder in place. If the files on disk are a newer version than the one
// running, reload: Chrome keeps chrome.storage (the connection), so nothing is reinstalled or paired again.
async function reloadIfUpdated() {
  try {
    const onDisk = await (await fetch(chrome.runtime.getURL("manifest.json"), {cache:"no-store"})).json();
    if (onDisk.version && onDisk.version !== chrome.runtime.getManifest().version) {
      chrome.runtime.reload();
      return true;
    }
  } catch {
    // a half-written manifest during an update: try again next time
  }
  return false;
}

chrome.storage.onChanged.addListener(() => render());
(async () => {
  if (await reloadIfUpdated()) return;
  await optimizerPageWatch.start({
    onPage,
    onSite(state, active) {   // another tab or site: its own last suggestion, or what to do there
      const moved = active?.id !== tab?.id || active?.host !== tab?.host;
      [site, tab] = [state, active];
      if (moved) {
        seq++;
        manual = false;
        const kept = shownByTab.get(active?.id);
        result = kept?.host === active?.host ? kept : null;
      }
      if (result) drawCard();
      else render();
    },
  });
})();

chrome.runtime.sendMessage({type:"settings"}).catch(() => {});
