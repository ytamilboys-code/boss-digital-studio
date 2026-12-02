const FALLBACK_CONFIG = {
  brand_name: "BOSS Digital Studio",
  owner_name: "Vinoth Kumar",
  daily_target_inr: 15000,
  settlement: {
    upi_id: "9787787754@superyes",
    razorpay_payment_page_base: "",
    whatsapp_number: "919787787754",
    configured: true
  },
  digital_products: [
    {
      id: "tnpsc_mega_vol1",
      title_ta: "TNPSC & தமிழ் பொது அறிவு மெகா தொகுப்பு (Vol 1 — 64 தலைப்புகள்)",
      title_en: "TNPSC & Tamil GK Mega E-Book Bundle (Vol 1 — 64 Topics)",
      price_inr: 199,
      highlights: [
        "8 நாட்களின் 24 Infographic ஆய்வுக் குறிப்புகள் + 40 வீடியோ சுருக்கங்கள்",
        "தமிழ் மன்னர்கள், ISRO விண்வெளி, அறிவியல் & TNPSC வினா-விடை",
        "மொபைலில் படிக்க எளிதான A4 PDF வடிவம்"
      ]
    },
    {
      id: "media_automation_kit",
      title_ta: "YouTube Shorts & Facebook Daily Auto-Publisher Script Pack",
      title_en: "Tamil AI Media Automation Engine",
      price_inr: 499,
      highlights: [
        "தினமும் 5 Shorts + 3 Posters உருவாக்கும் Python பைப்லைன்",
        "YouTube-to-Facebook Cross-Share & QC ஸ்கிரிப்ட்கள்",
        "Google AdSense SEO கட்டுரை மாற்றும் Repurposer"
      ]
    },
    {
      id: "boss_ai_app_kit",
      title_ta: "BOSS AI Assistant & Voice Workflow Starter Kit",
      title_en: "BOSS AI Kotlin/Flutter + VaakFlow Blueprint Pack",
      price_inr: 999,
      highlights: [
        "Android Jetpack Compose + Flutter UI டெம்ப்ளேட்கள்",
        "Gemini Voice Workflow Architecture (VaakFlow)",
        "கிளையண்ட்களுக்கு Customize செய்து விற்கலாம்"
      ]
    }
  ],
  b2b_services: [
    {
      id: "reels_agency_setup",
      title_ta: "நிறுவனங்களுக்கான Automated Tamil Reels & Posters அமைப்பு",
      price_inr: 9999,
      advance_inr: 2500,
      deliverables: "30-day content batch + auto-publisher + SEO article generator"
    },
    {
      id: "voice_whatsapp_agent",
      title_ta: "கடை/கிளினிக் AI Voice & WhatsApp Automation (VaakFlow)",
      price_inr: 14999,
      advance_inr: 5000,
      deliverables: "Tamil/English voice booking + Google Sheets/Tally webhook + WhatsApp alerts"
    },
    {
      id: "custom_mobile_app",
      title_ta: "நிறுவன பிரத்யேக Android / Flutter மொபைல் ஆப்",
      price_inr: 24999,
      advance_inr: 7500,
      deliverables: "Signed APK/AAB + Play Store checklist + Razorpay UPI checkout integration"
    }
  ]
};

let activeConfig = FALLBACK_CONFIG;

function formatInr(val) {
  return "₹" + Math.round(val).toLocaleString("en-IN");
}

function updatePlanner() {
  const ebooks = Number(document.getElementById("rng-ebook").value);
  const kits = Number(document.getElementById("rng-kit").value);
  const b2bMonth = Number(document.getElementById("rng-b2b").value);

  document.getElementById("lbl-ebook").textContent = ebooks;
  document.getElementById("lbl-kit").textContent = kits;
  document.getElementById("lbl-b2b").textContent = b2bMonth;

  const dailyDigital = ebooks * 199 + kits * 749;
  const dailyB2b = (b2bMonth * 12500) / 30;
  const totalDaily = dailyDigital + dailyB2b;

  document.getElementById("daily-total-inr").textContent = formatInr(totalDaily);
  const statusEl = document.getElementById("goal-status");
  if (totalDaily >= 15000) {
    statusEl.textContent = `✅ இலக்கு எட்டப்பட்டது! தினசரி ${formatInr(totalDaily)} (மாதம் ~${formatInr(totalDaily * 30)})`;
    statusEl.style.color = "#188038";
  } else {
    const gap = 15000 - totalDaily;
    statusEl.textContent = `📈 ₹15,000 இலக்குக்கு இன்னும் ${formatInr(gap)}/நாள் தேவை (மேலும் ${Math.ceil(gap / 199)} E-Books அல்லது 1 B2B ஆர்டர்/2 நாள்).`;
    statusEl.style.color = "#1a73e8";
  }
}

