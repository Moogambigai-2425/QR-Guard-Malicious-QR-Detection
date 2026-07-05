# Chapter 5: URL Feature Extraction

In our last chapter, [Machine Learning Pipeline](04_machine_learning_pipeline_.md), we learned that `QR-Guard` has a powerful "learning and prediction factory." This factory's brain, the machine learning model, is super smart at spotting phishing URLs. But there's a catch: computers don't understand human languages or complex web addresses. They understand *numbers*.

So, how do we feed a URL like `https://secure.login.bank-updates.ru/verify_your_account` into a number-crunching machine learning model? That's exactly the puzzle that **URL Feature Extraction** solves!

## What is URL Feature Extraction? (Describing a URL to a Computer)

Imagine you're trying to describe a suspicious person to a police sketch artist. You wouldn't just say, "They look suspicious." Instead, you'd give specific, measurable details: "tall, dark hair, glasses, wearing a blue hat, carrying a big backpack." These specific details are like "features."

**URL Feature Extraction** is exactly this process for URLs. It's like a special "URL descriptor" for `QR-Guard`. Its job is to take a raw, complex URL and break it down into a list of quantifiable, numerical characteristics or "features."

### Why do we need to "describe" a URL with numbers?

The core problem URL Feature Extraction solves is **translating URLs into a language computers understand: numbers.**
Think about it:
*   **Machine Learning Models Need Numbers:** Our [Machine Learning Pipeline](04_machine_learning_pipeline_.md) works with mathematical equations and patterns. It can't directly read "http://" or "bad-domain."
*   **Highlighting Suspicious Traits:** By turning different aspects of a URL into numbers (like its length, number of special characters, or how many parts it has), we can highlight specific traits that often appear in phishing URLs.
*   **Structured Information:** This process converts a free-form text string (the URL) into a structured format (a list of numbers) that the machine learning model can easily learn from and make predictions with.

In essence, URL Feature Extraction creates a **numerical fingerprint** for every URL. These fingerprints are then used by the machine learning model to distinguish between safe and dangerous links.

## Key Concepts: What Kinds of "Features" Do We Look For?

Just like describing a person, we look for many different characteristics in a URL. Here are some key "features" `QR-Guard` extracts:

| Feature Name           | What it Describes                                  | Why it's Important                                                                                                |
| :--------------------- | :------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------- |
| **URL Length**         | How many characters are in the entire URL.         | Very long URLs can sometimes be used to hide malicious intent or embed lots of data.                              |
| **Digit Ratio**        | The percentage of numbers in the URL.              | High number ratios might appear in automatically generated domains or IP addresses used by attackers.             |
| **Symbol Ratio**       | The percentage of special characters (like `-`, `_`, `?`). | Excessive symbols can make a URL hard to read or hint at specific encoding tricks.                                |
| **Entropy**            | How "random" or jumbled the URL looks.             | High randomness (like `xn--d1abbgf6aiiy.com`) can suggest automatically generated phishing domains.             |
| **Subdomain Count**    | How many sub-parts are before the main domain (e.g., `login.secure.google.com` has 2). | Many subdomains can be a trick to make a bad site look legitimate (e.g., `paypal.login.secure.bad-site.com`).    |
| **Path Depth**         | How many slashes (`/`) are in the URL path.        | A very deep path (many subfolders) might indicate a complex or hidden structure.                                  |
| **Query Length**       | The length of the part after `?` (e.g., `?id=123`). | Attackers sometimes embed long, random strings or encoded data in the query part.                                  |
| **Keyword Count**      | How many suspicious words (like "login", "verify") are in the URL. | Phishing URLs often use these words to trick users into thinking they are on a legitimate login page.            |
| **Suspicious TLD**     | Whether the URL uses a known suspicious top-level domain (like `.zip`, `.ru`). | Some domain endings are frequently abused for malicious activities due to ease or low cost of registration.      |

Each of these features gives a numerical value, allowing our machine learning model to "see" and "understand" different aspects of the URL.

## How `QR-Guard` Uses URL Feature Extraction

The `QR-Guard` system uses a special function called `extract_features` (located in `features.py`) to perform this crucial task.

**Use Case:** Given a cleaned URL, convert it into a set of numerical features that the [Machine Learning Pipeline](04_machine_learning_pipeline_.md) can use for prediction.

