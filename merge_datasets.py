import pandas as pd

# ----------------------------
# LOAD PHISHTANK
# ----------------------------
phishtank = pd.read_csv("phishtank.csv")

# Keep only verified & online phishing URLs
phishtank = phishtank[
    (phishtank["verified"] == "yes") &
    (phishtank["online"] == "yes")
]

phishtank_urls = phishtank[["url"]].copy()
phishtank_urls["label"] = 1

# ----------------------------
# LOAD TRANCO (NO HEADER)
# ----------------------------
tranco = pd.read_csv(
    "tranco.csv",
    header=None,
    names=["rank", "domain"]
)

tranco_urls = tranco[["domain"]].copy()
tranco_urls["url"] = "https://" + tranco_urls["domain"]
tranco_urls["label"] = 0
tranco_urls = tranco_urls[["url", "label"]]

# ----------------------------
# BALANCE DATASET
# ----------------------------
N = min(len(phishtank_urls), len(tranco_urls))

phishtank_urls = phishtank_urls.sample(N, random_state=42)
tranco_urls = tranco_urls.sample(N, random_state=42)

# ----------------------------
# MERGE & CLEAN
# ----------------------------
final_df = pd.concat([phishtank_urls, tranco_urls], ignore_index=True)

final_df = final_df.drop_duplicates(subset="url")
final_df = final_df[final_df["url"].str.startswith(("http://", "https://"))]
final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)

# ----------------------------
# SAVE
# ----------------------------
final_df.to_csv("urls.csv", index=False)

print("Merged dataset created:", final_df.shape)