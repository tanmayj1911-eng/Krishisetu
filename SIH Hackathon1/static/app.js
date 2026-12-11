const state = { products: [], cart: [], category: "All", language: "en", trend: null, map: null, markers: [], user: null, loginMethod: "password", portal: "home", mapsConfigured: false, directionsService: null, directionsRenderer: null, forecast: null, chatOpen: false, chatHistory: [], lowData: false, drafts: [], qualityReference: null, checklist: null, recognition: null, listening: false, speakReplies: false, speaking: false, lastSpeechLocale: "en-IN", assistantStatus: null, activeOrder: null, ratingDraft: {} };

const DRAFT_KEY = "krishisetu_offline_drafts";
const LOW_DATA_KEY = "krishisetu_low_data";

const locales = {
  en: {
    navMarket: "Marketplace", navPrices: "Price intelligence", navLogistics: "Logistics", navImpact: "Impact", eyebrow: "DIRECT FARM NETWORK",
    heroTitle: "Good food travels fairly.", heroLede: "Buy directly from verified farmers and FPOs. Better earnings at the farm; fresher food at your door.",
    exploreProduce: "Explore produce →", listHarvest: "List your harvest ↗", farmersTogether: "farmers growing with us", lessFoodMiles: "fewer food miles", farmerEarns: "farmer earns",
    trustVerified: "Verified at source", trustVerifiedDesc: "Know who grows your food", trustPrices: "Transparent prices", trustPricesDesc: "See exactly where your money goes", trustDelivery: "Smarter delivery", trustDeliveryDesc: "Grouped routes, lower emissions",
    todaysHarvest: "TODAY'S HARVEST", pickedForYou: "Picked for you, not warehouses.", viewAll: "View all produce →", all: "All", vegetables: "Vegetables", fruits: "Fruits", grains: "Grains", pulses: "Pulses", searchProduce: "Search produce, farmer…",
    priceIntelligence: "PRICE INTELLIGENCE", knowBeforeYouBuy: "Know the price before you buy.", priceNote: "Live market context and direct-price savings, made easy to understand.", marketSignal: "MARKET SIGNAL", consumerPrice: "CONSUMER PRICE TRACKER", directVsRetail: "Direct vs retail price", directFarm: "Direct farm price", retailPrice: "Typical retail price", yourSaving: "Your potential saving today",
    smartLogistics: "SMART LOGISTICS", oneRouteMoreGood: "One route. More good.", logisticsNote: "Our delivery engine groups nearby orders and plans the fastest road route for drivers.", routeLive: "Route planning live", todaysCluster: "TODAY'S CLUSTER", optimised: "Optimised", routeDistance: "ROUTE DISTANCE", arrivalTime: "ARRIVAL TIME", co2Saved: "CO₂ SAVED", optimiseRoute: "Optimise delivery route", routeHelper: "Groups 38 orders into one fresh delivery run.",
    sharedValue: "SHARED VALUE", fairerSystem: "A fairer food system starts with a shorter chain.", impactText: "KrishiSetu replaces opaque layers with clear prices, coordinated logistics, and decisions powered by agricultural market signals.", paidToFarmers: "paid directly to farmers", consumerSavings: "average consumer savings", co2Avoided: "CO₂ avoided by route clusters", footerText: "Built for a more connected Indian food economy.",
    lowData: "Data", lowDataOn: "Low data", lowDataOnMsg: "Low data mode on. Images and the map are not loaded.", lowDataOffMsg: "Low data mode off. Images will load normally.",
    gradeA: "Grade A", gradeB: "Grade B", gradeC: "Grade C", notGraded: "Not graded", farmerDeclared: "Farmer declared", fpoVerified: "FPO verified",
    quality: "Quality", grade: "Grade", verification: "Verification", postHarvest: "Post-harvest checklist",
    expectedTrend: "EXPECTED TREND", expectedRange: "EXPECTED PRICE RANGE", demand: "DEMAND", confidence: "CONFIDENCE",
    upward: "Upward", downward: "Downward", stable: "Stable", high: "High", medium: "Medium", low: "Low",
    offlineDraft: "Offline draft", draftSaved: "Saved as an offline draft. It will publish when you reconnect.", draftsPublished: "Offline drafts published.",
    publishDrafts: "Publish drafts now", speak: "Tap to speak", listening: "Listening…", voiceUnavailable: "Voice input is not supported in this browser. Please type your question.",
    confirmQuality: "Quality matches listing", raiseDispute: "Raise a quality dispute", settlement: "Settlement", underReview: "Under review", noDispute: "No dispute",
    yourOrder: "Your order", paymentTimeline: "Payment timeline", rateOrder: "Rate this order", submitRating: "Submit rating"
  },
  hi: {
    navMarket: "बाज़ार", navPrices: "मूल्य जानकारी", navLogistics: "लॉजिस्टिक्स", navImpact: "प्रभाव", eyebrow: "सीधे खेत से नेटवर्क",
    heroTitle: "अच्छा भोजन, न्यायपूर्ण सफ़र।", heroLede: "सत्यापित किसानों और FPO से सीधे खरीदें। किसान को बेहतर आय, आपके घर तक ताज़ा भोजन।",
    exploreProduce: "उपज देखें →", listHarvest: "अपनी फसल सूचीबद्ध करें ↗", farmersTogether: "किसान हमारे साथ", lessFoodMiles: "कम खाद्य दूरी", farmerEarns: "किसान की अधिक कमाई",
    trustVerified: "स्रोत पर सत्यापित", trustVerifiedDesc: "जानें आपका भोजन कौन उगाता है", trustPrices: "पारदर्शी कीमतें", trustPricesDesc: "जानें आपका पैसा कहाँ जाता है", trustDelivery: "स्मार्ट डिलीवरी", trustDeliveryDesc: "समूह रूट, कम उत्सर्जन",
    todaysHarvest: "आज की ताज़ा उपज", pickedForYou: "आपके लिए चुना गया, गोदामों के लिए नहीं।", viewAll: "सारी उपज देखें →", all: "सभी", vegetables: "सब्ज़ियाँ", fruits: "फल", grains: "अनाज", pulses: "दालें", searchProduce: "उपज या किसान खोजें…",
    priceIntelligence: "मूल्य जानकारी", knowBeforeYouBuy: "खरीदने से पहले कीमत जानें।", priceNote: "लाइव बाज़ार संदर्भ और सीधी खरीद की बचत, आसानी से समझें।", marketSignal: "बाज़ार संकेत", consumerPrice: "उपभोक्ता मूल्य ट्रैकर", directVsRetail: "सीधा और खुदरा मूल्य", directFarm: "सीधा किसान मूल्य", retailPrice: "सामान्य खुदरा मूल्य", yourSaving: "आज आपकी संभावित बचत",
    smartLogistics: "स्मार्ट लॉजिस्टिक्स", oneRouteMoreGood: "एक रूट। ज़्यादा भलाई।", logisticsNote: "हमारा डिलीवरी इंजन पास के ऑर्डर को जोड़ता है और सबसे तेज़ सड़क मार्ग चुनता है।", routeLive: "रूट प्लानिंग लाइव", todaysCluster: "आज का क्लस्टर", optimised: "अनुकूलित", routeDistance: "रूट दूरी", arrivalTime: "आने का समय", co2Saved: "CO₂ बचत", optimiseRoute: "डिलीवरी रूट अनुकूलित करें", routeHelper: "38 ऑर्डर को एक ताज़ा डिलीवरी रन में जोड़ता है।",
    sharedValue: "साझा मूल्य", fairerSystem: "न्यायपूर्ण खाद्य व्यवस्था, छोटी श्रृंखला से शुरू होती है।", impactText: "कृषिसेतु स्पष्ट कीमतों, समन्वित लॉजिस्टिक्स और कृषि बाज़ार संकेतों से फैसलों के साथ अपारदर्शी परतों को हटाता है।", paidToFarmers: "सीधे किसानों को भुगतान", consumerSavings: "औसत उपभोक्ता बचत", co2Avoided: "रूट क्लस्टर से CO₂ बचत", footerText: "अधिक जुड़ी भारतीय खाद्य अर्थव्यवस्था के लिए बनाया गया।",
    lowData: "डेटा", lowDataOn: "कम डेटा", lowDataOnMsg: "कम डेटा मोड चालू। तस्वीरें और नक्शा लोड नहीं होंगे।", lowDataOffMsg: "कम डेटा मोड बंद। तस्वीरें सामान्य रूप से लोड होंगी।",
    gradeA: "ग्रेड A", gradeB: "ग्रेड B", gradeC: "ग्रेड C", notGraded: "ग्रेड नहीं", farmerDeclared: "किसान द्वारा घोषित", fpoVerified: "FPO सत्यापित",
    quality: "गुणवत्ता", grade: "ग्रेड", verification: "सत्यापन", postHarvest: "कटाई के बाद की सूची",
    expectedTrend: "संभावित रुझान", expectedRange: "संभावित मूल्य सीमा", demand: "मांग", confidence: "विश्वास स्तर",
    upward: "ऊपर", downward: "नीचे", stable: "स्थिर", high: "अधिक", medium: "मध्यम", low: "कम",
    offlineDraft: "ऑफ़लाइन ड्राफ़्ट", draftSaved: "ऑफ़लाइन ड्राफ़्ट के रूप में सहेजा गया। नेटवर्क आते ही प्रकाशित होगा।", draftsPublished: "ऑफ़लाइन ड्राफ़्ट प्रकाशित हुए।",
    publishDrafts: "ड्राफ़्ट अभी प्रकाशित करें", speak: "बोलने के लिए दबाएँ", listening: "सुन रहे हैं…", voiceUnavailable: "इस ब्राउज़र में आवाज़ इनपुट उपलब्ध नहीं है। कृपया टाइप करें।",
    confirmQuality: "गुणवत्ता सूची के अनुसार है", raiseDispute: "गुणवत्ता शिकायत दर्ज करें", settlement: "निपटान", underReview: "समीक्षाधीन", noDispute: "कोई शिकायत नहीं",
    yourOrder: "आपका ऑर्डर", paymentTimeline: "भुगतान समयरेखा", rateOrder: "इस ऑर्डर को रेट करें", submitRating: "रेटिंग भेजें"
  },
  mr: {
    navMarket: "बाजार", navPrices: "किंमत माहिती", navLogistics: "लॉजिस्टिक्स", navImpact: "परिणाम", eyebrow: "थेट शेतकरी नेटवर्क",
    heroTitle: "चांगले अन्न, योग्य प्रवास.", heroLede: "सत्यापित शेतकरी व FPO कडून थेट खरेदी करा. शेतकऱ्याला चांगला दर; घरापर्यंत ताजे अन्न.",
    exploreProduce: "उत्पादन पहा →", listHarvest: "पीक सूचीबद्ध करा ↗", farmersTogether: "शेतकरी आमच्यासोबत", lessFoodMiles: "कमी अन्न अंतर", farmerEarns: "शेतकऱ्याची कमाई",
    trustVerified: "स्रोतावर सत्यापित", trustVerifiedDesc: "तुमचे अन्न कोण पिकवते ते जाणून घ्या", trustPrices: "पारदर्शक दर", trustPricesDesc: "तुमचे पैसे कुठे जातात ते पहा", trustDelivery: "स्मार्ट वितरण", trustDeliveryDesc: "एकत्रित मार्ग, कमी उत्सर्जन",
    todaysHarvest: "आजचा ताजा माल", pickedForYou: "तुमच्यासाठी निवडलेले, गोदामांसाठी नाही.", viewAll: "सर्व उत्पादन पहा →", all: "सर्व", vegetables: "भाज्या", fruits: "फळे", grains: "धान्य", pulses: "डाळी", searchProduce: "उत्पादन किंवा शेतकरी शोधा…",
    priceIntelligence: "किंमत माहिती", knowBeforeYouBuy: "खरेदीपूर्वी किंमत जाणून घ्या.", priceNote: "थेट खरेदीची बचत आणि बाजार संदर्भ सहज समजून घ्या.", marketSignal: "बाजार संकेत", consumerPrice: "ग्राहक किंमत ट्रॅकर", directVsRetail: "थेट व किरकोळ दर", directFarm: "थेट शेतकरी दर", retailPrice: "सामान्य किरकोळ दर", yourSaving: "आजची संभाव्य बचत",
    smartLogistics: "स्मार्ट लॉजिस्टिक्स", oneRouteMoreGood: "एक मार्ग. अधिक चांगले.", logisticsNote: "आमचे इंजिन जवळच्या ऑर्डरचे गट करते आणि सर्वात जलद रस्ता मार्ग निवडतो.", routeLive: "मार्ग नियोजन सुरू", todaysCluster: "आजचा क्लस्टर", optimised: "अनुकूलित", routeDistance: "मार्ग अंतर", arrivalTime: "पोहोचण्याची वेळ", co2Saved: "CO₂ बचत", optimiseRoute: "वितरण मार्ग अनुकूलित करा", routeHelper: "38 ऑर्डर एका ताज्या वितरण फेरीत एकत्र करतो.",
    sharedValue: "सामायिक मूल्य", fairerSystem: "न्याय्य अन्न व्यवस्था लहान साखळीने सुरू होते.", impactText: "कृषिसेतू स्पष्ट दर, समन्वित लॉजिस्टिक्स आणि कृषी बाजार संकेतांनी अपारदर्शक थर काढून टाकते.", paidToFarmers: "थेट शेतकऱ्यांना अदा", consumerSavings: "सरासरी ग्राहक बचत", co2Avoided: "मार्ग क्लस्टरने वाचवलेले CO₂", footerText: "अधिक जोडलेल्या भारतीय अन्न अर्थव्यवस्थेसाठी तयार केलेले.",
    lowData: "डेटा", lowDataOn: "कमी डेटा", lowDataOnMsg: "कमी डेटा मोड सुरू. प्रतिमा व नकाशा लोड होणार नाहीत.", lowDataOffMsg: "कमी डेटा मोड बंद. प्रतिमा नेहमीप्रमाणे लोड होतील.",
    gradeA: "ग्रेड A", gradeB: "ग्रेड B", gradeC: "ग्रेड C", notGraded: "ग्रेड नाही", farmerDeclared: "शेतकऱ्याने घोषित", fpoVerified: "FPO सत्यापित",
    quality: "गुणवत्ता", grade: "ग्रेड", verification: "सत्यापन", postHarvest: "काढणीनंतरची यादी",
    expectedTrend: "अपेक्षित कल", expectedRange: "अपेक्षित दर श्रेणी", demand: "मागणी", confidence: "विश्वास पातळी",
    upward: "वर", downward: "खाली", stable: "स्थिर", high: "जास्त", medium: "मध्यम", low: "कमी",
    offlineDraft: "ऑफलाइन मसुदा", draftSaved: "ऑफलाइन मसुदा म्हणून जतन केले. नेटवर्क आल्यावर प्रकाशित होईल.", draftsPublished: "ऑफलाइन मसुदे प्रकाशित झाले.",
    publishDrafts: "मसुदे आता प्रकाशित करा", speak: "बोलण्यासाठी दाबा", listening: "ऐकत आहे…", voiceUnavailable: "या ब्राउझरमध्ये आवाज इनपुट उपलब्ध नाही. कृपया टाइप करा.",
    confirmQuality: "गुणवत्ता यादीनुसार आहे", raiseDispute: "गुणवत्ता तक्रार नोंदवा", settlement: "निपटारा", underReview: "पुनरावलोकनाधीन", noDispute: "तक्रार नाही",
    yourOrder: "तुमची ऑर्डर", paymentTimeline: "देयक कालरेषा", rateOrder: "या ऑर्डरला रेट करा", submitRating: "रेटिंग पाठवा"
  }
};

