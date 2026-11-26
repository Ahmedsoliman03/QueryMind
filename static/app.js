const SESSION_KEY = "QueryMind_session_id";
const VISITOR_KEY = "QueryMind_visitor_id";
const LANG_KEY = "QueryMind_lang";

let visitorId = localStorage.getItem(VISITOR_KEY);
if (!visitorId) {
  visitorId = "v_" + (crypto.randomUUID ? crypto.randomUUID() : Math.random().toString(36).slice(2));
  localStorage.setItem(VISITOR_KEY, visitorId);
}

let sessionId = localStorage.getItem(SESSION_KEY) || null;
let lang = localStorage.getItem(LANG_KEY) || "en";

const langToggleBtn = document.getElementById("langToggleBtn");
const copyCloneBtn = document.getElementById("copyCloneBtn");
const brandTitleEl = document.getElementById("brandTitle");
const brandSubtitleEl = document.getElementById("brandSubtitle");
const quotaCardEl = document.getElementById("quotaCard");
const pdfLeftValEl = document.getElementById("pdfLeftVal");
const qLeftValEl = document.getElementById("qLeftVal");
const modeGroupEl = document.getElementById("modeGroup");
const chatModeEl = document.getElementById("chatMode");
const chatSectorEl = document.getElementById("chatSector");

const uploadForm = document.getElementById("uploadForm");
const uploadSectorModeEl = document.getElementById("uploadSectorMode");
const customSectorInputEl = document.getElementById("customSectorInput");
const pdfFileEl = document.getElementById("pdfFile");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatusEl = document.getElementById("uploadStatus");

const chatMessagesEl = document.getElementById("chatMessages");
const emptyStateEl = document.getElementById("emptyState");
const chatForm = document.getElementById("chatForm");
const chatInputEl = document.getElementById("chatInput");
const sendBtn = document.getElementById("sendBtn");
const newSessionBtn = document.getElementById("newSessionBtn");

const I18N = {
  en: {
    toggle: "Arabic",
    introTitle: "What is QueryMind?",
    introDesc: "QueryMind is an open-source AI assistant microservice for your business. Connect your own PDFs (with automatic sector discovery) or a live read-only SQL database, and get accurate, grounded answers in Arabic or English—ready to plug into any Web or Mobile app.",
    copyClone: "Copy git clone",
    copiedClone: "Clone Copied!",
    setupBtn: "Self-Host & Docs",
    newChat: "New Chat",
    subtitle: "Free Trial Test Mode • 1 PDF • 3 Questions",
    trialTag: "FREE TRIAL MODE",
    quotaTitle: "Your Test Allowance",
    quotaHint: "Upload 1 PDF and ask up to 3 questions. Clone QueryMind for unlimited use.",
    lblPdfLeft: "PDF Uploads Left",
    lblQLeft: "Questions Left",
    cloneCta: "Clone & Self-Host Unlimited",
    uploadTitle: "1. Upload Your PDF",
    uploadHint: "Starts empty. Upload your own PDF to test Auto-Sector Discovery.",
    lblUploadSec: "Sector Assignment",
    optAutoSec: "Auto-Discover Sectors (AI)",
    optCustomSec: "Specify Custom Sector",
    lblPdfFile: "PDF File",
    uploadBtn: "Upload & Index PDF",
    queryTitle: "2. Filter by Sector",
    queryHint: "Sectors appear automatically after uploading your PDF.",
    lblTargetSec: "Target Sector",
    emptyTitle: "Welcome to QueryMind Playground",
    emptyDesc: "Upload a PDF on the left to begin, then ask up to 3 questions to test how QueryMind answers strictly from your document.",
    chatPlaceholder: "Ask a question about your uploaded PDF...",
    sendBtn: "Send",
    thinking: "Thinking...",
    uploading: "Uploading, parsing, and indexing PDF...",
  },
  ar: {
    toggle: "English",
    introTitle: "إيه هو QueryMind؟",
    introDesc: "QueryMind هو مساعد ذكاء اصطناعي مفتوح المصدر لأي بيزنس أو مشروع. ارفع ملفات الـ PDF الخاصة بشركتك (مع تقسيم تلقائي للقطاعات) أو وصّله بقاعدة بياناتك الحية (قراءة فقط)، واحصل على إجابات دقيقة بالعربي أو الإنجليزي جاهزة للربط مع أي موقع ويب أو تطبيق موبايل.",
    copyClone: "نسخ أمر Clone",
    copiedClone: "تم النسخ!",
    setupBtn: "الاستضافة والشرح",
    newChat: "محادثة جديدة",
    subtitle: "وضع التجربة المجانية • ملف PDF واحد • 3 أسئلة",
    trialTag: "وضع التجربة المجانية",
    quotaTitle: "رصيد التجربة الخاص بك",
    quotaHint: "متاح لك رفع ملف PDF واحد وطرح 3 أسئلة عليه. نزّل QueryMind على سيرفرك للاستخدام المفتوح.",
    lblPdfLeft: "ملفات PDF المتبقية",
    lblQLeft: "الأسئلة المتبقية",
    cloneCta: "نزّل المشروع للاستخدام غير المحدود",
    uploadTitle: "1. ارفع ملف الـ PDF",
    uploadHint: "المساحة تبدأ فارغة. ارفع ملفك لتجربة اكتشاف القطاعات تلقائياً.",
    lblUploadSec: "تحديد القطاع",
    optAutoSec: "اكتشاف القطاعات تلقائياً (AI)",
    optCustomSec: "كتابة اسم قطاع محدد",
    lblPdfFile: "ملف الـ PDF",
    uploadBtn: "رفع وفهرسة الملف",
    queryTitle: "2. الفلترة بالقطاع",
    queryHint: "القطاعات بتظهر تلقائياً بعد ما ترفع ملفك.",
    lblTargetSec: "القطاع المستهدف",
    emptyTitle: "أهلاً بك في مساحة تجربة QueryMind",
    emptyDesc: "ارفع ملف PDF من القائمة ثم اسأل لحد 3 أسئلة لتجربة دقة الإجابات من ملفك فقط.",
    chatPlaceholder: "اسأل سؤالاً عن ملف الـ PDF المرفوع...",
    sendBtn: "إرسال",
    thinking: "جاري البحث وتجهيز الإجابة...",
    uploading: "جاري رفع وقراءة وفهرسة الملف...",
  },
};

