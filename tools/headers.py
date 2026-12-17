"""Regenerate vercel.json security headers. Run after editing index.html or admin.html:
    python3 tools/headers.py
The Content-Security-Policy only allows the page's own inline scripts (by SHA-256 hash)."""
import base64, hashlib, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUPABASE = "https://xinhknkfwbrpirxuitng.supabase.co"

def script_hashes(name):
    html = open(os.path.join(ROOT, name), encoding="utf-8").read()
    out = []
    for m in re.finditer(r"<script>(.*?)</script>", html, re.S):
        digest = hashlib.sha256(m.group(1).encode("utf-8")).digest()
        out.append("'sha256-" + base64.b64encode(digest).decode() + "'")
    return out

def csp(name):
    return "; ".join([
        "default-src 'self'",
        "script-src 'self' " + " ".join(script_hashes(name)),
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
        "font-src https://fonts.gstatic.com",
        "connect-src 'self' " + SUPABASE,
        "img-src 'self' data:",
        "object-src 'none'",
        "base-uri 'none'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ])

common = [
    {"key": "X-Content-Type-Options", "value": "nosniff"},
    {"key": "X-Frame-Options", "value": "DENY"},
    {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
    {"key": "Permissions-Policy", "value": "geolocation=(self), camera=(), microphone=(), payment=(), usb=()"},
    {"key": "Cross-Origin-Opener-Policy", "value": "same-origin"},
]
cfg = {
    "cleanUrls": False,
    "headers": [
        {"source": "/(.*)", "headers": common},
        {"source": "/", "headers": [{"key": "Content-Security-Policy", "value": csp("index.html")}]},
        {"source": "/index.html", "headers": [{"key": "Content-Security-Policy", "value": csp("index.html")}]},
        {"source": "/admin.html", "headers": [
            {"key": "Content-Security-Policy", "value": csp("admin.html")},
            {"key": "X-Robots-Tag", "value": "noindex, nofollow"},
            {"key": "Cache-Control", "value": "no-store"},
        ]},
    ],
}
with open(os.path.join(ROOT, "vercel.json"), "w") as f:
    json.dump(cfg, f, indent=2)
print("vercel.json updated:", len(script_hashes("index.html")), "+", len(script_hashes("admin.html")), "script hashes")
