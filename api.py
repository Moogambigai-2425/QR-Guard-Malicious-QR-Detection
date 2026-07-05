from fastapi import FastAPI, UploadFile, File, HTTPException
import shutil
import os
from qr_scanner import scan_qr

app = FastAPI(
    title="Malicious QR Code Scanner",
    description="QR-based phishing and redirect abuse detection",
    version="1.0"
)

TMP_DIR = "/tmp/qr_uploads"
os.makedirs(TMP_DIR, exist_ok=True)

@app.post("/scan")
async def scan_qr_api(file: UploadFile = File(...)):
    if not file.filename.lower().endswith((".png", ".jpg", ".jpeg")):
        raise HTTPException(status_code=400, detail="Upload an image file")

    path = os.path.join(TMP_DIR, file.filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        result = scan_qr(path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(path):
            os.remove(path)

    return {
        "status": "ok",
        "results": result
    }