function apiHeaders(extra = {}) {
  return { "X-Visitor-Id": visitorId, ...extra };
}

function applyLanguage() {
  const t = I18N[lang];
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  langToggleBtn.textContent = t.toggle;
  document.getElementById("introTitle").textContent = t.introTitle;
  document.getElementById("introDesc").textContent = t.introDesc;
  if (copyCloneBtn) copyCloneBtn.textContent = t.copyClone;
  document.getElementById("setupBtn").textContent = t.setupBtn;
  newSessionBtn.textContent = t.newChat;
  brandSubtitleEl.textContent = t.subtitle;
  document.getElementById("trialTag").textContent = t.trialTag;
  document.getElementById("quotaTitle").textContent = t.quotaTitle;
  document.getElementById("quotaHint").textContent = t.quotaHint;
  document.getElementById("lblPdfLeft").textContent = t.lblPdfLeft;
  document.getElementById("lblQLeft").textContent = t.lblQLeft;
  document.getElementById("cloneCta").textContent = t.cloneCta;
  document.getElementById("uploadTitle").textContent = t.uploadTitle;
  document.getElementById("uploadHint").textContent = t.uploadHint;
  document.getElementById("lblUploadSec").textContent = t.lblUploadSec;
  document.getElementById("optAutoSec").textContent = t.optAutoSec;
  document.getElementById("optCustomSec").textContent = t.optCustomSec;
  document.getElementById("lblPdfFile").textContent = t.lblPdfFile;
  uploadBtn.textContent = t.uploadBtn;
  document.getElementById("queryTitle").textContent = t.queryTitle;
  document.getElementById("queryHint").textContent = t.queryHint;
  document.getElementById("lblTargetSec").textContent = t.lblTargetSec;
  document.getElementById("emptyTitle").textContent = t.emptyTitle;
  document.getElementById("emptyDesc").textContent = t.emptyDesc;
  chatInputEl.placeholder = t.chatPlaceholder;
  sendBtn.textContent = t.sendBtn;
}

langToggleBtn.addEventListener("click", () => {
  lang = lang === "en" ? "ar" : "en";
  localStorage.setItem(LANG_KEY, lang);
  applyLanguage();
});

if (copyCloneBtn) {
  copyCloneBtn.addEventListener("click", async () => {
    const repo = copyCloneBtn.getAttribute("data-repo") || "https://github.com/Ahmedsoliman03/QueryMind.git";
    await navigator.clipboard.writeText(`git clone ${repo}`);
    copyCloneBtn.textContent = I18N[lang].copiedClone;
    setTimeout(() => (copyCloneBtn.textContent = I18N[lang].copyClone), 1800);
  });
}

function showUploadStatus(message, type) {
  uploadStatusEl.textContent = message;
  uploadStatusEl.className = `status-box ${type}`;
}

function appendMessage(role, content) {
  if (emptyStateEl) emptyStateEl.classList.add("hidden");

  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.setAttribute("dir", "auto");
  bubble.textContent = content;
  wrapper.appendChild(bubble);

  chatMessagesEl.appendChild(wrapper);
  chatMessagesEl.scrollTop = chatMessagesEl.scrollHeight;
  return wrapper;
}

