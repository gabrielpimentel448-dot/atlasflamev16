const DEFAULT_CFG = {
  endpoint: "http://localhost:8080/translate",
  engine: "argos",
  source: "en",
  target: "pt",
  bilingual: true,
};

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "os-ai-translate-selection",
    title: "Traduzir seleção com IA Open-Source Local",
    contexts: ["selection"],
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "os-ai-translate-selection" && tab && tab.id) {
    chrome.tabs.sendMessage(tab.id, { action: "translate_selection", text: info.selectionText });
  }
});

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.action === "call_local_translator") {
    chrome.storage.local.get(DEFAULT_CFG, async (cfg) => {
      try {
        const res = await fetch(cfg.endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            q: msg.text,
            source: cfg.source,
            target: cfg.target,
            engine: cfg.engine,
            format: "text",
          }),
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        sendResponse({ ok: true, translatedText: data.translatedText });
      } catch (err) {
        sendResponse({ ok: false, error: err.message });
      }
    });
    return true;
  }
});
