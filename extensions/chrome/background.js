const hosts = ["chatgpt.com", "claude.ai", "gemini.google.com"];
// Clicking the icon opens the side panel (Chrome 114+), which stays open across tabs and sites.
chrome.sidePanel.setPanelBehavior({openPanelOnActionClick:true}).catch(() => {});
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
  if (!enabled) await chrome.permissions.remove({origins:[origin]}).catch(() => false);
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
// side panel may be closed while the app's tab is open, so it does not wait itself). Nothing is copied or pasted.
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

// P7 ② / O12: one rating is the day, the site, the model, the task type and good / not good, given in the side panel
// for its last suggestion. myRatings (at most 500) stays in this browser for suggestions made without the app;
// webRatings waits until the app is connected, then goes to it.
async function rate(rating) {
  const {model, category, good, host, day} = rating || {};
  if (typeof good !== "boolean" || typeof category !== "string" || typeof host !== "string"
      || !/^\d{4}-\d{2}-\d{2}$/.test(day) || !(model === null || typeof model === "string")) return false;
  const kept = {day, host, model, category, good};
  const {myRatings = [], webRatings = []} = await chrome.storage.local.get(["myRatings", "webRatings"]);
  await chrome.storage.local.set({myRatings:[...myRatings, kept].slice(-500), webRatings:[...webRatings, kept].slice(-500)});
  await sendRatings();
  return true;
}

async function sendRatings() {
  const {webRatings = []} = await chrome.storage.local.get("webRatings");
  if (!webRatings.length) return;
  const sent = await authenticated("web-ratings", {ratings:webRatings}).catch(() => null);
  if (!sent?.saved) return;
  const now = (await chrome.storage.local.get("webRatings")).webRatings || [];
  await chrome.storage.local.set({webRatings:now.slice(webRatings.length)});   // keep any rated meanwhile
}

// Up to 0.8.7 a tag could appear on chat pages. Suggestions now live in the extension's own window only: remove the old page
// scripts, the site access they needed (unless usage recording still uses it) and their settings.
async function dropPageTags() {
  const old = (await chrome.scripting.getRegisteredContentScripts()).map(item => item.id).filter(id => id.startsWith("draft-"));
  if (old.length) await chrome.scripting.unregisterContentScripts({ids:old});
  const {draftEnabled = {}, enabled = {}} = await chrome.storage.local.get(["draftEnabled", "enabled"]);
  for (const host of Object.keys(draftEnabled))
    if (!enabled[host]) await chrome.permissions.remove({origins:["https://" + host + "/*"]}).catch(() => false);
  await chrome.storage.local.remove(["draftEnabled", "localEnhancement", "tagFatigue"]);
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
      if (current.token === state.token) await chrome.storage.local.remove(["token", "entrySnapshot"]);
    }
    return response.ok ? await response.json() : null;
  } catch {
    return null;
  }
}

async function refreshSettings() {
  // O8: the app answers with the extension version it ships; the side panel compares it with this one.
  const snapshot = await authenticated("entry-settings", {version:chrome.runtime.getManifest().version});
  const catalog = snapshot?.api_catalog;
  const validCatalog = catalog?.schema === 1 && typeof catalog.ref === "string" &&
    (!catalog.checked_on || /^\d{4}-\d{2}-\d{2}$/.test(catalog.checked_on)) &&
    Array.isArray(catalog.models) && catalog.models.length <= 1000 && catalog.models.every(model =>
      typeof model.model_id === "string" && typeof model.provider === "string" && Array.isArray(model.price_schedule));
  if (snapshot?.access_config?.version === 1 && validCatalog) {
    const {entrySnapshot} = await chrome.storage.local.get("entrySnapshot");
    // The app's saved settings are the only editable copy; the extension keeps a read-only snapshot.
    const update = {entrySyncedAt:new Date().toISOString()};
    if (JSON.stringify(snapshot) !== JSON.stringify(entrySnapshot)) update.entrySnapshot = snapshot;
    await chrome.storage.local.set(update);
  }
  return snapshot;
}

// Registered content scripts survive extension updates with their old file list. Re-register every enabled site
// so an update that adds files takes effect without re-granting permission. Runs on install/update and on "Sync".
async function refreshRegistrations() {
  const {enabled} = await chrome.storage.local.get("enabled");
  for (const host of hosts) if (enabled?.[host]) await configure(host, true);
}
chrome.runtime.onInstalled.addListener(() => sequential(async () => {
  await dropPageTags();
  await refreshRegistrations();
}));
chrome.alarms.create("optimizer-sync", {periodInMinutes: 1});
chrome.alarms.onAlarm.addListener(() => sequential(async () => {
  await flush();
  await sendRatings();
  await refreshSettings();
}));
chrome.runtime.onMessage.addListener((message, sender, respond) => {
  const senderHost = sender.url && new URL(sender.url).hostname;
  const localPopup = sender.url === chrome.runtime.getURL("sidepanel.html");
  const action = async () => {
    if (localPopup && message.type === "rate") return rate(message.rating);
    if (localPopup && message.type === "settings") return refreshSettings();
    if (localPopup && message.type === "configure") return configure(message.host, message.enabled);
    if (localPopup && message.type === "disconnect") {
      await chrome.storage.local.remove(["token", "pairState", "requestId", "entrySnapshot", "entrySyncedAt"]);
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
  if (sender.url === chrome.runtime.getURL("sidepanel.html") && message.type === "pair") {
    pair();  // runs on its own: waiting for "Allow" must not hold up captured events
    respond(true);
    return false;
  }
  sequential(action).then(respond, () => respond(false));
  return true;
});

// Also check when the browser starts, so an update applies even before the side panel is opened.
chrome.runtime.onStartup.addListener(async () => {
  try {
    const onDisk = await (await fetch(chrome.runtime.getURL("manifest.json"), {cache:"no-store"})).json();
    if (onDisk.version && onDisk.version !== chrome.runtime.getManifest().version) chrome.runtime.reload();
  } catch {
    // keep running the current version
  }
});
