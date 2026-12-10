// Where each chat site keeps its input box, model name and attachment cards (read by page_read.js when the
// person opens the popup). A box that cannot be found means the person types the question in the popup.
globalThis.optimizerDraftSites = {
  "chatgpt.com": {
    composer:'#prompt-textarea, textarea[name="prompt"]', model:'[data-testid="model-switcher-dropdown-button"]',
    attachments:'[data-testid="composer-attachment"], [data-testid="attachment-preview"]'
  },
  "claude.ai": {
    composer:'[data-testid="chat-input"] [contenteditable="true"], div.ProseMirror[contenteditable="true"]',
    model:'[data-testid="model-selector-dropdown"]',
    attachments:'[data-testid="composer-attachment"], [data-testid="file-thumbnail"]'
  },
  "gemini.google.com": {
    composer:'rich-textarea [contenteditable="true"]',
    model:'[data-test-id="bard-mode-menu-button"]',
    attachments:'file-preview, [data-test-id="attachment-preview"]'
  },
  "chat.deepseek.com": {composer:'textarea', attachments:'[data-testid="attachment-preview"]'},
  "chat.qwen.ai": {composer:'textarea, [contenteditable="true"][role="textbox"]', attachments:'[data-testid="attachment-preview"]'},
  "www.kimi.com": {composer:'[contenteditable="true"][role="textbox"], textarea', attachments:'[data-testid="attachment-preview"]'},
  "grok.com": {composer:'textarea, [contenteditable="true"][role="textbox"]', attachments:'[data-testid="attachment-preview"]'},
  "chat.mistral.ai": {composer:'textarea, [contenteditable="true"][role="textbox"], div.ProseMirror[contenteditable="true"]', attachments:'[data-testid="attachment-preview"]'}
};

// The model open on the page (page_read.js): a catalog model ID, a Claude family name, or null.
globalThis.optimizerPageModel = {
  current(host) {
    const selector = globalThis.optimizerDraftSites[host]?.model;
    const model = selector && document.querySelector(selector)?.textContent?.trim().slice(0, 60);
    if (!model) return null;
    const exact = model.toLowerCase().replace(/\s+/g, "-");
    const found = this.entries(host).find(entry => exact === entry.model);
    if (found?.match === "name") return found.model;
    const family = model.match(/\b(Opus|Sonnet|Haiku|Fable)\b/)?.[0];
    return this.entries(host).some(entry => family && entry.match === "family" && entry.quote.includes(family)) ? family : null;
  },
  // Always a catalog model ID: a family name becomes the model it stands for.
  id(host) {
    const model = this.current(host);
    if (!/^(Opus|Sonnet|Haiku|Fable)$/.test(model || "")) return model;
    return this.entries(host).find(entry => entry.match === "family" && entry.quote.includes(model))?.model ?? null;
  },
  entries(host) {
    const catalog = globalThis.optimizerSharedData;
    return catalog.web_entries.sites[host]?.plans.flatMap(plan => catalog.subscriptions[plan]?.models || []) || [];
  }
};
