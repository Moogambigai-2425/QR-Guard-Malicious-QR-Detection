# Chapter 3: Heuristic Rules & Threat Indicators

In our previous chapter, we explored the [QR Code Scan Engine](02_qr_code_scan_engine_.md), which acts as the main detective of our `QR-Guard` system. We learned that this engine performs many tasks, from reading the QR code and following redirects to consulting an expert AI. But before it even talks to the AI, our detective uses a quick, common-sense checklist to spot obvious danger signs.

This chapter is all about that checklist: **Heuristic Rules & Threat Indicators**.

## What are Heuristic Rules & Threat Indicators? (The Quick Security Check)

Imagine you're entering a secure building. Before you go through the advanced metal detectors and biometric scans (which take more time and specialized equipment), a security guard might do a quick visual check:
*   "Are you wearing a suspicious mask?"
*   "Do you have a large, unusually shaped bag?"
*   "Are you trying to sneak in through a service entrance?"

These are simple, predefined rules based on common patterns of suspicious behavior. They don't require complex analysis, but they can quickly flag obvious threats.

In `QR-Guard`, **Heuristic Rules & Threat Indicators** work exactly like this quick security check for URLs. Instead of complex machine learning, this part relies on simple, predefined rules and common patterns that malicious URLs often show. It's like a 'checklist of suspicious signs' that the [QR Code Scan Engine](02_qr_code_scan_engine_.md) uses to get an immediate sense of danger.

### Why do we need a "Quick Check"?

Heuristic rules solve the problem of **speed and simplicity** in threat detection.
*   **Catch Obvious Threats Quickly:** Many phishing attempts use very common, easy-to-spot tricks. Heuristics can catch these immediately.
*   **Less Resource Intensive:** They don't require powerful computers or complex calculations like machine learning does.
*   **Immediate Red Flags:** They provide clear, human-understandable reasons for why a URL might be suspicious.

For example, a heuristic rule might check if a URL contains known phishing keywords like "login" or "verify," if it uses a notoriously suspicious top-level domain (like ".zip" or ".ru"), or if the URL is unusually long. These rules provide immediate red flags and contribute to the overall risk assessment, often catching obvious threats quickly before deeper analysis is even needed.

## Key Types of Heuristic Rules

Our `QR-Guard` detective uses several common types of heuristic rules to check a URL. Let's look at a few examples:

### 1. Suspicious Keywords
*   **Concept:** Bad actors often include words in their URLs that trick people into thinking they're on a legitimate site.
*   **Examples:** URLs containing "login," "verify," "secure," "bank," or "account" might be trying to trick you.
*   **`QR-Guard` Check:** Does the URL contain any of these keywords?

### 2. Suspicious Top-Level Domains (TLDs)
*   **Concept:** A Top-Level Domain (TLD) is the last part of a domain name (like ".com", ".org", ".zip"). Some TLDs are known to be frequently used for malicious activities because they are cheap or easy to register.
*   **Examples:** ".zip", ".ru" (Russia), ".tk", ".ml", ".ga", ".cf" are often abused.
*   **`QR-Guard` Check:** Does the URL end with one of these known suspicious TLDs?

### 3. Excessive Subdomains
*   **Concept:** Subdomains are parts of a domain before the main domain (e.g., `www.sub.example.com` has "www" and "sub" as subdomains). Too many subdomains can be a way to hide the true nature of a URL or make it look like a legitimate service (e.g., `login.microsoft.updates.secure.bad-site.com`).
*   **Example:** `login.account.secure.free-money.xyz` has multiple subdomains.
*   **`QR-Guard` Check:** Does the URL have three or more subdomains?

### 4. Unusually Long URL
*   **Concept:** Legitimate URLs are usually concise. Malicious URLs, especially phishing ones, can sometimes be unusually long because they try to embed a lot of data or keywords to trick security tools or users.
*   **`QR-Guard` Check:** Is the URL longer than a certain number of characters (e.g., 120 characters)?

### 5. High URL Entropy
*   **Concept:** "Entropy" in this context refers to how random or jumbled a string of text looks. A URL with high entropy (like `xn--d1abbgf6aiiy.com`) might indicate automatically generated domain names, which are sometimes used by attackers to quickly create many phishing sites.
*   **`QR-Guard` Check:** Does the URL's text look unusually random or jumbled?

## How `QR-Guard` Uses Heuristic Rules

The [QR Code Scan Engine](02_qr_code_scan_engine_.md) uses a dedicated function called `heuristic_analysis` to apply these rules.

**Use Case:** Given an expanded (final destination) URL, determine if it shows any obvious suspicious signs.

### Input

The `heuristic_analysis` function takes a single string: the `url` that has been cleaned and expanded (after following all redirects).

### Output

It returns a `list` of strings, where each string is a "reason" explaining why the URL was flagged as suspicious. If no suspicious signs are found, the list will be empty.

