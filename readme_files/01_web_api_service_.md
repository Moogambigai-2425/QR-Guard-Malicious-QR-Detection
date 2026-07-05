# Chapter 1: Web API Service

Welcome to the first chapter of our `QR-Guard` tutorial! We're going to start our journey by exploring the **Web API Service**. Don't worry if those words sound big and complicated—we'll break them down into easy-to-understand pieces.

## What is a Web API Service? (The Project's Front Desk)

Imagine `QR-Guard` as a helpful office building designed to scan QR codes for safety. You, as a user or another application, want to use this service to check a QR code. But you don't want to go inside the building, understand all the complex machinery, or talk to every expert. You just want to drop off your QR code image and get a report back.

This is exactly what the **Web API Service** does for `QR-Guard`! It acts like the friendly "front desk" or "receptionist" for our project.

### Why do we need a "Front Desk"?

The core problem the Web API Service solves is **simplifying interaction**.
Think about it:
*   You have a QR code image.
*   You want `QR-Guard` to scan it and tell you if it's safe or suspicious.
*   You don't want to run complex code on your computer or understand how the scanning works internally.

The Web API Service provides a **simple, standardized way** for you (or any other application) to interact with the `QR-Guard` scanner **over the internet**. You send your QR code image to this service, and it takes care of all the heavy lifting, giving you back a clear report.

## Breaking Down "Web API Service"

Let's look at each part of the name:

1.  **Web:** This simply means "over the internet." You don't need to be on the same computer as the `QR-Guard` scanner; you can access it from anywhere in the world as long as you have an internet connection.
2.  **API:** This stands for "Application Programming Interface." Think of it like a restaurant menu. The menu lists all the dishes (tasks) the kitchen (our `QR-Guard` scanner) can prepare. You don't need to know how to cook; you just pick from the menu, and the kitchen does the work. An API provides a "menu" of functions or tasks that other programs can use.
3.  **Service:** This implies something that performs a specific job or provides a utility for others. Our `QR-Guard` API performs the service of scanning QR codes.

So, a **Web API Service** is essentially an "internet-accessible menu of tasks" that allows other programs or users to easily get work done (like scanning QR codes) without knowing the complex details of *how* that work is done.

## How to Use the `QR-Guard` Web API Service

Our `QR-Guard` Web API Service offers a main "dish" on its menu: scanning a QR code image.
Let's see how you would use it:

**Use Case:** Upload a QR code image and get a scan report.

### Input

You would send an image file (like a `.png` or `.jpg`) containing the QR code you want to scan.

### Output

The service will send back a "scan report" in a structured format called JSON. This report will tell you details like the URL found, if there were redirects, and a "phishing score" with a "verdict" (e.g., "Safe," "Suspicious," "Malicious").

### Example: Sending a QR Image

Imagine `QR-Guard`'s Web API Service is running at an address like `http://localhost:8000`. You can use a simple tool called `curl` (common on many computers) to send an image to it:

```bash
curl -X POST -F "file=@./my_qr_code.png" http://localhost:8000/scan
```
*   `curl`: The command-line tool.
*   `-X POST`: Tells `curl` we want to "post" (send) data.
*   `-F "file=@./my_qr_code.png"`: This is where we attach our image file. Replace `./my_qr_code.png` with the actual path to your QR code image.
*   `http://localhost:8000/scan`: This is the address of our "front desk" and the specific "task" (`/scan`) we want to perform.

When you run this command, `curl` sends your image to the `QR-Guard` Web API Service. The service processes it and sends back a report.

### Example Output

After sending the image, you might get a response that looks something like this:

```json
{
  "status": "ok",
  "results": [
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
}
```
This report tells you that a URL was found, it wasn't shortened or redirected, and it was considered "Safe" with a low phishing score.

## Inside the Web API Service: What Happens When You Send an Image?

Let's peek behind the front desk to see what happens when you upload an image.

### Step-by-Step Walkthrough

When you send your QR code image to the Web API Service:

1.  **Receive Request:** The Web API Service receives your image and the request to scan it.
2.  **Save Temporarily:** It saves your image file onto its temporary storage space.
3.  **Delegate Task:** It then hands off this temporary image file to the dedicated [QR Code Scan Engine](02_qr_code_scan_engine_.md) (the "expert" who knows how to actually read QR codes and analyze them).
4.  **Wait for Results:** The Web API Service waits for the [QR Code Scan Engine](02_qr_code_scan_engine_.md) to finish its work and send back the scan report.
5.  **Clean Up:** Once the report is received, the Web API Service responsibly deletes the temporary image file it saved.
6.  **Return Report:** Finally, the Web API Service sends this scan report back to you.

Here's a simple diagram to visualize this flow:

