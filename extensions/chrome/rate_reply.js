// P7 ② / O12: "这次回答好 / 不好" under the latest finished reply, on sites where the draft card is on.
// Kept: the day, the site, the open model, the task type and the score. Never the question or the reply.
(() => {
  const host = location.hostname;
  const adapter = globalThis.optimizerAdapters?.[host];
  if (!adapter || globalThis.optimizerRateLoaded) return;
  globalThis.optimizerRateLoaded = true;
  const msg = key => chrome.i18n.getMessage(key);
  const shown = node => node.getClientRects().length > 0;
  let enabled = false;
  let mount;
  let target;

  function rate(good, user, root) {
    const text = user?.innerText?.slice(0, 6000) || "";
    const category = text ? globalThis.optimizerClassify.classifyRules(text)[0] : "general";
    chrome.runtime.sendMessage({type:"web-rating", payload:{model:globalThis.optimizerPageModel.id(host), category, good}})
      .catch(() => {});
    root.querySelector("p").textContent = msg("rateSaved");
  }

  function place() {
    if (!enabled || !chrome.runtime?.id || document.querySelector(adapter.busy)) return;
    const reply = [...document.querySelectorAll(adapter.reply)].filter(shown).at(-1);
    if (!reply || reply === target && mount?.isConnected) return;
    const user = [...document.querySelectorAll(adapter.user)].filter(shown).at(-1);
    mount?.remove();
    mount = document.createElement("div");
    target = reply;
    const root = mount.attachShadow({mode:"closed"});
    const style = document.createElement("style");
    style.textContent = "p{margin:4px 0;font:12px system-ui;color:#666;display:flex;gap:6px;align-items:center}" +
      "button{font:inherit;border:1px solid #ccc;border-radius:10px;background:none;padding:1px 8px;cursor:pointer}";
    const line = document.createElement("p");
    line.append(msg("rateAsk"));
    for (const [key, good] of [["rateGood", true], ["rateBad", false]]) {
      const button = document.createElement("button");
      button.textContent = msg(key);
      button.addEventListener("click", () => rate(good, user, root));
      line.append(button);
    }
    root.append(style, line);
    reply.after(mount);
  }

  async function refresh() {
    enabled = !!(await chrome.storage.local.get("draftEnabled")).draftEnabled?.[host];
    if (!enabled) mount?.remove();
  }

  refresh().catch(() => {});
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && "draftEnabled" in changes) refresh().catch(() => {});
  });
  setInterval(place, 1500);
})();
