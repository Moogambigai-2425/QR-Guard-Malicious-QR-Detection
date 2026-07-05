# Chapter 6: Dataset Curation

In our previous chapter, [URL Feature Extraction](05_url_feature_extraction_.md), we learned how to transform a complex URL into a simple, numerical "fingerprint" that our machine learning model can understand. This is a crucial step for the [Machine Learning Pipeline](04_machine_learning_pipeline_.md) to do its job.

But before we can train any smart model, or extract any features, we need the raw material itself: a large, organized collection of URLs, clearly labeled as either "safe" or "malicious." Where do these URLs come from? How do we prepare them?

This is where **Dataset Curation** comes in!

## What is Dataset Curation? (The Project's Librarian)

Imagine `QR-Guard`'s machine learning model is a student who needs to learn how to tell the difference between safe and dangerous websites. For this student to learn effectively, they need a **well-organized and reliable set of textbooks**. If the textbooks are full of errors, confusing, or only show examples of one type of website, the student won't learn properly.

**Dataset Curation** is like being the **librarian** for `QR-Guard`'s knowledge base. It's the essential process of:

1.  **Finding Books (Data Sources):** Discovering reliable sources that list known safe and known malicious URLs.
2.  **Labeling Books (Assigning Labels):** Clearly marking each URL as either "safe" (e.g., `0`) or "malicious" (e.g., `1`).
3.  **Organizing the Library (Merging & Cleaning):** Combining these lists from different sources, removing any duplicate entries, and making sure everything is in a consistent format.
4.  **Ensuring Variety (Balancing):** Making sure the "library" has a good mix of both safe and malicious examples, so the student gets a balanced education.

### Why do we need a "Librarian"?

Dataset Curation solves the problem of **providing high-quality, reliable, and balanced training data** for the [Machine Learning Pipeline](04_machine_learning_pipeline_.md).
Think about it:
*   **Accuracy:** If our model learns from bad data, it will make bad predictions. Clean, correctly labeled data is vital for an accurate `QR-Guard`.
*   **Balance:** If the model only sees 99 safe URLs for every 1 malicious one, it might just learn to say "safe" all the time, missing actual threats.
*   **Efficiency:** Organizing and cleaning data beforehand saves a lot of trouble during the training phase.

Without careful **Dataset Curation**, our machine learning model would be trying to learn from incomplete or misleading information, making it less effective at protecting you from malicious QR codes.

## Key Concepts of Dataset Curation

Our `QR-Guard` librarian performs several key tasks:

### 1. Gathering Raw Data
*   **Concept:** The first step is to collect raw lists of URLs. We need two main types:
    *   **Known Malicious URLs:** From sources that track phishing and malware.
    *   **Known Safe URLs:** From lists of popular, legitimate websites.
*   **`QR-Guard`'s Sources:**
    *   **Phishtank:** A public database of verified phishing URLs. (Our "bad books")
    *   **Tranco:** A list of the most popular websites on the internet, which we can consider generally safe. (Our "good books")

### 2. Labeling the Data
*   **Concept:** Every URL needs a clear label to tell the machine learning model whether it's good or bad.
*   **`QR-Guard`'s Labels:**
    *   `1`: For malicious (phishing) URLs.
    *   `0`: For safe (legitimate) URLs.

### 3. Merging and Cleaning
*   **Concept:** Combining URLs from different sources can lead to duplicates or inconsistent formats. This step involves merging all the data into one big list, removing duplicate entries, and ensuring all URLs start with "http://" or "https://".
*   **Why it's important:** Prevents the model from learning the same thing multiple times and ensures clean data.

### 4. Balancing the Dataset
*   **Concept:** It's common to have many more safe URLs than malicious ones. However, if the machine learning model trains on a dataset with, say, 10,000 safe URLs and only 100 malicious ones, it might become biased and mostly predict "safe." Balancing means trying to have a roughly equal number of safe and malicious examples.
*   **`QR-Guard`'s Approach:** We take an equal number of randomly selected safe and malicious URLs from our collected lists to ensure a balanced view.

## How `QR-Guard` Performs Dataset Curation

The **Dataset Curation** process in `QR-Guard` is mainly handled by a Python script called `merge_datasets.py`. This script is run by a developer or system administrator to *prepare* the data before the machine learning model is trained.

**Use Case:** Create a clean, labeled, and balanced list of URLs (both safe and malicious) from raw sources, ready for feature extraction and model training.

### Input

The `merge_datasets.py` script requires two input files:
*   `phishtank.csv`: A CSV file containing a list of known phishing URLs.
*   `tranco.csv`: A CSV file containing a list of known popular/safe domains.

### Output

