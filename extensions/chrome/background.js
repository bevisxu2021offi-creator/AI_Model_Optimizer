importScripts("draft_sites.js", "shared_data.js", "access_local.js");
const draftHosts = Object.keys(globalThis.optimizerDraftSites);
const hosts = ["chatgpt.com", "claude.ai", "gemini.google.com"];
// The app's bridge port is found automatically: the saved one first, then the usual range. "Advanced" can set it.
const PORTS = [8515, 8516, 8517, 8518, 8519, 8520, 8521, 8522, 8523, 8524];
const PAIR_SECONDS = 300;
let work = Promise.resolve();

function sequential(action) {
  const next = work.catch(() => {}).then(action);
  work = next;
  return next;
}

async function configure(host, enabled) {
  if (!hosts.includes(host)) return false;
  const id = host.split(".")[0];
  const origin = "https://" + host + "/*";
  const state = await chrome.storage.local.get(["enabled", "queue"]);
  const next = {...state.enabled, [host]: enabled};
  if (enabled) {
    if (!await chrome.permissions.contains({origins: [origin]})) return false;
    await chrome.scripting.unregisterContentScripts({ids:[id]}).catch(() => {});
    await chrome.scripting.registerContentScripts([{
      id, matches:[origin], js:["shared_data.js", "classify.js", "adapters.js", "content.js"], runAt:"document_idle"
    }]);
  } else {
    await chrome.scripting.unregisterContentScripts({ids:[id]}).catch(() => {});

  }
  const queue = enabled ? state.queue ?? [] : (state.queue ?? []).filter(event =>
    event.provider !== {"chatgpt.com":"ChatGPT","claude.ai":"Claude","gemini.google.com":"Gemini"}[host]);
  await chrome.storage.local.set({enabled:next, queue});
  if (!enabled) {
    const {draftEnabled} = await chrome.storage.local.get("draftEnabled");
    if (!draftEnabled?.[host]) await chrome.permissions.remove({origins:[origin]}).catch(() => false);
  }
  return true;
}

async function flush() {
  const state = await chrome.storage.local.get(["queue","token","port"]);
  if (!state.token || !state.queue?.length) return;
  const pending = [...state.queue];
  try {
    while (pending.length) {
      const response = await fetch("http://127.0.0.1:" + (state.port || 8515) + "/events", {
        method:"POST", headers: {"Content-Type":"application/json", Authorization:"Bearer " + state.token},
        body:JSON.stringify(pending[0]), signal:AbortSignal.timeout(3500)
      });
      if (response.status === 400 || response.status === 413) {
        pending.shift();
        await chrome.storage.local.set({lastStatus:"A record failed validation."});
        continue;
      }
      if (!response.ok) throw new Error("Pairing or bridge rejected the request");
      pending.shift();
      await chrome.storage.local.set({lastStatus:"Connected"});
    }
  } catch (error) {
    await chrome.storage.local.set({lastStatus:String(error.message)});
  } finally {
    await chrome.storage.local.set({queue:pending});
  }
}

async function hello(port) {
  try {
    const response = await fetch("http://127.0.0.1:" + port + "/hello", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:"{}", signal:AbortSignal.timeout(800)});
    if (!response.ok) return null;
    const body = await response.json();
    return body.app === "AI Optimizer" ? body : null;
  } catch {
    return null;
  }
}

async function discover() {
  const {port} = await chrome.storage.local.get("port");
  for (const candidate of [...new Set([port, ...PORTS].filter(Boolean))]) {
    const found = await hello(candidate);
    if (found) return {...found, port:candidate};
  }
  return null;
}

async function bridge(port, endpoint, body) {
  const response = await fetch("http://127.0.0.1:" + port + "/" + endpoint, {
    method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(body),
    signal:AbortSignal.timeout(3000)});
  if (!response.ok) throw new Error(String(response.status));
  return response.json();
}