### Example: Checking a URL

You wouldn't typically call `heuristic_analysis` directly as a user; it's an internal step within the [QR Code Scan Engine](02_qr_code_scan_engine_.md)'s `scan_qr` function. However, conceptually, it works like this:

```python
# (Inside qr_scanner.py, conceptually)

# Imagine this is the URL after decoding the QR and following redirects
suspicious_url = "https://secure.login.bank-updates.ru/verify_your_account?id=random_stuff"

# Our heuristic analysis function would be called like this:
reasons_found = heuristic_analysis(suspicious_url)

# The 'reasons_found' list would then contain entries like:
# ["Suspicious keyword present", "Suspicious TLD", "Excessive subdomains", "Unusually long URL"]
```

## Inside the Heuristic Rules: The Detective's Checklist

Let's look at the actual code for the `heuristic_analysis` function from `qr_scanner.py`. This is where all those quick checks happen.

```mermaid
sequenceDiagram
    participant A as "QR Code Scan Engine"
    participant B as "Heuristic Rules (heuristic_analysis)"
    participant C as "URL Analysis Tools"

    A->>B: 1. Give URL for quick check (e.g., "http://secure.login.bad-site.zip/verify")
    Note over B: Brakes down URL, converts to lowercase.
    B->>C: 2. Check for keywords ("login", "verify", etc.)
    C-->>B: 3. Found "login" and "verify"!
    B->>C: 4. Check for suspicious TLDs (".zip", ".ru", etc.)
    C-->>B: 5. Found ".zip"!
    B->>C: 6. Check for too many subdomains (like "secure.login.bad-site")
    C-->>B: 7. Found excessive subdomains!
    B->>C: 8. Check if URL is unusually long
    C-->>B: 9. Yes, it's very long!
    Note over B: (Also checks for high entropy/randomness)
    B-->>A: 10. Return list of "Suspicious Reasons"
```

### The Code Behind the Checklist (`heuristic_analysis` in `qr_scanner.py`)

Here's the simplified `heuristic_analysis` function. We'll break it down into smaller parts.

```python
# --- File: qr_scanner.py (simplified heuristic_analysis function) ---
from urllib.parse import urlparse
import tldextract # Helps analyze domain names

# These lists define what we consider suspicious!
PHISH_KEYWORDS = {
    "login", "verify", "secure", "update",
    "bank", "account", "wallet", "auth"
}
SUSPICIOUS_TLDS = {
    "tk", "ml", "ga", "cf", "ru", "zip"
}

def heuristic_analysis(url):
    reasons = [] # This list will store all the suspicious signs we find
    parsed = urlparse(url) # Breaks the URL into parts (scheme, domain, path, etc.)
    ext = tldextract.extract(url) # Extracts the main domain, subdomain, and TLD

    lower_url = url.lower() # Convert the URL to lowercase for easier checking

    # --- Rule 1: Suspicious Keywords ---
    if any(k in lower_url for k in PHISH_KEYWORDS):
        reasons.append("Suspicious keyword present")

    # --- Rule 2: Suspicious TLD ---
    if ext.suffix in SUSPICIOUS_TLDS:
        reasons.append("Suspicious TLD")

    # --- Rule 3: Excessive Subdomains ---
    # Counts the dots in the subdomain part (e.g., 'sub1.sub2.domain.com' -> 'sub1.sub2')
    subdomains = ext.subdomain.count(".") + (1 if ext.subdomain else 0)
    if subdomains >= 3: # If 3 or more subdomains
        reasons.append("Excessive subdomains")

    # --- Rule 4: High URL Entropy (Randomness) ---
    # The 'entropy' function calculates how random the URL looks.
    # (We assume 'entropy' is defined elsewhere in qr_scanner.py)
    # If the entropy is too high, it might be auto-generated.
    if entropy(url) > 4.2:
        reasons.append("High URL entropy")

    # --- Rule 5: Unusually Long URL ---
    if len(url) > 120: # If the URL is longer than 120 characters
        reasons.append("Unusually long URL")

    return reasons # Return all the reasons found
```

Let's break down each part:

1.  **Setting up the Detective's Tools:**
    ```python
    # --- File: qr_scanner.py ---
    from urllib.parse import urlparse
    import tldextract

    PHISH_KEYWORDS = {
        "login", "verify", "secure", "update",
        "bank", "account", "wallet", "auth"
    }
    SUSPICIOUS_TLDS = {
        "tk", "ml", "ga", "cf", "ru", "zip"
    }
    ```
    *   `urlparse` and `tldextract`: These are Python tools that help break down a URL into its components (like domain name, path, query, and top-level domain).
    *   `PHISH_KEYWORDS` and `SUSPICIOUS_TLDS`: These are predefined sets of words and domain endings that `QR-Guard` considers suspicious. Our detective will check if the URL contains any of these.