It produces a single CSV file:
*   `urls.csv`: A unified dataset of URLs, each clearly labeled as `0` (safe) or `1` (malicious), with duplicates removed and the dataset balanced.

### Example: Running the Curation Script

You would run this script from your command line:

```bash
python merge_datasets.py
```

After running, it would print a message like:

```
Merged dataset created: (12345, 2)
```
This output `(12345, 2)` means that your `urls.csv` file now has 12,345 rows (URLs) and 2 columns (the URL itself and its `label`). This file is then used by `build_dataset.py` (which we saw in [URL Feature Extraction](05_url_feature_extraction_.md)) to create the numerical features for training.

## Inside Dataset Curation: The Librarian's Workflow

Let's look at the step-by-step process our "librarian" (`merge_datasets.py`) follows to create the `urls.csv` file.

```mermaid
sequenceDiagram
    participant A as "Raw Phishing Data (phishtank.csv)"
    participant B as "Raw Safe Data (tranco.csv)"
    participant C as "Dataset Curation Script (merge_datasets.py)"
    participant D as "Labeled URLs (urls.csv)"
    participant E as "Feature Extraction Script (build_dataset.py)"

    A->>C: 1. Load Phishing URLs
    Note over C: Filter, label as '1'
    B->>C: 2. Load Safe URLs
    Note over C: Convert to full URLs, label as '0'
    C->>C: 3. Balance Datasets (take equal numbers)
    C->>C: 4. Merge & Remove Duplicates
    C->>D: 5. Save Cleaned & Labeled URLs
    D->>E: 6. Provide for Feature Extraction
    Note over E: (then to ML Model Training)
```

### The Code Behind the Librarian (`merge_datasets.py`)

Here's how the `merge_datasets.py` script (simplified) performs its tasks.

#### 1. Loading and Labeling Phishing URLs

First, the script loads the phishing URLs from `phishtank.csv`. It then filters them to only keep `verified` and `online` entries, and assigns a `label` of `1` (malicious).

```python
# --- File: merge_datasets.py (simplified) ---
import pandas as pd

# Load known phishing URLs from Phishtank
phishtank = pd.read_csv("phishtank.csv")

# Keep only verified & online phishing URLs
phishtank = phishtank[
    (phishtank["verified"] == "yes") &
    (phishtank["online"] == "yes")
]

# Keep only the URL column and label them as '1' (malicious)
phishtank_urls = phishtank[["url"]].copy()
phishtank_urls["label"] = 1
print("Loaded phishing URLs:", len(phishtank_urls))
```
*   `pd.read_csv`: Reads the `phishtank.csv` file into a DataFrame.
*   `phishtank[...]`: Filters the URLs, ensuring we only consider high-quality, active phishing links.
*   `phishtank_urls["label"] = 1`: This is the crucial labeling step, marking these URLs as malicious.

#### 2. Loading and Labeling Safe URLs

Next, it loads safe domains from `tranco.csv`, converts them into full URLs (e.g., `google.com` becomes `https://google.com`), and assigns a `label` of `0` (safe).

```python
# --- File: merge_datasets.py (simplified) ---
# ... (previous code) ...

# Load known safe domains from Tranco (it has no header, so we name columns)
tranco = pd.read_csv(
    "tranco.csv",
    header=None,
    names=["rank", "domain"]
)

# Convert domains to full HTTPS URLs and label them as '0' (safe)
tranco_urls = tranco[["domain"]].copy()
tranco_urls["url"] = "https://" + tranco_urls["domain"]
tranco_urls["label"] = 0
tranco_urls = tranco_urls[["url", "label"]] # Reorder columns
print("Loaded safe URLs:", len(tranco_urls))
```
*   `pd.read_csv(..., header=None, names=...)`: Loads the Tranco file, specifying column names because it doesn't have a header row.
*   `tranco_urls["url"] = "https://" + tranco_urls["domain"]`: Creates a complete URL from just the domain name, making it consistent with phishing URLs.
*   `tranco_urls["label"] = 0`: Labels these URLs as safe.

#### 3. Balancing the Dataset

To prevent bias, we take an equal number of URLs from both the phishing and safe lists.

```python
# --- File: merge_datasets.py (simplified) ---
# ... (previous code) ...

# Find the smaller size between phishing and safe URLs
N = min(len(phishtank_urls), len(tranco_urls))

# Randomly select 'N' URLs from each dataset to balance them
phishtank_urls = phishtank_urls.sample(N, random_state=42)
tranco_urls = tranco_urls.sample(N, random_state=42)
print(f"Balanced to N={N} per class.")
```
*   `N = min(len(phishtank_urls), len(tranco_urls))`: Determines the size of the smaller list.
*   `.sample(N, random_state=42)`: Randomly picks `N` entries from each list. `random_state=42` ensures that if you run the script again, you get the same random selection.