// One-click pairing: ask the app, open it so the person can click "Allow", then wait for the token here (the
// popup closes when the app's tab opens, so it cannot wait itself). Nothing is copied or pasted.
async function pair() {
  await chrome.storage.local.set({pairState:"searching"});
  const found = await discover();
  if (!found) {
    await chrome.storage.local.set({pairState:"closed"});
    return;
  }
  const appPort = found.app_port || 8512;
  let requestId;
  try {
    requestId = (await bridge(found.port, "pair-request", {})).request_id;
  } catch {
    await chrome.storage.local.set({pairState:"closed"});
    return;
  }
  await chrome.storage.local.set({port:found.port, appPort, pairState:"waiting", requestId});
  await chrome.tabs.create({url:"http://127.0.0.1:" + appPort + "/"});
  for (let second = 0; second < PAIR_SECONDS; second++) {
    await new Promise(resolve => setTimeout(resolve, 1000));
    const state = await chrome.storage.local.get(["pairState", "requestId"]);
    if (state.pairState !== "waiting" || state.requestId !== requestId) return;  // cancelled or replaced
    let answer;
    try {
      answer = await bridge(found.port, "pair-status", {request_id:requestId});
    } catch {
      continue;
    }
    if (answer.status === "approved") {
      await chrome.storage.local.set({token:answer.token, pairState:null, requestId:null});
      await sequential(flush);
      await refreshSettings();
      return;
    }
    if (answer.status !== "pending") {
      await chrome.storage.local.set({pairState:answer.status === "denied" ? "denied" : "expired", requestId:null});
      return;
    }
  }
  await chrome.storage.local.set({pairState:"expired", requestId:null});
}

// Registered content scripts survive extension updates with their old file list. Re-register every enabled site
// so an update that adds files (e.g. shared_data.js, classify.js) takes effect without re-granting permission.
// Runs on install/update and on "Retry sync".
async function configureDraft(host, enabled) {
  if (!draftHosts.includes(host)) return false;
  const origin = "https://" + host + "/*";
  const id = "draft-" + host.replaceAll(".", "-");
  const files = ["shared_data.js", "classify.js", "entry_routes.js", "draft_sites.js", "file_meta.js", "draft_card.js",
    "draft.js"];
  const {draftEnabled, enabled: usage} = await chrome.storage.local.get(["draftEnabled", "enabled"]);
  if (enabled && !await chrome.permissions.contains({origins:[origin]})) return false;
  await chrome.scripting.unregisterContentScripts({ids:[id]}).catch(() => {});
  if (enabled) await chrome.scripting.registerContentScripts([{id, matches:[origin], js:files, runAt:"document_idle"}]);
  await chrome.storage.local.set({draftEnabled:{...draftEnabled, [host]:enabled}});
  if (!enabled && !usage?.[host]) await chrome.permissions.remove({origins:[origin]}).catch(() => false);
  return true;
}

async function authenticated(endpoint, body) {
  const state = await chrome.storage.local.get(["token", "port"]);
  if (!state.token) return null;
  try {
    const response = await fetch("http://127.0.0.1:" + (state.port || 8515) + "/" + endpoint, {
      method:"POST", headers:{"Content-Type":"application/json", Authorization:"Bearer " + state.token},
      body:JSON.stringify(body), signal:AbortSignal.timeout(4000)
    });
    if (response.status === 403) {
      const current = await chrome.storage.local.get("token");
      if (current.token === state.token) {
        await chrome.storage.local.remove(["token", "appSnapshot", "appChangedAt"]);
        await applyAccess();
      }
    }
    return response.ok ? await response.json() : null;
  } catch {
    return null;
  }
}

async function refreshSettings() {
  const snapshot = await authenticated("entry-settings", {});
  const catalog = snapshot?.api_catalog;
  const validCatalog = catalog?.schema === 1 && typeof catalog.ref === "string" &&
    (!catalog.checked_on || /^\d{4}-\d{2}-\d{2}$/.test(catalog.checked_on)) &&
    Array.isArray(catalog.models) && catalog.models.length <= 1000 && catalog.models.every(model =>
      typeof model.model_id === "string" && typeof model.provider === "string" && Array.isArray(model.price_schedule));
  if (snapshot?.access_config?.version === 1 && validCatalog) {
    const {appSnapshot, accessAnswers} = await chrome.storage.local.get(["appSnapshot", "accessAnswers"]);
    const now = new Date().toISOString();
    const update = {entrySyncedAt:now};
    if (JSON.stringify(snapshot) !== JSON.stringify(appSnapshot)) {
      update.appSnapshot = snapshot;
      // First sight of the app: its change time is unknown, so answers already given here stay in use.
      update.appChangedAt = appSnapshot || !accessAnswers ? now : "";
    }
    await chrome.storage.local.set(update);
    await applyAccess();
  }
  return snapshot;
}

// entrySnapshot is what the router reads: the most recently changed of the welcome answers and the app's settings.
async function applyAccess() {
  const state = await chrome.storage.local.get(["accessAnswers", "appSnapshot", "appChangedAt", "entrySnapshot"]);
  const chosen = globalThis.optimizerAccess.choose(state);
  if (!chosen) return chrome.storage.local.remove(["entrySnapshot", "entrySource"]);
  if (JSON.stringify(chosen.snapshot) !== JSON.stringify(state.entrySnapshot))
    await chrome.storage.local.set({entrySnapshot:chosen.snapshot});
  await chrome.storage.local.set({entrySource:chosen.source});
}

