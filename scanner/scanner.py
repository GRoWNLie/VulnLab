"""
VulnLab Scanner - VulnLab demo uygulamasındaki SQLi ve XSS açıklarını tespit eden
basit bir tarayıcı.

*** GÜVENLİK SINIRI: Bu araç yalnızca localhost/127.0.0.1 hedeflerine karşı
çalışır. Başka bir host verilirse çalışmayı reddeder. Bu araç, iznin olmadığı
sistemlere karşı kullanılmak için TASARLANMAMIŞTIR ve TEŞVİK EDİLMEMEKTEDİR. ***
"""
import argparse
import sys
from urllib.parse import urlparse

import requests

ALLOWED_HOSTS = {"127.0.0.1", "localhost"}

SQLI_PAYLOADS = [
    "' OR '1'='1",
    "' OR '1'='1' -- ",
    "admin'--",
]

XSS_MARKER = "VULNLAB_XSS_TEST_12345"
XSS_PAYLOAD = f"<script>{XSS_MARKER}</script>"


def assert_safe_target(base_url: str):
    host = urlparse(base_url).hostname
    if host not in ALLOWED_HOSTS:
        print(f"[!] Refusing to scan '{host}'. This scanner only targets {ALLOWED_HOSTS}.")
        print("[!] It is built to test the local VulnLab demo app, not third-party systems.")
        sys.exit(1)


def test_sqli_login(base_url: str):
    print("\n=== SQL Injection test: /login ===")
    baseline = requests.post(f"{base_url}/login", data={"username": "nonexistent_user_xyz", "password": "wrong"})
    baseline_success = "Login successful" in baseline.text

    for payload in SQLI_PAYLOADS:
        resp = requests.post(f"{base_url}/login", data={"username": payload, "password": "irrelevant"})
        vulnerable = "Login successful" in resp.text and not baseline_success
        status = "VULNERABLE" if vulnerable else "not triggered"
        print(f"  payload={payload!r:30} -> {status}")
        if vulnerable:
            print("    [!] Login bypass achieved via SQL injection.")


def test_xss_search(base_url: str):
    print("\n=== Reflected XSS test: /search ===")
    resp = requests.get(f"{base_url}/search", params={"q": XSS_PAYLOAD})
    reflected_unescaped = XSS_PAYLOAD in resp.text
    reflected_escaped = XSS_MARKER in resp.text and not reflected_unescaped

    if reflected_unescaped:
        print(f"  [!] VULNERABLE - payload reflected unescaped in response body.")
    elif reflected_escaped:
        print("  [OK] Payload was reflected but HTML-escaped (not exploitable).")
    else:
        print("  [OK] Payload not reflected.")


def main():
    parser = argparse.ArgumentParser(
        description="VulnLab scanner — tests the local VulnLab demo app for SQLi/XSS. "
                     "Refuses to run against non-localhost targets."
    )
    parser.add_argument("--url", default="http://127.0.0.1:5000", help="Base URL of the running VulnLab app")
    args = parser.parse_args()

    assert_safe_target(args.url)

    try:
        requests.get(args.url, timeout=3)
    except requests.RequestException:
        print(f"[!] Could not reach {args.url}. Is VulnLab running? (python app/app.py)")
        sys.exit(1)

    test_sqli_login(args.url)
    test_xss_search(args.url)


if __name__ == "__main__":
    main()
