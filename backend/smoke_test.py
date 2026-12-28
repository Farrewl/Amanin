"""
smoke_test.py — quick in-process sanity check, tidak butuh server/port asli.
Jalankan: python smoke_test.py
"""
import json
import sys
import time

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

CASES = [
    ("HEALTH", "GET", "/api/v1/health", None),
    ("SAFE - google", "POST", "/api/v1/detect/url", {"url": "https://www.google.com/search?q=hello"}),
    ("HIGH - ip+@+keywords", "POST", "/api/v1/detect/url",
     {"url": "http://192.168.1.5/paypal-secure-login@verify-account.tk/webscr"}),
    ("HIGH - shortener", "POST", "/api/v1/detect/url", {"url": "http://bit.ly/3xAbCdE"}),
    ("SUSPICIOUS - odd tld, https, clean", "POST", "/api/v1/detect/url",
     {"url": "https://promo-diskon.xyz/event"}),
    ("No scheme - github.com (real domain, tests WHOIS timeout path)", "POST",
     "/api/v1/detect/url", {"url": "github.com"}),
    ("Invalid URL", "POST", "/api/v1/detect/url", {"url": "!!!not a url###"}),
    ("Empty URL", "POST", "/api/v1/detect/url", {"url": ""}),
]

exit_code = 0
for name, method, path, payload in CASES:
    start = time.time()
    try:
        if method == "GET":
            resp = client.get(path)
        else:
            resp = client.post(path, json=payload)
        elapsed = time.time() - start
        print(f"\n=== {name} [{resp.status_code}] ({elapsed:.2f}s) ===")
        try:
            print(json.dumps(resp.json(), indent=2, ensure_ascii=False))
        except Exception:
            print(resp.text)
    except Exception as exc:
        elapsed = time.time() - start
        print(f"\n=== {name} -> EXCEPTION after {elapsed:.2f}s: {exc!r} ===")
        exit_code = 1

sys.exit(exit_code)
