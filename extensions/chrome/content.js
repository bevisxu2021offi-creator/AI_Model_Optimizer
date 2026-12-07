(() => {
  if (globalThis.optimizerWatcher) return;
  const adapter = globalThis.optimizerAdapters?.[location.hostname];
  if (!adapter) return;
  let pending;
  const seen = new Set();
  const encoder = new TextEncoder();

  async function hash(value) {
    const bytes = await crypto.subtle.digest("SHA-256", encoder.encode(value));
    return Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, "0")).join("");
  }

  function category(text) {
    if (/\b(python|sql|javascript|debug|code)\b|代码|编程/i.test(text)) return "code";
    if (/\b(probability|statistics|equation|math)\b|概率|数学/i.test(text)) return "math";
    if (/\b(research|explain|summarize)\b|解释|研究/i.test(text)) return "knowledge";
    if (/\b(logic|puzzle|deduce)\b|逻辑|推理/i.test(text)) return "reasoning";
    return "general";
  }

  async function collect() {
    const state = await chrome.storage.local.get(["enabled", "token"]);
    if (!state.enabled?.[location.hostname] || !state.token || document.querySelector(adapter.busy)) return;
    const user = [...document.querySelectorAll(adapter.user)].filter(node => node.getClientRects().length).at(-1);
    const reply = [...document.querySelectorAll(adapter.reply)].filter(node => node.getClientRects().length).at(-1);
    if (!user || !reply || !(user.compareDocumentPosition(reply) & Node.DOCUMENT_POSITION_FOLLOWING)) return;
    const input = user.innerText.trim();
    const output = reply.innerText.trim();
    if (!input || !output) return;
    const thread = location.pathname;
    const session = await hash(adapter.provider + thread);
    const elementId = reply.getAttribute("data-message-id") ?? reply.id ?? "";
    const event = await hash([session, elementId, input, output].join("\u0000"));
    if (seen.has(event)) return;
    const label = adapter.model && document.querySelector(adapter.model);
    const inputTokens = Math.ceil(encoder.encode(input).length / 4);
    const outputTokens = Math.ceil(encoder.encode(output).length / 4);
    const accepted = await chrome.runtime.sendMessage({type: "event", payload: {
      provider: adapter.provider, session_id: session, source_event_id: event,
      timestamp: new Date().toISOString(), task_category: category(input),
      input_tokens: inputTokens, output_tokens: outputTokens, total_tokens: inputTokens + outputTokens,
      displayed_model: label?.innerText?.trim().slice(0, 80) || undefined
    }});
    if (accepted) seen.add(event);
  }

  const watcher = new MutationObserver(() => {
    clearTimeout(pending);
    pending = setTimeout(() => collect().catch(() => {}), 2400);
  });
  watcher.observe(document.body, {childList: true, subtree: true, characterData:true, attributes:true,
    attributeFilter: ["data-is-streaming", "data-testid"]});
  globalThis.optimizerWatcher = watcher;
})();
