// The popup. Clicking the icon on a chat site reads the question typed in its input box (activeTab, only at that
// moment) and says which model suits it; nothing ever pops up on the page itself. Elsewhere, or with an empty box,
// the person types the question here. Works without the app (the same rules run here); connected, the app's
// saved plans and every rating are used. All text comes from _locales, so the language follows the browser.
const get = id => document.getElementById(id);
const msg = (key, ...values) => chrome.i18n.getMessage(key, values.map(String)) || key;
const openedAt = Date.now();

document.documentElement.lang = chrome.i18n.getUILanguage();
for (const node of document.querySelectorAll("[data-i18n]")) node.textContent = msg(node.dataset.i18n);
for (const node of document.querySelectorAll("[data-i18n-placeholder]")) node.placeholder = msg(node.dataset.i18nPlaceholder);

let reachable = null;      // null: not checked yet; true/false after /status
let activeTab = null;
let page = null;           // what page_read.js returned for the open chat page
let result = null;         // the suggestion on screen
let ready = false;         // the page has been read: show a view
let checking = false;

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
const tabHost = () => { try { return new URL(activeTab?.url || "").hostname; } catch { return null; } };
const chatHost = () => Object.hasOwn(globalThis.optimizerDraftSites, tabHost()) ? tabHost() : null;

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

async function render() {
  const state = await stored();
  get("open-app").href = appUrl(state);
  const catalog = state.entrySnapshot?.api_catalog || globalThis.optimizerSharedData.api_catalog;
  get("settings-source").textContent = state.entrySnapshot && state.entrySyncedAt
    ? msg("settingsSource", globalThis.optimizerEntryRoutes.localDay(new Date(state.entrySyncedAt))) : msg("settingsNotSynced");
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
  get("view-b").hidden = !ready || Boolean(result);
  get("view-c").hidden = !ready || !result;
  get("ask-hint").hidden = !page || Boolean(page.text);
}

// ------------------------------------------------------------------ connecting (optional)
get("connect").onclick = async () => {
  await chrome.storage.local.set({pairState:"searching"});
  await chrome.runtime.sendMessage({type:"pair"});
};
get("cancel").onclick = () => chrome.storage.local.set({pairState:null, requestId:null});

// ------------------------------------------------------------------ the question
async function readPage() {
  if (!chatHost() || !activeTab?.id) return null;
  try {
    const frames = await chrome.scripting.executeScript({target:{tabId:activeTab.id},
      files:["shared_data.js", "draft_sites.js", "page_read.js"]});
    return frames.at(-1)?.result ?? null;
  } catch {
    return null;   // a page Chrome does not let extensions read: the person types the question instead
  }
}

async function recommend(task) {
  const state = await stored();
  const hits = Object.keys(state.limitHits || {}).filter(model => state.limitHits[model] > Date.now());   // U19
  const payload = {task, limit_hits:hits, ...(chatHost() ? {host:chatHost()} : {}),
    ...(page?.current_model ? {current_model:page.current_model} : {}),
    ...(page?.text === task && page.attachments.length ? {attachments:page.attachments} : {})};
  // The rules here answer at once (with the ratings kept in this browser); the app's answer replaces it.
  const offline = globalThis.optimizerEntryRoutes.route(payload, {...state.entrySnapshot, ratings:state.myRatings || []});
  if (offline.recommendation) showResult(task, offline);
  if (state.token) {
    const local = await call("entry-recommend", payload).catch(() => null);
    if (local?.recommendation) return showResult(task, local);
  }
  if (!offline.recommendation) throw new Error(msg("entry_" + offline.reason_code));
}

get("ask").onclick = async () => {
  const task = get("task").value.trim();
  get("task-error").hidden = Boolean(task);
  get("ask-error").hidden = true;
  if (!task) return get("task").focus();
  get("ask").disabled = true;
  get("ask").textContent = msg("recommending");
  try {
    await recommend(task);
  } catch (error) {
    get("ask-error").textContent = error.message;
    get("ask-error").hidden = false;
  } finally {
    get("ask").disabled = false;
    get("ask").textContent = msg("recommend");
    await render();
  }
};

// ------------------------------------------------------------------ the suggestion
// U17: a plan whose exact model is not established is named as the plan; the site has the final word. The plan
// name follows the message file Chrome picked (planLanguage), which can differ from getUILanguage().
const shown = pick => pick.model_on_page
  ? msg("modelOnPage", optimizerSharedData.subscriptions[pick.plan]?.name[msg("planLanguage")] || pick.site)
  : pick.label;
