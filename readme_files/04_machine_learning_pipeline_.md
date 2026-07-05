# Chapter 4: Machine Learning Pipeline

In our last chapter, [Heuristic Rules & Threat Indicators](03_heuristic_rules___threat_indicators_.md), we learned about `QR-Guard`'s quick security checks for URLs. These rules are great for spotting obvious threats based on simple patterns. But what about more clever, subtle phishing attempts that don't follow easy rules?

For those sophisticated tricks, `QR-Guard` needs a smarter "brain" – one that can learn from experience and detect hidden patterns. This is where the **Machine Learning Pipeline** comes in.

## What is a Machine Learning Pipeline? (The Project's Learning & Prediction Factory)

Imagine `QR-Guard` has a special "factory" that's incredibly good at learning and making predictions. This factory is called the **Machine Learning Pipeline**. It's not just one step, but a series of interconnected steps that handle the entire life of our machine learning model, from learning how to spot danger to making real-time predictions.

### Why do we need a "Learning & Prediction Factory"?

The core problem the Machine Learning Pipeline solves is enabling `QR-Guard` to **detect unknown and complex phishing patterns**.
Think about it:
*   Phishing attacks are constantly evolving. New tricks emerge all the time.
*   Simple rules (`if URL contains 'login' then suspicious`) can be fooled or missed.
*   We need a system that can adapt and learn from vast amounts of data.

The **Machine Learning Pipeline** acts like a specialized factory that:
1.  **Gathers information:** Collects huge amounts of URLs, some known to be safe, others known to be phishing.
2.  **Learns patterns:** Processes this information to discover complex patterns that distinguish phishing URLs from safe ones.
3.  **Makes predictions:** Once it has learned, it becomes a "crystal ball" that can look at a brand-new, unseen URL and predict how likely it is to be malicious.

In short, it's the part of `QR-Guard` that enables it to **learn from past examples** to **predict future threats**.

## Key Concepts of the Machine Learning Pipeline

Our "learning and prediction factory" has three main departments:

### 1. Data Preparation (Gathering Ingredients)
*   **Concept:** Just like a chef needs good ingredients, a machine learning model needs high-quality data to learn from. This stage involves collecting a large dataset of URLs. Each URL is given a "label": `0` for safe, `1` for phishing. This step also turns raw URLs into numerical "features" that the computer can understand.
*   **Analogy:** Finding and cleaning all the right ingredients (like fresh vegetables, spices) for a complex recipe.
*   **References:** This involves [Dataset Curation](06_dataset_curation_.md) (collecting the URLs) and [URL Feature Extraction](05_url_feature_extraction_.md) (turning them into numbers).

### 2. Model Training (Learning the Recipe)
*   **Concept:** This is where the machine learning algorithm "studies" the prepared data (the numerical features and their labels). It looks for hidden relationships and patterns that consistently appear in phishing URLs but not in safe ones. The goal is to build a "model" that can accurately make these distinctions.
*   **Analogy:** A chef repeatedly practicing a new recipe with the ingredients until they've mastered it and know exactly what works. The perfected recipe is the "model."

### 3. Prediction (Cooking for Guests)
*   **Concept:** Once the model is trained, it's ready for action! When `QR-Guard` encounters a new, unknown URL, this trained model uses all the patterns it learned to make an educated guess. It predicts the probability that the new URL is phishing.
*   **Analogy:** The masterful chef now uses their perfected recipe to cook a brand-new dish for a guest, confidently predicting how it will turn out.

## How `QR-Guard` Uses the Machine Learning Pipeline (for Prediction)

While the entire pipeline builds and trains the model, the part that `QR-Guard` actively uses during a scan is the "Prediction" stage. Specifically, the [QR Code Scan Engine](02_qr_code_scan_engine_.md) asks the trained model for its expert opinion on a URL.

**Use Case:** Get an "expert AI" opinion on a new URL's likelihood of being malicious.

### Input

You provide a `url` string (the cleaned, expanded URL from the QR code).

### Output

The service returns a `float` (a number with decimals) between `0.0` and `1.0`.
*   A value close to `0.0` means the model thinks it's very likely **safe**.
*   A value close to `1.0` means the model thinks it's very likely **phishing**.

### Example: Getting a Prediction

You wouldn't directly call this as a user; it's an internal step for the [QR Code Scan Engine](02_qr_code_scan_engine_.md). But conceptually, it works like this using the `predict_url` function:

