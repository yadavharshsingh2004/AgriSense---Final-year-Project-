let currentLang = "en";

const dictionary = {
  severity: {
    en: "Severity",
    hi: "गंभीरता",
    ur: "سنگینی",
    bh: "गंभीरता",
    sa: "गौरवता",
    gu: "તીવ્રતા",
    pa: "ਗੰਭੀਰਤਾ",
    hr: "गंभीरता",
    ne: "গম্ভীৰতা"
  },
  urgency: {
    en: "Immediate action required",
    hi: "तुरंत कार्रवाई आवश्यक है",
    ur: "فوری کارروائی ضروری ہے",
    bh: "तुरंते कार्रवाई जरूरी बा",
    sa: "शीघ्र कार्य आवश्यकम्",
    gu: "તરત પગલા લેવાની જરૂર છે",
    pa: "ਤੁਰੰਤ ਕਾਰਵਾਈ ਲੋੜੀਂਦੀ ਹੈ",
    hr: "फटाफट काम करना पड़ेगा",
    ne: "তৎক্ষণাত ব্যৱস্থা লওক"
  }
};


function toHindi(text) {
  const map = {
    "Remove": "हटाएँ",
    "destroy": "नष्ट करें",
    "infected": "संक्रमित",
    "leaves": "पत्तियां",
    "Apply": "लगाएँ",
    "fungicide": "फंगीसाइड",
    "water": "पानी",
    "Avoid": "बचें",
    "Ensure": "सुनिश्चित करें",
    "Monitor": "निगरानी रखें",
    "Immediate action required": "तुरंत कार्रवाई आवश्यक है"
  };

  let result = text;

  for (let key in map) {
    const regex = new RegExp(key, "gi");
    result = result.replace(regex, map[key]);
  }

  return result;
}

function changeLanguage() {
  currentLang = document.getElementById("languageSelect").value;
}


function speakResult(text) {
  const speech = new SpeechSynthesisUtterance(text);

  const langMap = {
    en: "en-US",
    hi: "hi-IN",
    ur: "ur-PK",
    bh: "hi-IN",
    sa: "hi-IN",
    gu: "gu-IN",
    pa: "pa-IN",
    hr: "hi-IN",
    ne: "as-IN"
  };

  speech.lang = langMap[currentLang] || "en-US";
  window.speechSynthesis.speak(speech);
}

function triggerFileInput() {
  document.getElementById("fileInput").click();
}

function handleFileUpload(event) {
  const file = event.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = function (e) {
    showImagePreview(e.target.result);
  };

  reader.readAsDataURL(file);

  document.getElementById("resultBox").style.display = "none";
  document.getElementById("loaderBox").style.display = "none";
}

function showImagePreview(imageSrc) {
  const img = document.getElementById("previewImg");
  img.src = imageSrc;
  img.style.display = "block";

  document.getElementById("uploadPlaceholder").style.display = "none";
  document.getElementById("uploadZone").classList.add("has-image");

  document.getElementById("predictBtn").disabled = false;
}

async function runPrediction() {
  showLoader(true);
  document.getElementById("resultBox").style.display = "none";
  document.getElementById("predictBtn").disabled = true;

  const loadingMessages = [
    "Analyzing image...",
    "Running disease model...",
    "Checking leaf patterns...",
    "Generating recommendations...",
  ];

  let msgIndex = 0;
  const loaderText = document.getElementById("loaderText");

  const msgInterval = setInterval(() => {
    msgIndex = (msgIndex + 1) % loadingMessages.length;
    loaderText.textContent = loadingMessages[msgIndex];
  }, 800);

  try {
    const file = document.getElementById("fileInput").files[0];

    if (!file) {
      alert("Please upload an image first");
      return;
    }

    const formData = new FormData();
    formData.append("image", file);

    const response = await fetch("http://127.0.0.1:5000/predict", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) throw new Error("Backend error");

    const result = await response.json();

    clearInterval(msgInterval);
    showLoader(false);
    document.getElementById("predictBtn").disabled = false;

    showResult({
      disease: result.disease,
      confidence: result.confidence,
      severity:
        result.severity === "Severe"
          ? "High"
          : result.severity === "Moderate"
          ? "Medium"
          : "None",
      recommendations: result.treatments,
      urgency: result.urgency
    });

  } catch (error) {
    clearInterval(msgInterval);
    showLoader(false);
    document.getElementById("predictBtn").disabled = false;

    alert("Error connecting to backend");
    console.error(error);
  }
}

function showLoader(visible) {
  document.getElementById("loaderBox").style.display = visible ? "block" : "none";
}

function showResult(data) {
  const cleanName = data.disease
    .replace(/_/g, " ")
    .replace(/\b\w/g, c => c.toUpperCase());

  document.getElementById("diseaseName").textContent = cleanName;

  document.getElementById("confidenceText").textContent =
    data.confidence.toFixed(1) + "%";

  const bar = document.getElementById("confBarFill");
  bar.style.width = "0%";
  setTimeout(() => {
    bar.style.width = data.confidence.toFixed(1) + "%";
  }, 100);

  const badge = document.getElementById("severityBadge");
  badge.textContent = dictionary.severity[currentLang] + ": " + data.severity;

  badge.className = "severity-badge";

  if (data.severity === "High") badge.classList.add("sev-high");
  else if (data.severity === "Medium") badge.classList.add("sev-medium");
  else badge.classList.add("sev-none");

  
  const urgencyEl = document.getElementById("urgencyText");
  if (urgencyEl) {
    urgencyEl.textContent =
      currentLang === "hi"
        ? toHindi(data.urgency)
        : dictionary.urgency[currentLang];
  }


  const recList = document.getElementById("recList");
  recList.innerHTML = "";

  data.recommendations.forEach(function (text) {
    const li = document.createElement("li");
    li.className = "rec-item";

    const dot = document.createElement("div");
    dot.className = "rec-dot";

    const span = document.createElement("span");
    span.textContent =
      currentLang === "hi"
        ? toHindi(text)
        : text;

    li.appendChild(dot);
    li.appendChild(span);
    recList.appendChild(li);
  });

  
  speakResult(`Disease is ${cleanName}. Severity is ${data.severity}`);

  const resultBox = document.getElementById("resultBox");
  resultBox.style.display = "block";

  resultBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
}