async function refreshQuota() {
  try {
    const res = await fetch("/api/quota", { headers: apiHeaders() });
    if (!res.ok) return;
    const q = await res.json();
    if (q.playground_mode) {
      quotaCardEl.classList.remove("hidden");
      pdfLeftValEl.textContent = `${q.uploads_remaining} / ${q.max_uploads}`;
      qLeftValEl.textContent = `${q.questions_remaining} / ${q.max_questions}`;
      uploadBtn.disabled = q.uploads_remaining <= 0;
      const outOfQuestions = q.questions_remaining <= 0;
      chatInputEl.disabled = outOfQuestions;
      sendBtn.disabled = outOfQuestions;
    }
  } catch (err) {
    console.error("Failed to refresh quota:", err);
  }
}

async function loadConfigAndSectors() {
  try {
    const [cfgRes, secRes] = await Promise.all([
      fetch("/api/config", { headers: apiHeaders() }),
      fetch("/api/sectors", { headers: apiHeaders() }),
    ]);
    if (cfgRes.ok) {
      const cfg = await cfgRes.json();
      document.title = `${cfg.business_name} — Playground`;
      brandTitleEl.textContent = `${cfg.business_name} Playground`;
      if (copyCloneBtn && cfg.github_repo_url) {
        copyCloneBtn.setAttribute("data-repo", cfg.github_repo_url);
      }
      if (cfg.db_mode_enabled) modeGroupEl.classList.remove("hidden");
    }
    if (secRes.ok) {
      const secData = await secRes.json();
      chatSectorEl.innerHTML = `<option value="all">All Sectors (${secData.total_chunks || 0} items)</option>`;
      (secData.sectors || []).forEach((s) => {
        const opt = document.createElement("option");
        opt.value = s.name;
        opt.textContent = `${s.name} (${s.count})`;
        chatSectorEl.appendChild(opt);
      });
    }
  } catch (err) {
    console.error("Failed to load config/sectors:", err);
  }
}

async function loadHistory() {
  if (!sessionId) return;
  try {
    const res = await fetch(`/api/history/${encodeURIComponent(sessionId)}`, { headers: apiHeaders() });
    if (!res.ok) return;
    const data = await res.json();
    if (Array.isArray(data.messages) && data.messages.length > 0) {
      data.messages.forEach((msg) => appendMessage(msg.role, msg.content));
    }
  } catch (err) {
    console.error("Failed to load chat history:", err);
  }
}

uploadSectorModeEl.addEventListener("change", () => {
  customSectorInputEl.classList.toggle("hidden", uploadSectorModeEl.value !== "custom");
});

uploadForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const file = pdfFileEl.files[0];
  if (!file) return;

  const sectorValue =
    uploadSectorModeEl.value === "custom"
      ? (customSectorInputEl.value.trim() || "auto")
      : "auto";

  uploadBtn.disabled = true;
  showUploadStatus(I18N[lang].uploading, "info");

  const formData = new FormData();
  formData.append("file", file);
  formData.append("sector", sectorValue);

  try {
    const res = await fetch("/api/upload-pdf/", {
      method: "POST",
      headers: apiHeaders(),
      body: formData,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Upload failed");

    const sectorsList = (data.sectors_detected || [data.sector]).join(", ");
    showUploadStatus(
      `Indexed ${data.chunks_indexed} chunks (${data.pages_parsed} pages). Sectors: ${sectorsList}`,
      "success"
    );
    uploadForm.reset();
    customSectorInputEl.classList.add("hidden");
    await loadConfigAndSectors();
  } catch (err) {
    showUploadStatus(err.message, "error");
  } finally {
    await refreshQuota();
  }
});

async function sendQuery(queryText) {
  const trimmed = queryText.trim();
  if (!trimmed) return;

  appendMessage("user", trimmed);
  chatInputEl.value = "";
  chatInputEl.disabled = true;
  sendBtn.disabled = true;

  const loadingMsg = appendMessage("assistant", I18N[lang].thinking);

  try {
    const res = await fetch("/api/chat/", {
      method: "POST",
      headers: apiHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify({
        query: trimmed,
        sector: chatSectorEl.value,
        session_id: sessionId,
        mode: chatModeEl ? chatModeEl.value : "pdf",
      }),
    });
    const data = await res.json();
    loadingMsg.remove();

    if (!res.ok) throw new Error(data.detail || "Chat request failed");

    sessionId = data.session_id;
    localStorage.setItem(SESSION_KEY, sessionId);
    appendMessage("assistant", data.answer);
  } catch (err) {
    loadingMsg.remove();
    appendMessage("assistant", err.message);
  } finally {
    await refreshQuota();
    if (!chatInputEl.disabled) chatInputEl.focus();
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendQuery(chatInputEl.value);
});

newSessionBtn.addEventListener("click", () => {
  sessionId = null;
  localStorage.removeItem(SESSION_KEY);
  chatMessagesEl.innerHTML = "";
  if (emptyStateEl) {
    emptyStateEl.classList.remove("hidden");
    chatMessagesEl.appendChild(emptyStateEl);
  }
});

applyLanguage();
refreshQuota();
loadConfigAndSectors();
loadHistory();