### Input

The `extract_features` function takes a single string: the `url` that needs to be analyzed (this is usually the "expanded URL" after following redirects, as determined by the [QR Code Scan Engine](02_qr_code_scan_engine_.md)).

### Output

It returns a `dictionary` where each key is a feature name (like "url\_length") and its value is the calculated numerical feature.

### Example: Describing a URL

You wouldn't typically call `extract_features` directly as a user. It's an internal helper function. However, conceptually, it works like this:

```python
# (Conceptual use inside ml_infer.py or build_dataset.py)
from features import extract_features

# Let's say this is a URL we need to analyze
example_url = "https://www.google.com/search?q=qrguard"

# The extract_features function transforms it into numbers
url_features = extract_features(example_url)

print(f"Features for '{example_url}':")
# This would print a dictionary of numbers like:
# {
#   'url_length': 34,
#   'digit_ratio': 0.0,
#   'symbol_ratio': 0.205,
#   'entropy': 3.75,
#   'subdomain_count': 1,
#   'path_depth': 1,
#   'query_length': 12,
#   'keyword_count': 0,
#   'suspicious_tld': 0
# }
```
*   `from features import extract_features`: This line imports our "URL descriptor" function.
*   `url_features = extract_features(example_url)`: This is where the magic happens! The function takes the text URL and returns a dictionary of numbers.
*   The output shows how a URL is broken down into quantifiable traits. For instance, `url_length: 34` means the URL has 34 characters. `suspicious_tld: 0` means its top-level domain (`.com`) is not considered suspicious.

## Inside the Feature Extractor: The 'URL Descriptor's' Job

Let's look at how the `extract_features` function (from `features.py`) actually works step-by-step to create these numerical fingerprints.

```mermaid
sequenceDiagram
    participant A as Raw URL (e.g., "http://login.bad.zip/verify?id=1")
    participant B as extract_features function
    participant C as URL Parsing Tools
    participant D as ML Model (via ml_infer)

    A->>B: 1. Receive URL
    B->>C: 2. Break down URL parts (domain, path, query, TLD)
    C-->>B: 3. Return URL parts
    B->>B: 4. Calculate length, digit/symbol ratios, entropy
    B->>B: 5. Count subdomains, path depth, query length
    B->>B: 6. Check for suspicious keywords & TLDs
    B-->>D: 7. Return Dictionary of Numerical Features
    Note over D: ML Model uses these numbers for prediction
```

### The Code Behind the Descriptor (`features.py`)

Here's the simplified `extract_features` function. We'll break it down into smaller, understandable pieces.

First, the necessary tools and lists of suspicious items:

```python
# --- File: features.py (part 1) ---
import math
import re
from urllib.parse import urlparse # Helps break down URL parts
import tldextract # Helps analyze domain names

# Lists of words and domain endings considered suspicious
# (Also used in Chapter 3: Heuristic Rules)
PHISH_KEYWORDS = ["login", "verify", "secure", "bank", "account"]
SUSPICIOUS_TLDS = ["tk", "ml", "ga", "cf", "ru", "zip"]
```
*   `urllib.parse` and `tldextract`: These are powerful Python libraries that help us easily break down a URL into its different components (like the scheme `http://`, the domain `example.com`, the path `/page`, or the top-level domain `.com`).
*   `PHISH_KEYWORDS` and `SUSPICIOUS_TLDS`: These are predefined lists that `QR-Guard` uses to check for suspicious words or domain endings. You might remember seeing these in [Heuristic Rules & Threat Indicators](03_heuristic_rules___threat_indicators_.md) as well!

Next, a special function to measure "randomness":

```python
# --- File: features.py (part 2: Entropy function) ---
def entropy(s):
    if not s: # If the string is empty, entropy is 0
        return 0
    probs = [s.count(c) / len(s) for c in set(s)] # Calculate probability of each character
    return -sum(p * math.log2(p) for p in probs) # Apply the entropy formula
```
*   The `entropy` function calculates how "random" or "jumbled" a piece of text (like a URL) looks. A string like `aaaaa` has low entropy, while `adfj3s` has higher entropy.
*   This is important because attackers sometimes create very random-looking URLs to avoid detection or to make many similar-looking fake domains quickly.