#### 4. Merging and Cleaning

Finally, the balanced lists are combined, and any remaining duplicate URLs are removed. We also ensure all URLs start with "http://" or "https://".

```python
# --- File: merge_datasets.py (simplified) ---
# ... (previous code) ...

# Combine the balanced phishing and safe URLs into one DataFrame
final_df = pd.concat([phishtank_urls, tranco_urls], ignore_index=True)

# Remove any duplicate URLs that might still exist
final_df = final_df.drop_duplicates(subset="url")

# Ensure all URLs are properly formatted (start with http:// or https://)
final_df = final_df[final_df["url"].str.startswith(("http://", "https://"))]

# Shuffle the entire dataset randomly for good measure
final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)
print("Final dataset size after merge and clean:", final_df.shape)
```
*   `pd.concat`: Stacks the `phishtank_urls` and `tranco_urls` DataFrames on top of each other.
*   `drop_duplicates(subset="url")`: Removes any rows where the `url` is exactly the same, keeping only the first occurrence.
*   `final_df[final_df["url"].str.startswith(...)]`: Filters out any entries that aren't proper web links, just in case.
*   `.sample(frac=1)`: Randomly shuffles all the rows in the combined dataset, which is good practice before training.

#### 5. Saving the Curated Dataset

The carefully curated dataset is then saved to `urls.csv`.

```python
# --- File: merge_datasets.py (simplified) ---
# ... (previous code) ...

# Save the final, clean, balanced, and labeled dataset to a CSV file
final_df.to_csv("urls.csv", index=False)
print("Curated dataset saved to urls.csv")
```
*   `final_df.to_csv("urls.csv", index=False)`: Writes the DataFrame to a CSV file. `index=False` prevents pandas from writing its internal index as a column in the CSV.

### Next Step: From `urls.csv` to `features.csv` (A Reminder)

After `merge_datasets.py` creates `urls.csv`, this file becomes the input for the `build_dataset.py` script, which we discussed in [URL Feature Extraction](05_url_feature_extraction_.md).

```python
# --- File: build_dataset.py (simplified reminder) ---
import pandas as pd
from features import extract_features # From Chapter 5

# Load the urls.csv created by our librarian (Dataset Curation)
df = pd.read_csv("urls.csv")  # This file has 'url' and 'label' columns

# Apply the feature extraction to each URL
X_features = df["url"].apply(extract_features)
X_features_df = pd.DataFrame(list(X_features)) # Convert to a table of features

# Combine the numerical features with their labels
final_dataset = pd.concat([X_features_df, df["label"]], axis=1)

# Save the dataset of numbers, ready for ML training
final_dataset.to_csv("features.csv", index=False)
print("Numerical features extracted and saved to features.csv")
```
*   This code snippet shows how the output of Dataset Curation (`urls.csv`) directly feeds into the [URL Feature Extraction](05_url_feature_extraction_.md) process to produce `features.csv`, which is the final dataset used to train the [Machine Learning Pipeline](04_machine_learning_pipeline_.md).

## Conclusion

**Dataset Curation** is the foundational step that ensures our `QR-Guard` system's intelligence is built on solid ground. By acting as the "librarian," it diligently finds, collects, labels, merges, cleans, and balances the raw URL data from various sources. This meticulous preparation results in a high-quality `urls.csv` file, which is then transformed into numerical features (`features.csv`) by [URL Feature Extraction](05_url_feature_extraction_.md). Without this crucial process, the [Machine Learning Pipeline](04_machine_learning_pipeline_.md) would lack the reliable "textbooks" it needs to learn effectively and accurately detect phishing threats.

You've now explored all the core components of `QR-Guard`, from the moment a user interacts with it to how it learns and makes its expert decisions! We've seen how the [Web API Service](01_web_api_service_.md) acts as the front desk, the [QR Code Scan Engine](02_qr_code_scan_engine_.md) as the main detective, supported by quick [Heuristic Rules & Threat Indicators](03_heuristic_rules___threat_indicators_.md) and an intelligent [Machine Learning Pipeline](04_machine_learning_pipeline_.md). We also learned how this intelligence is fueled by [URL Feature Extraction](05_url_feature_extraction_.md) and the vital **Dataset Curation** process. Together, these components form a robust system designed to protect users from malicious QR codes.

---

<sub><sup>Pandiarajan D(https://github.com/itz-me-pandian/)</sup></sub> <sub><sup>**References**: [[1]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/build_dataset.py), [[2]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/merge_datasets.py)</sup></sub>