const cropHindi = { "Farm-fresh Tomatoes": "ताज़े टमाटर", "Crisp Green Capsicum": "हरी शिमला मिर्च", "Sharbati Wheat": "शरबती गेहूं", "Purple Brinjal": "बैंगनी बैंगन", "Sweet Bananas": "मीठे केले", "Desi Toor Dal": "देसी तूर दाल" };
const cropMarathi = { "Farm-fresh Tomatoes": "ताजे टोमॅटो", "Crisp Green Capsicum": "हिरवी ढोबळी मिरची", "Sharbati Wheat": "शरबती गहू", "Purple Brinjal": "जांभळे वांगे", "Sweet Bananas": "गोड केळी", "Desi Toor Dal": "देशी तूर डाळ" };

const $ = (selector) => document.querySelector(selector);
const escapeHTML = (value = "") => String(value).replace(/[&<>'"]/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" }[char]));
const formatMoney = (value) => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(Number(value));

async function api(path, options = {}) {
  const response = await fetch(path, { headers: { "Content-Type": "application/json", ...(options.headers || {}) }, ...options });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Something went wrong. Please try again.");
  return data;
}

function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  window.clearTimeout(showToast.timer);
  showToast.timer = window.setTimeout(() => toast.classList.remove("show"), 3200);
}

function productTitle(product) {
  if (state.language === "hi") return product.hindi_title || cropHindi[product.title] || product.title;
  if (state.language === "mr") return cropMarathi[product.title] || product.title;
  return product.title;
}

function productImage(product) { return product.image_data || product.image_url || "https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=900&q=85"; }

function gradeChipHTML(product) {
  const quality = product.quality || {};
  const grade = quality.grade || "";
  if (!grade) return "";
  return `<span class="grade-tag grade-${grade.toLowerCase()}">${escapeHTML(quality.grade_label || `Grade ${grade}`)}</span>`;
}

function verifyChipHTML(product) {
  const quality = product.quality || {};
  if (!quality.grade_source) return "";
  const verified = quality.grade_source === "fpo_verified";
  const label = verified ? (quality.verified_by ? `✓ FPO verified · ${quality.verified_by}` : "✓ FPO verified") : "Farmer declared";
  return `<span class="verify-chip ${verified ? "verified" : "declared"}">${escapeHTML(label)}</span>`;
}

function renderProducts() {
  const grid = $("#productsGrid");
  if (!state.products.length) { grid.innerHTML = '<div class="loading-card">No fresh listings match this search yet.</div>'; return; }
  grid.innerHTML = state.products.map((product) => {
    const saving = Math.max(0, Math.round((1 - Number(product.price) / Number(product.market_price)) * 100));
    const quality = product.quality || {};
    return `<article class="product-card" data-open-product="${product.id}">
      <div class="product-image" data-initial="${escapeHTML((product.title || "?").slice(0, 1).toUpperCase())}"><img src="${escapeHTML(productImage(product))}" alt="${escapeHTML(productTitle(product))}" loading="lazy" />${product.is_verified ? '<span class="verified-tag">✓ VERIFIED FARM</span>' : '<span class="verified-tag">NEW LISTING</span>'}${product.is_organic ? '<span class="organic-tag">ORGANIC</span>' : ''}${gradeChipHTML(product)}</div>
      <div class="product-body"><div class="product-source"><span class="farmer-avatar">${escapeHTML(product.farmer_initials)}</span><span>${escapeHTML(product.farmer_name)} · ${escapeHTML(product.farm_location)}</span></div>
      <h3 class="product-title">${escapeHTML(productTitle(product))}</h3>
      ${quality.grade_source ? `<div class="product-quality-row">${verifyChipHTML(product)}</div>` : ""}
      <p class="harvest-detail">Harvested ${escapeHTML(product.harvest_date)} · ${escapeHTML(product.inventory)} ${escapeHTML(product.unit)} available</p>
      <div class="price-row"><p><b>${formatMoney(product.price)}</b> <small>/ ${escapeHTML(product.unit)}</small></p><small class="savings">${saving}% less</small><button class="add-cart" aria-label="Add ${escapeHTML(product.title)} to basket" data-add-id="${product.id}">+</button></div></div>
    </article>`;
  }).join("");
  grid.querySelectorAll("[data-add-id]").forEach((button) => button.addEventListener("click", (event) => { event.stopPropagation(); addToCart(Number(button.dataset.addId)); }));
  grid.querySelectorAll("[data-open-product]").forEach((card) => card.addEventListener("click", () => openProductDetail(Number(card.dataset.openProduct))));
}

async function loadProducts() {
  const search = $("#productSearch").value.trim();
  const result = await api(`/api/products?category=${encodeURIComponent(state.category)}&q=${encodeURIComponent(search)}`);
  state.products = result.products;
  renderProducts();
}

function addToCart(productId) {
  const product = state.products.find((item) => item.id === productId);
  if (!product) return;
  const existing = state.cart.find((item) => item.id === productId);
  if (existing) existing.quantity += 1;
  else state.cart.push({ ...product, quantity: 1 });
  renderCart();
  showToast(`${productTitle(product)} added to your basket.`);
}

function renderCart() {
  const itemContainer = $("#cartItems");
  const total = state.cart.reduce((sum, item) => sum + Number(item.price) * item.quantity, 0);
  $("#cartCount").textContent = state.cart.reduce((sum, item) => sum + item.quantity, 0);
  $("#cartTotal").textContent = formatMoney(total);
  if (!state.cart.length) { itemContainer.innerHTML = '<p class="empty-cart">Your basket is waiting for good food.</p>'; return; }
  itemContainer.innerHTML = state.cart.map((item) => `<div class="cart-line"><img src="${escapeHTML(productImage(item))}" alt="" /><div><b>${escapeHTML(productTitle(item))}</b><small>${item.quantity} × ${formatMoney(item.price)} / ${escapeHTML(item.unit)}</small></div><b>${formatMoney(item.price * item.quantity)}</b><button type="button" data-remove-id="${item.id}" aria-label="Remove item">×</button></div>`).join("");
  itemContainer.querySelectorAll("[data-remove-id]").forEach((button) => button.addEventListener("click", () => { state.cart = state.cart.filter((item) => item.id !== Number(button.dataset.removeId)); renderCart(); }));
}

function setLanguage(nextLanguage) {
  state.language = nextLanguage;
  document.documentElement.lang = nextLanguage;
  $("#languageLabel").textContent = nextLanguage.toUpperCase();
  const dictionary = locales[nextLanguage];
  document.querySelectorAll("[data-i18n]").forEach((element) => { const text = dictionary[element.dataset.i18n]; if (text) element.textContent = text; });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => { const text = dictionary[element.dataset.i18nPlaceholder]; if (text) element.placeholder = text; });
  renderProducts();
  if (state.trend) renderTrend(state.trend);
  if (state.forecast) renderDirectional(state.forecast);
  applyLowData(state.lowData, false);
  renderDrafts();
}

function makeLine(values, x, y) { return values.map((value, index) => `${index ? "L" : "M"}${x(index).toFixed(1)},${y(value).toFixed(1)}`).join(" "); }

function renderTrend(data) {
  state.trend = data;
  const chart = $("#priceChart");
  const points = data.points || [];
  if (!points.length) { chart.innerHTML = ""; return; }
  const width = 640, height = 250, left = 36, right = 10, top = 14, bottom = 31;
  const allPrices = points.flatMap((point) => [Number(point.farm_price), Number(point.retail_price)]);
  const minimum = Math.floor((Math.min(...allPrices) - 5) / 5) * 5;
  const maximum = Math.ceil((Math.max(...allPrices) + 5) / 5) * 5;
  const x = (index) => left + (index / Math.max(1, points.length - 1)) * (width - left - right);
  const y = (value) => top + (1 - (value - minimum) / Math.max(1, maximum - minimum)) * (height - top - bottom);
  const farm = points.map((point) => Number(point.farm_price));
  const retail = points.map((point) => Number(point.retail_price));
  const grid = [0, .5, 1].map((ratio) => { const value = maximum - (maximum - minimum) * ratio; const pointY = y(value); return `<line class="chart-axis" x1="${left}" x2="${width - right}" y1="${pointY}" y2="${pointY}"/><text class="chart-label" x="2" y="${pointY + 3}">₹${Math.round(value)}</text>`; }).join("");
  const labels = points.map((point, index) => `<text class="chart-label" text-anchor="middle" x="${x(index)}" y="${height - 8}">${new Date(`${point.record_date}T00:00:00`).toLocaleDateString("en-IN", { day: "numeric", month: "short" })}</text>`).join("");
  const farmLine = makeLine(farm, x, y), retailLine = makeLine(retail, x, y);
  const area = `${farmLine} L${x(farm.length - 1)},${height - bottom} L${x(0)},${height - bottom} Z`;
  const dots = points.map((_, index) => `<circle class="chart-dot-direct" cx="${x(index)}" cy="${y(farm[index])}" r="3.5"/><circle class="chart-dot-retail" cx="${x(index)}" cy="${y(retail[index])}" r="3.5"/>`).join("");
  chart.innerHTML = `<defs><linearGradient id="directGradient" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d7652" stop-opacity=".18"/><stop offset="1" stop-color="#0d7652" stop-opacity="0"/></linearGradient></defs>${grid}<path class="direct-area" d="${area}"/><path class="retail-line" d="${retailLine}"/><path class="direct-line" d="${farmLine}"/>${dots}${labels}`;
  const finalFarm = farm.at(-1), finalRetail = retail.at(-1);
  $("#savingsValue").textContent = `${Math.round((1 - finalFarm / finalRetail) * 100)}% less`;
}

async function updateIntelligence(crop) {
  const [trend, market] = await Promise.all([api(`/api/price-trends?crop=${encodeURIComponent(crop)}`), api(`/api/upag/market-data?crop=${encodeURIComponent(crop)}`)]);
  renderTrend(trend);
  const selector = $("#cropSelector");
  if (!selector.options.length) selector.innerHTML = trend.crops.map((item) => `<option value="${escapeHTML(item)}">${escapeHTML(item)}</option>`).join("");
  selector.value = crop;
  $("#marketCropTitle").textContent = market.crop;
  $("#marketPrice").textContent = Number(market.market_price).toLocaleString("en-IN");
  $("#marketUnit").textContent = `/ ${market.unit.replace("₹/", "")}`;
  const direction = market.direction === "up" ? "up" : "down";
  const arrow = direction === "up" ? "↗" : "↘";
  const trendBox = $("#marketTrend");
  trendBox.className = `market-trend ${direction}`;
  trendBox.textContent = `${arrow} ${market.change}% ${direction === "up" ? "higher" : "lower"} than last week`;
  $("#marketInsight").textContent = market.insight;
  $("#upagBadge").textContent = market.mode === "live" ? "UPAg live feed" : "UPAg snapshot";
  $("#upagLink").href = market.source_url;
}

const DEFAULT_STOPS = [
  { name: "Nashik Harvest Hub", lat: 19.9975, lng: 73.7898 },
  { name: "Pune Fresh Centre", lat: 18.5204, lng: 73.8567 },
  { name: "Neighbourhood drops", lat: 18.5624, lng: 73.9167 },
];
function defaultStops() { return DEFAULT_STOPS.map((stop) => ({ ...stop })); }

