import streamlit as st
import os
from dotenv import load_dotenv


load_dotenv()


from fetchers import fetch_pagespeed


st.set_page_config(page_title="PageSpeed Insights Dashboard", layout="wide")


st.markdown(
    """
    <style>
        /* =========================
           Theme variables
           ========================= */


        /* Light Mode */
        :root {
            --color-bg: #ffffff;
            --color-text: #111827;
            --color-text-secondary: #1f2937;
            --color-border: #d1d5db;
            --color-bg-secondary: #f3f4f6;
            --color-shadow: rgba(0, 0, 0, 0.08);
            --color-blue: #1e40af;
            --color-blue-light: #dbeafe;
        }
        


        /* Dark Mode */
        @media (prefers-color-scheme: dark) {
            :root {
                --color-bg: #0f172a;
                --color-text: #f1f5f9;
                --color-text-secondary: #cbd5e1;
                --color-border: #334155;
                --color-bg-secondary: #1e293b;
                --color-shadow: rgba(0, 0, 0, 0.3);
                --color-blue: #60a5fa;
                --color-blue-light: rgba(96, 165, 250, 0.1);
            }
        }


        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            color: var(--color-text);
        }


        /* =========================
           ✅ LIGHT MODE FIXES
           Make ALL dashboard headings/labels dark + fully visible
           ========================= */
        @media (prefers-color-scheme: light) {


            /* Override Streamlit container opacity */
            [data-testid="stMarkdownContainer"],
            [data-testid="stMarkdownContainer"] *,
            .device-card,
            .device-card *,
            .device-content,
            .device-content * {
                opacity: 1 !important;
                color: #111827 !important;
            }


            /* Make all markdown headings dark and bold */
            [data-testid="stMarkdownContainer"] h1,
            [data-testid="stMarkdownContainer"] h2,
            [data-testid="stMarkdownContainer"] h3,
            [data-testid="stMarkdownContainer"] h4,
            [data-testid="stMarkdownContainer"] h5,
            [data-testid="stMarkdownContainer"] h6 {
                color: #111827 !important;
                font-weight: 900 !important;
                opacity: 1 !important;
            }


            /* Make all markdown text dark */
            [data-testid="stMarkdownContainer"] p,
            [data-testid="stMarkdownContainer"] span,
            [data-testid="stMarkdownContainer"] li,
            [data-testid="stMarkdownContainer"] div {
                color: #111827 !important;
                opacity: 1 !important;
            }


            /* ✅ Custom dashboard labels - EXPLICIT DARK COLORS */
            .score-circle-label,
            .score-row-label,
            .vital-label,
            .vital-description,
            .legend-text,
            .device-card,
            .device-content {
                color: #111827 !important;
                opacity: 1 !important;
                font-weight: 800 !important;
            }


            /* Device header stays blue (already set) */
            .device-header {
                background: linear-gradient(135deg, #1e3a8a, #1e40af) !important;
                color: #111827 !important;
                font-weight: 900 !important;
            }


            /* Vital value stays blue */
            .vital-value {
                color: #1e40af !important;
                font-weight: 900 !important;
            }


            /* Make description text slightly darker but still visible */
            .vital-description {
                color: #374151 !important;
                font-weight: 700 !important;
                opacity: 1 !important;
            }


            /* Legend text dark */
            .legend-text {
                color: #111827 !important;
                font-weight: 800 !important;
                opacity: 1 !important;
            }


            /* Score row labels dark */
            .score-row-label {
                color: #111827 !important;
                font-weight: 800 !important;
                opacity: 1 !important;
            }


            /* Section titles - light blue background with BLACK text for maximum visibility */
            .section-title {
                color: #111827 !important;
                background: #dbeafe !important;
                padding: 0.5rem 1rem !important;
                display: inline-block !important;
                border-radius: 4px !important;
                font-weight: 900 !important;
                opacity: 1 !important;
                text-transform: uppercase;
                letter-spacing: 1.5px;
            }
        }


        /* Headings default (works in dark too via vars) */
        h1, h2, h3, h4, h5, h6 {
            color: var(--color-text);
            font-weight: 800;
        }


        .header-section {
            margin-bottom: 2rem;
        }


        .legend-container {
            display: flex;
            gap: 2rem;
            margin: 2rem 0;
            padding: 1.5rem;
            background: var(--color-bg-secondary);
            border-radius: 8px;
            border: 2px solid var(--color-border);
            flex-wrap: wrap;
            justify-content: center;
        }


        .legend-item {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }


        .legend-circle {
            width: 24px;
            height: 24px;
            border-radius: 50%;
            border: 2px solid;
        }


        .legend-circle.excellent {
            border-color: #16a34a;
            background: linear-gradient(135deg, #22c55e, #16a34a);
        }


        .legend-circle.good {
            border-color: #f59e0b;
            background: linear-gradient(135deg, #fbbf24, #f59e0b);
        }


        .legend-circle.average {
            border-color: #ea580c;
            background: linear-gradient(135deg, #fb923c, #ea580c);
        }


        .legend-circle.poor {
            border-color: #dc2626;
            background: linear-gradient(135deg, #ef4444, #dc2626);
        }


        .legend-text {
            font-size: 0.95rem;
            color: var(--color-text);
            font-weight: 800;
        }


        .results-container {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
        }


        .device-card {
            background: var(--color-bg);
            border: 2px solid var(--color-border);
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 8px var(--color-shadow);
        }


        .device-header {
            background: linear-gradient(135deg, #1e3a8a, #1e40af);
            padding: 1.5rem;
            border-bottom: 3px solid #1e3a8a;
            text-align: center;
            font-weight: 900;
            font-size: 1.25rem;
            color: #ffffff !important;
        }


        .device-content {
            padding: 2rem;
            color: var(--color-text);
        }


        .score-circle-container {
            display: flex;
            justify-content: center;
            margin-bottom: 2rem;
        }


        .score-circle {
            width: 160px;
            height: 160px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 3.5rem;
            font-weight: 900;
            border: 8px solid;
            color: white !important;
            position: relative;
            box-shadow: 0 6px 16px rgba(0, 0, 0, 0.15);
        }


        .score-circle.excellent {
            border-color: #16a34a;
            background: linear-gradient(135deg, #22c55e, #16a34a);
        }


        .score-circle.good {
            border-color: #f59e0b;
            background: linear-gradient(135deg, #fbbf24, #f59e0b);
        }


        .score-circle.average {
            border-color: #ea580c;
            background: linear-gradient(135deg, #fb923c, #ea580c);
        }


        .score-circle.poor {
            border-color: #dc2626;
            background: linear-gradient(135deg, #ef4444, #dc2626);
        }


        .score-circle-label {
            text-align: center;
            font-size: 1rem;
            color: var(--111827-text);
            margin-top: 1rem;
            font-weight: 800;
        }


        .divider {
            height: 2px;
            background: var(--color-border);
            margin: 2rem 0;
        }


        .section-title {
            font-size: 0.9rem;
            font-weight: 900;
            color: var(111827);
            margin-bottom: 1.5rem;
            text-transform: uppercase;
            letter-spacing: 1.5px;
        }


        .mini-circle {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 48px;
            height: 48px;
            border-radius: 50%;
            font-size: 1.3rem;
            font-weight: 800;
            color: white !important;
            border: 3px solid;
            flex-shrink: 0;
            box-shadow: 0 3px 8px rgba(0, 0, 0, 0.15);
        }


        .mini-circle.excellent {
            border-color: #16a34a;
            background: linear-gradient(135deg, #22c55e, #16a34a);
        }


        .mini-circle.good {
            border-color: #f59e0b;
            background: linear-gradient(135deg, #fbbf24, #f59e0b);
        }


        .mini-circle.average {
            border-color: #ea580c;
            background: linear-gradient(135deg, #fb923c, #ea580c);
        }


        .mini-circle.poor {
            border-color: #dc2626;
            background: linear-gradient(135deg, #ef4444, #dc2626);
        }


        .score-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 1.2rem 1.5rem;
            background: var(--color-bg-secondary);
            border: 2px solid var(--color-border);
            border-radius: 8px;
            margin-bottom: 0.75rem;
        }


        .score-row-label {
            font-weight: 800;
            color: var(--color-text);
            flex: 1;
            font-size: 1rem;
        }


        .vitals-grid-container {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }


        .vital-box {
            background: var(--color-blue-light);
            border: 2px solid #93c5fd;
            border-radius: 12px;
            padding: 1.5rem;
            text-align: center;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 1rem;
            transition: all 0.3s ease;
        }


        @media (prefers-color-scheme: dark) {
            .vital-box {
                background: rgba(96, 165, 250, 0.12);
                border: 2px solid rgba(96, 165, 250, 0.4);
            }
        }


        .vital-box:hover {
            box-shadow: 0 6px 16px var(--color-shadow);
            transform: translateY(-2px);
            border-color: var(--color-blue);
        }


        .vital-icon {
            font-size: 2.8rem;
            line-height: 1;
        }


        .vital-label {
            font-size: 0.9rem;
            color: var(--color-text);
            font-weight: 800;
            line-height: 1.4;
        }


        .vital-value {
            font-size: 2rem;
            font-weight: 900;
            color: var(--color-blue) !important;
        }


        .vital-description {
            font-size: 0.75rem;
            color: var(--color-text-secondary);
            line-height: 1.3;
            font-weight: 600;
        }


        /* Expanders (Diagnostics) */
        .stExpander {
            border: 2px solid var(--color-border) !important;
        }


        .streamlit-expanderHeader {
            background-color: var(--color-bg-secondary) !important;
            color: var(--color-text) !important;
            font-weight: 900 !important;
        }


        .streamlit-expanderHeader p,
        .streamlit-expanderHeader span {
            color: var(--color-text) !important;
            font-weight: 900 !important;
            opacity: 1 !important;
        }


        .streamlit-expanderContent,
        .streamlit-expanderContent p,
        .streamlit-expanderContent li {
            color: var(--color-text) !important;
            opacity: 1 !important;
            font-weight: 700 !important;
        }


        /* Inputs (generic) */
        input, textarea, select {
            color: var(--color-text) !important;
            background-color: var(--color-bg-secondary) !important;
            border-color: var(--color-border) !important;
        }


        label {
            color: var(--color-text) !important;
            font-weight: 800 !important;
        }


        button, .stButton button {
            font-weight: 800 !important;
        }


        /* ✅ Light mode ONLY: URL input with proper visibility */
        @media (prefers-color-scheme: light) {
            [data-testid="stTextInput"] input {
                color: white !important;
                -webkit-text-fill-color: white !important;
                caret-color: white !important;
                background-color: #f3f4f6 !important;
                border: 2px solid #d1d5db !important;
            }


            [data-testid="stTextInput"] input::placeholder {
                color: #f1f5f9 !important; 
                opacity: 1 !important;
            }


            [data-testid="stTextInput"] input:focus {
                background-color: #0f172a !important;
                border-color: #1e40af !important;
                box-shadow: 0 0 0 3px rgba(30, 64, 175, 0.1) !important;
            }
        }


        @media (max-width: 1024px) {
            .results-container { grid-template-columns: 1fr; }
            .legend-container { flex-direction: column; gap: 1rem; }
            .vitals-grid-container { grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); }
        }


        @media (max-width: 768px) {
            .vitals-grid-container { grid-template-columns: repeat(2, 1fr); gap: 1rem; }
            .vital-box { padding: 1rem; }
            .vital-value { font-size: 1.5rem; }
        }


        @media (max-width: 480px) {
            .vitals-grid-container { grid-template-columns: 1fr; }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown("## 🚀 PageSpeed Insights Dashboard")
st.markdown("---")


st.markdown('<div class="header-section">', unsafe_allow_html=True)
col1, col2 = st.columns([4, 1])


with col1:
    site_url = st.text_input(
        "Website URL",
        value=os.environ.get("SITE_URL", "https://allelitecfc.com/"),
        placeholder="https://example.com",
        label_visibility="collapsed",
    )


with col2:
    analyze_button = st.button("Analyze", use_container_width=True, type="primary")


st.markdown("</div>", unsafe_allow_html=True)


pagespeed_key = os.environ.get("PAGESPEED_API_KEY", "")


EXCLUDED_METRICS = {"total-blocking-time"}



def normalize_score(s):
    if s is None:
        return None
    try:
        f = float(s)
    except Exception:
        return None
    if f <= 1:
        return round(f * 100, 1)
    return round(f, 1)



def get_score_color(score):
    if score is None:
        return "poor"
    if score >= 90:
        return "excellent"
    elif score >= 50:
        return "good"
    elif score >= 25:
        return "average"
    else:
        return "poor"



def fetch_both(url, key):
    mobile = fetch_pagespeed(url, api_key=key or None, strategy="mobile")
    desktop = fetch_pagespeed(url, api_key=key or None, strategy="desktop")
    return mobile, desktop



def fmt(numeric, display):
    if numeric is not None:
        try:
            numeric = float(numeric)
        except Exception:
            numeric = None


    if numeric is not None:
        if numeric >= 1000:
            return f"{numeric/1000:.2f} s"
        else:
            return f"{int(round(numeric))} ms"
    if display:
        return display
    return "N/A"



def clean_desc(desc: str) -> str:
    return (desc or "").strip()



DIAG_ACTIONS = {
    "unused-javascript": [
        "Remove unused JS (tree-shake, code split, remove unused plugins).",
        "Defer non-critical scripts (`defer` / `async` where safe).",
        "Load heavy features only on pages that need them.",
    ],
    "unused-css-rules": [
        "Remove unused CSS (purge unused selectors, reduce theme/plugin CSS).",
        "Inline critical CSS and defer the rest.",
    ],
    "render-blocking-resources": [
        "Inline critical CSS and defer non-critical CSS.",
        "Defer non-critical JS to avoid blocking first paint.",
        "Use `preload` for key fonts/CSS when needed.",
    ],
    "total-byte-weight": [
        "Reduce page payload: compress images, remove heavy JS/CSS, lazy-load media.",
        "Enable Brotli/Gzip and long cache headers for static assets.",
    ],
    "bootup-time": [
        "Reduce JS bundle size and third-party scripts.",
        "Prefer lighter libraries and remove duplicate polyfills.",
    ],
    "third-party-summary": [
        "Remove unnecessary third-party scripts (chat widgets, trackers).",
        "Load third-party scripts after interaction or consent.",
    ],
    "server-response-time": [
        "Improve TTFB using caching (server/page), faster hosting, and DB optimization.",
        "Use a CDN and reduce backend render time.",
    ],
    "uses-text-compression": [
        "Enable Brotli or Gzip compression for HTML/CSS/JS.",
    ],
}



def render_diagnostics(diagnostics):
    if not diagnostics:
        st.info("No diagnostics available for this run.")
        return


    def diag_sort_key(d):
        return (0 if d.get("displayValue") else 1, d.get("title") or d.get("id") or "")


    for d in sorted(diagnostics, key=diag_sort_key):
        diag_id = d.get("id") or ""
        title = d.get("title") or diag_id or "Diagnostic"
        value = d.get("displayValue") or ""
        header = f"{title} — {value}" if value else title


        with st.expander(header, expanded=False):
            desc = clean_desc(d.get("description"))
            if desc:
                st.markdown("**Why this matters**")
                st.markdown(desc)


            actions = DIAG_ACTIONS.get(diag_id)
            if actions:
                st.markdown("**What to do**")
                for a in actions:
                    st.markdown(f"- {a}")


            details = d.get("details") or {}
            dtype = details.get("type")


            if dtype == "table":
                headings = details.get("headings", [])
                items = details.get("items", [])


                if headings and items:
                    cols = [h.get("key") for h in headings if h.get("key")]
                    labels = {h.get("key"): h.get("label") for h in headings if h.get("key")}


                    rows = []
                    for it in items:
                        row = {}
                        for c in cols:
                            v = it.get(c)
                            if isinstance(v, dict) and "text" in v:
                                row[labels.get(c, c)] = v.get("text")
                            else:
                                row[labels.get(c, c)] = v
                        rows.append(row)


                    st.dataframe(rows, use_container_width=True, height=260)


            if dtype == "opportunity":
                overall = []
                if details.get("overallSavingsMs") is not None:
                    overall.append(f"Estimated time savings: {details['overallSavingsMs']} ms")
                if details.get("overallSavingsBytes") is not None:
                    overall.append(f"Estimated byte savings: {details['overallSavingsBytes']} bytes")
                if overall:
                    st.markdown("**Potential savings**")
                    for line in overall:
                        st.markdown(f"- {line}")



VITAL_ICONS = {
    "first-contentful-paint": "⏱️",
    "largest-contentful-paint": "⚡",
    "speed-index": "📊",
    "cumulative-layout-shift": "📐",
}


VITAL_DESCRIPTIONS = {
    "first-contentful-paint": "Time until first content appears",
    "largest-contentful-paint": "Time until main content loads",
    "speed-index": "How quickly content is displayed",
    "cumulative-layout-shift": "Visual stability score",
}



def render_device_card(device_data, device_icon, device_name):
    perf = normalize_score(device_data.get("performance_score"))
    accessibility = normalize_score(device_data.get("accessibility_score"))
    best_practices = normalize_score(device_data.get("best_practices_score"))
    seo = normalize_score(device_data.get("seo_score"))


    perf_color = get_score_color(perf)
    acc_color = get_score_color(accessibility)
    best_color = get_score_color(best_practices)
    seo_color = get_score_color(seo)


    st.markdown('<div class="device-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="device-header">{device_icon} {device_name}</div>', unsafe_allow_html=True)
    st.markdown('<div class="device-content">', unsafe_allow_html=True)


    st.markdown(
        f"""
        <div class="score-circle-container">
            <div>
                <div class="score-circle {perf_color}">{int(perf) if perf is not None else 'N/A'}</div>
                <div class="score-circle-label">Performance</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<div class="section-title">Scores</div>', unsafe_allow_html=True)


    st.markdown(
        f"""
        <div class="score-row">
            <span class="score-row-label">Accessibility</span>
            <span class="mini-circle {acc_color}">{int(accessibility) if accessibility is not None else 'N/A'}</span>
        </div>
        <div class="score-row">
            <span class="score-row-label">Best Practices</span>
            <span class="mini-circle {best_color}">{int(best_practices) if best_practices is not None else 'N/A'}</span>
        </div>
        <div class="score-row">
            <span class="score-row-label">SEO</span>
            <span class="mini-circle {seo_color}">{int(seo) if seo is not None else 'N/A'}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">⚡ Core Web Vitals & Metrics</div>', unsafe_allow_html=True)


    metrics = device_data.get("metrics", {}) or {}
    keys = sorted(k for k in metrics.keys() if k not in EXCLUDED_METRICS)


    vitals_html = '<div class="vitals-grid-container">'
    for key in keys:
        label = key.replace("-", " ").title()
        m_val = metrics.get(key, {})
        m_num = m_val.get("numeric_ms") if isinstance(m_val, dict) else None
        m_disp = m_val.get("display") if isinstance(m_val, dict) else m_val
        m_formatted = fmt(m_num, m_disp)


        icon = VITAL_ICONS.get(key, "📌")
        description = VITAL_DESCRIPTIONS.get(key, "")


        vitals_html += (
            f'<div class="vital-box">'
            f'<div class="vital-icon">{icon}</div>'
            f'<div class="vital-label">{label}</div>'
            f'<div class="vital-value">{m_formatted}</div>'
            f'<div class="vital-description">{description}</div>'
            f"</div>"
        )


    vitals_html += "</div>"
    st.markdown(vitals_html, unsafe_allow_html=True)


    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Diagnostics</div>', unsafe_allow_html=True)


    diagnostics = device_data.get("diagnostics", [])
    render_diagnostics(diagnostics)


    st.markdown("</div></div>", unsafe_allow_html=True)



def show_results(mobile, desktop):
    st.markdown("---")
    st.markdown("## Results")


    st.markdown('<div class="results-container">', unsafe_allow_html=True)


    col1, col2 = st.columns(2)
    with col1:
        render_device_card(mobile, "📱", "Mobile")
    with col2:
        render_device_card(desktop, "🖥️", "Desktop")


    st.markdown("</div>", unsafe_allow_html=True)


    st.markdown(
        """
        <div class="legend-container">
            <div class="legend-item">
                <div class="legend-circle excellent"></div>
                <span class="legend-text">Excellent (90+)</span>
            </div>
            <div class="legend-item">
                <div class="legend-circle good"></div>
                <span class="legend-text">Good (50-89)</span>
            </div>
            <div class="legend-item">
                <div class="legend-circle average"></div>
                <span class="legend-text">Average (25-49)</span>
            </div>
            <div class="legend-item">
                <div class="legend-circle poor"></div>
                <span class="legend-text">Poor (&lt;25)</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )



if analyze_button or st.session_state.get("has_results"):
    if not site_url:
        st.error("❌ Please provide a website URL.")
    else:
        with st.spinner("Analyzing..."):
            try:
                mobile, desktop = fetch_both(site_url, pagespeed_key)
                st.session_state.has_results = True
                show_results(mobile, desktop)
            except Exception as e:
                st.error(f"❌ Error: {e}")