Now, let's look at the main `extract_features` function itself:

```python
# --- File: features.py (part 3: main extract_features function start) ---
def extract_features(url):
    p = urlparse(url) # Break URL into parts (scheme, netloc, path, query, etc.)
    ext = tldextract.extract(url) # Get detailed domain info (subdomain, domain, TLD)

    # Calculate count of digits and symbols in the entire URL
    digits = sum(c.isdigit() for c in url)
    symbols = sum(not c.isalnum() for c in url) # Non-alphanumeric characters
```
*   `p = urlparse(url)`: This line uses `urllib.parse` to break the URL into components like `scheme` (`https`), `netloc` (`www.example.com`), `path` (`/page`), and `query` (`?id=123`).
*   `ext = tldextract.extract(url)`: This is super useful for getting specific domain parts like the `subdomain` (`www`), `domain` (`example`), and `suffix` (`.com`).
*   `digits` and `symbols`: These lines simply count how many numbers and special characters are present in the *entire* URL string.

Finally, the function gathers all these calculated values into a dictionary:

```python
# --- File: features.py (part 4: returning features) ---
    return {
        "url_length": len(url),                                     # Total characters in URL
        "digit_ratio": digits / max(len(url), 1),                   # Percentage of digits
        "symbol_ratio": symbols / max(len(url), 1),                 # Percentage of symbols
        "entropy": entropy(url),                                    # How random the URL looks
        "subdomain_count": ext.subdomain.count(".") + (1 if ext.subdomain else 0),
                                                                    # Number of subdomains (e.g., login.secure.example.com has 2)
        "path_depth": p.path.count("/"),                            # Number of slashes in the path
        "query_length": len(p.query),                               # Length of the part after '?'
        "keyword_count": sum(k in url.lower() for k in PHISH_KEYWORDS),
                                                                    # How many suspicious keywords are found
        "suspicious_tld": int(ext.suffix in SUSPICIOUS_TLDS),       # Is the TLD (e.g., .zip) on our suspicious list? (1 for yes, 0 for no)
    }
```
*   This block creates a Python `dictionary`. Each key in the dictionary is the name of a feature (like "url\_length"), and its value is the calculated number for that feature.
*   `len(url)`: Gives us the total character count.
*   `digits / max(len(url), 1)`: Calculates the ratio of digits. `max(len(url), 1)` prevents division by zero if the URL is empty.
*   `subdomain_count`: Counts dots in the `subdomain` part and adds 1 if a subdomain exists, effectively counting the number of subdomains.
*   `keyword_count`: This cleverly checks how many of our `PHISH_KEYWORDS` (like "login") appear in the URL (converted to lowercase for a consistent check).
*   `suspicious_tld`: This checks if the extracted top-level domain (like `.zip`) is in our `SUSPICIOUS_TLDS` list. It returns `1` if it is, `0` otherwise, making it a perfect numerical feature!

This dictionary of numbers is the "numerical fingerprint" that gets passed on to the [Machine Learning Pipeline](04_machine_learning_pipeline_.md). It's what the model "sees" and uses to decide if a URL is safe or not. These features also play a vital role when we're building our training data, as we'll see in [Dataset Curation](06_dataset_curation_.md).

## Conclusion

**URL Feature Extraction** is the critical step in `QR-Guard` that transforms a complex, human-readable URL into a set of quantifiable, numerical characteristics. By acting as a "URL descriptor," it converts textual information into a structured, numerical format that our machine learning models can understand and learn from. This process allows `QR-Guard` to "see" and analyze the subtle (and not-so-subtle) patterns that distinguish safe URLs from malicious ones, making our threat detection system intelligent and robust.

Next, we'll discover where all those URLs (both good and bad) come from in the first place, in the chapter on [Dataset Curation](06_dataset_curation_.md).

---


<sub><sup>[Moogambigai A](https://github.com/Moogambigai-2425) [Nikhil karthik S](https://github.com/nikhil-karthik-avvss) [Pandiarajan D](https://github.com/itz-me-pandian/)</sup></sub> <sub><sup>**References**: [[1]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/build_dataset.py), [[2]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/features.py), [[3]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/ml_infer.py)</sup></sub>