/* ---------------- Google Maps ----------------
   The key is served from /api/config so it stays in .env rather than the
   source. Without a key the panel renders a schematic route instead, so the
   logistics portal still demonstrates stop sequencing offline. */
function loadGoogleMaps(key) {
  return new Promise((resolve, reject) => {
    if (window.google && window.google.maps) { resolve(); return; }
    const script = document.createElement("script");
    script.src = `https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(key)}&libraries=geometry&loading=async`;
    script.async = true;
    script.onerror = () => reject(new Error("Google Maps failed to load."));
    window.__krishiSetuMapsReady = resolve;
    script.onload = () => resolve();
    document.head.appendChild(script);
  });
}

async function setupMap() {
  let config = { google_maps_key: "", maps_configured: false };
  try { config = await api("/api/config"); } catch { /* fall through to schematic */ }
  state.mapsConfigured = Boolean(config.maps_configured);
  if (!state.mapsConfigured) { showSchematic(defaultStops()); drawRoute(seedRoute()); return; }
  try {
    await loadGoogleMaps(config.google_maps_key);
    state.map = new google.maps.Map($("#logisticsMap"), {
      center: { lat: 18.78, lng: 74.02 }, zoom: 8, disableDefaultUI: true, zoomControl: true,
      styles: [
        { featureType: "poi", stylers: [{ visibility: "off" }] },
        { featureType: "transit", stylers: [{ visibility: "off" }] },
        { featureType: "water", stylers: [{ color: "#cfe3d8" }] },
        { featureType: "landscape", stylers: [{ color: "#f2f6ee" }] },
      ],
    });
    state.directionsService = new google.maps.DirectionsService();
    state.directionsRenderer = new google.maps.DirectionsRenderer({
      map: state.map, suppressMarkers: true,
      polylineOptions: { strokeColor: "#0d7652", strokeWeight: 5, strokeOpacity: .85 },
    });
    $("#mapFallback").hidden = true;
    drawRoute(seedRoute());
  } catch (error) {
    state.mapsConfigured = false;
    $("#mapFallbackNote").textContent = `${error.message} Showing the schematic route instead.`;
    showSchematic(defaultStops());
    drawRoute(seedRoute());
  }
}

function seedRoute() {
  return { ordered_stops: defaultStops(), distance_km: 235, duration_min: 285, provider: "KrishiSetu route sequencing", mode: "initial" };
}

/* Renders the ordered stops without any map tiles, so the sequencing logic is
   still visible when no Maps key is configured. */
function showSchematic(stops) {
  const fallback = $("#mapFallback");
  if (fallback) fallback.hidden = false;
  const svg = $("#schematicRoute");
  if (!svg) return;
  const width = 420, height = 260, padding = 52;
  const lats = stops.map((stop) => stop.lat), lngs = stops.map((stop) => stop.lng);
  const spanLat = Math.max(...lats) - Math.min(...lats) || 1, spanLng = Math.max(...lngs) - Math.min(...lngs) || 1;
  const points = stops.map((stop) => ({
    ...stop,
    x: padding + ((stop.lng - Math.min(...lngs)) / spanLng) * (width - padding * 2),
    y: height - padding - ((stop.lat - Math.min(...lats)) / spanLat) * (height - padding * 2),
  }));
  const colors = ["#0d7652", "#e5a94b", "#e77459"];
  const path = points.map((point, index) => `${index ? "L" : "M"}${point.x.toFixed(1)} ${point.y.toFixed(1)}`).join(" ");
  svg.innerHTML = `<path class="schematic-line" d="${path}" />` + points.map((point, index) =>
    `<circle class="schematic-node" cx="${point.x.toFixed(1)}" cy="${point.y.toFixed(1)}" r="8" fill="${colors[index] || "#0d7652"}" />` +
    `<text class="schematic-label" x="${point.x.toFixed(1)}" y="${(point.y - 15).toFixed(1)}" text-anchor="middle">${index + 1}. ${escapeHTML(point.name)}</text>`
  ).join("");
}

function renderRouteStops(stops) {
  const classes = ["stop-origin", "stop-mid", "stop-end"];
  const labels = ["Collection", "Sort & consolidate", "Last mile"];
  $("#routeStops").innerHTML = stops.map((stop, index) => {
    const position = index === 0 ? 0 : index === stops.length - 1 ? 2 : 1;
    return `<div class="route-stop"><i class="${classes[position]}"></i><div><b>${escapeHTML(stop.name)}</b><small>${labels[position]} • stop ${index + 1}</small></div></div>`;
  }).join("");
}

function setRouteMetrics(distanceKm, durationMin, provider) {
  $("#routeDistance").textContent = `${distanceKm} km`;
  $("#routeTime").textContent = `${Math.floor(durationMin / 60)}h ${Math.round(durationMin % 60)}m`;
  $("#co2Saved").textContent = `${Math.round(distanceKm * .12)} kg`;
  const note = $("#routeProvider");
  if (note) note.textContent = provider ? `Sequencing: ${provider}` : "";
}

function drawRoute(route) {
  const stops = route.ordered_stops || [];
  renderRouteStops(stops);
  setRouteMetrics(route.distance_km, route.duration_min, route.provider);
  if (!state.mapsConfigured || !state.map || stops.length < 2) { showSchematic(stops); return; }
  // Google returns road-snapped distance/duration, which is more accurate than
  // our straight-line estimate, so the metrics are updated once it responds.
  const request = {
    origin: { lat: stops[0].lat, lng: stops[0].lng },
    destination: { lat: stops[stops.length - 1].lat, lng: stops[stops.length - 1].lng },
    waypoints: stops.slice(1, -1).map((stop) => ({ location: { lat: stop.lat, lng: stop.lng }, stopover: true })),
    travelMode: google.maps.TravelMode.DRIVING,
  };
  state.directionsService.route(request, (result, status) => {
    if (status !== "OK") { setRouteMetrics(route.distance_km, route.duration_min, `${route.provider} (straight-line estimate)`); return; }
    state.directionsRenderer.setDirections(result);
    (state.markers || []).forEach((marker) => marker.setMap(null));
    const colors = ["#0d7652", "#e5a94b", "#e77459"];
    state.markers = stops.map((stop, index) => new google.maps.Marker({
      position: { lat: stop.lat, lng: stop.lng }, map: state.map, title: `${index + 1}. ${stop.name}`,
      label: { text: String(index + 1), color: "#fff", fontSize: "11px", fontWeight: "700" },
      icon: { path: google.maps.SymbolPath.CIRCLE, scale: 11, fillColor: colors[index] || "#0d7652", fillOpacity: 1, strokeColor: "#fff", strokeWeight: 3 },
    }));
    const legs = result.routes[0].legs;
    const meters = legs.reduce((sum, leg) => sum + leg.distance.value, 0);
    const seconds = legs.reduce((sum, leg) => sum + leg.duration.value, 0);
    setRouteMetrics(Math.round(meters / 100) / 10, Math.round(seconds / 60), "Google Maps road routing");
  });
}

async function optimiseRoute() {
  const button = $("#optimiseRoute");
  button.disabled = true; button.innerHTML = "<span>Optimising route…</span>";
  try {
    const route = await api("/api/fulfilment/plan", { method: "POST", body: JSON.stringify({ stops: defaultStops(), units: 190, cold_chain: true }) });
    drawRoute(route);
    $("#routeHelper").textContent = `${route.fulfilment.orders_consolidated} orders consolidated • ${route.fulfilment.estimated_empty_km_saved} empty km avoided • ${route.fulfilment.suggested_vehicle}`;
    showToast("Delivery route optimised for today's cluster.");
  } catch (error) { showToast(error.message); }
  finally { button.disabled = false; button.innerHTML = `<span>${locales[state.language].optimiseRoute}</span> <span>→</span>`; }
}

function applyUser(user) {
  state.user = user;
  const button = $("#profileButton");
  if (user) {
    const initials = user.name.trim().split(/\s+/).map((part) => part[0]).slice(0, 2).join("").toUpperCase() || "U";
    button.textContent = initials;
    button.classList.add("logged-in");
    button.title = `${user.name} · ${user.role === "farmer" ? "Farmer/FPO" : "Buyer"} — click to log out`;
    localStorage.setItem("krishisetu_user", JSON.stringify(user));
    document.querySelectorAll(".portal-link-role").forEach((link) => { link.hidden = link.dataset.portal !== user.role; });
  } else {
    button.textContent = "＋";
    button.classList.remove("logged-in");
    button.title = "Sign up or log in";
    localStorage.removeItem("krishisetu_user");
    document.querySelectorAll(".portal-link-role").forEach((link) => { link.hidden = true; });
    if (["farmer", "buyer"].includes(state.portal)) showPortal("home");
  }
}

function switchAuthTab(tab) {
  document.querySelectorAll(".auth-tab").forEach((button) => button.classList.toggle("active", button.dataset.tab === tab));
  $("#signupForm").classList.toggle("hidden", tab !== "signup");
  switchLoginMethod(tab === "login" ? (state.loginMethod || "password") : state.loginMethod || "password");
  if (tab !== "login") { $("#loginForm").classList.add("hidden"); $("#otpForm").classList.add("hidden"); }
}

function switchLoginMethod(method) {
  state.loginMethod = method;
  document.querySelectorAll(".login-method-pill").forEach((button) => button.classList.toggle("active", button.dataset.method === method));
  const onLoginTab = document.querySelector('.auth-tab[data-tab="login"]').classList.contains("active");
  $("#loginForm").classList.toggle("hidden", !(onLoginTab && method === "password"));
  $("#otpForm").classList.toggle("hidden", !(onLoginTab && method === "otp"));
}

async function sendOtpCode() {
  const button = $("#sendOtpButton"), message = $("#otpMessage");
  const identifier = $("#otpIdentifier").value.trim();
  const channel = document.querySelector('input[name="otp_channel"]:checked').value;
  if (!identifier) { message.className = "form-message"; message.textContent = "Enter your email or phone number first."; return; }
  button.disabled = true; button.textContent = "Sending…";
  try {
    const result = await api("/api/auth/otp/request", { method: "POST", body: JSON.stringify({ identifier, channel }) });
    message.className = "form-message success";
    message.textContent = result.mode === "demo" ? `${result.message} Your code: ${result.demo_code}` : result.message;
    document.querySelectorAll(".otp-code-area").forEach((element) => element.classList.remove("hidden"));
    $("#otpCodeInput").focus();
  } catch (error) { message.className = "form-message"; message.textContent = error.message; }
  finally { button.disabled = false; button.innerHTML = "Send code <span>→</span>"; }
}

async function submitOtpLogin(event) {
  event.preventDefault();
  const message = $("#otpMessage");
  const identifier = $("#otpIdentifier").value.trim();
  const code = $("#otpCodeInput").value.trim();
  try {
    const result = await api("/api/auth/otp/verify", { method: "POST", body: JSON.stringify({ identifier, code }) });
    applyUser(result.user);
    message.className = "form-message success"; message.textContent = "Logged in!";
    event.currentTarget.reset();
    document.querySelectorAll(".otp-code-area").forEach((element) => element.classList.add("hidden"));
    window.setTimeout(() => { $("#authModal").close(); showWelcome(result.user, true); }, 450);
  } catch (error) { message.className = "form-message"; message.textContent = error.message; }
}

async function submitSignup(event) {
  event.preventDefault();
  const form = event.currentTarget, message = $("#signupMessage");
  const payload = Object.fromEntries(new FormData(form).entries());
  try {
    const result = await api("/api/auth/signup", { method: "POST", body: JSON.stringify(payload) });
    applyUser(result.user);
    message.className = "form-message success"; message.textContent = "Account created!";
    form.reset();
    window.setTimeout(() => { $("#authModal").close(); showWelcome(result.user, false); }, 550);
  } catch (error) { message.className = "form-message"; message.textContent = error.message; }
}

async function submitLogin(event) {
  event.preventDefault();
  const form = event.currentTarget, message = $("#loginMessage");
  const payload = Object.fromEntries(new FormData(form).entries());
  try {
    const result = await api("/api/auth/login", { method: "POST", body: JSON.stringify(payload) });
    applyUser(result.user);
    message.className = "form-message success"; message.textContent = "Logged in!";
    form.reset();
    window.setTimeout(() => { $("#authModal").close(); showWelcome(result.user, true); }, 450);
  } catch (error) { message.className = "form-message"; message.textContent = error.message; }
}

function openAuthModal(tab = "signup") {
  switchAuthTab(tab);
  $("#signupMessage").textContent = ""; $("#loginMessage").textContent = ""; $("#otpMessage").textContent = "";
  document.querySelectorAll(".otp-code-area").forEach((element) => element.classList.add("hidden"));
  $("#authModal").showModal();
}

/* Downscale a crop photo in the browser before it is sent. On a rural
   connection an unmodified 4 MB phone photo is the single largest thing the
   app would upload, so this matters more than any other data saving. */
