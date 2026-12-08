const hosts = ["chatgpt.com", "claude.ai", "gemini.google.com"];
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

// Registered content scripts survive extension updates with their old file list. Re-register every enabled site
// so an update that adds files (e.g. shared_data.js, classify.js) takes effect without re-granting permission.
// Runs on install/update and on "Retry sync".
async function refreshRegistrations() {
  const {enabled} = await chrome.storage.local.get("enabled");
  for (const host of hosts) if (enabled?.[host]) await configure(host, true);
}
chrome.runtime.onInstalled.addListener(() => sequential(refreshRegistrations));
chrome.alarms.create("optimizer-sync", {periodInMinutes: 1});
chrome.alarms.onAlarm.addListener(() => sequential(flush));
chrome.runtime.onMessage.addListener((message, sender, respond) => {
  const senderHost = sender.url && new URL(sender.url).hostname;
  const localPopup = sender.url === chrome.runtime.getURL("popup.html");
  const action = async () => {
    if (localPopup && message.type === "configure") return configure(message.host, message.enabled);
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
  sequential(action).then(respond, () => respond(false));
  return true;
});