```python
# --- (Conceptual use inside qr_scanner.py) ---
from ml_infer import predict_url

new_url = "https://phishing-site.example.com/login"

# Ask the ML model (the crystal ball) for its prediction
phishing_probability = predict_url(new_url)

print(f"The ML model predicts this URL has a {phishing_probability:.2f} probability of being phishing.")
```
*   `from ml_infer import predict_url`: This line imports the prediction function from the `ml_infer.py` file, which contains our trained model.
*   `predict_url(new_url)`: This is where we feed the new URL to our "crystal ball."
*   `phishing_probability`: This variable will hold the model's prediction, a number like `0.95` (very likely phishing) or `0.02` (very likely safe).

## Inside the Machine Learning Pipeline: The Factory's Workflow

Let's peek behind the scenes and see the different stages of our "learning and prediction factory."

Here's how the entire pipeline generally works:

```mermaid
sequenceDiagram
    participant A as Raw Data (Phishtank, Tranco)
    participant B as Data Collector (merge_datasets.py)
    participant C as Feature Extractor (build_dataset.py)
    participant D as Model Trainer (train_model.py)
    participant E as Trained Model (rf_model.pkl)
    participant F as ML Prediction Service (ml_infer.py)
    participant G as QR Code Scan Engine

    A->>B: 1. Raw URLs & Status (Phishing/Safe)
    Note over B: Combines and labels URLs. Creates urls.csv
    B-->>C: 2. Labeled URLs (urls.csv)
    C->>C: 3. Extracts features from each URL
    Note over C: Creates features.csv (numbers for ML)
    C-->>D: 4. Numerical Features & Labels (features.csv)
    D->>D: 5. Learns patterns, builds "Crystal Ball"
    Note over D: Finds what makes phishing URLs different.
    D-->>E: 6. Saves Trained Model & Scaler (rf_model.pkl)
    G->>F: 7. New URL to check (e.g., "http://bad.com")
    F->>F: 8. Extracts features from new URL
    F->>E: 9. Queries "Crystal Ball" with features
    E-->>F: 10. Returns Phishing Probability
    F-->>G: 11. Returns Phishing Probability (e.g., 0.92)
```

### 1. Collecting & Labeling Data (`merge_datasets.py`)

The first step in our factory is to gather a large collection of URLs and clearly label them as either "safe" or "phishing." We get these URLs from reliable sources.

```python
# --- File: merge_datasets.py (simplified) ---
import pandas as pd

# 1. Load known phishing URLs from a source like Phishtank
phishtank_urls = pd.read_csv("phishtank.csv")[["url"]].copy()
phishtank_urls["label"] = 1 # Mark these as '1' (phishing)

# 2. Load known safe URLs from a source like Tranco
tranco_urls = pd.read_csv("tranco.csv", header=None, names=["rank", "domain"])
tranco_urls["url"] = "https://" + tranco_urls["domain"] # Make them full URLs
tranco_urls["label"] = 0 # Mark these as '0' (safe)

# 3. Combine them into one big list
final_df = pd.concat([phishtank_urls, tranco_urls], ignore_index=True)
final_df.to_csv("urls.csv", index=False) # Save this list to a file
print("Dataset of raw URLs with labels created!")
```
*   `pd.read_csv`: We use the `pandas` library to load data from CSV files.
*   `phishtank_urls["label"] = 1`: We add a new column called `label` and set it to `1` for all phishing URLs.
*   `tranco_urls["label"] = 0`: Similarly, safe URLs get a `0`.
*   `pd.concat`: This combines our phishing and safe URL lists into one large dataset. This dataset (`urls.csv`) is our "raw material" for learning.
*   **Reference:** This process is explained in more detail in [Dataset Curation](06_dataset_curation_.md).

### 2. Extracting Features (`build_dataset.py`)

Computers don't understand text like "https://evil.com". They need numbers! This step takes each URL and converts it into a list of numbers, called "features," that describe its characteristics.

```python
# --- File: build_dataset.py (simplified) ---
import pandas as pd
from features import extract_features # This function does the magic!

df = pd.read_csv("urls.csv") # Load our collected URLs with labels

# Apply 'extract_features' to EACH URL in the dataset
X_features = df["url"].apply(extract_features)
X_features_df = pd.DataFrame(list(X_features)) # Convert the features into a table

# Combine the numerical features with their original 'label'
final_dataset = pd.concat([X_features_df, df["label"]], axis=1)
final_dataset.to_csv("features.csv", index=False) # Save the new dataset
print("Numerical features extracted and saved!")
```
*   `from features import extract_features`: This line imports a special function that knows how to look at a URL and pull out interesting numbers (e.g., its length, number of dots, presence of certain symbols, etc.).
*   `df["url"].apply(extract_features)`: This applies `extract_features` to every single URL in our `urls.csv` file.
*   `features.csv`: This new file now contains rows of numbers for each URL, along with its `label` (0 or 1). This is the data our machine learning model will truly understand.
*   **Reference:** The details of how `extract_features` works are covered in [URL Feature Extraction](05_url_feature_extraction_.md).

