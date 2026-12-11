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

// The model open on the page (page_read.js): a catalog model ID, a Claude family name, or null. Sites rename the
// markup of their model menu (ChatGPT dropped data-testid in 2026), so when the site's own selector finds nothing
// the page's menu buttons are read, and a label only has to contain a catalog name ("ChatGPT 6.2 Sol",
// "GPT‑6.2 Sol Thinking"): the longest name that fits wins, so GPT-6.2 Sol is never read as GPT-6 Sol.
globalThis.optimizerPageModel = {
  current(host) {
    const selector = globalThis.optimizerDraftSites[host]?.model;
    const labels = [...(selector ? document.querySelectorAll(selector) : [])];
    if (!labels.length) labels.push(...document.querySelectorAll('button[aria-haspopup="menu"], button[aria-haspopup="listbox"], [role="combobox"]'));
    for (const node of labels.slice(0, 20)) {
      const found = this.match(host, node.textContent?.trim().slice(0, 60) || "");
      if (found) return found;
    }
    return null;
  },
  match(host, label) {
    const words = label.toLowerCase().replace(/[‐-―−]/g, "-").replace(/\s+/g, "-").replace(/\bchatgpt-(?=\d)/g, "gpt-");
    const named = this.entries(host).filter(entry => entry.match === "name" && new RegExp(
      "(^|[^a-z0-9.])" + entry.model.replace(/[.]/g, "\\.") + "(?![a-z0-9.]|-[0-9])").test(words))
      .sort((a, b) => b.model.length - a.model.length)[0];
    if (named) return named.model;
    const family = label.match(/\b(Opus|Sonnet|Haiku|Fable)\b/)?.[0];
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
