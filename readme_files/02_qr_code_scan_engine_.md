# Chapter 2: QR Code Scan Engine

In our first chapter, we met the [Web API Service](01_web_api_service_.md), which acts like the "front desk" of our `QR-Guard` project. It's the friendly interface where you drop off your QR code image and pick up your scan report. But what happens *after* you drop off the image? Who does the actual hard work of scanning and investigating?

That's where the **QR Code Scan Engine** comes in!

## What is the QR Code Scan Engine? (The Main Detective)

Imagine the `QR-Guard` project as a special agency designed to protect you from tricky QR codes. The [Web API Service](01_web_api_service_.md) is the receptionist, but the **QR Code Scan Engine** is like the **main detective** in this agency. Its job is to meticulously investigate every QR code you bring in.

Here's its mission:

*   **Find Hidden Clues:** It first carefully reads the QR code image to find any URLs (web links) hidden inside.
*   **Follow the Trail:** It then follows these URLs, checking if they try to "redirect" you (send you to another link, and then another, like a winding path).
*   **Check for Suspicious Signs:** It applies a set of predefined "suspicious rules" (like a detective's checklist for bad guys) to see if the URL looks fishy.
*   **Consult the Expert AI:** It even consults a special machine learning "expert" to get an advanced opinion on how risky the URL might be.
*   **Write the Report:** Finally, it gathers all its findings, gives the URL a "risk score," and delivers a clear verdict: "Safe," "Suspicious," or "Malicious."

In short, the **QR Code Scan Engine** is the brain and brawn behind `QR-Guard`'s ability to actually *scan* and *analyze* QR codes for threats.

## How to Use the QR Code Scan Engine Directly

While the [Web API Service](01_web_api_service_.md) is how most applications interact with `QR-Guard`, you can also use the **QR Code Scan Engine** directly. This is useful if you're building a part of `QR-Guard` itself or want to test its core scanning ability without the web interface.

The main function you'll use from the Scan Engine is `scan_qr`.

**Use Case:** You have an image file (e.g., `my_qr_code.png`) and you want to get a detailed scan report for it.

### Input

You provide the file path to a QR code image.

### Output

It returns a list of scan reports (in Python dictionary format), one for each URL found in the QR code.

### Example: Scanning an Image

Let's say you have a QR code image named `my_qr_code.png` in the same folder. You can use a Python script to scan it:

```python
# --- Example: scan_local_qr.py ---
from qr_scanner import scan_qr
import json # To pretty-print the output

# Path to your QR code image
image_file = "my_qr_code.png"

# Call the QR Code Scan Engine
scan_report = scan_qr(image_file)

# Print the report in an easy-to-read format
print(json.dumps(scan_report, indent=2))
```
*   `from qr_scanner import scan_qr`: This line imports our main detective function from the `qr_scanner.py` file.
*   `scan_qr(image_file)`: This is where we give the detective the QR code image to investigate.
*   `json.dumps(...)`: This just helps display the results in a neat, structured way.

If `my_qr_code.png` contained the URL `https://example.com/safe-link`, the output would look similar to what we saw in Chapter 1:

```json
[
  {
    "original_url": "https://example.com/safe-link",
    "expanded_url": "https://example.com/safe-link",
    "redirect_chain": [],
    "shortened": false,
    "phishing_score": 10,
    "verdict": "Safe",
    "reasons": []
  }
]
```

## Inside the Scan Engine: The Detective's Process

Let's go deeper and see what the **QR Code Scan Engine** (our main detective) actually does step-by-step when you hand it a QR code image.

### Step-by-Step Walkthrough

When `scan_qr(image_path)` is called:

1.  **Read the QR Image:** The engine first uses special tools to look at the image and find any QR codes. If it finds one, it "decodes" it to get the raw text or URL hidden inside.
2.  **Clean the URL:** It takes this raw URL and cleans it up, removing any extra spaces or special codes. This is the "original URL."
3.  **Follow Redirects:** It then starts investigating the "original URL." It checks if this URL immediately sends you to another URL (a redirect). If so, it follows that new URL, then the next, and so on, keeping track of the entire "redirect chain" until it reaches the final destination (the "expanded URL").
4.  **Apply Suspicious Rules:** With the final "expanded URL" in hand, it applies a checklist of [Heuristic Rules & Threat Indicators](03_heuristic_rules___threat_indicators_.md). These are simple, common-sense rules to spot suspicious patterns (like unusual domain names or keywords).
5.  **Consult the Expert AI:** The engine then sends the "expanded URL" to a special [Machine Learning Pipeline](04_machine_learning_pipeline_.md) which acts like an "expert AI." This AI looks at many complex features of the URL (extracted by [URL Feature Extraction](05_url_feature_extraction_.md)) and gives a probability of it being malicious, based on what it learned from its [Dataset Curation](06_dataset_curation_.md).
6.  **Calculate Risk Score:** Based on all the findings (redirects, suspicious rules, and the AI's opinion), the engine calculates an overall "phishing score."
7.  **Determine Verdict:** Using this score, it assigns a clear verdict: "Safe," "Suspicious," or "Malicious."
8.  **Compile Report:** Finally, it puts all this information into a detailed report for you.

Here's a simple diagram to visualize this process:

```mermaid
sequenceDiagram
    participant A as Web API Service
    participant B as QR Code Scan Engine
    participant C as Heuristic Rules
    participant D as ML Model
    participant E as Final Report

    A->>B: 1. Scan QR Image (Image Path)
    Note over B: Reads QR code, finds URL.
    B->>B: 2. Analyze Redirects
    Note over B: Follows URL path to final destination.
    B->>C: 3. Apply Heuristic Rules (URL)
    C-->>B: 4. Suspicious Reasons
    B->>D: 5. Consult ML Model (URL)
    D-->>B: 6. Risk Probability
    B->>E: 7. Compute Final Risk & Verdict
    E-->>B: 8. Detailed Report
    B-->>A: 9. Return Report
```

### The Code Behind the Detective (`qr_scanner.py`)

The heart of our **QR Code Scan Engine** lives in the `qr_scanner.py` file. Let's explore the main functions that make up our detective's process.

#### The Main `scan_qr` Function

This is the central function that orchestrates the entire scanning process:

```python
# --- File: qr_scanner.py (simplified) ---
def scan_qr(image_path):
    urls = extract_urls_from_qr(image_path) # 1. Read QR code
    results = []

    for url in urls:
        original = normalize_url(url) # Clean the URL
        expanded, redirects = analyze_redirects(original) # 2. Follow redirects
        heuristic_reasons = heuristic_analysis(expanded) # 3. Apply suspicious rules
        ml_prob = ml_score(expanded) # 4. Consult ML model

        score, verdict, reasons = compute_risk( # 5. Calculate risk & verdict
            original, expanded, redirects, heuristic_reasons, ml_prob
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
```
*   `urls = extract_urls_from_qr(image_path)`: This is the first step, finding the URL(s) inside the QR code.
*   The `for url in urls:` loop means the engine can handle QR codes that might somehow contain multiple URLs (though usually there's just one).
*   Each line inside the loop calls a different "investigation tool" or "expert." Let's look at them individually.

#### 1. Reading the QR Code (`extract_urls_from_qr`)

The first job of our detective is to actually *read* the QR code image and pull out the hidden data.

```python
# --- File: qr_scanner.py (simplified) ---
import cv2
from pyzbar.pyzbar import decode

def extract_urls_from_qr(image_path):
    image = cv2.imread(image_path) # Load the image file
    decoded = decode(image) # Decode any QR codes found
    urls = []

    for obj in decoded:
        payload = obj.data.decode(errors="ignore").strip()
        if payload.startswith(("http://", "https://")):
            urls.append(payload) # Only keep proper web links
    return urls
```
*   `cv2.imread`: This uses the `opencv` library to load the image.
*   `decode(image)`: This function from `pyzbar` does the magic of scanning the image for QR code patterns and extracting the data.
*   It then checks if the extracted data looks like a proper URL (starts with "http://" or "https://").

#### 2. Following the Trail (`analyze_redirects`)

Many malicious QR codes don't directly link to a bad site. Instead, they use a series of "redirects" to hide their true destination. Our detective diligently follows this trail.

```python
# --- File: qr_scanner.py (simplified) ---
import requests

MAX_REDIRECTS = 5 # Don't follow too many redirects (could be a loop)
TIMEOUT = 5       # Stop if a server takes too long to respond

def analyze_redirects(url):
    redirects = []
    current = url # Start with the original URL

    try:
        for _ in range(MAX_REDIRECTS):
            r = requests.head(current, allow_redirects=False, timeout=TIMEOUT)
            if r.is_redirect: # If this URL tells us to go elsewhere
                location = r.headers.get("Location") # Get the new URL
                if not location: break
                redirects.append(location) # Add it to our trail
                current = location # Now follow the new URL
            else:
                break # No more redirects, we found the final destination
    except Exception:
        pass # Ignore errors, just stop following redirects

    return current, redirects # Return final URL and the full trail
```
*   `requests.head(..., allow_redirects=False)`: This is a clever way to check a URL without actually visiting it. It just asks the server: "Where would you send me if I clicked this link?"
*   `r.is_redirect`: Checks if the server responded with a redirect instruction.
*   `r.headers.get("Location")`: Extracts the new URL from the server's response.
*   `current, redirects`: The function returns the *final* URL after all redirects (`current`) and a list of all the URLs in between (`redirects`).

#### 3. Checking for Suspicious Signs (`heuristic_analysis`)

Now, with the final (expanded) URL, the detective applies a checklist of simple, rule-based checks. These are called "heuristics." You'll learn much more about these in the next chapter, [Heuristic Rules & Threat Indicators](03_heuristic_rules___threat_indicators_.md).

```python
# --- File: qr_scanner.py (simplified) ---
from urllib.parse import urlparse
import tldextract # Helps analyze domain names

PHISH_KEYWORDS = {"login", "verify", "account"} # Examples of suspicious words
SUSPICIOUS_TLDS = {"tk", "ml", "zip"} # Examples of often-abused domain endings

def heuristic_analysis(url):
    reasons = []
    parsed = urlparse(url) # Break down the URL into parts
    ext = tldextract.extract(url) # Get domain info

    lower_url = url.lower()

    if any(k in lower_url for k in PHISH_KEYWORDS):
        reasons.append("Suspicious keyword present") # Is "login" in the URL?

    if ext.suffix in SUSPICIOUS_TLDS:
        reasons.append("Suspicious TLD") # Is it a .zip or .tk domain?

    # ... more heuristic checks (see next chapter) ...

    return reasons # List of all suspicious reasons found
```
*   This function checks for various red flags like common phishing keywords, suspicious domain endings (TLDs), or unusually long URLs.
*   Each rule that "fires" adds a reason to the `reasons` list.

#### 4. Consulting the Expert AI (`ml_score`)

For more advanced threat detection, our detective consults a specialized AI (Artificial Intelligence) expert. This expert uses machine learning to predict how likely a URL is to be malicious, based on patterns it learned from many, many previous URLs.

```python
# --- File: qr_scanner.py (simplified) ---
# This part is conditional; ML might not always be set up.
try:
    from ml_infer import predict_url
    ML_AVAILABLE = True
except Exception:
    ML_AVAILABLE = False # If we can't load the ML model, don't use it

def ml_score(url):
    if ML_AVAILABLE:
        return predict_url(url) # Ask the ML model for its prediction
    return 0.0 # If ML isn't available, assume no risk from it
```
*   `from ml_infer import predict_url`: This line tries to load the machine learning prediction function from `ml_infer.py`.
*   `predict_url(url)`: This function takes the URL, extracts special [URL Feature Extraction](05_url_feature_extraction_.md) from it, and feeds them into the trained machine learning model (which was built via the [Machine Learning Pipeline](04_machine_learning_pipeline_.md) using [Dataset Curation](06_dataset_curation_.md)). It returns a number (a probability) between 0 and 1, where higher numbers mean higher risk.

#### 5. Making a Final Judgment (`compute_risk`)

Finally, the detective brings together all the evidence: the original URL, the expanded URL, any redirects, the heuristic reasons, and the ML model's probability. It then crunches these numbers to create a total "phishing score" and assign a clear verdict.

```python
# --- File: qr_scanner.py (simplified) ---
TRUSTED_DOMAINS = {"google.com", "github.com"} # Domains we generally trust

def compute_risk(original, expanded, redirects, heuristic_reasons, ml_prob):
    score = 0
    reasons = []

    # Add points based on ML model's opinion
    ml_component = int(ml_prob * 40)
    if any(td in urlparse(expanded).netloc.lower() for td in TRUSTED_DOMAINS):
        ml_component = int(ml_component * 0.2) # Less impact for trusted sites
    score += ml_component
    if ml_prob > 0.7 and ml_component > 10:
        reasons.append("ML model flags phishing pattern")

    # Add points for redirects
    if redirects:
        score += min(len(redirects) * 8, 25)
        reasons.append("Redirect chain detected")

    # Add points for heuristic findings
    score += len(heuristic_reasons) * 7
    reasons.extend(heuristic_reasons)

    # Determine verdict based on total score
    if score >= 70:
        verdict = "Malicious"
    elif score >= 40:
        verdict = "Suspicious"
    else:
        verdict = "Safe"

    return score, verdict, reasons
```
*   This function takes all the gathered information and calculates a final score.
*   Each piece of evidence (like a redirect, a suspicious keyword, or a high ML probability) adds "points" to the score.
*   There's even a special rule to reduce the ML impact if the URL points to a known trusted domain (like `google.com`) to avoid false alarms.
*   Based on the final score, a `verdict` is assigned.

## Conclusion

The **QR Code Scan Engine** is the central component of `QR-Guard`, acting as the main investigator that takes a QR code image, deciphers its hidden URLs, meticulously analyzes them for redirects and suspicious patterns using [Heuristic Rules & Threat Indicators](03_heuristic_rules___threat_indicators_.md), and leverages the intelligence of a [Machine Learning Pipeline](04_machine_learning_pipeline_.md) to assess risk. Finally, it compiles all these findings into a comprehensive report with a clear verdict.

You've now seen how the `scan_qr` function brings together many powerful tools to keep you safe!

Next, we'll dive deeper into one of these key tools: the [Heuristic Rules & Threat Indicators](03_heuristic_rules___threat_indicators_.md) that help our detective spot suspicious signs without needing complex AI.

---


<sub><sup>[Moogambigai A](https://github.com/Moogambigai-2425) [Nikhil karthik S](https://github.com/nikhil-karthik-avvss) [Pandiarajan D](https://github.com/itz-me-pandian/)</sup></sub> <sub><sup>**References**: [[1]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/ml_infer.py), [[2]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/qr_scanner.py)</sup></sub>