function openCheckout(item, isService) {
  const payAmount = isService ? item.advance_inr : item.price_inr;
  const cfg = activeConfig.settlement;
  document.getElementById("modal-title").textContent = item.title_ta;
  document.getElementById("modal-desc").textContent = isService
    ? `முழுத் திட்டம்: ${formatInr(item.price_inr)} (முன்பணம் மட்டும் இப்போது) • ${item.deliverables}`
    : "Digital Instant Delivery — பணம் செலுத்தியவுடன் WhatsApp/Link வழியாக உடனடிப் பதிவிறக்கம்";
  document.getElementById("modal-price").textContent = formatInr(payAmount);

  const upiLink = `upi://pay?pa=${encodeURIComponent(cfg.upi_id)}&pn=${encodeURIComponent(activeConfig.owner_name)}&am=${payAmount}&cu=INR&tn=${encodeURIComponent(item.id)}`;
  const waText = encodeURIComponent(`வணக்கம் ${activeConfig.owner_name}, நான் "${item.title_ta}" (${formatInr(payAmount)}) UPI (${cfg.upi_id}) வழியாகச் செலுத்தியுள்ளேன் / பெற விரும்புகிறேன்.`);

  const rzpBtn = document.getElementById("btn-rzp");
  const hasRzp = Boolean(cfg.razorpay_payment_page_base && !cfg.razorpay_payment_page_base.includes("CONFIGURE_YOUR"));
  rzpBtn.hidden = !hasRzp;
  if (hasRzp) rzpBtn.href = cfg.razorpay_payment_page_base;

  document.getElementById("btn-upi").href = upiLink;
  const copyBtn = document.getElementById("btn-copy-upi");
  copyBtn.textContent = `📋 UPI ID நகலெடுக்க (${cfg.upi_id})`;
  copyBtn.onclick = async () => {
    try {
      if (navigator.clipboard) await navigator.clipboard.writeText(cfg.upi_id);
      copyBtn.textContent = `✅ நகலெடுக்கப்பட்டது: ${cfg.upi_id}`;
    } catch (_) {
      copyBtn.textContent = `UPI ID: ${cfg.upi_id}`;
    }
  };

  document.getElementById("btn-wa").href = `https://wa.me/${cfg.whatsapp_number}?text=${waText}`;
  document.getElementById("modal-note").textContent = cfg.configured
    ? `Direct Bank UPI: ${cfg.upi_id} • செலுத்தியவுடன் WhatsApp ரசீது அனுப்பினால் உடனடி டெலிவரி!`
    : "குறிப்பு: முதலில் config/store_config.json-இல் உங்கள் உண்மையான Razorpay & UPI விவரங்களை உள்ளிடவும்.";

  document.getElementById("checkout-modal").hidden = false;
}

function renderCatalog(cfg) {
  activeConfig = cfg;
  document.getElementById("setup-banner").hidden = Boolean(cfg.settlement && cfg.settlement.configured);

  const pGrid = document.getElementById("products-grid");
  pGrid.innerHTML = "";
  (cfg.digital_products || []).forEach((p) => {
    const el = document.createElement("article");
    el.className = "card";
    const items = (p.highlights || []).map((h) => `<li>${h}</li>`).join("");
    el.innerHTML = `
      <div>
        <h3>${p.title_ta}</h3>
        <div class="price">${formatInr(p.price_inr)}</div>
        <ul>${items}</ul>
      </div>
      <button class="btn primary">உடனே வாங்குக (${formatInr(p.price_inr)})</button>
    `;
    el.querySelector("button").addEventListener("click", () => openCheckout(p, false));
    pGrid.appendChild(el);
  });

  const sGrid = document.getElementById("services-grid");
  sGrid.innerHTML = "";
  (cfg.b2b_services || []).forEach((s) => {
    const el = document.createElement("article");
    el.className = "card b2b";
    el.innerHTML = `
      <div>
        <h3>${s.title_ta}</h3>
        <div class="price">${formatInr(s.price_inr)}</div>
        <ul>
          <li>${s.deliverables}</li>
          <li>முன்பணம்: ${formatInr(s.advance_inr)} • டெலிவரி: ${s.turnaround_days || 5} நாட்கள்</li>
        </ul>
      </div>
      <button class="btn accent">ஆர்டர் புக் செய்க (முன்பணம் ${formatInr(s.advance_inr)})</button>
    `;
    el.querySelector("button").addEventListener("click", () => openCheckout(s, true));
    sGrid.appendChild(el);
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  ["rng-ebook", "rng-kit", "rng-b2b"].forEach((id) => {
    document.getElementById(id).addEventListener("input", updatePlanner);
  });
  document.getElementById("modal-close").addEventListener("click", () => {
    document.getElementById("checkout-modal").hidden = true;
  });
  updatePlanner();
  try {
    const res = await fetch("../config/store_config.json");
    if (res.ok) {
      renderCatalog(await res.json());
      return;
    }
  } catch (_) {}
  renderCatalog(FALLBACK_CONFIG);
});
