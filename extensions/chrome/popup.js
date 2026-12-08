const get = id => document.getElementById(id);
const status = get("status");
get("extension-id").textContent = chrome.runtime.id;

async function request(endpoint, body={}) {
  const {token, port} = await chrome.storage.local.get(["token","port"]);
  if (!token) throw new Error("Pair in Settings to continue.");
  let response;
  try {
    response = await fetch("http://127.0.0.1:" + (port || 8515) + "/" + endpoint, {
      method:"POST", headers:{Authorization:"Bearer " + token,"Content-Type":"application/json"},
      body:JSON.stringify(body), signal:AbortSignal.timeout(5000)
    });
  } catch {
    throw new Error("App not running. Open AI Optimizer to continue.");
  }
  if (response.status === 403) throw new Error("Connection rejected. Check the pairing code in Settings.");
  if (response.status === 404) throw new Error("Open AI Optimizer and pair it in Settings → Connect tools.");
  if (!response.ok) throw new Error("The app could not process this request.");
  return response.json();
}

async function refresh() {
  const state = await chrome.storage.local.get(["enabled","queue","lastStatus","port","appPort","token"]);
  if (document.activeElement !== get("port")) get("port").value = state.port || 8515;
  if (document.activeElement !== get("app-port")) get("app-port").value = state.appPort || 8512;
  get("open-app").href = "http://127.0.0.1:" + (state.appPort || 8512) + "/";
  get("token").placeholder = state.token ? "Pairing saved" : "";
  for (const checkbox of document.querySelectorAll("[data-host]"))
    checkbox.checked = Boolean(state.enabled?.[checkbox.dataset.host]);
  status.textContent = "Connecting…";
  try {
    await request("status");
    status.textContent = Object.values(state.enabled || {}).some(Boolean) ?
      "Connected" : "Connected · no sites authorized";
  } catch (error) {
    status.textContent = error.message;
  }
  status.textContent += " · " + (state.queue?.length ?? 0) + " queued";
}

for (const button of document.querySelectorAll("[data-panel]")) {
  button.onclick = () => {
    for (const candidate of document.querySelectorAll("[data-panel]")) {
      candidate.setAttribute("aria-pressed", String(candidate === button));
      get(candidate.dataset.panel).hidden = candidate !== button;
    }
    if (button.dataset.panel === "usage") showUsage();
  };
}
for (const checkbox of document.querySelectorAll("[data-host]")) {
  checkbox.addEventListener("change", async () => {
    const {host} = checkbox.dataset;
    const enabled = checkbox.checked;
    if (enabled && !await chrome.permissions.request({origins:["https://" + host + "/*"]})) {
      checkbox.checked = false;
      status.textContent = "Site permission required for capture.";
      return;
    }
    await chrome.runtime.sendMessage({type:"configure",host,enabled});
    await refresh();
  });
}

get("pair").onclick = async () => {
  const token = get("token").value.trim();
  const port = Number(get("port").value);
  const appPort = Number(get("app-port").value);
  const valid = value => Number.isInteger(value) && value >= 1024 && value <= 65535;
  if (!token || !valid(port) || !valid(appPort)) {
    status.textContent = "Enter a pairing code and valid local ports.";
    return;
  }
  await chrome.storage.local.set({token,port,appPort});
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
let latestPrompt = "";
let latestFeedback = null;
get("ask").onclick = async () => {
  const answer = get("answer");
  get("provider").hidden = true;
  get("copy").hidden = true;
  get("feedback").hidden = true;
  get("used-model").checked = false;
  latestFeedback = null;
  const task = get("task").value.trim();
  if (!task) {
    answer.textContent = "Enter a task to get a recommendation.";
    return;
  }
  get("ask").disabled = true;
  answer.textContent = "Finding an eligible model…";
  try {
    const response = await request("recommend", {task, priority:get("priority").value});
    const model = response.recommendation;
    if (!model) {
      answer.textContent = response.reason;
      return;
    }
    const title = document.createElement("strong");
    title.textContent = model.label;
    answer.replaceChildren(title,
      document.createTextNode(model.evidence + " · estimated $" + model.cost.toFixed(6)));
    if (model.historical) answer.append(" · historical configuration");
    if (response.evidence_status === "out_of_distribution") {
      const warning = document.createElement("p");
      warning.className = "evidence-warning";
      warning.textContent = "Insufficient evidence: no benchmark prompt is similar to this task, so this uses "
        + "averages for its task type only.";
      answer.append(warning);
    }
    latestPrompt = task;
    get("copy").hidden = false;
    if (!model.historical) {
      latestFeedback = {model:model.model,category:response.category};
      get("feedback").hidden = false;
    }
    if (model.destination) {
      get("provider").href = model.destination;
      get("provider").hidden = false;
    }
  } catch (error) {
    answer.textContent = error.message;
  } finally {
    get("ask").disabled = false;
  }
};
get("save-feedback").onclick = async () => {
  if (!latestFeedback || !get("used-model").checked) {
    status.textContent = "Confirm the exact model you used.";
    return;
  }
  get("save-feedback").disabled = true;
  try {
    await request("feedback", {...latestFeedback, rating:get("rating").value});
    status.textContent = "Result saved.";
    latestFeedback = null;
    get("feedback").hidden = true;
  } catch (error) {
    status.textContent = error.message;
  } finally {
    get("save-feedback").disabled = false;
  }
};
get("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText(latestPrompt);
    status.textContent = "Prompt copied.";
  } catch {
    status.textContent = "Select and copy your prompt from the text area.";
  }
};
async function showUsage() {
  const list = get("usage-values");
  list.textContent = "Loading…";
  try {
    const values = await request("usage");
    list.replaceChildren();
    for (const [label,value] of Object.entries(values)) {
      const name=document.createElement("dt"), displayed=document.createElement("dd");
      name.textContent=label;
      displayed.textContent=value;
      list.append(name,displayed);
    }
  } catch (error) {
    list.textContent = error.message;
  }
}
get("refresh-usage").onclick = showUsage;
refresh();
