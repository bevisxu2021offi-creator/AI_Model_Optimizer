document.documentElement.lang = chrome.i18n.getUILanguage();
for (const node of document.querySelectorAll("[data-i18n]")) node.textContent = chrome.i18n.getMessage(node.dataset.i18n);
