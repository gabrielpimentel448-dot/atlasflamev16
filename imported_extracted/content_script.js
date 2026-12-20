const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "CODE", "PRE", "NOSCRIPT", "TEXTAREA", "INPUT", "SVG"]);
const TRANSLATED_ATTR = "data-os-ai-translated";
let activeObserver = null;

function translateViaBackground(text) {
  return new Promise((resolve, reject) => {
    chrome.runtime.sendMessage({ action: "call_local_translator", text }, (resp) => {
      if (chrome.runtime.lastError) return reject(new Error(chrome.runtime.lastError.message));
      if (!resp || !resp.ok) return reject(new Error(resp ? resp.error : "Sem resposta do serviço"));
      resolve(resp.translatedText);
    });
  });
}

function collectTranslatableBlocks(root = document.body) {
  const candidates = root.querySelectorAll("p, h1, h2, h3, h4, li, blockquote, figcaption, td, th");
  return Array.from(candidates).filter((el) => {
    if (SKIP_TAGS.has(el.tagName)) return false;
    if (el.getAttribute(TRANSLATED_ATTR) === "1") return false;
    const txt = (el.innerText || "").trim();
    return txt.length >= 6 && txt.length <= 1800;
  });
}

async function translatePage(bilingual = true) {
  const blocks = collectTranslatableBlocks();
  for (const el of blocks) {
    el.setAttribute(TRANSLATED_ATTR, "1");
    const original = el.innerText.trim();
    try {
      const translated = await translateViaBackground(original);
      if (bilingual) {
        const span = document.createElement("div");
        span.className = "os-ai-bilingual-block";
        span.style.cssText =
          "margin-top:4px;padding:4px 8px;border-left:3px solid #38bdf8;background:rgba(56,189,248,0.1);font-size:0.95em;";
        span.textContent = translated;
        el.appendChild(span);
      } else {
        el.setAttribute("data-os-ai-original", original);
        el.textContent = translated;
      }
    } catch (err) {
      console.warn("[OS-AI-Translator] Falha ao traduzir bloco:", err.message);
    }
  }
}

function undoTranslations() {
  if (activeObserver) {
    activeObserver.disconnect();
    activeObserver = null;
  }
  document.querySelectorAll(".os-ai-bilingual-block").forEach((n) => n.remove());
  document.querySelectorAll(`[${TRANSLATED_ATTR}="1"]`).forEach((el) => {
    const orig = el.getAttribute("data-os-ai-original");
    if (orig !== null) {
      el.textContent = orig;
      el.removeAttribute("data-os-ai-original");
    }
    el.removeAttribute(TRANSLATED_ATTR);
  });
}

function showFloatingToast(text) {
  const existing = document.getElementById("os-ai-toast");
  if (existing) existing.remove();
  const box = document.createElement("div");
  box.id = "os-ai-toast";
  box.style.cssText =
    "position:fixed;bottom:20px;right:20px;max-width:420px;z-index:2147483647;background:#0f172a;color:#f8fafc;border:1px solid #38bdf8;border-radius:10px;padding:12px 14px;box-shadow:0 8px 24px rgba(0,0,0,0.45);font:14px/1.45 system-ui,sans-serif;";
  box.textContent = text;
  box.onclick = () => box.remove();
  document.body.appendChild(box);
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.action === "translate_page") {
    translatePage(Boolean(msg.bilingual)).then(() => {
      if (msg.watchDynamic && !activeObserver) {
        activeObserver = new MutationObserver(() => translatePage(Boolean(msg.bilingual)));
        activeObserver.observe(document.body, { childList: true, subtree: true });
      }
      sendResponse({ ok: true });
    });
    return true;
  }
  if (msg.action === "undo_page") {
    undoTranslations();
    sendResponse({ ok: true });
  }
  if (msg.action === "translate_selection") {
    translateViaBackground(msg.text)
      .then((res) => showFloatingToast(res))
      .catch((err) => showFloatingToast("Erro na tradução local: " + err.message));
  }
});
