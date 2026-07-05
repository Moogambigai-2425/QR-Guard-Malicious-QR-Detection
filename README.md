# Tutorial: QR-Guard

QR-Guard is a project designed to **protect users from malicious QR codes**. It works by scanning QR code images to extract URLs. These URLs are then put through a thorough *risk assessment*, which involves checking for redirects, applying predefined *suspicious rules (heuristics)*, and using a *machine learning model* to predict if a URL is harmful. Finally, it provides a clear verdict on whether the URL is safe, suspicious, or outright malicious.


## Visual Overview

```mermaid
flowchart TD
    A0["QR Code Scan Engine"]
    A1["URL Feature Extraction"]
    A2["Machine Learning Pipeline"]
    A3["Web API Service"]
    A4["Dataset Curation"]
    A5["Heuristic Rules & Threat Indicators"]
    A3 -- "Invokes scan" --> A0
    A0 -- "Applies rules" --> A5
    A0 -- "Queries model" --> A2
    A2 -- "Uses features" --> A1
    A2 -- "Trains on data" --> A4
    A4 -- "Prepares raw URLs for" --> A1
```

## Chapters

1. [Web API Service](readme_files/01_web_api_service_.md)
2. [QR Code Scan Engine](readme_files/02_qr_code_scan_engine_.md)
3. [Heuristic Rules & Threat Indicators](readme_files/03_heuristic_rules___threat_indicators_.md)
4. [Machine Learning Pipeline](readme_files/04_machine_learning_pipeline_.md)
5. [URL Feature Extraction](readme_files/05_url_feature_extraction_.md)
6. [Dataset Curation](readme_files/06_dataset_curation_.md)

---

<sub><sup>[Moogambigai A](https://github.com/Moogambigai-2425) [Nikhil Karthik S](https://github.com/nikhil-karthik-avvss) [Pandiarajan D](https://github.com/itz-me-pandian/)</sup></sub>