2.  **The `heuristic_analysis` Function:**
    ```python
    # --- File: qr_scanner.py ---
    def heuristic_analysis(url):
        reasons = [] # Start with an empty list for suspicious reasons
        parsed = urlparse(url) # Get URL parts
        ext = tldextract.extract(url) # Get TLD and subdomain info
        lower_url = url.lower() # Make URL lowercase for consistent checks
    ```
    *   `reasons = []`: This list will collect every suspicious sign found.
    *   `urlparse(url)` and `tldextract.extract(url)`: These lines use the tools to dissect the URL, making it easier to check specific parts like the domain or path.
    *   `lower_url = url.lower()`: Converts the URL to lowercase so that checks like `if "Login" in url` and `if "login" in url` are handled the same way.

3.  **Checking for Keywords:**
    ```python
    # --- File: qr_scanner.py (inside heuristic_analysis) ---
    if any(k in lower_url for k in PHISH_KEYWORDS):
        reasons.append("Suspicious keyword present")
    ```
    *   This line checks if *any* of the words in our `PHISH_KEYWORDS` set (`"login"`, `"verify"`, etc.) are present in the URL. If even one is found, it adds `"Suspicious keyword present"` to our `reasons` list.

4.  **Checking for Suspicious TLDs:**
    ```python
    # --- File: qr_scanner.py (inside heuristic_analysis) ---
    if ext.suffix in SUSPICIOUS_TLDS:
        reasons.append("Suspicious TLD")
    ```
    *   `ext.suffix` gives us the Top-Level Domain (like ".com" or ".zip"). This line checks if that suffix is in our `SUSPICIOUS_TLDS` set.

5.  **Checking for Excessive Subdomains:**
    ```python
    # --- File: qr_scanner.py (inside heuristic_analysis) ---
    subdomains = ext.subdomain.count(".") + (1 if ext.subdomain else 0)
    if subdomains >= 3:
        reasons.append("Excessive subdomains")
    ```
    *   `ext.subdomain` gives us the subdomain part of the URL (e.g., for `sub1.sub2.example.com`, `ext.subdomain` would be "sub1.sub2").
    *   We count the number of dots (`.`) in the subdomain and add 1 if there's any subdomain at all. This helps us count how many layers of subdomains there are. If there are 3 or more, it's flagged.

6.  **Checking for High Entropy (Randomness):**
    ```python
    # --- File: qr_scanner.py (inside heuristic_analysis) ---
    # The 'entropy' function is also defined in qr_scanner.py
    def entropy(s):
        if not s: return 0
        probs = [s.count(c) / len(s) for c in set(s)]
        return -sum(p * math.log2(p) for p in probs)

    if entropy(url) > 4.2:
        reasons.append("High URL entropy")
    ```
    *   The `entropy` function calculates a number that represents how "random" the URL string appears. A higher number means more randomness.
    *   If this number goes above a certain threshold (here, `4.2`), it suggests the URL might be machine-generated or purposefully obfuscated.

7.  **Checking for Unusually Long URLs:**
    ```python
    # --- File: qr_scanner.py (inside heuristic_analysis) ---
    if len(url) > 120:
        reasons.append("Unusually long URL")
    ```
    *   `len(url)` simply tells us how many characters are in the URL. If it's longer than 120 characters, it's considered suspicious.

### Contribution to the Overall Risk Score

Each reason found by `heuristic_analysis` is then used by the [QR Code Scan Engine](02_qr_code_scan_engine_.md)'s `compute_risk` function. For every suspicious sign detected by these heuristic rules, the overall `phishing_score` for the URL increases, contributing to a `Suspicious` or even `Malicious` verdict. This shows how these simple checks are a vital part of `QR-Guard`'s protection.

## Conclusion

The **Heuristic Rules & Threat Indicators** are like the first line of defense for `QR-Guard`. They provide a quick, simple, and effective way to spot common and obvious signs of malicious intent in a URL, without needing complex AI. By checking for suspicious keywords, TLDs, subdomain patterns, URL length, and randomness, our system can immediately raise red flags and contribute to a fast and accurate risk assessment.

While these rules are great for catching obvious threats, some attackers are more sophisticated and hide their tricks better. For those more subtle threats, we need a more powerful tool: the `Machine Learning Pipeline`.

Next, we'll delve into the [Machine Learning Pipeline](04_machine_learning_pipeline_.md), which acts as the advanced "expert AI" to detect even more complex and hidden phishing patterns.

---


<sub><sup>[Moogambigai A](https://github.com/Moogambigai-2425) [Nikhil karthik S](https://github.com/nikhil-karthik-avvss) [Pandiarajan D](https://github.com/itz-me-pandian/)</sup></sub> <sub><sup>**References**: [[1]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/features.py), [[2]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/qr_scanner.py)</sup></sub>