function compressImage(file, maxEdge) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error("That image could not be read."));
    reader.onload = () => {
      const image = new Image();
      image.onerror = () => resolve(reader.result); // Fall back to the original.
      image.onload = () => {
        const scale = Math.min(1, maxEdge / Math.max(image.width, image.height));
        if (scale === 1 && file.size < 400 * 1024) { resolve(reader.result); return; }
        const canvas = document.createElement("canvas");
        canvas.width = Math.round(image.width * scale);
        canvas.height = Math.round(image.height * scale);
        canvas.getContext("2d").drawImage(image, 0, 0, canvas.width, canvas.height);
        try { resolve(canvas.toDataURL("image/jpeg", state.lowData ? 0.55 : 0.75)); }
        catch { resolve(reader.result); }
      };
      image.src = reader.result;
    };
    reader.readAsDataURL(file);
  });
}

function collectListingPayload(form) {
  const payload = Object.fromEntries(new FormData(form).entries());
  payload.is_organic = form.elements.is_organic.checked;
  payload.inventory = payload.quantity;
  payload.post_harvest = Array.from(document.querySelectorAll("#postHarvestChecklist input:checked")).map((box) => box.value);
  delete payload.crop_photo;
  return payload;
}

/* ================= Low data mode ================= */
function t(key) { return (locales[state.language] || locales.en)[key] || locales.en[key] || key; }

function applyLowData(enabled, announce) {
  state.lowData = Boolean(enabled);
  document.body.classList.toggle("low-data", state.lowData);
  const button = $("#lowDataButton");
  if (button) {
    button.setAttribute("aria-pressed", String(state.lowData));
    $("#lowDataLabel").textContent = state.lowData ? t("lowDataOn") : t("lowData");
  }
  try { localStorage.setItem(LOW_DATA_KEY, state.lowData ? "1" : "0"); } catch { /* private mode */ }
  if (announce) showToast(state.lowData ? t("lowDataOnMsg") : t("lowDataOffMsg"));
}

/* ================= Offline drafts ================= */
function loadDrafts() {
  try { state.drafts = JSON.parse(localStorage.getItem(DRAFT_KEY) || "[]"); }
  catch { state.drafts = []; }
  return state.drafts;
}

function persistDrafts() {
  try { localStorage.setItem(DRAFT_KEY, JSON.stringify(state.drafts)); } catch { /* private mode */ }
}

