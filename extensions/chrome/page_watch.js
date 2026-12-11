// Follows the tab the person is looking at while the side panel is open. On a chat site they allowed, it injects
// page_read.js, which reports back through a port; on any other tab, or a site not allowed yet, it says so.
// Messages from tabs other than the active one are ignored. When the side panel closes, this page goes away, the
// ports disconnect and page_read.js removes its listeners: nothing reads the page with the panel closed.
(() => {
  const sites = globalThis.optimizerDraftSites;
  let active = null;          // {id, host}
  let onPage = () => {};      // (message, tab) for each message from the active tab's reader
  let onSite = () => {};      // (state, tab): "offsite", "ask" (needs the site allowed), "reading" or "unreadable"
  const readers = new Map();  // tab id → port
  // Without the "tabs" permission Chrome hides a tab's address until its site is allowed. An unknown tab may be one
  // of these chat sites, so the panel offers to allow them together; once all are allowed, unknown means elsewhere.
  const MAIN = ["chatgpt.com", "claude.ai", "gemini.google.com"];

  const hostOf = url => { try { return new URL(url).hostname; } catch { return null; } };
  const origin = host => "https://" + host + "/*";

  chrome.runtime.onConnect.addListener(port => {
    const tab = port.sender?.tab;
    if (port.name !== "reader" || !tab) return;
    readers.set(tab.id, port);
    port.onDisconnect.addListener(() => readers.get(tab.id) === port && readers.delete(tab.id));
    port.onMessage.addListener(message => {
      if (tab.id === active?.id && message?.host === active.host) onPage(message, active);
    });
  });

  async function follow() {
    const [tab] = await chrome.tabs.query({active:true, currentWindow:true}).catch(() => []);
    const host = hostOf(tab?.url);
    active = tab ? {id:tab.id, host} : null;
    if (tab && !host && !await chrome.permissions.contains({origins:MAIN.map(origin)})) return onSite("ask", active);
    if (!tab || !Object.hasOwn(sites, host)) return onSite("offsite", active);
    if (!await chrome.permissions.contains({origins:[origin(host)]})) return onSite("ask", active);
    const reader = readers.get(tab.id);
    if (reader) {
      reader.postMessage("read");
      return onSite("reading", active);
    }
    try {
      await chrome.scripting.executeScript({target:{tabId:tab.id}, files:["shared_data.js", "draft_sites.js", "page_read.js"]});
      onSite("reading", active);
    } catch {
      onSite("unreadable", active);   // a page Chrome keeps extensions out of, or one still loading
    }
  }

  // Each chat site is allowed once; Chrome shows its own prompt. Must run from a click in the panel.
  async function allow() {
    const hosts = active?.host ? [active.host] : MAIN;
    if (!active || !await chrome.permissions.request({origins:hosts.map(origin)})) return false;
    await follow();
    return true;
  }

  chrome.tabs.onActivated.addListener(() => follow());
  chrome.tabs.onUpdated.addListener((tabId, change) => {
    if (tabId === active?.id && (change.url || change.status === "complete")) follow();
  });
  chrome.windows?.onFocusChanged.addListener(() => follow());

  globalThis.optimizerPageWatch = {
    start(handlers) {
      ({onPage, onSite} = handlers);
      return follow();
    },
    allow,
    active:() => active,
  };
})();
