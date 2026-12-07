const get = id => document.getElementById(id);
const status = get("status");
get("extension-id").textContent = chrome.runtime.id;

async function refresh() {
  const state = await chrome.storage.local.get(["enabled","queue","lastStatus","port","token"]);
  get("port").value = state.port || 8515;
  get("token").placeholder = state.token ? "Pairing saved" : "";
  for (const checkbox of document.querySelectorAll("[data-host]"))
    checkbox.checked = Boolean(state.enabled?.[checkbox.dataset.host]);
  status.textContent = (state.lastStatus || "No data sent") + " · " + (state.queue?.length ?? 0) + " queued";
}

for (const checkbox of document.querySelectorAll("[data-host]")) {
  checkbox.addEventListener("change", async () => {
    const host = checkbox.dataset.host;
    const enabled = checkbox.checked;
    if (enabled && !await chrome.permissions.request({origins:["https://" + host + "/*"]})) {
      checkbox.checked = false;
      return;
    }
    await chrome.runtime.sendMessage({type:"configure",host,enabled});
    await refresh();
  });
}

get("pair").onclick = async () => {
  const token = get("token").value.trim();
  const port = Number(get("port").value);
  if (!token || !Number.isInteger(port) || port < 1024 || port > 65535) {
    status.textContent = "Enter a pairing code and a valid local port.";
    return;
  }
  await chrome.storage.local.set({token,port});
  get("token").value = "";
  await chrome.runtime.sendMessage({type:"sync"});
  await refresh();
};
get("sync").onclick = async () => {
  await chrome.runtime.sendMessage({type:"sync"});
  await refresh();
};
get("clear").onclick = async () => {
  await chrome.runtime.sendMessage({type:"clear"});
  await refresh();
};
refresh();
