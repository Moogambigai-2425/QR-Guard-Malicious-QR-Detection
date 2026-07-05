import math
import re
from urllib.parse import urlparse
import tldextract

PHISH_KEYWORDS = ["login", "verify", "secure", "bank", "account"]
SUSPICIOUS_TLDS = ["tk", "ml", "ga", "cf", "ru", "zip"]

def entropy(s):
    if not s:
        return 0
    probs = [s.count(c) / len(s) for c in set(s)]
    return -sum(p * math.log2(p) for p in probs)

def extract_features(url):
    p = urlparse(url)
    ext = tldextract.extract(url)

    digits = sum(c.isdigit() for c in url)
    symbols = sum(not c.isalnum() for c in url)

    return {
        "url_length": len(url),
        "digit_ratio": digits / max(len(url), 1),
        "symbol_ratio": symbols / max(len(url), 1),
        "entropy": entropy(url),
        "subdomain_count": ext.subdomain.count(".") + (1 if ext.subdomain else 0),
        "path_depth": p.path.count("/"),
        "query_length": len(p.query),
        "keyword_count": sum(k in url.lower() for k in PHISH_KEYWORDS),
        "suspicious_tld": int(ext.suffix in SUSPICIOUS_TLDS),
    }
