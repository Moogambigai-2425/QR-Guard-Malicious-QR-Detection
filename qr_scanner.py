import cv2
import json
import math
import requests
import tldextract
from urllib.parse import urlparse, unquote
from pyzbar.pyzbar import decode

# ============================
# CONFIG
# ============================

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl",
    "is.gd", "buff.ly", "ow.ly", "qrco.de", "q-r.to"
}

PHISH_KEYWORDS = {
    "login", "verify", "secure", "update",
    "bank", "account", "wallet", "auth"
}

SUSPICIOUS_TLDS = {
    "tk", "ml", "ga", "cf", "ru", "zip"
}

# Trusted domains to reduce false positives
TRUSTED_DOMAINS = {
    "google.com",
    "github.com",
    "chatgpt.com",
    "openai.com",
    "microsoft.com",
    "apple.com",
    "amazon.com"
}

MAX_REDIRECTS = 5
TIMEOUT = 5

# ============================
# SAFE ML IMPORT
# ============================

try:
    from ml_infer import predict_url
    ML_AVAILABLE = True
except Exception:
    ML_AVAILABLE = False

# ============================
# QR CODE PROCESSING
# ============================

def extract_urls_from_qr(image_path):
    image = cv2.imread(image_path)
    decoded = decode(image)
    urls = []

    for obj in decoded:
        payload = obj.data.decode(errors="ignore").strip()
        if payload.startswith(("http://", "https://")):
            urls.append(payload)

    return urls

# ============================
# URL UTILITIES
# ============================

def normalize_url(url):
    return unquote(url.strip())

def entropy(s):
    if not s:
        return 0
    probs = [s.count(c) / len(s) for c in set(s)]
    return -sum(p * math.log2(p) for p in probs)

# ============================
# REDIRECT ANALYSIS
# ============================

def analyze_redirects(url):
    redirects = []
    current = url

    try:
        for _ in range(MAX_REDIRECTS):
            r = requests.head(
                current,
                allow_redirects=False,
                timeout=TIMEOUT
            )
            if r.is_redirect:
                location = r.headers.get("Location")
                if not location:
                    break
                redirects.append(location)
                current = location
            else:
                break
    except Exception:
        pass

    return current, redirects

# ============================
# SHORTENER DETECTION
# ============================

def is_shortened(url):
    domain = urlparse(url).netloc.lower()
    return domain in SHORTENERS

# ============================
# HEURISTIC ANALYSIS
# ============================

def heuristic_analysis(url):
    reasons = []
    parsed = urlparse(url)
    ext = tldextract.extract(url)

    lower_url = url.lower()

    if any(k in lower_url for k in PHISH_KEYWORDS):
        reasons.append("Suspicious keyword present")

    if ext.suffix in SUSPICIOUS_TLDS:
        reasons.append("Suspicious TLD")

    subdomains = ext.subdomain.count(".") + (1 if ext.subdomain else 0)
    if subdomains >= 3:
        reasons.append("Excessive subdomains")

    if entropy(url) > 4.2:
        reasons.append("High URL entropy")

    if len(url) > 120:
        reasons.append("Unusually long URL")

    return reasons

# ============================
# ML SCORE
# ============================

def ml_score(url):
    if ML_AVAILABLE:
        return predict_url(url)
    return 0.0

# ============================
# RISK SCORING ENGINE
# ============================

def compute_risk(original, expanded, redirects, heuristic_reasons, ml_prob):
    score = 0
    reasons = []

    domain = urlparse(expanded).netloc.lower()

    # ---- ML COMPONENT (calibrated) ----
    ml_component = int(ml_prob * 40)

    # Reduce ML impact for trusted domains
    if any(td in domain for td in TRUSTED_DOMAINS):
        ml_component = int(ml_component * 0.2)

    score += ml_component

    if ml_prob > 0.7 and ml_component > 10:
        reasons.append("ML model flags phishing pattern")

    # ---- Shortener abuse ----
    if is_shortened(original):
        score += 15
        reasons.append("URL shortener detected")

    # ---- Redirect abuse ----
    if redirects:
        score += min(len(redirects) * 8, 25)
        reasons.append("Redirect chain detected")

    # ---- Heuristics ----
    score += len(heuristic_reasons) * 7
    reasons.extend(heuristic_reasons)

    # ---- Verdict mapping ----
    if score >= 70:
        verdict = "Malicious"
    elif score >= 40:
        verdict = "Suspicious"
    else:
        verdict = "Safe"

    return score, verdict, reasons

# ============================
# MAIN SCAN FUNCTION
# ============================

def scan_qr(image_path):
    urls = extract_urls_from_qr(image_path)
    results = []

    for url in urls:
        original = normalize_url(url)
        expanded, redirects = analyze_redirects(original)
        heuristic_reasons = heuristic_analysis(expanded)
        ml_prob = ml_score(expanded)

        score, verdict, reasons = compute_risk(
            original,
            expanded,
            redirects,
            heuristic_reasons,
            ml_prob
        )

        results.append({
            "original_url": original,
            "expanded_url": expanded,
            "redirect_chain": redirects,
            "shortened": is_shortened(original),
            "phishing_score": score,
            "verdict": verdict,
            "reasons": reasons
        })

    return results

# ============================
# CLI ENTRY POINT
# ============================

if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python qr_scanner.py <qr_image>")
        sys.exit(1)

    output = scan_qr(sys.argv[1])
    print(json.dumps(output, indent=2))
