(() => {
  const adapters = {
    "chatgpt.com": {
      provider: "ChatGPT",
      user: '[data-message-author-role="user"]',
      reply: '[data-message-author-role="assistant"]',
      busy: 'button[data-testid="stop-button"]',
      model: '[data-testid="model-switcher-dropdown-button"]'
    },
    "claude.ai": {
      provider: "Claude",
      user: '[data-testid="user-message"]',
      reply: '[data-is-streaming="false"] .standard-markdown',
      busy: '[data-is-streaming="true"]'
    },
    "gemini.google.com": {
      provider: "Gemini",
      user: "user-query",
      reply: "model-response .markdown",
      busy: 'button[aria-label*="Stop response"]'
    }
  };
  globalThis.optimizerAdapters = adapters;
})();
