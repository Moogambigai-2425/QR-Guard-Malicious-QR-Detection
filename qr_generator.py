import qrcode

# Demo URLs
safe_url = "https://www.wikipedia.org"
malicious_url = "http://192.168.1.5/login/verify-account"

# Generate SAFE QR
safe_qr = qrcode.make(safe_url)
safe_qr.save("input/safe_qr.png")

# Generate MALICIOUS QR (for demo)
malicious_qr = qrcode.make(malicious_url)
malicious_qr.save("input/malicious_qr.png")

print("QR codes generated successfully!")