async function enableAllDrafts() {
  let count = 0;
  for (const host of draftHosts) if (await configureDraft(host, true)) count++;
  return count;
}

async function refreshRegistrations() {
  const {enabled, draftEnabled} = await chrome.storage.local.get(["enabled","draftEnabled"]);
  for (const host of draftHosts) if (draftEnabled?.[host]) await configureDraft(host, true);
  for (const host of hosts) if (enabled?.[host]) await configure(host, true);
}
chrome.runtime.onInstalled.addListener(({reason}) => {
  if (reason === "install") chrome.tabs.create({url:chrome.runtime.getURL("welcome.html")});
  sequential(refreshRegistrations);
});
chrome.alarms.create("optimizer-sync", {periodInMinutes: 1});
chrome.alarms.onAlarm.addListener(() => sequential(async () => {
  await flush();
  await refreshSettings();
}));
chrome.runtime.onMessage.addListener((message, sender, respond) => {
  const senderHost = sender.url && new URL(sender.url).hostname;
  const localPopup = sender.url === chrome.runtime.getURL("popup.html");
  const localPage = localPopup || sender.url?.startsWith(chrome.runtime.getURL("welcome.html"));
  const action = async () => {
    if (localPopup && message.type === "configure-draft") return configureDraft(message.host, message.enabled);
    if (localPage && message.type === "enable-all-drafts") return enableAllDrafts();
    if (localPage && message.type === "save-access") {
      const answers = {...globalThis.optimizerAccess.clean(message.answers), updated_at:new Date().toISOString()};
      await chrome.storage.local.set({accessAnswers:answers});
      await applyAccess();
      return true;
    }
    if (localPopup && message.type === "settings") return refreshSettings();
    if (localPopup && message.type === "configure") return configure(message.host, message.enabled);
    if (localPopup && message.type === "disconnect") {
      await chrome.storage.local.remove(["token", "pairState", "requestId", "appSnapshot", "appChangedAt", "entrySyncedAt"]);
      await applyAccess();
      return true;
    }
    if (localPopup && message.type === "clear") {
      await chrome.storage.local.set({queue:[], lastStatus:"Queue cleared"});
      return true;
    }
    if (localPopup && message.type === "sync") {
      await refreshRegistrations();
      await flush();
      return true;
    }
    if (message.type !== "event" || !hosts.includes(senderHost)) return false;
    const state = await chrome.storage.local.get(["queue","enabled","token"]);
    if (!state.token || !state.enabled?.[senderHost]) return false;
    const queue = state.queue ?? [];
    if (queue.length >= 200) return false;
    if (!queue.some(row => row.source_event_id === message.payload.source_event_id)) {
      queue.push(message.payload);
      await chrome.storage.local.set({queue});
    }
    await flush();
    return true;
  };
  if (sender.url === chrome.runtime.getURL("popup.html") && message.type === "pair") {
    pair();  // runs on its own: waiting for "Allow" must not hold up captured events
    respond(true);
    return false;
  }
  if (draftHosts.includes(senderHost) && ["draft-recommend", "draft-feedback"].includes(message.type)) {
    const draftAction = async () => {
      const {draftEnabled, localEnhancement} = await chrome.storage.local.get(["draftEnabled", "localEnhancement"]);
      if (!draftEnabled?.[senderHost] || !localEnhancement ||
          !await chrome.permissions.contains({origins:["https://" + senderHost + "/*"]})) return null;
      const endpoint = message.type === "draft-recommend" ? "entry-recommend" : "entry-feedback";
      const payload = message.type === "draft-recommend" ? {...message.payload, host:senderHost} : message.payload;
      return authenticated(endpoint, payload);
    };
    draftAction().then(respond, () => respond(null));
    return true;
  }
  sequential(action).then(respond, () => respond(false));
  return true;
});

chrome.permissions.onRemoved.addListener(({origins = []}) => {
  for (const host of draftHosts) {
    if (origins.includes(`https://${host}/*`)) sequential(() => configureDraft(host, false));
  }
});

// Also check when the browser starts, so an update applies even before the popup is opened.
chrome.runtime.onStartup.addListener(async () => {
  try {
    const onDisk = await (await fetch(chrome.runtime.getURL("manifest.json"), {cache:"no-store"})).json();
    if (onDisk.version && onDisk.version !== chrome.runtime.getManifest().version) chrome.runtime.reload();
  } catch {
    // keep running the current version
  }
});
