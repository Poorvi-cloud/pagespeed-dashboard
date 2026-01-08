import requests
import os

# Diagnostics/audit keys you want to show in UI (you can add more anytime)
DIAG_KEYS = [
    "render-blocking-resources",
    "unused-css-rules",
    "unused-javascript",
    "uses-long-cache-ttl",
    "total-byte-weight",
    "dom-size",
    "mainthread-work-breakdown",
    "bootup-time",
    "third-party-summary",
    "third-party-facades",
    "server-response-time",
    "uses-text-compression",
    "uses-optimized-images",
    "uses-webp-images",
    "uses-responsive-images",
    "offscreen-images",
    "unminified-css",
    "unminified-javascript",
    "efficient-animated-content",
    "legacy-javascript",
    "font-display",
    "duplicated-javascript",
    "uses-rel-preconnect",
    "uses-rel-preload",
    "uses-http2",
    "uses-passive-event-listeners",
    "no-document-write",
    "non-composited-animations",
    "layout-shifts",
    "long-tasks",
]

# Force these categories so you always get the 4 donuts
# PSI API: category is "repeated" query param [web:57][web:61]
DEFAULT_CATEGORIES = ["performance", "accessibility", "best-practices", "seo"]


def fetch_pagespeed(url, api_key=None, strategy="mobile", categories=None):
    categories = categories or DEFAULT_CATEGORIES

    params = {
        "url": url,
        "strategy": strategy,
        # IMPORTANT: repeated param -> requests will serialize list as ?category=a&category=b...
        "category": categories,
    }
    if api_key:
        params["key"] = api_key

    r = requests.get(
        "https://www.googleapis.com/pagespeedonline/v5/runPagespeed",
        params=params,
        timeout=60
    )
    r.raise_for_status()
    data = r.json()

    lh = data.get("lighthouseResult", {})
    categories_obj = lh.get("categories", {})
    audits = lh.get("audits", {})

    # Scores (0..1)
    perf_score = categories_obj.get("performance", {}).get("score")
    accessibility_score = categories_obj.get("accessibility", {}).get("score")
    best_practices_score = categories_obj.get("best-practices", {}).get("score")
    seo_score = categories_obj.get("seo", {}).get("score")

    # Metrics
    metric_keys = [
        "first-contentful-paint",
        "largest-contentful-paint",
        "speed-index",
        "total-blocking-time",
        "cumulative-layout-shift",
    ]

    metrics = {}
    for key in metric_keys:
        a = audits.get(key)
        if not a:
            continue
        metrics[key] = {
            "display": a.get("displayValue", ""),
            "numeric_ms": a.get("numericValue"),
        }

    # Diagnostics (rich)
    diagnostics = []
    for key in DIAG_KEYS:
        a = audits.get(key)
        if not a:
            continue

        diagnostics.append({
            "id": key,
            "title": a.get("title"),
            "description": a.get("description"),
            "score": a.get("score"),
            "scoreDisplayMode": a.get("scoreDisplayMode"),
            "displayValue": a.get("displayValue"),
            "numericValue": a.get("numericValue"),
            "details": a.get("details"),
        })

    return {
        "performance_score": perf_score,
        "accessibility_score": accessibility_score,
        "best_practices_score": best_practices_score,
        "seo_score": seo_score,
        "metrics": metrics,
        "diagnostics": diagnostics,
        "raw": data,
    }


if __name__ == "__main__":
    test_url = "https://www.example.com"
    api_key = os.environ.get("PAGESPEED_API_KEY")
    res = fetch_pagespeed(test_url, api_key=api_key, strategy="mobile")
    print("Scores:",
          res["performance_score"],
          res["accessibility_score"],
          res["best_practices_score"],
          res["seo_score"])
    print("Diagnostics count:", len(res["diagnostics"]))