### 3. Training the Model (`train_model.py`)

Now we have our numerical data (`features.csv`). This is where the machine learning algorithm (our "student") actually *learns*. We feed it the features and tell it the correct label (safe or phishing) for each, and it tries to find the patterns that connect the features to the labels.

```python
# --- File: train_model.py (simplified) ---
import pandas as pd
import joblib # Tool to save and load models
from sklearn.ensemble import RandomForestClassifier # Our chosen learning algorithm

# Load our numerical features and labels
df = pd.read_csv("features.csv")
X = df.drop(columns=["label"]) # These are the features (the numbers)
y = df["label"] # These are the labels (0 or 1, the answers)

# Create a RandomForestClassifier (our "student" algorithm)
rf = RandomForestClassifier(n_estimators=100, random_state=42)

# This is the "learning" part! The student studies the features (X)
# and their correct answers (y) to find patterns.
rf.fit(X, y)

joblib.dump(rf, "rf_model.pkl") # Save the trained student (our "crystal ball")
print("Machine Learning model trained and saved successfully!")
```
*   `RandomForestClassifier`: This is a powerful type of machine learning model. Think of it as a team of many small decision-makers that collectively learn to classify URLs.
*   `rf.fit(X, y)`: This is the core "training" step. The model (`rf`) is given the features (`X`) and the correct labels (`y`) and adjusts itself internally to best predict `y` from `X`.
*   `joblib.dump(rf, "rf_model.pkl")`: After training, the `rf` model (our "crystal ball" or "expert brain") is saved to a file (`rf_model.pkl`). This means we don't have to train it every time; we can just load it later.

### 4. Making Predictions (`ml_infer.py`)

Finally, once our model is trained and saved, `QR-Guard` can use it to make predictions on new, unseen URLs.

```python
# --- File: ml_infer.py (simplified) ---
import joblib # Tool to load models
import pandas as pd
from features import extract_features # To get features from a new URL

# Load the trained model (our "crystal ball")
rf_model = joblib.load("rf_model.pkl")

def predict_url(url_to_check):
    # 1. Extract features from the new, incoming URL
    new_url_features = extract_features(url_to_check)
    # 2. Put these features into a table format the model expects
    X_new = pd.DataFrame([new_url_features])

    # 3. Ask the "crystal ball" to predict the probability
    #    [0][1] means we want the probability of being '1' (phishing)
    probability = rf_model.predict_proba(X_new)[0][1]
    return probability
```
*   `joblib.load("rf_model.pkl")`: This line loads our previously trained and saved model, bringing our "crystal ball" to life.
*   `extract_features(url_to_check)`: Just like during training, any new URL must first be converted into the same set of numerical features.
*   `rf_model.predict_proba(X_new)[0][1]`: This is the prediction step. We give the model the new URL's features, and it returns the probability (between 0 and 1) that it belongs to the "phishing" category (`1`).

## Conclusion

The **Machine Learning Pipeline** is the powerful "learning and prediction factory" within `QR-Guard`. It's responsible for collecting vast amounts of URL data, training a smart model to recognize complex phishing patterns, and then using that trained model to provide expert, data-driven predictions on the safety of new URLs. This advanced capability allows `QR-Guard` to detect sophisticated threats that simple rules might miss, making our system much more robust.

You've now seen how `QR-Guard` learns to be smart! But how exactly do we turn a complex URL string into a set of simple numbers that the machine learning model can understand? That's what we'll explore in the next chapter: [URL Feature Extraction](05_url_feature_extraction_.md).

---


<sub><sup>[Moogambigai A](https://github.com/Moogambigai-2425) [Nikhil karthik S](https://github.com/nikhil-karthik-avvss) [Pandiarajan D](https://github.com/itz-me-pandian/)</sup></sub> <sub><sup>**References**: [[1]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/build_dataset.py), [[2]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/merge_datasets.py), [[3]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/ml_infer.py), [[4]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/train_model.py)</sup></sub>
