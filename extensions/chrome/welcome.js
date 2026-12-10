// Welcome page (W1, W2): one click turns suggestions on for every supported site; three questions say what the
// person can use. Answers stay in chrome.storage.local.
const msg = (key, values) => chrome.i18n.getMessage(key, values);
const language = chrome.i18n.getUILanguage().startsWith("zh") ? "zh" : "en";
const access = globalThis.optimizerAccess;
document.documentElement.lang = chrome.i18n.getUILanguage();
for (const node of document.querySelectorAll("[data-i18n]")) node.textContent = msg(node.dataset.i18n);

function option(parent, type, name, value, label, checked) {
  const wrap = document.createElement("label");
  wrap.className = "check";
  const input = Object.assign(document.createElement("input"), {type, name, value, checked});
  wrap.append(input, document.createTextNode(label));
  parent.append(wrap);
}

function picked(name) {
  return [...document.querySelectorAll(`input[name="${name}"]:checked`)].map(input => input.value);
}

async function save() {
  const answers = {subscriptions:picked("subscriptions"), free_entries:picked("free"), spend:picked("spend")[0]};
  const ok = await chrome.runtime.sendMessage({type:"save-access", answers}).catch(() => false);
  document.getElementById("access-status").textContent = msg(ok ? "accessSaved" : "accessFailed");
}

async function render() {
  const {accessAnswers} = await chrome.storage.local.get("accessAnswers");
  const answers = access.clean(accessAnswers);
  for (const plan of access.paid)
    option(document.getElementById("subscriptions"), "checkbox", "subscriptions", plan, access.planName(plan, language),
      answers.subscriptions.includes(plan));
  for (const plan of access.free)
    option(document.getElementById("free"), "checkbox", "free", plan, access.planName(plan, language),
      answers.free_entries.includes(plan));
  for (const value of access.SPEND)
    option(document.getElementById("spend"), "radio", "spend", value, msg("spend_" + value), answers.spend === value);
  document.getElementById("access").addEventListener("change", save);
}

document.getElementById("enable").addEventListener("click", async () => {
  const origins = Object.keys(globalThis.optimizerDraftSites).map(host => `https://${host}/*`);
  const status = document.getElementById("enable-status");
  // Must run inside the click: Chrome only shows the permission prompt for a user gesture.
  const granted = await chrome.permissions.request({origins}).catch(() => false);
  if (!granted) {
    status.textContent = msg("welcomeDeclined");
    return;
  }
  const count = await chrome.runtime.sendMessage({type:"enable-all-drafts"}).catch(() => 0);
  status.textContent = msg("welcomeEnabled", [String(count)]);
});

render();