// The catalog model ID a rating is kept under: Claude rows name a family, which stands for one model of the plan.
const modelId = pick => pick.model || (pick.family && optimizerSharedData.subscriptions[pick.plan]?.models
  .find(mapping => mapping.quote.includes(pick.family))?.model) || null;

function reasonLine(pick, response) {
  if (pick.kind === "api") return msg("draftApiRange", pick.cost.toFixed(4), pick.cost_upper.toFixed(4));
  if (pick.model_on_page || !chatHost()) return msg(pick.kind === "free" ? "entryFree" : "entrySubscription");
  if (pick.host !== chatHost()) return msg("goElsewhere", pick.site);
  return ["same", "fits"].includes(response.vs_current) ? msg("keepCurrent") : msg("switchHere", shown(pick));
}

// What the suggestion rests on: the person's own ratings and public benchmarks (research data).
function basisLine(pick, response) {
  if (pick.kind === "api")
    return msg(response.evidence_status === "out_of_distribution" || pick.confidence === "low" ? "evidenceLow" : "basisApi");
  if (pick.ratings > 0) return msg("basisMine", pick.ratings);
  return msg(pick.prior !== null && pick.prior !== undefined ? "basisPublic" : "basisPlan");
}

function showResult(task, response) {
  const pick = response.recommendation;
  result = {task, pick};
  get("question").textContent = task.length > 90 ? task.slice(0, 90) + "…" : task;
  get("model").textContent = shown(pick);
  get("reason").textContent = reasonLine(pick, response);
  get("why").hidden = !pick.tier;
  get("why").textContent = pick.tier ? msg(pick.tier === "lighter" ? "tierLighter" : "tierSpared") : "";
  get("tool-unverified").hidden = !pick.tools_unverified?.length;   // U12
  const gone = (response.quota_blocked || []).filter(item => item.source === "page").map(item => item.model);   // U19
  const names = Object.fromEntries(optimizerSharedData.api_catalog.models.map(m => [m.model_id, m.display_name]));
  get("quota-page").hidden = !gone.length;
  get("quota-page").textContent = gone.length ? msg("draftQuotaPage", gone.map(model => names[model] || model).join("、")) : "";
  get("basis").textContent = basisLine(pick, response);
  const away = pick.destination && new URL(pick.destination).hostname !== tabHost();
  get("open-site").hidden = !away;
  get("open-site").textContent = msg("openWith", pick.site);
  get("manual").hidden = true;
  get("copy-status").textContent = "";
  // Asked the next time the popup opens, not now. Only the model, site and task type are kept.
  chrome.storage.local.set({lastRecommendation:{at:Date.now(), label:shown(pick), model:modelId(pick),
    host:pick.kind === "api" ? null : pick.host, category:response.category, entry_id:pick.entry_id,
    feedback_id:response.feedback_id ?? null}});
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
  chrome.tabs.create({url:result.pick.destination});
};
get("again").onclick = async () => {
  result = null;
  await render();
  get("task").focus();
};

// ------------------------------------------------------------------ "was it good?" (the person's own data)
function feedbackBanner(state) {
  const last = state.lastRecommendation;
  get("feedback").hidden = !last || last.at >= openedAt;
  if (last && last.at < openedAt) get("feedback-question").textContent = msg("feedbackAsk", last.label);
}

async function rate(good) {
  const {lastRecommendation:last, token} = await stored();
  await chrome.storage.local.remove("lastRecommendation");
  if (!last) return;
  if (last.host && last.category)
    await chrome.runtime.sendMessage({type:"rate", rating:{day:globalThis.optimizerEntryRoutes.localDay(),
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
  [activeTab] = await chrome.tabs.query({active:true, currentWindow:true}).catch(() => [null]);
  page = await readPage();
  if (page?.limit) {   // U19: keep only the model ID and when its allowance comes back
    const {limitHits = {}} = await stored();
    const kept = Object.fromEntries(Object.entries(limitHits).filter(([, until]) => until > Date.now()));
    await chrome.storage.local.set({limitHits:{...kept, [page.limit.model]:page.limit.until}});
  }
  ready = true;
  if (page?.text) await recommend(page.text).catch(error => {
    get("task").value = page.text;
    get("ask-error").textContent = error.message;
    get("ask-error").hidden = false;
  });
  await render();
  if (!result) get("task").focus();
})();

chrome.runtime.sendMessage({type:"settings"}).catch(() => {});
