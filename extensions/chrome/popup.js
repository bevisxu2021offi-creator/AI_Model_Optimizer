// Popup states (spec 4.6): A not connected · B connected, ask · C the recommendation.
// All text comes from _locales via chrome.i18n, so the language follows the browser.
const get = id => document.getElementById(id);
const msg = (key, ...values) => chrome.i18n.getMessage(key, values.map(String)) || key;
const HOSTS = ["chatgpt.com", "claude.ai", "gemini.google.com"];
const ANSWERS = {fbGood:"Good", fbOkay:"Okay", fbPoor:"Poor", fbUnused:null};

document.documentElement.lang = chrome.i18n.getUILanguage();
for (const node of document.querySelectorAll("[data-i18n]")) node.textContent = msg(node.dataset.i18n);
for (const node of document.querySelectorAll("[data-i18n-placeholder]")) node.placeholder = msg(node.dataset.i18nPlaceholder);

let reachable = null;      // null: not checked yet; true/false after /status
let activeTab = null;
let result = null;         // the current recommendation (state C)
let checking = false;
let offlineManual = false;

async function stored() {
  return chrome.storage.local.get(["token", "port", "appPort", "pairState", "queue", "enabled", "later",
                                   "lastRecommendation", "draftEnabled", "localEnhancement", "entrySnapshot",
                                   "entrySyncedAt", "limitHits"]);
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

function appUrl(state) {
  return "http://127.0.0.1:" + (state.appPort || 8512) + "/";
}

function show(view) {
  for (const name of ["a", "b", "c"]) get("view-" + name).hidden = name !== view;
}

function connectionLine(state) {
  const line = get("connection");
  line.className = "";
  line.replaceChildren();
  const waiting = state.queue?.length ?? 0;
  if (state.token && reachable !== false) {
    if (reachable) {
      line.className = "ok";
      line.textContent = msg("connected");
    }
    return;
  }
  if (reachable === false || state.pairState === "closed") {
    const open = document.createElement("button");
    open.className = "text";
    open.textContent = msg("appClosed");
    open.onclick = () => chrome.tabs.create({url:appUrl(state)});
    line.append(open);
  }
  if (waiting) {
    const pending = document.createElement("span");
    pending.textContent = msg("pending", waiting);
    line.append(document.createElement("br"), pending);
  }
}

async function render() {
  const state = await stored();
  get("open-app").href = appUrl(state);
  const catalog = state.entrySnapshot?.api_catalog || globalThis.optimizerSharedData.api_catalog;
  get("settings-source").textContent = state.entrySnapshot && state.entrySyncedAt
    ? msg("settingsSource", state.entrySyncedAt.slice(0, 10)) : msg("settingsNotSynced");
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
  const draft = draftHost();
  get("draft-site").hidden = !draft;
  get("draft-toggle").textContent = msg(state.draftEnabled?.[draft] ? "draftDisable" : "draftEnable");
  get("enhance-label").hidden = !state.token;
  get("enhance").checked = Boolean(state.localEnhancement);
  get("offline-ask").hidden = Boolean(state.token || offlineManual || result);
  get("advanced").hidden = !state.token;
  if (!state.token && !offlineManual && !result) {
    show("a");
    const notes = {searching:"searching", waiting:"waiting", denied:"denied", expired:"expired"};
    get("a-note").textContent = notes[state.pairState] ? msg(notes[state.pairState]) : "";
    const busy = state.pairState === "searching" || state.pairState === "waiting";
    get("connect").hidden = busy;
    get("cancel").hidden = state.pairState !== "waiting";
    return;
  }
  if (result) {
    show("c");
    return;
  }
  show("b");
  siteBanner(state);
  feedbackBanner(state);
}

// ------------------------------------------------------------------ state A
get("connect").onclick = async () => {
  await chrome.storage.local.set({pairState:"searching"});
  await chrome.runtime.sendMessage({type:"pair"});
};
get("cancel").onclick = () => chrome.storage.local.set({pairState:null, requestId:null});

// ------------------------------------------------------------------ state B
function draftHost() {
  const host = activeTab?.url && new URL(activeTab.url).hostname;
  return Object.hasOwn(globalThis.optimizerDraftSites, host) ? host : null;
}

get("offline-ask").onclick = () => { offlineManual = true; render(); };
get("enhance").onchange = async () => {
  await chrome.storage.local.set({localEnhancement:get("enhance").checked});
};
get("draft-toggle").onclick = async () => {
  const host = draftHost();
  if (!host) return;
  const {draftEnabled} = await stored();
  const enabling = !draftEnabled?.[host];
  if (enabling && !await chrome.permissions.request({origins:["https://" + host + "/*"]})) return;
  if (!await chrome.runtime.sendMessage({type:"configure-draft", host, enabled:enabling})) return;
  if (enabling) {
    try {
      await chrome.scripting.executeScript({target:{tabId:activeTab.id},
        files:["shared_data.js", "classify.js", "entry_routes.js", "draft_sites.js", "draft.js"]});
    } catch {
      await chrome.tabs.reload(activeTab.id);
    }
  }
  await render();
};
function siteHost() {
  try {
    const host = new URL(activeTab?.url || "").hostname;
    return HOSTS.includes(host) ? host : null;
  } catch {
    return null;
  }
}

function siteBanner(state) {
  const host = siteHost();
  get("site-ask").hidden = !host || Boolean(state.enabled?.[host]) || Boolean(state.later?.[host]);
  get("site-recording").hidden = !host || !state.enabled?.[host] || !get("site-reload").hidden;
}

get("site-allow").onclick = async () => {
  const host = siteHost();
  if (!host || !await chrome.permissions.request({origins:["https://" + host + "/*"]})) return;
  await chrome.runtime.sendMessage({type:"configure", host, enabled:true});
  try {   // start recording in the open page now; if the page refuses, ask for a reload
    await chrome.scripting.executeScript({target:{tabId:activeTab.id},
      files:["shared_data.js", "classify.js", "adapters.js", "content.js"]});
  } catch {
    get("site-reload").hidden = false;
  }
  await render();
};
get("site-later").onclick = async () => {
  const {later} = await stored();
  await chrome.storage.local.set({later:{...later, [siteHost()]:true}});
};
get("reload").onclick = async () => {
  await chrome.tabs.reload(activeTab.id);
  get("site-reload").hidden = true;
  await render();
};

function feedbackBanner(state) {
  const last = state.lastRecommendation;
  get("feedback").hidden = !last;
  if (!last) return;
  get("feedback-question").textContent = msg("feedbackAsk", last.label);
  const answers = get("feedback-answers");
  answers.replaceChildren();
  for (const [key, rating] of Object.entries(ANSWERS)) {
    const button = document.createElement("button");
    button.textContent = msg(key);
    button.onclick = async () => {
      await chrome.storage.local.remove("lastRecommendation");
      if (rating || last.feedback_id) {
        try {
          if (last.feedback_id) {
            await call("entry-feedback", {identifier:last.feedback_id, entry_id:last.entry_id, value:(rating || "Unused").toLowerCase()});
          } else if (last.model) await call("feedback", {model:last.model, category:last.category, rating});
        } catch {}
      }
      get("feedback").hidden = true;
      get("ask-error").hidden = false;
      get("ask-error").className = "note";
      get("ask-error").textContent = msg("thanks");
    };
    answers.append(button);
  }
}

get("ask").onclick = async () => {
  const task = get("task").value.trim();
  get("task-error").hidden = Boolean(task);
  get("ask-error").hidden = true;
  get("ask-error").className = "error";
  if (!task) {
    get("task").focus();
    return;
  }
  get("ask").disabled = true;
  get("ask").textContent = msg("recommending");
  try {
    const priority = document.querySelector("[name=priority]:checked").value;
    const state = await stored();
    const hits = Object.keys(state.limitHits || {}).filter(model => state.limitHits[model] > Date.now());   // U19
    const payload = {task, priority, limit_hits:hits, ...(draftHost() ? {host:draftHost()} : {})};
    let response;
    if (state.token) {
      try { response = await call("entry-recommend", payload); } catch {}
    }
    response ||= globalThis.optimizerEntryRoutes.route(payload, state.entrySnapshot);
    if (!response.recommendation) throw new Error(msg("entry_" + response.reason_code));
    showResult(task, response);
  } catch (error) {
    get("ask-error").textContent = error.message;
    get("ask-error").hidden = false;
  } finally {
    get("ask").disabled = false;
    get("ask").textContent = msg("recommend");
    await render();
  }
};

// ------------------------------------------------------------------ state C
// U17: a plan whose exact model is not established is named as the plan; the site has the final word. The plan
// name follows the message file Chrome picked (planLanguage), which can differ from getUILanguage().
const shown = pick => pick.model_on_page
  ? msg("modelOnPage", optimizerSharedData.subscriptions[pick.plan]?.name[msg("planLanguage")] || pick.site)
  : pick.label;

function showResult(task, response) {
  const pick = response.recommendation;
  result = {task, pick};
  get("model").textContent = shown(pick);
  get("reason").textContent = pick.kind === "free" ? msg("entryFree") : pick.kind === "subscription"
    ? msg("entrySubscription") : msg("draftApiRange", pick.cost.toFixed(4), pick.cost_upper.toFixed(4));
  get("relaxed").hidden = !response.relaxed;
  get("tool-unverified").hidden = !pick.tools_unverified?.length;   // U12
  const gone = (response.quota_blocked || []).filter(item => item.source === "page").map(item => item.model);   // U19
  const names = Object.fromEntries(optimizerSharedData.api_catalog.models.map(m => [m.model_id, m.display_name]));
  get("quota-page").hidden = !gone.length;
  get("quota-page").textContent = gone.length ? msg("draftQuotaPage", gone.map(model => names[model] || model).join("、")) : "";
  get("tier-note").hidden = !pick.tier;
  get("tier-note").textContent = pick.tier ? msg(pick.tier === "lighter" ? "draftTierLighter" : "draftTierSpared") : "";
  get("evidence-low").hidden = response.evidence_status !== "out_of_distribution" && pick.confidence !== "low";
  const level = pick.confidence;
  get("confidence").className = "chip " + level;
  get("confidence").textContent = msg("confidence", msg("conf" + level[0].toUpperCase() + level.slice(1)));
  get("open-site").textContent = pick.kind === "api" ? msg("entryApi") : msg("open", pick.site);
  get("open-site").hidden = !pick.destination && pick.kind !== "api";
  get("manual").hidden = true;
  get("copy-status").textContent = "";
  const destination = pick.destination && new URL(pick.destination).hostname;
  const here = activeTab?.url && new URL(activeTab.url).hostname;
  get("on-site").hidden = !destination || destination !== here;
  get("on-site").textContent = msg("onSite", pick.site, pick.label);
  // Asked the next time the popup opens, not now.
  if (response.feedback_id)
    chrome.storage.local.set({lastRecommendation:{entry_id:pick.entry_id, feedback_id:response.feedback_id,
      model:pick.model, label:pick.label, category:response.category}});
}

get("copy-update").onclick = async () => {
  try {
    await navigator.clipboard.writeText(get("update-command").textContent);
    get("copy-update").textContent = msg("copiedCommand");
  } catch {
    getSelection().selectAllChildren(get("update-command"));  // the person copies it with Ctrl+C
  }
};

get("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText(result.task);
    get("copy-status").textContent = msg("copied");
  } catch {
    get("manual").value = result.task;
    get("manual").hidden = false;
    get("manual").select();
    get("copy-status").textContent = msg("copyFailed");
  }
};
get("open-site").onclick = () => chrome.tabs.create({url:result.pick.destination || result.pick.estimate.source});
get("again").onclick = async () => {
  result = null;
  await render();
  get("task").focus();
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
get("reset-quiet").onclick = () => chrome.storage.local.remove("tagFatigue");  // O5: every tag in full again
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
  await render();
  if (!get("view-b").hidden) get("task").focus();
})();

chrome.runtime.sendMessage({type:"settings"}).catch(() => {});