function saveOfflineDraft(listing) {
  loadDrafts();
  state.drafts.push({
    draft_id: `d-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
    owner: state.user ? state.user.name : "",
    saved_at: new Date().toISOString(),
    listing,
  });
  persistDrafts();
  renderDrafts();
  showToast(t("draftSaved"));
}

function myDrafts() {
  return loadDrafts().filter((draft) => !state.user || !draft.owner || draft.owner === state.user.name);
}

function renderDrafts() {
  const panel = $("#offlineDraftsPanel"), list = $("#offlineDraftsList");
  if (!panel || !list) return;
  const drafts = myDrafts();
  panel.classList.toggle("hidden", drafts.length === 0);
  list.innerHTML = drafts.map((draft) => `<div class="draft-row">
      <div><b>${escapeHTML(draft.listing.title || "Untitled lot")}</b><small>${t("offlineDraft")} · ${escapeHTML(String(draft.listing.quantity || ""))} ${escapeHTML(draft.listing.unit || "")} · saved ${new Date(draft.saved_at).toLocaleString("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })}</small></div>
      <button type="button" data-drop-draft="${escapeHTML(draft.draft_id)}" aria-label="Delete draft">×</button>
    </div>`).join("");
  list.querySelectorAll("[data-drop-draft]").forEach((button) => button.addEventListener("click", () => {
    state.drafts = loadDrafts().filter((draft) => draft.draft_id !== button.dataset.dropDraft);
    persistDrafts(); renderDrafts();
  }));
  $("#syncDraftsButton").textContent = navigator.onLine ? t("publishDrafts") : "Waiting for network…";
  $("#syncDraftsButton").disabled = !navigator.onLine;
}

async function syncDrafts(silent) {
  const drafts = myDrafts();
  if (!drafts.length || !state.user || state.user.role !== "farmer" || !navigator.onLine) return;
  try {
    const result = await api("/api/listings/sync", { method: "POST", body: JSON.stringify({ user: state.user, drafts }) });
    const handled = new Set([...result.published, ...result.already_synced].map((item) => item.draft_id));
    state.drafts = loadDrafts().filter((draft) => !handled.has(draft.draft_id));
    persistDrafts(); renderDrafts();
    if (result.failed.length) showToast(`${result.failed.length} draft(s) could not publish: ${result.failed[0].error}`);
    else if (handled.size) showToast(t("draftsPublished"));
    await loadProducts();
    if (state.portal === "farmer") renderFarmerPortal();
  } catch (error) { if (!silent) showToast(error.message); }
}

/* ================= Voice input ================= */
/* Speech recognition errors are reported per cause. "Voice input is not
   supported" was previously shown for a denied microphone permission too,
   which sends the user looking for the wrong fix. */
const SPEECH_ERRORS = {
  "not-allowed": "Microphone access was blocked. Allow the microphone for this site in your browser settings.",
  "service-not-allowed": "The browser blocked speech recognition. Try Chrome, or check your privacy settings.",
  "no-speech": "I didn't catch anything. Tap the mic and speak again.",
  "audio-capture": "No microphone was found. Check that one is connected and not in use by another app.",
  "network": "Speech recognition needs a network connection. Please type your question instead.",
  "aborted": "",
};

function speechLocaleForInput() {
  // Prefer the language of the last exchange, then the UI language.
  if (state.lastSpeechLocale && state.chatHistory.length) return state.lastSpeechLocale;
  return { hi: "hi-IN", mr: "mr-IN" }[state.language] || "en-IN";
}

function setupVoiceInput() {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const mic = $("#chatMic");
  if (!mic) return;
  if (!Recognition) {
    // Graceful fallback: the button explains itself rather than disappearing
    // or breaking the text input beside it.
    mic.addEventListener("click", () => showToast(t("voiceUnavailable")));
    mic.title = t("voiceUnavailable");
    mic.classList.add("unsupported");
    return;
  }
  const recognition = new Recognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;

  const stopListening = () => {
    state.listening = false;
    mic.classList.remove("listening");
    mic.title = t("speak");
  };

  recognition.addEventListener("result", (event) => {
    const transcript = Array.from(event.results).map((result) => result[0].transcript).join(" ").trim();
    if (transcript) { $("#chatInput").value = transcript; sendChat(transcript); }
    else showToast(SPEECH_ERRORS["no-speech"]);
  });
  recognition.addEventListener("error", (event) => {
    stopListening();
    const message = SPEECH_ERRORS[event.error];
    if (message) showToast(message);
    else if (message !== "") showToast(t("voiceUnavailable"));
  });
  recognition.addEventListener("end", stopListening);

  mic.addEventListener("click", () => {
    if (state.listening) { try { recognition.stop(); } catch { stopListening(); } return; }
    stopSpeaking();  // Never let the mic hear our own playback.
    recognition.lang = speechLocaleForInput();
    try {
      recognition.start();
      state.listening = true;
      mic.classList.add("listening");
      mic.title = t("listening");
      showToast(`${t("listening")} (${recognition.lang})`);
    } catch { stopListening(); showToast(t("voiceUnavailable")); }
  });
  state.recognition = recognition;
}

/* ================= Quality controls on the listing form ================= */
async function loadQualityReference() {
  if (state.qualityReference) return state.qualityReference;
  state.qualityReference = await api("/api/quality/reference");
  const container = $("#qualityParameters");
  container.innerHTML = state.qualityReference.parameters.map((parameter) => `
    <label>${escapeHTML(parameter.label)}<select name="quality_${escapeHTML(parameter.key)}" data-quality-parameter>
      <option value="">Not recorded</option>
      ${parameter.options.map((option) => `<option value="${escapeHTML(option)}">${escapeHTML(option)}</option>`).join("")}
    </select></label>`).join("");
  container.querySelectorAll("[data-quality-parameter]").forEach((select) => select.addEventListener("change", suggestGradeFromForm));
  return state.qualityReference;
}

/* Mirrors quality_service.suggest_grade: worst parameter caps the grade. The
   server recomputes this, so the client copy is only a live hint. */
function suggestGradeFromForm() {
  const reference = state.qualityReference;
  if (!reference) return;
  const scores = [];
  reference.parameters.forEach((parameter) => {
    const select = document.querySelector(`[name="quality_${parameter.key}"]`);
    const value = select ? select.value : "";
    if (value) scores.push(parameter.options.indexOf(value));
  });
  if (!scores.length) return;
  const worst = Math.max(...scores);
  const average = scores.reduce((sum, value) => sum + value, 0) / scores.length;
  const suggested = worst === 0 && average < 0.4 ? "A" : (worst >= 2 || average >= 1.4) ? "C" : "B";
  const select = $("#gradeSelect");
  if (select && !select.dataset.touched) select.value = suggested;
  $("#gradeHint").innerHTML = `Suggested from what you recorded: <b>Grade ${suggested}</b>. You can change it. Your grade shows to buyers as <b>farmer declared</b>; an FPO account can record a separate verified grade. Neither is a government or laboratory certification.`;
}

async function renderChecklist(crop) {
  const container = $("#postHarvestChecklist");
  if (!container) return;
  try {
    const category = document.querySelector('#listingForm [name="category"]');
    const checklist = await api(`/api/quality/checklist?crop=${encodeURIComponent(crop || "")}&category=${encodeURIComponent(category ? category.value : "")}`);
    state.checklist = checklist;
    $("#checklistIntro").textContent = checklist.note;
    container.innerHTML = checklist.steps.map((step) => `
      <label class="checklist-item${step.tailored ? " tailored" : ""}">
        <input type="checkbox" value="${escapeHTML(step.key)}" />
        <span><b>${escapeHTML(step.title)}</b><small>${escapeHTML(step.detail)}</small></span>
      </label>`).join("");
  } catch { container.innerHTML = ""; }
}

/* ================= Product detail ================= */
function qualityBlockHTML(product) {
  const quality = product.quality || {};
  if (!quality.grade_source) {
    return `<p class="detail-note">This lot has not been graded yet. The seller can add a grade from the listing form.</p>`;
  }
  const parameters = quality.parameters || {};
  const labels = { size: "Size", colour: "Colour", damage: "Visible damage", freshness: "Freshness" };
  const cells = Object.keys(labels).filter((key) => parameters[key])
    .map((key) => `<div><small>${labels[key].toUpperCase()}</small><b>${escapeHTML(parameters[key])}</b></div>`).join("");
  return `
    <div class="product-quality-row">
      <span class="grade-tag grade-${(quality.grade || "").toLowerCase()}" style="position:static">${escapeHTML(quality.grade_label)}</span>
      ${verifyChipHTML(product)}
    </div>
    <p class="detail-note">${escapeHTML(quality.grade_summary)}</p>
    ${cells ? `<div class="quality-grid">${cells}</div>` : ""}
    ${quality.notes ? `<p class="detail-note">Seller notes: ${escapeHTML(quality.notes)}</p>` : ""}
    <p class="detail-note">${quality.grade_source === "fpo_verified"
      ? `Inspected and recorded by ${escapeHTML(quality.verified_by || "an FPO account")}. This is a producer-collective check, not a government or laboratory certification.`
      : "This grade was declared by the seller and has not been independently inspected."}</p>`;
}

async function openProductDetail(productId) {
  const modal = $("#productModal");
  $("#productDetail").innerHTML = '<p class="empty-cart">Loading listing…</p>';
  modal.showModal();
  try {
    const { product } = await api(`/api/products/${productId}`);
    const saving = Math.max(0, Math.round((1 - Number(product.price) / Number(product.market_price)) * 100));
    const steps = (product.post_harvest && product.post_harvest.steps) || [];
    const done = steps.filter((step) => step.done);
    $("#productDetail").innerHTML = `
      <p class="eyebrow"><span></span>LISTING DETAIL</p>
      <div class="product-detail-head">
        <img src="${escapeHTML(productImage(product))}" alt="${escapeHTML(productTitle(product))}" />
        <div>
          <h2>${escapeHTML(productTitle(product))}</h2>
          <div class="product-source"><span class="farmer-avatar">${escapeHTML(product.farmer_initials)}</span><span>${escapeHTML(product.farmer_name)} · ${escapeHTML(product.farm_location)}</span></div>
          <p class="detail-note">Harvested ${escapeHTML(product.harvest_date)} · ${escapeHTML(String(product.inventory))} ${escapeHTML(product.unit)} available</p>
          <div class="detail-price"><b>${formatMoney(product.price)}</b><small>/ ${escapeHTML(product.unit)} · ${saving}% below typical retail</small></div>
        </div>
      </div>
      <div class="detail-section">
        <p class="kicker">QUALITY AND GRADE</p>
        ${qualityBlockHTML(product)}
      </div>
      <div class="detail-section">
        <p class="kicker">ABOUT THIS LOT</p>
        <p class="detail-note">${escapeHTML(product.description)}</p>
      </div>
      ${done.length ? `<div class="detail-section"><p class="kicker">POST-HARVEST STEPS COMPLETED</p>
        <p class="detail-note">${done.map((step) => escapeHTML(step.title)).join(" · ")} (${done.length}/${steps.length})</p></div>` : ""}
      <button class="button button-primary full-width" id="detailAddCart" style="margin-top:18px">Add to basket <span>→</span></button>`;
    const addButton = $("#detailAddCart");
    if (addButton) addButton.addEventListener("click", () => {
      if (!state.products.find((item) => item.id === product.id)) state.products.push(product);
      addToCart(product.id); modal.close();
    });
  } catch (error) {
    $("#productDetail").innerHTML = `<p class="form-message">${escapeHTML(error.message)}</p>`;
  }
}

/* ================= Order detail, payment lifecycle ================= */
const STATE_LABELS = {
  payment_pending: "Payment pending", payment_confirmed: "Payment confirmed", funds_held: "Funds held",
  delivery_pending: "Delivery pending", quality_confirmation_pending: "Quality confirmation pending",
  funds_released: "Funds released", settlement_complete: "Settlement complete",
  pay_on_delivery: "Pay on delivery", dispute: "Dispute", refunded: "Refunded",
};

function timelineHTML(order, events) {
  const flow = order.flow || [];
  const reached = new Set(events.map((event) => event.state));
  const current = order.payment_state;
  const currentIndex = flow.indexOf(current);
  const steps = flow.map((stateName, index) => {
    const isCurrent = stateName === current;
    const isDone = reached.has(stateName) || (currentIndex > -1 && index < currentIndex);
    const event = events.slice().reverse().find((item) => item.state === stateName);
    const cssClass = isCurrent ? "current" : isDone ? "done" : "pending";
    return `<div class="timeline-step ${cssClass}"><i></i><div><b>${escapeHTML(STATE_LABELS[stateName] || stateName)}</b>
      <small>${escapeHTML(event ? event.note : "Not reached yet.")}</small></div></div>`;
  });
  if (current === "dispute" || current === "refunded") {
    const event = events.slice().reverse().find((item) => item.state === current);
    steps.push(`<div class="timeline-step alert"><i></i><div><b>${escapeHTML(STATE_LABELS[current])}</b><small>${escapeHTML(event ? event.note : "")}</small></div></div>`);
  }
  return steps.join("");
}

function ratingFormHTML(order, subjectType, subjectName) {
  const criteria = [["on_time_payment", "Paid on time"], ["order_completion", "Order completed"], ["no_cancellation", "No cancellation"], ["overall", "Overall"]];
  const rows = criteria.map(([key, label]) => `<div class="rating-row"><span>${label}</span><div class="star-group" data-criterion="${key}">
    ${[1, 2, 3, 4, 5].map((value) => `<button type="button" class="star-btn" data-value="${value}">★</button>`).join("")}
  </div></div>`).join("");
  return `<div class="rating-box">
    <p class="kicker">RATE THIS ORDER</p>
    <p class="detail-note">Rating ${escapeHTML(subjectName)} as a ${subjectType === "buyer" ? "buyer" : "seller / FPO"}.</p>
    ${rows}
    <p class="form-message" id="ratingMessage" aria-live="polite"></p>
    <button class="button button-dark full-width" id="submitRating" data-subject-type="${subjectType}" data-subject-name="${escapeHTML(subjectName)}" data-order="${escapeHTML(order.order_code)}">Submit rating <span>→</span></button>
  </div>`;
}

async function openOrderDetail(orderCode) {
  const modal = $("#orderModal");
  $("#orderDetail").innerHTML = '<p class="empty-cart">Loading order…</p>';
  modal.showModal();
  try {
    const data = await api(`/api/orders/${encodeURIComponent(orderCode)}`);
    state.activeOrder = data.order;
    state.ratingDraft = {};
    const order = data.order;
    const role = state.user ? state.user.role : "";
    const actions = availableActionsFor(order, role);
    const items = JSON.parse(order.items_json || "[]");
    const isSeller = role === "farmer";
    const subjectType = isSeller ? "buyer" : "fpo";
    const subjectName = isSeller ? order.customer_name : (items[0] && items[0].seller) || "";
    const canRate = ["funds_released", "settlement_complete"].includes(order.payment_state);

    $("#orderDetail").innerHTML = `
      <p class="eyebrow"><span></span>ORDER DETAIL</p>
      <div class="order-head">
        <div><h2>${escapeHTML(order.order_code)}</h2>
          <p class="detail-note">${escapeHTML(order.address)}</p></div>
        <span class="order-amount">₹${Number(order.total).toLocaleString("en-IN")}</span>
      </div>
      <div class="escrow-banner">
        <b>${escapeHTML(order.payment_state_detail.label)}</b> — ${escapeHTML(order.payment_state_detail.detail)}
        <br />This is a prototype model of an escrow flow. No payment gateway is connected, so no real money is held, moved or released.
      </div>
      <p class="kicker">ITEMS</p>
      <div class="portal-list">${items.map((item) => `<div class="portal-row"><div><b>${escapeHTML(item.title)}</b><small>${item.quantity} × ₹${item.price} / ${escapeHTML(item.unit || "")}</small></div><span class="row-value">₹${Math.round(item.price * item.quantity)}</span></div>`).join("")}</div>
      <p class="kicker spaced">PAYMENT TIMELINE</p>
      <div class="timeline">${timelineHTML(order, data.events)}</div>
      <div class="settlement-line"><b>${escapeHTML(order.settlement.label)}</b><span>${escapeHTML(order.settlement.detail)}</span></div>
      ${data.dispute ? `<div class="dispute-box"><p class="kicker">QUALITY DISPUTE — ${escapeHTML((data.dispute.status || "").replace(/_/g, " ").toUpperCase())}</p>
        <p class="detail-note"><b>${escapeHTML(data.dispute.reason)}</b>${data.dispute.detail ? ` — ${escapeHTML(data.dispute.detail)}` : ""}</p>
        <p class="detail-note">Raised by ${escapeHTML(data.dispute.raised_by)}${data.dispute.resolution ? ` · Resolution: ${escapeHTML(data.dispute.resolution)}` : ""}</p></div>` : ""}
      ${actions.length ? `<div class="order-actions">${actions.map((action) => `<button class="button ${action.action === "raise_dispute" ? "button-warn" : "button-primary"}" data-order-action="${action.action}">${escapeHTML(action.label)}</button>`).join("")}</div>` : ""}
      <div id="disputeFormWrap"></div>
      ${canRate && subjectName ? ratingFormHTML(order, subjectType, subjectName) : ""}`;

    bindOrderActions(order);
  } catch (error) {
    $("#orderDetail").innerHTML = `<p class="form-message">${escapeHTML(error.message)}</p>`;
  }
}

/* Mirrors payments_service.TRANSITIONS. The server re-checks every one of
   these, so this only decides which buttons are worth showing. */
const CLIENT_TRANSITIONS = {
  confirm_payment: { from: ["payment_pending"], role: "buyer", label: "Confirm payment" },
  mark_dispatched: { from: ["funds_held", "pay_on_delivery"], role: "farmer", label: "Mark as dispatched" },
  mark_delivered: { from: ["delivery_pending"], role: "farmer", label: "Mark as delivered" },
  confirm_quality: { from: ["quality_confirmation_pending"], role: "buyer", label: "Quality matches listing" },
  raise_dispute: { from: ["quality_confirmation_pending", "delivery_pending"], role: "buyer", label: "Raise a quality dispute" },
  resolve_release: { from: ["dispute"], role: "farmer", label: "Resolve — release to seller" },
  resolve_refund: { from: ["dispute"], role: "farmer", label: "Resolve — refund buyer" },
  complete_settlement: { from: ["funds_released"], role: "farmer", label: "Mark settlement paid" },
};

function availableActionsFor(order, role) {
  return Object.entries(CLIENT_TRANSITIONS)
    .filter(([action, rule]) => rule.role === role && rule.from.includes(order.payment_state)
      && !(action === "raise_dispute" && !["none", ""].includes(order.dispute_status || "none")))
    .map(([action, rule]) => ({ action, label: rule.label }));
}

function bindOrderActions(order) {
  document.querySelectorAll("[data-order-action]").forEach((button) => button.addEventListener("click", async () => {
    const action = button.dataset.orderAction;
    if (action === "raise_dispute") { showDisputeForm(order); return; }
    button.disabled = true;
    try {
      const result = await api(`/api/orders/${encodeURIComponent(order.order_code)}/payment`, {
        method: "POST", body: JSON.stringify({ user: state.user, action }),
      });
      showToast(result.message);
      await openOrderDetail(order.order_code);
      refreshActivePortal();
    } catch (error) { showToast(error.message); button.disabled = false; }
  }));

  const ratingButton = $("#submitRating");
  if (ratingButton) {
    document.querySelectorAll(".star-group").forEach((group) => {
      group.querySelectorAll(".star-btn").forEach((star) => star.addEventListener("click", () => {
        const value = Number(star.dataset.value);
        state.ratingDraft[group.dataset.criterion] = value;
        group.querySelectorAll(".star-btn").forEach((item) => item.classList.toggle("on", Number(item.dataset.value) <= value));
      }));
    });
    ratingButton.addEventListener("click", async () => {
      const message = $("#ratingMessage");
      const required = ["on_time_payment", "order_completion", "no_cancellation", "overall"];
      if (required.some((key) => !state.ratingDraft[key])) {
        message.className = "form-message"; message.textContent = "Give a star rating for each line before submitting.";
        return;
      }
      try {
        const result = await api("/api/ratings", {
          method: "POST",
          body: JSON.stringify({
            user: state.user, order_code: ratingButton.dataset.order,
            subject_type: ratingButton.dataset.subjectType, subject_name: ratingButton.dataset.subjectName,
            ...state.ratingDraft,
          }),
        });
        message.className = "form-message success"; message.textContent = result.message;
        ratingButton.disabled = true;
      } catch (error) { message.className = "form-message"; message.textContent = error.message; }
    });
  }
}

function showDisputeForm(order) {
  const wrap = $("#disputeFormWrap");
  const reasons = ["Grade lower than listed", "Produce damaged in transit", "Quantity short", "Not fresh on arrival", "Wrong item delivered", "Other"];
  wrap.innerHTML = `<div class="dispute-box">
    <p class="kicker">RAISE A QUALITY DISPUTE</p>
    <p class="detail-note">The order moves to “Under review” and any held funds stay held until it is resolved.</p>
    <select id="disputeReason">${reasons.map((reason) => `<option>${escapeHTML(reason)}</option>`).join("")}</select>
    <textarea id="disputeDetail" placeholder="What was wrong? (optional)"></textarea>
    <p class="form-message" id="disputeMessage" aria-live="polite"></p>
    <button class="button button-warn full-width" id="submitDispute" type="button">Submit dispute <span>→</span></button>
  </div>`;
  $("#submitDispute").addEventListener("click", async () => {
    const message = $("#disputeMessage");
    try {
      const result = await api(`/api/orders/${encodeURIComponent(order.order_code)}/dispute`, {
        method: "POST",
        body: JSON.stringify({ user: state.user, reason: $("#disputeReason").value, detail: $("#disputeDetail").value }),
      });
      showToast(result.message);
      await openOrderDetail(order.order_code);
      refreshActivePortal();
    } catch (error) { message.className = "form-message"; message.textContent = error.message; }
  });
}

function refreshActivePortal() {
  if (state.portal === "farmer") renderFarmerPortal();
  if (state.portal === "buyer") renderBuyerPortal();
}

function trustBlockHTML(summary) {
  if (!summary || !summary.count) {
    return `<div class="trust-score"><b>—</b><span>${escapeHTML((summary && summary.label) || "No ratings yet")}</span></div>
      <small>${escapeHTML((summary && summary.note) || "Trust score appears after the first completed order is rated.")}</small>`;
  }
  const labels = { on_time_payment: "On-time payment", order_completion: "Order completion", no_cancellation: "No cancellation", overall: "Overall" };
  return `<div class="trust-score"><b>${summary.overall}</b><span>${escapeHTML(summary.label)}</span></div>
    <small>${escapeHTML(summary.note)}</small>
    <div class="trust-criteria">${Object.entries(labels).map(([key, label]) =>
      `<div><span>${label}</span><b>${summary.criteria[key] === null ? "—" : summary.criteria[key]}</b></div>`).join("")}</div>`;
}

async function renderTrust(elementId, subjectType, subjectName) {
  const element = document.getElementById(elementId);
  if (!element) return;
  try {
    const data = await api(`/api/ratings?subject_type=${encodeURIComponent(subjectType)}&subject_name=${encodeURIComponent(subjectName)}`);
    element.innerHTML = trustBlockHTML(data.summary);
  } catch { element.innerHTML = trustBlockHTML(null); }
}

function orderRowHTML(order, extraChips) {
  const chips = [`<span class="status-chip">${escapeHTML(order.payment_state_detail ? order.payment_state_detail.label : (order.payment_state || "").replace(/_/g, " "))}</span>`];
  if (order.dispute_status && order.dispute_status !== "none") chips.push(`<span class="status-chip pending">${escapeHTML(order.dispute_status_label || "Under review")}</span>`);
  if (order.settlement && order.settlement.status !== "pending") chips.push(`<span class="status-chip ${order.settlement.status === "complete" ? "verified" : "pending"}">${escapeHTML(order.settlement.label)}</span>`);
  return `<div class="portal-row clickable" data-open-order="${escapeHTML(order.order_code)}">
      <div><b>${escapeHTML(order.order_code)}</b><small>${escapeHTML(order.customer_name || "")} · ${escapeHTML(order.payment_method)}</small>
      <div class="row-chips">${chips.concat(extraChips || []).join("")}</div></div>
      <span class="row-value">₹${Math.round(order.total)}</span>
    </div>`;
}

function bindOrderRows(container) {
  container.querySelectorAll("[data-open-order]").forEach((row) =>
    row.addEventListener("click", () => openOrderDetail(row.dataset.openOrder)));
}

async function submitListing(event) {
  event.preventDefault();
  if (!state.user || state.user.role !== "farmer") {
    showToast("Only a Farmer / FPO account can publish a crop listing.");
    return;
  }
  const form = event.currentTarget, message = $("#listingMessage"), photo = $("#cropPhoto").files[0];
  const payload = collectListingPayload(form);
  if (photo) {
    if (photo.size > 5 * 1024 * 1024) { message.textContent = "Please choose a crop image below 5 MB."; return; }
    payload.image_data = await compressImage(photo, state.lowData ? 720 : 1100);
  }
  try {
    const result = await api("/api/products", { method: "POST", body: JSON.stringify(payload) });
    message.className = "form-message success"; message.textContent = result.message;
    resetListingForm(form);
    await loadProducts();
    window.setTimeout(() => $("#listingModal").close(), 900);
    showToast("Your crop listing is live for buyer discovery.");
  } catch (error) {
    // A failed publish is the exact moment a farmer on a weak connection needs
    // the draft kept, so the listing is saved locally rather than lost.
    if (!navigator.onLine || /fetch|network|failed/i.test(error.message)) {
      saveOfflineDraft(payload);
      message.className = "form-message success";
      message.textContent = t("draftSaved");
      resetListingForm(form);
      window.setTimeout(() => $("#listingModal").close(), 1100);
      return;
    }
    message.className = "form-message"; message.textContent = error.message;
  }
}

function resetListingForm(form) {
  form.reset();
  $("#photoHint").innerHTML = "Upload a clear crop photo <b>＋</b>";
  form.elements.harvest_date.value = new Date().toISOString().slice(0, 10);
  renderChecklist("");
}

async function checkout(event) {
  event.preventDefault();
  const message = $("#checkoutMessage");
  if (!state.user || state.user.role !== "buyer") {
    message.className = "form-message";
    message.textContent = "Please log in with a Buyer / Consumer account before checkout.";
    return;
  }
  if (!state.cart.length) { message.textContent = "Add at least one fresh item before checkout."; return; }
  const payload = Object.fromEntries(new FormData(event.currentTarget).entries());
  payload.items = state.cart.map((item) => ({ id: item.id, title: item.title, price: item.price, quantity: item.quantity, unit: item.unit }));
  payload.buyer_user_id = state.user.id;
  try {
    const result = await api("/api/orders", { method: "POST", body: JSON.stringify(payload) });
    message.className = "form-message success";
    message.textContent = `Order ${result.order.order_code} created. ${payload.payment_method === "COD" ? "Pay at delivery." : "Connect your payment gateway credentials to collect live payments."}`;
    state.cart = []; renderCart(); event.currentTarget.reset(); showToast("Order reserved in today’s delivery cluster.");
  } catch (error) { message.className = "form-message"; message.textContent = error.message; }
}


async function openDashboard() {
  if (!state.user) { openAuthModal("signup"); return; }
  const user = state.user;
  $("#dashboardTitle").textContent = `${user.name}'s dashboard`;
  $("#dashboardSubtitle").textContent = user.role === "farmer"
    ? "Manage your harvest, inventory and marketplace visibility."
    : "Track your purchases and see how much you save by buying direct.";
  $("#dashboardStats").innerHTML = "";
  $("#dashboardBody").innerHTML = '<p class="empty-cart">Loading your marketplace activity…</p>';
  $("#dashboardModal").showModal();
  try {
    const data = await api(`/api/dashboard?name=${encodeURIComponent(user.name)}&role=${encodeURIComponent(user.role)}`);
    const stats = data.stats || {};
    const statItems = user.role === "farmer"
      ? [["Listings", stats.listings], ["Verified", stats.verified], ["Inventory", stats.inventory_units], ["Orders", stats.orders_visible]]
      : [["Orders", stats.orders], ["Total spent", `₹${Number(stats.total_spent).toLocaleString("en-IN")}`], ["Active", stats.active_orders], ["Items", stats.items]];
    $("#dashboardStats").innerHTML = statItems.map(([label, value]) =>
      `<div class="dashboard-stat"><b>${escapeHTML(String(value))}</b><span>${escapeHTML(label)}</span></div>`).join("");
    if (user.role === "farmer") {
      const products = data.products || [];
      $("#dashboardBody").innerHTML = `
        <div class="dashboard-section-title"><h3>My crop listings</h3><span>${products.length} listing${products.length === 1 ? "" : "s"}</span></div>
        <div class="dashboard-list">${products.length ? products.map((item) => `
          <div class="dashboard-row">
            <div><strong>${escapeHTML(item.title)}</strong><small>${escapeHTML(item.farm_location)} · ${Number(item.inventory).toLocaleString("en-IN")} ${escapeHTML(item.unit)} available</small></div>
            <span class="status-chip ${item.is_verified ? "verified" : "pending"}">${item.is_verified ? "✓ Verified" : "Pending review"}</span>
          </div>`).join("") : '<p class="empty-cart">No listings yet. Use “List your harvest” to add one.</p>'}</div>
        <div class="dashboard-note">Verified listings appear first in the marketplace. Your crop inventory starts reducing as the marketplace order workflow is connected.</div>`;
    } else {
      const orders = data.orders || [];
      $("#dashboardBody").innerHTML = `
        <div class="dashboard-section-title"><h3>My orders</h3><span>${orders.length} order${orders.length === 1 ? "" : "s"}</span></div>
        <div class="dashboard-list">${orders.length ? orders.map((order) => `
          <div class="dashboard-row order-row">
            <div><strong>${escapeHTML(order.order_code)}</strong><small>${escapeHTML(order.address)}</small></div>
            <div class="order-meta"><b>₹${Number(order.total).toLocaleString("en-IN")}</b><span class="status-chip">${escapeHTML(order.fulfilment_status.replaceAll("_"," "))}</span></div>
          </div>`).join("") : '<p class="empty-cart">No orders yet. Browse the marketplace and buy directly from a farmer.</p>'}</div>
        <div class="dashboard-note">Direct marketplace pricing and clustered fulfilment are designed to reduce avoidable intermediary and delivery costs.</div>`;
    }
  } catch (error) {
    $("#dashboardBody").innerHTML = `<p class="form-message">${escapeHTML(error.message)}</p>`;
  }
}


/* ---------------- Portal navigation ---------------- */
const PORTAL_TITLES = {
  home: "KrishiSetu — From farm, fairly",
  marketplace: "Marketplace — KrishiSetu",
  intelligence: "Price & demand forecast — KrishiSetu",
  logistics: "Logistics — KrishiSetu",
  farmer: "Farmer portal — KrishiSetu",
  buyer: "Buyer portal — KrishiSetu",
};

function showPortal(name) {
  const target = document.getElementById(`portal-${name}`);
  if (!target) return;
  state.portal = name;
  document.querySelectorAll(".portal").forEach((portal) => portal.classList.toggle("active", portal === target));
  document.querySelectorAll(".portal-link").forEach((link) => link.classList.toggle("active", link.dataset.portal === name));
  document.title = PORTAL_TITLES[name] || PORTAL_TITLES.home;
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (name === "intelligence" && !state.forecast) loadForecast("Tomato").catch((error) => showToast(error.message));
  if (name === "farmer") renderFarmerPortal();
  if (name === "buyer") renderBuyerPortal();
  if (name === "logistics" && state.map && window.google) google.maps.event.trigger(state.map, "resize");
}

/* ---------------- Role portals ---------------- */
function statCard(value, label) { return `<div><b>${value}</b><small>${label}</small></div>`; }

async function renderFarmerPortal() {
  const locked = $("#farmerLocked"), content = $("#farmerContent");
  const isFarmer = state.user && state.user.role === "farmer";
  locked.hidden = isFarmer; content.hidden = !isFarmer;
  if (!isFarmer) {
    locked.querySelector("h3").textContent = state.user ? "This portal is for farmers and FPOs" : "Sign in as a farmer or FPO";
    locked.querySelector("p").textContent = state.user
      ? `You are signed in as a buyer. Switch to the buyer portal, or create a farmer account to list produce.`
      : "Create a farmer account to list produce, track inventory and read the demand forecast before you sow.";
    return;
  }
  $("#farmerGreeting").innerHTML = `${escapeHTML(state.user.name.split(" ")[0])}'s harvest, <em>your price.</em>`;
  try {
    const [data, signals] = await Promise.all([
      api(`/api/dashboard?name=${encodeURIComponent(state.user.name)}&role=farmer`),
      api("/api/forecast/signals"),
    ]);
    $("#farmerStats").innerHTML = [
      statCard(data.stats.listings, "ACTIVE LISTINGS"),
      statCard(data.stats.verified, "VERIFIED"),
      statCard(data.stats.inventory_units, "INVENTORY UNITS"),
      statCard(data.stats.orders_visible, "ORDERS IN NETWORK"),
    ].join("");
    $("#farmerListings").innerHTML = data.products.length
      ? data.products.map((product) => {
          const quality = product.quality || {};
          const chips = [];
          if (quality.grade) chips.push(`<span class="status-chip ${quality.grade_source === "fpo_verified" ? "verified" : ""}">${escapeHTML(quality.grade_label)} · ${escapeHTML(quality.grade_source_label)}</span>`);
          else chips.push('<span class="status-chip pending">Not graded</span>');
          const steps = (product.post_harvest && product.post_harvest.steps) || [];
          const done = steps.filter((step) => step.done).length;
          if (steps.length) chips.push(`<span class="status-chip">Post-harvest ${done}/${steps.length}</span>`);
          return `<div class="portal-row clickable" data-open-product="${product.id}"><div><b>${escapeHTML(product.title)}</b><small>${product.inventory} ${escapeHTML(product.unit)} left • harvested ${escapeHTML(product.harvest_date)}${product.is_organic ? " • organic" : ""}</small><div class="row-chips">${chips.join("")}</div></div><span class="row-value">₹${Math.round(product.price)}/${escapeHTML(product.unit)}</span></div>`;
        }).join("")
      : `<div class="portal-empty">No listings yet. Use “List your harvest” to publish your first crop.</div>`;
    $("#farmerListings").querySelectorAll("[data-open-product]").forEach((row) =>
      row.addEventListener("click", () => openProductDetail(Number(row.dataset.openProduct))));

    const sales = data.sales || [];
    $("#farmerSales").innerHTML = sales.length
      ? sales.map((order) => orderRowHTML(order)).join("")
      : `<div class="portal-empty">No sales yet. Orders containing your listings appear here with their settlement status.</div>`;
    bindOrderRows($("#farmerSales"));

    const disputes = data.disputes || [];
    $("#farmerDisputes").innerHTML = disputes.length
      ? disputes.map((dispute) => `<div class="portal-row clickable" data-open-order="${escapeHTML(dispute.order_code)}"><div><b>${escapeHTML(dispute.order_code)}</b><small>${escapeHTML(dispute.reason)} • raised by ${escapeHTML(dispute.raised_by)}</small><div class="row-chips"><span class="status-chip pending">Under review</span></div></div><span class="row-value">₹${Math.round(dispute.order_total || 0)}</span></div>`).join("")
      : `<div class="portal-empty">No open quality disputes.</div>`;
    bindOrderRows($("#farmerDisputes"));

    renderTrust("farmerRating", "fpo", state.user.name);
    renderDrafts();
    if (state.user.is_fpo) renderVerificationQueue();
    else $("#verificationQueueWrap").classList.add("hidden");

    $("#farmerSignals").innerHTML = signals.signals.slice(0, 4).map((signal) =>
      `<li><div><b>${escapeHTML(signal.crop)}</b></div><span class="signal-meta">${signal.demand_label} • ${signal.change_percent > 0 ? "+" : ""}${signal.change_percent}%</span></li>`).join("");
  } catch (error) { showToast(error.message); }
}

/* Only an FPO account sees this: it lists other members' ungraded lots so the
   collective can inspect them and record a verified grade. */
async function renderVerificationQueue() {
  const wrap = $("#verificationQueueWrap"), list = $("#verificationQueue");
  if (!wrap || !list) return;
  wrap.classList.remove("hidden");
  try {
    const data = await api(`/api/quality/pending?farmer=${encodeURIComponent(state.user.name)}`);
    list.innerHTML = data.products.length
      ? data.products.map((product) => {
          const quality = product.quality || {};
          return `<div class="portal-row"><div><b>${escapeHTML(product.title)}</b><small>${escapeHTML(product.farmer_name)} · ${escapeHTML(product.farm_location)}</small>
            <div class="row-chips"><span class="status-chip">${escapeHTML(quality.grade ? `${quality.grade_label} declared` : "Not graded")}</span></div></div>
            <div class="order-meta"><select data-verify-grade="${product.id}" aria-label="Verified grade">
              <option value="">Grade…</option><option value="A">A</option><option value="B">B</option><option value="C">C</option>
            </select><button class="button button-dark" data-verify="${product.id}" type="button">Verify</button></div></div>`;
        }).join("")
      : `<div class="portal-empty">No lots are waiting for verification right now.</div>`;
    list.querySelectorAll("[data-verify]").forEach((button) => button.addEventListener("click", async () => {
      const productId = button.dataset.verify;
      const grade = document.querySelector(`[data-verify-grade="${productId}"]`).value;
      if (!grade) { showToast("Choose the grade you observed before verifying."); return; }
      button.disabled = true;
      try {
        const result = await api("/api/quality/verify", { method: "POST", body: JSON.stringify({ user: state.user, product_id: Number(productId), grade }) });
        showToast(result.message);
        await Promise.all([loadProducts(), renderVerificationQueue()]);
      } catch (error) { showToast(error.message); button.disabled = false; }
    }));
  } catch (error) { list.innerHTML = `<div class="portal-empty">${escapeHTML(error.message)}</div>`; }
}

async function renderBuyerPortal() {
  const locked = $("#buyerLocked"), content = $("#buyerContent");
  const isBuyer = state.user && state.user.role === "buyer";
  locked.hidden = isBuyer; content.hidden = !isBuyer;
  if (!isBuyer) {
    locked.querySelector("h3").textContent = state.user ? "This portal is for buyers" : "Sign in as a buyer";
    locked.querySelector("p").textContent = state.user
      ? "You are signed in as a farmer. Switch to the farmer portal, or create a buyer account to place orders."
      : "Create a buyer account to track orders, review spending and place bulk orders with FPOs.";
    return;
  }
  $("#buyerGreeting").innerHTML = `${escapeHTML(state.user.name.split(" ")[0])}'s basket, <em>fair price.</em>`;
  try {
    const data = await api(`/api/dashboard?name=${encodeURIComponent(state.user.name)}&role=buyer`);
    $("#buyerStats").innerHTML = [
      statCard(data.stats.orders, "ORDERS PLACED"),
      statCard(`₹${Math.round(data.stats.total_spent)}`, "TOTAL SPENT"),
      statCard(data.stats.active_orders, "IN TRANSIT"),
      statCard(data.stats.items, "ITEMS BOUGHT"),
    ].join("");
    $("#buyerOrders").innerHTML = data.orders.length
      ? data.orders.map((order) => orderRowHTML(order)).join("")
      : `<div class="portal-empty">No orders yet. Browse the marketplace to place your first order.</div>`;
    bindOrderRows($("#buyerOrders"));
    renderTrust("buyerRating", "buyer", state.user.name);
    const deals = [...state.products].sort((a, b) => (b.market_price - b.price) - (a.market_price - a.price)).slice(0, 4);
    $("#buyerDeals").innerHTML = deals.map((product) => {
      const saving = Math.round((1 - product.price / product.market_price) * 100);
      return `<div class="portal-row"><div><b>${escapeHTML(product.title)}</b><small>${escapeHTML(product.farmer_name)}</small></div><span class="row-value">${saving}% off</span></div>`;
    }).join("");
  } catch (error) { showToast(error.message); }
}

/* ---------------- Demand forecast ---------------- */
async function loadForecast(crop) {
  const data = await api(`/api/forecast?crop=${encodeURIComponent(crop)}`);
  state.forecast = data;
  const selector = $("#forecastSelector");
  if (selector && !selector.options.length) {
    selector.innerHTML = data.crops.map((item) => `<option value="${escapeHTML(item)}">${escapeHTML(item)}</option>`).join("");
  }
  if (selector) selector.value = data.crop;
  $("#forecastCrop").textContent = data.crop;
  $("#forecastNow").textContent = `₹${data.current_farm_price}`;
  $("#forecastNext").textContent = `₹${data.projected_farm_price}`;
  const delta = $("#forecastDelta");
  delta.textContent = `${data.change_percent > 0 ? "+" : ""}${data.change_percent}% projected`;
  delta.className = `forecast-delta ${data.direction === "rising" ? "up" : data.direction === "falling" ? "down" : "flat"}`;
  $("#forecastMethod").textContent = `${data.method}. Confidence: ${data.confidence}.`;
  $("#forecastAdvice").textContent = data.advice;
  $("#demandFill").style.width = `${data.demand_index}%`;
  $("#demandLabel").textContent = data.demand_label;
  $("#demandIndex").textContent = `index ${data.demand_index}/100`;
  $("#demandNote").textContent = data.demand_note;
  $("#forecastDisclaimer").textContent = data.disclaimer;
  renderDirectional(data);
  drawForecastChart(data);
  try {
    const signals = await api("/api/forecast/signals");
    $("#signalList").innerHTML = signals.signals.slice(0, 5).map((signal) =>
      `<li><div><b>${escapeHTML(signal.crop)}</b></div><span class="signal-meta">${signal.demand_label} • ₹${signal.projected_farm_price}</span></li>`).join("");
  } catch { /* the panel above is still useful without the ranking */ }
}

/* A forecast is a direction and a range, not a promised price. This panel is
   what a farmer should read; the exact projected number stays above it as
   supporting detail rather than as the headline. */
function renderDirectional(data) {
  const directional = data.directional;
  if (!directional) return;
  const trendKey = { Upward: "upward", Downward: "downward", Stable: "stable" }[directional.trend_label] || "stable";
  const levelKey = { High: "high", Medium: "medium", Low: "low" };
  $("#dirTrend").textContent = `${directional.trend_symbol} ${t(trendKey)}`;
  $("#dirTrend").className = directional.trend_tone === "up" ? "up" : directional.trend_tone === "down" ? "down" : "";
  $("#dirRange").textContent = directional.expected_range_text;
  $("#dirDemand").textContent = t(levelKey[directional.demand_level] || "medium");
  $("#dirConfidence").textContent = t(levelKey[directional.confidence_level] || "medium");
  $("#dirNote").textContent = `${directional.headline} ${directional.confidence_note}`;
  renderSourceStrip(data.provenance);
}

function renderSourceStrip(provenance) {
  if (!provenance) return;
  $("#sourceBadge").textContent = provenance.label;
  $("#sourceIntegration").textContent = `${provenance.detail} ${provenance.integration_note}`;
  const statusLabels = { planned: "Planned", adapter_ready: "Adapter ready", future: "Future" };
  $("#sourceList").innerHTML = (provenance.sources || []).map((source) =>
    `<li><b>${escapeHTML(source.name)}</b><small>${escapeHTML(source.role)}</small><span>${escapeHTML(statusLabels[source.status] || source.status)}</span></li>`).join("");
}

function drawForecastChart(data) {
  const svg = $("#forecastChart");
  if (!svg) return;
  const width = 640, height = 250, left = 34, right = 12, top = 14, bottom = 26;
  const history = data.history.map((point) => point.farm_price);
  const projected = data.projections.map((point) => point.value);
  const lower = data.projections.map((point) => point.lower), upper = data.projections.map((point) => point.upper);
  const all = [...history, ...lower, ...upper];
  const min = Math.min(...all) * .94, max = Math.max(...all) * 1.06;
  const total = history.length + projected.length - 1;
  const x = (index) => left + (index / total) * (width - left - right);
  const y = (value) => top + (1 - (value - min) / (max - min || 1)) * (height - top - bottom);

  const historyPath = history.map((value, index) => `${index ? "L" : "M"}${x(index).toFixed(1)} ${y(value).toFixed(1)}`).join(" ");
  const linkIndex = history.length - 1;
  const forecastPath = [`M${x(linkIndex).toFixed(1)} ${y(history[linkIndex]).toFixed(1)}`]
    .concat(projected.map((value, index) => `L${x(linkIndex + index + 1).toFixed(1)} ${y(value).toFixed(1)}`)).join(" ");
  const bandPath = [`M${x(linkIndex).toFixed(1)} ${y(history[linkIndex]).toFixed(1)}`]
    .concat(upper.map((value, index) => `L${x(linkIndex + index + 1).toFixed(1)} ${y(value).toFixed(1)}`))
    .concat(lower.slice().reverse().map((value, index) => `L${x(total - index).toFixed(1)} ${y(value).toFixed(1)}`))
    .concat(["Z"]).join(" ");

  const ticks = [min, (min + max) / 2, max].map((value) =>
    `<line class="chart-axis" x1="${left}" y1="${y(value).toFixed(1)}" x2="${width - right}" y2="${y(value).toFixed(1)}" />` +
    `<text class="chart-label" x="4" y="${(y(value) + 3).toFixed(1)}">₹${Math.round(value)}</text>`).join("");

  const dots = history.map((value, index) => `<circle class="chart-dot-direct" cx="${x(index).toFixed(1)}" cy="${y(value).toFixed(1)}" r="3.5" />`).join("")
    + projected.map((value, index) => `<circle class="chart-dot-forecast" cx="${x(linkIndex + index + 1).toFixed(1)}" cy="${y(value).toFixed(1)}" r="3.5" />`).join("");

  const todayLabel = `<text class="chart-label" x="${x(linkIndex).toFixed(1)}" y="${height - 8}" text-anchor="middle">today</text>`;
  const endLabel = `<text class="chart-label" x="${x(total).toFixed(1)}" y="${height - 8}" text-anchor="end">${data.projections[data.projections.length - 1].date.slice(5)}</text>`;
  const startLabel = `<text class="chart-label" x="${left}" y="${height - 8}" text-anchor="start">${data.history[0].date.slice(5)}</text>`;

  svg.innerHTML = ticks + `<path class="forecast-band" d="${bandPath}" />`
    + `<path class="direct-line" d="${historyPath}" /><path class="forecast-line" d="${forecastPath}" />`
    + `<line class="chart-axis" x1="${x(linkIndex).toFixed(1)}" y1="${top}" x2="${x(linkIndex).toFixed(1)}" y2="${height - bottom}" stroke-dasharray="3 4" />`
    + dots + startLabel + todayLabel + endLabel;
}

/* ---------------- Welcome screen ---------------- */
const WELCOME_PORTALS = {
  farmer: [
    { icon: "☘", title: "Farmer portal", note: "List produce, track inventory, read demand" },
    { icon: "⌁", title: "Price & forecast", note: "See where prices are heading before you sow" },
    { icon: "♧", title: "Logistics", note: "Grouped pickups from your nearest hub" },
  ],
  buyer: [
    { icon: "⌑", title: "Marketplace", note: "Buy direct from verified farmers and FPOs" },
    { icon: "◉", title: "Buyer portal", note: "Track orders and spending in one place" },
    { icon: "⌁", title: "Price & forecast", note: "Compare direct prices against retail" },
  ],
};

function showWelcome(user, returning) {
  const overlay = $("#welcomeOverlay");
  const first = user.name.trim().split(/\s+/)[0];
  $("#welcomeKicker").textContent = returning ? "WELCOME BACK" : "WELCOME TO KRISHISETU";
  $("#welcomeTitle").innerHTML = returning ? `Good to see you, <em>${escapeHTML(first)}.</em>` : `Welcome, <em>${escapeHTML(first)}.</em>`;
  $("#welcomeLede").textContent = returning
    ? (user.role === "farmer" ? "Your listings and demand signals are ready." : "Your orders and today's best-value produce are ready.")
    : (user.role === "farmer" ? "Your farmer account is set up. Here's what you can do from here." : "Your buyer account is set up. Here's what you can do from here.");
  $("#welcomePortals").innerHTML = (WELCOME_PORTALS[user.role] || []).map((item) =>
    `<div class="welcome-portal-item"><span>${item.icon}</span><div><b>${escapeHTML(item.title)}</b><small>${escapeHTML(item.note)}</small></div></div>`).join("");
  $("#welcomeEnter").innerHTML = `${user.role === "farmer" ? "Open farmer portal" : "Open buyer portal"} <span>→</span>`;
  overlay.classList.add("show");
}

function closeWelcome(openPortal) {
  $("#welcomeOverlay").classList.remove("show");
  if (openPortal && state.user) showPortal(state.user.role === "farmer" ? "farmer" : "buyer");
}

/* ---------------- Assistant ---------------- */

/* ---- Speech output (SpeechSynthesis) ---- */
const SPEECH_KEY = "krishisetu_speak_replies";

function speechSupported() {
  return typeof window !== "undefined" && "speechSynthesis" in window && typeof SpeechSynthesisUtterance === "function";
}

/* Indian-language voices load asynchronously in most browsers, so this is
   called again on the voiceschanged event rather than resolved once. */
function pickVoice(locale) {
  try {
    const voices = window.speechSynthesis.getVoices() || [];
    if (!voices.length) return null;
    const lang = locale.toLowerCase();
    const base = lang.split("-")[0];
    return voices.find((voice) => voice.lang && voice.lang.toLowerCase() === lang)
      || voices.find((voice) => voice.lang && voice.lang.toLowerCase().startsWith(base))
      || null;
  } catch { return null; }
}

function stopSpeaking() {
  if (!speechSupported()) return;
  try { window.speechSynthesis.cancel(); } catch { /* ignore */ }
  state.speaking = false;
  document.querySelectorAll(".chat-listen.speaking").forEach((button) => {
    button.classList.remove("speaking");
    button.textContent = "🔊";
  });
}

function speak(text, locale, button) {
  if (!speechSupported()) {
    showToast("This browser cannot read replies aloud. Chrome or Edge on Android usually can.");
    return;
  }
  stopSpeaking();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = locale || state.lastSpeechLocale || "en-IN";
  const voice = pickVoice(utterance.lang);
  if (voice) utterance.voice = voice;
  else if (utterance.lang.startsWith("hi")) {
    // No Hindi voice installed: say so once rather than reading Hindi with an
    // English voice, which is unintelligible.
    showToast("No Hindi voice is installed on this device, so playback may sound wrong.");
  }
  utterance.rate = 0.95;
  utterance.onstart = () => { state.speaking = true; if (button) { button.classList.add("speaking"); button.textContent = "⏹"; } };
  const finish = () => { state.speaking = false; if (button) { button.classList.remove("speaking"); button.textContent = "🔊"; } };
  utterance.onend = finish;
  utterance.onerror = () => { finish(); showToast("Could not play the reply aloud."); };
  try { window.speechSynthesis.speak(utterance); }
  catch { finish(); showToast("Could not play the reply aloud."); }
}

function setSpeakReplies(enabled, announce) {
  state.speakReplies = Boolean(enabled);
  const button = $("#chatSpeakToggle");
  if (button) {
    button.setAttribute("aria-pressed", String(state.speakReplies));
    button.textContent = state.speakReplies ? "🔊" : "🔈";
    button.title = state.speakReplies ? "Stop reading replies aloud" : "Read replies aloud";
  }
  if (!state.speakReplies) stopSpeaking();
  try { localStorage.setItem(SPEECH_KEY, state.speakReplies ? "1" : "0"); } catch { /* private mode */ }
  if (announce) showToast(state.speakReplies ? "Replies will be read aloud." : "Replies will no longer be read aloud.");
}

/* ---- Chat rendering ---- */
function appendChat(text, who, meta) {
  const log = $("#chatLog");
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble ${who}`;
  const body = document.createElement("span");
  body.className = "chat-text";
  body.textContent = text;
  bubble.appendChild(body);

  if (who.startsWith("bot") && !who.includes("typing") && meta !== false) {
    const tools = document.createElement("div");
    tools.className = "chat-tools";
    if (meta && meta.sourceLabel) {
      const tag = document.createElement("span");
      tag.className = `chat-source ${meta.sourceClass || ""}`;
      tag.textContent = meta.sourceLabel;
      tools.appendChild(tag);
    }
    if (speechSupported()) {
      const listen = document.createElement("button");
      listen.type = "button";
      listen.className = "chat-listen";
      listen.textContent = "🔊";
      listen.title = "Listen to this reply";
      listen.setAttribute("aria-label", "Listen to this reply");
      listen.addEventListener("click", () => {
        if (listen.classList.contains("speaking")) { stopSpeaking(); return; }
        speak(text, (meta && meta.locale) || state.lastSpeechLocale, listen);
      });
      tools.appendChild(listen);
    }
    if (tools.children.length) bubble.appendChild(tools);
  }

  log.appendChild(bubble);
  log.scrollTop = log.scrollHeight;
  return bubble;
}

function renderChatSuggestions(suggestions) {
  $("#chatSuggestions").innerHTML = (suggestions || []).map((item) =>
    `<button class="chat-chip" type="button">${escapeHTML(item)}</button>`).join("");
}

/* Answers from the database are labelled differently from answers written by
   the model, so a user can tell which is which. */
function sourceMeta(result) {
  const locale = result.speech_locale || "en-IN";
  if (result.source === "gemini") return { sourceLabel: "AI answer", sourceClass: "ai", locale };
  if (result.source === "rules_fallback") return { sourceLabel: "Offline answer", sourceClass: "offline", locale };
  if (result.source === "unavailable") return { sourceLabel: "Unavailable", sourceClass: "offline", locale };
  return { sourceLabel: "Live platform data", sourceClass: "live", locale };
}

async function sendChat(message) {
  if (!message.trim()) return;
  stopSpeaking();
  appendChat(message, "user", false);
  $("#chatInput").value = "";
  renderChatSuggestions([]);
  const typing = appendChat("Thinking…", "bot typing", false);
  try {
    const result = await api("/api/chat", {
      method: "POST",
      body: JSON.stringify({
        message,
        user: state.user,
        // Recent turns give the model follow-up context ("and in sandy soil?").
        history: state.chatHistory.slice(-6),
      }),
    });
    typing.remove();
    const meta = sourceMeta(result);
    state.lastSpeechLocale = meta.locale;
    const bubble = appendChat(result.reply, "bot", meta);
    renderChatSuggestions(result.suggestions);
    state.chatHistory.push({ role: "user", text: message });
    state.chatHistory.push({ role: "model", text: result.reply });
    if (state.chatHistory.length > 12) state.chatHistory = state.chatHistory.slice(-12);
    if (state.speakReplies) speak(result.reply, meta.locale, bubble.querySelector(".chat-listen"));
  } catch (error) {
    typing.remove();
    appendChat(`Sorry, I couldn't reach the assistant: ${error.message}`, "bot", false);
  }
}

/* Tells the user honestly whether replies are local or going to an AI service. */
async function loadAssistantStatus() {
  const label = $("#chatStatus");
  if (!label) return;
  try {
    const status = await api("/api/chat/status");
    state.assistantStatus = status;
    if (status.gemini && status.gemini.configured) {
      label.textContent = "AI assistant • live data stays on this server";
    } else {
      label.textContent = "Offline assistant • no data leaves this server";
    }
  } catch { label.textContent = "Assistant ready"; }
}

function openChat() {
  state.chatOpen = true;
  $("#chatPanel").hidden = false;
  $("#chatFab").classList.add("hidden");
  if (!$("#chatLog").children.length) {
    const name = state.user ? state.user.name.split(" ")[0] : "";
    appendChat(state.user
      ? `Namaste ${name}! Ask me about prices, the demand forecast, selling, delivery or payments.`
      : "Namaste! I'm the KrishiSetu assistant. Ask me about prices, selling, buying, delivery or payments.", "bot");
    renderChatSuggestions(state.user && state.user.role === "farmer"
      ? ["What should I sow next?", "How do I list my crop?", "Tomato price forecast"]
      : ["What is KrishiSetu?", "How do I buy produce?", "How does delivery work?"]);
  }
  $("#chatInput").focus();
}

function closeChat() {
  stopSpeaking();
  state.chatOpen = false;
  $("#chatPanel").hidden = true;
  $("#chatFab").classList.remove("hidden");
}

function openListingModal() {
  $("#listingModal").showModal();
  loadQualityReference().catch(() => { /* the rest of the form still works */ });
  const titleField = document.querySelector('#listingForm [name="title"]');
  renderChecklist(titleField ? titleField.value : "");
  $("#listingOfflineHint").classList.toggle("hidden", navigator.onLine);
}

function initialiseEvents() {
  $("#languageButton").addEventListener("click", () => setLanguage(state.language === "en" ? "hi" : state.language === "hi" ? "mr" : "en"));
  $("#lowDataButton").addEventListener("click", () => applyLowData(!state.lowData, true));
  $("#cartButton").addEventListener("click", () => $("#cartModal").showModal());
  $("#openListing").addEventListener("click", openListingModal);
  $("#listingForm").addEventListener("submit", submitListing); $("#checkoutForm").addEventListener("submit", checkout);
  $("#productClose").addEventListener("click", () => $("#productModal").close());
  $("#orderClose").addEventListener("click", () => $("#orderModal").close());
  $("#gradeSelect").addEventListener("change", (event) => { event.target.dataset.touched = "1"; });
  $("#syncDraftsButton").addEventListener("click", () => syncDrafts(false));

  // Re-tailor the post-harvest checklist as the farmer names the crop.
  let cropTimer;
  const titleField = document.querySelector('#listingForm [name="title"]');
  if (titleField) titleField.addEventListener("input", () => {
    window.clearTimeout(cropTimer);
    cropTimer = window.setTimeout(() => renderChecklist(titleField.value), 400);
  });
  const categoryField = document.querySelector('#listingForm [name="category"]');
  if (categoryField) categoryField.addEventListener("change", () => renderChecklist(titleField ? titleField.value : ""));

  // Connectivity: publish anything held locally as soon as the network returns.
  window.addEventListener("online", () => {
    $("#listingOfflineHint").classList.add("hidden");
    renderDrafts();
    syncDrafts(true);
    showToast("Back online. Publishing any offline drafts.");
  });
  window.addEventListener("offline", () => {
    $("#listingOfflineHint").classList.remove("hidden");
    renderDrafts();
    showToast("You are offline. New listings will be saved as drafts on this device.");
  });

  $("#profileButton").addEventListener("click", () => {
    if (state.user) openDashboard();
    else openAuthModal("signup");
  });
  $("#dashboardClose").addEventListener("click", () => $("#dashboardModal").close());
  $("#dashboardLogout").addEventListener("click", () => {
    $("#dashboardModal").close();
    applyUser(null);
    showToast("You have been logged out.");
  });
  $("#authClose").addEventListener("click", () => $("#authModal").close());
  document.querySelectorAll(".auth-tab").forEach((button) => button.addEventListener("click", () => switchAuthTab(button.dataset.tab)));
  document.querySelectorAll(".login-method-pill").forEach((button) => button.addEventListener("click", () => switchLoginMethod(button.dataset.method)));
  $("#signupForm").addEventListener("submit", submitSignup);
  $("#loginForm").addEventListener("submit", submitLogin);
  $("#sendOtpButton").addEventListener("click", sendOtpCode);
  $("#otpForm").addEventListener("submit", submitOtpLogin);
  $("#cropPhoto").addEventListener("change", (event) => { const file = event.target.files[0]; if (file) $("#photoHint").innerHTML = `<span>✓ ${escapeHTML(file.name)}</span><b>⌁</b>`; });
  $("#categoryPills").addEventListener("click", (event) => { const button = event.target.closest("button[data-category]"); if (!button) return; state.category = button.dataset.category; document.querySelectorAll("#categoryPills button").forEach((item) => item.classList.toggle("active", item === button)); loadProducts().catch((error) => showToast(error.message)); });
  let searchTimer; $("#productSearch").addEventListener("input", () => { window.clearTimeout(searchTimer); searchTimer = window.setTimeout(() => loadProducts().catch((error) => showToast(error.message)), 250); });
  $("#cropSelector").addEventListener("change", (event) => updateIntelligence(event.target.value).catch((error) => showToast(error.message)));
  $("#optimiseRoute").addEventListener("click", optimiseRoute);
  $(".all-produce").addEventListener("click", () => { state.category = "All"; document.querySelector('#categoryPills button[data-category="All"]').click(); document.querySelector("#marketplace").scrollIntoView({ behavior: "smooth" }); });
  document.querySelectorAll("dialog").forEach((dialog) => dialog.addEventListener("click", (event) => { if (event.target === dialog) dialog.close(); }));

  // Portal navigation: any element carrying data-portal switches workspace.
  document.addEventListener("click", (event) => {
    const trigger = event.target.closest("[data-portal]");
    if (trigger) { event.preventDefault(); showPortal(trigger.dataset.portal); return; }
    const authTrigger = event.target.closest("[data-open-auth]");
    if (authTrigger) { event.preventDefault(); openAuthModal(authTrigger.dataset.openAuth); }
  });
  $("#farmerListButton").addEventListener("click", openListingModal);
  $("#forecastSelector").addEventListener("change", (event) => loadForecast(event.target.value).catch((error) => showToast(error.message)));

  // Welcome screen
  $("#welcomeEnter").addEventListener("click", () => closeWelcome(true));
  $("#welcomeSkip").addEventListener("click", () => closeWelcome(false));
  $("#welcomeOverlay").addEventListener("click", (event) => { if (event.target === $("#welcomeOverlay")) closeWelcome(false); });

  // Assistant
  $("#chatFab").addEventListener("click", openChat);
  $("#portalAssistant").addEventListener("click", openChat);
  $("#chatClose").addEventListener("click", closeChat);
  $("#chatForm").addEventListener("submit", (event) => { event.preventDefault(); sendChat($("#chatInput").value); });
  $("#chatSuggestions").addEventListener("click", (event) => { const chip = event.target.closest(".chat-chip"); if (chip) sendChat(chip.textContent); });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    if (state.chatOpen) closeChat();
    else if ($("#welcomeOverlay").classList.contains("show")) closeWelcome(false);
  });
}

async function start() {
  $("#listingForm").elements.harvest_date.value = new Date().toISOString().slice(0, 10);
  const savedUser = localStorage.getItem("krishisetu_user");
  if (savedUser) { try { applyUser(JSON.parse(savedUser)); } catch { localStorage.removeItem("krishisetu_user"); } }
  try { applyLowData(localStorage.getItem(LOW_DATA_KEY) === "1", false); } catch { /* private mode */ }
  initialiseEvents();
  setupVoiceInput();
  try { setSpeakReplies(localStorage.getItem(SPEECH_KEY) === "1", false); } catch { /* private mode */ }
  const speakToggle = $("#chatSpeakToggle");
  if (speakToggle) {
    if (!speechSupported()) { speakToggle.classList.add("unsupported"); speakToggle.title = "This browser cannot read replies aloud."; }
    speakToggle.addEventListener("click", () => {
      if (!speechSupported()) { showToast("This browser cannot read replies aloud."); return; }
      setSpeakReplies(!state.speakReplies, true);
    });
  }
  // Voice lists load lazily in most browsers.
  if (speechSupported() && typeof window.speechSynthesis.addEventListener === "function") {
    window.speechSynthesis.addEventListener("voiceschanged", () => pickVoice(state.lastSpeechLocale));
  }
  loadAssistantStatus();
  loadDrafts();
  renderDrafts();
  // Low data mode skips the Maps script entirely; the schematic route still
  // demonstrates stop sequencing without loading map tiles.
  if (state.lowData) { showSchematic(defaultStops()); drawRoute(seedRoute()); }
  else setupMap();
  if (navigator.onLine) syncDrafts(true);
  if (state.user) document.querySelectorAll(".portal-link-role").forEach((link) => { link.hidden = link.dataset.portal !== state.user.role; });
  try { await Promise.all([loadProducts(), updateIntelligence("Tomato")]); }
  catch (error) { showToast(`Could not load marketplace data: ${error.message}`); }
}
document.addEventListener("DOMContentLoaded", start);