```mermaid
sequenceDiagram
    participant A as User/Application
    participant B as Web API Service
    participant C as QR Code Scan Engine

    A->>B: 1. Upload QR Code Image (POST /scan)
    Note over B: Receives image, saves temporarily.
    B->>C: 2. Request Scan with Image Path
    Note over C: Scans QR code, analyzes URL.
    C-->>B: 3. Return Scan Report
    Note over B: Deletes temporary image.
    B-->>A: 4. Send Scan Report (JSON)
```

### The Code Behind the "Front Desk" (`api.py`)

The `QR-Guard` Web API Service is built using a Python framework called FastAPI, which makes it easy to create these "front desk" services.

Let's look at a simplified version of the code that handles our `/scan` endpoint:

```python
# --- File: api.py ---
from fastapi import FastAPI, UploadFile, File, HTTPException
import shutil
import os
from qr_scanner import scan_qr # This is our QR Code Scan Engine!

app = FastAPI(
    title="Malicious QR Code Scanner",
    description="QR-based phishing and redirect abuse detection",
    version="1.0"
)

TMP_DIR = "/tmp/qr_uploads"
os.makedirs(TMP_DIR, exist_ok=True) # Ensure directory exists
```
*   `FastAPI`: This sets up our web service. `app` is like our whole "office building."
*   `UploadFile`, `File`, `HTTPException`: These are tools from FastAPI to handle file uploads and errors.
*   `scan_qr` from `qr_scanner`: This is the function that belongs to the [QR Code Scan Engine](02_qr_code_scan_engine_.md). Our Web API Service uses it to do the actual scanning.
*   `TMP_DIR`: A temporary folder where uploaded images will be saved before being scanned.

Now, let's look at the actual `/scan` "menu item" code:

```python
# --- File: api.py (continued) ---
@app.post("/scan")
async def scan_qr_api(file: UploadFile = File(...)):
    # 1. Check if the uploaded file is an image
    if not file.filename.lower().endswith((".png", ".jpg", ".jpeg")):
        raise HTTPException(status_code=400, detail="Upload an image file")

    # 2. Save the uploaded file temporarily
    path = os.path.join(TMP_DIR, file.filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        # 3. Ask the QR Code Scan Engine to do the actual scanning
        result = scan_qr(path)
    except Exception as e:
        # 4. Handle any errors during scanning
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # 5. ALWAYS clean up the temporary file, even if there was an error
        if os.path.exists(path):
            os.remove(path)

    # 6. Return the scan results
    return {
        "status": "ok",
        "results": result
    }
```
*   `@app.post("/scan")`: This special line tells FastAPI that the `scan_qr_api` function should run whenever someone sends a `POST` request to the `/scan` address.
*   `async def scan_qr_api(file: UploadFile = File(...)):`: This defines our "task." It expects a `file` which is an `UploadFile` (our QR image).
*   **Line 1 (Check file type):** It first makes sure you've uploaded a valid image file (PNG, JPG, JPEG). If not, it sends back an error.
*   **Line 2 (Save file):** It then saves your uploaded image temporarily using `shutil.copyfileobj`. This makes the image available for the scanner.
*   **Line 3 (Call Scanner):** This is the crucial step where our Web API Service uses the `scan_qr(path)` function. This function comes from the [QR Code Scan Engine](02_qr_code_scan_engine_.md) chapter, which does the heavy lifting of actually reading and analyzing the QR code.
*   **Line 4 (Error Handling):** If anything goes wrong during the scan, it catches the error and reports it.
*   **Line 5 (Cleanup):** The `finally` block ensures that no matter what happens (success or error), the temporary image file is *always* deleted. This is good practice to keep the system tidy.
*   **Line 6 (Return Results):** Finally, it takes the `result` from the `scan_qr` function and sends it back to you as a JSON response.

## Conclusion

In this chapter, we've learned that the **Web API Service** is like the "front desk" of our `QR-Guard` project. It provides a simple, internet-accessible way for you to submit QR code images and receive scan reports without needing to understand the complex inner workings. It acts as a friendly interface, handling file uploads, delegating the scanning task, and returning clear results.

Next, we'll dive deeper into the core of our system: the [QR Code Scan Engine](02_qr_code_scan_engine_.md), which is the "expert" that actually reads the QR codes and extracts their hidden information.

---


<sub><sup>[Moogambigai A](https://github.com/Moogambigai-2425) [Nikhil karthik S](https://github.com/nikhil-karthik-avvss) [Pandiarajan D](https://github.com/itz-me-pandian/)</sup></sub> <sub><sup>**References**: [[1]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/api.py), [[2]](https://github.com/itz-me-pandian/QR-Guard/blob/c7441634baa5b554e8795e1868517715b58e5eb5/qr_scanner.py)</sup></sub>

