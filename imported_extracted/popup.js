const fields = ["endpoint", "engine", "source", "target", "bilingual", "watchDynamic"];
const msgEl = document.getElementById("msg");

chrome.storage.local.get(
  { endpoint: "http://localhost:8080/translate", engine: "argos", source: "en", target: "pt", bilingual: true, watchDynamic: false },
  (cfg) => {
    fields.forEach((id) => {
      const el = document.getElementById(id);
      if (el.type === "checkbox") el.checked = Boolean(cfg[id]);
      else el.value = cfg[id];
    });
  }
);

function saveConfig() {
  const cfg = {};
  fields.forEach((id) => {
    const el = document.getElementById(id);
    cfg[id] = el.type === "checkbox" ? el.checked : el.value.trim();
  });
  chrome.storage.local.set(cfg);
  return cfg;
}

document.getElementById("translatePageBtn").addEventListener("click", async () => {
  const cfg = saveConfig();
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  msgEl.textContent = "Traduzindo blocos visíveis...";
  chrome.tabs.sendMessage(tab.id, { action: "translate_page", bilingual: cfg.bilingual, watchDynamic: cfg.watchDynamic }, () => {
    msgEl.textContent = "Tradução concluída.";
  });
});

document.getElementById("undoBtn").addEventListener("click", async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  chrome.tabs.sendMessage(tab.id, { action: "undo_page" }, () => {
    msgEl.textContent = "Página restaurada ao original.";
  });
});
