// A missing composer disables automatic recommendation until the DOM is recognized again.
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
