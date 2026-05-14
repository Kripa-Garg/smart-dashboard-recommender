import streamlit as st
import pandas as pd

from data_engine.analyzer import analyze_data
from chart_engine.recommender import recommend_charts
from chart_engine.visualization_generator import generate_visualizations

# ══════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="VizAI · Intelligence Studio",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ══════════════════════════════════════════════════════════════
# MASTER CSS — "Luxury Sci-Fi Terminal"
# ══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Oxanium:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@300;400;500;600&display=swap');

/* ──────────────────────────────────────
   CSS VARIABLES
────────────────────────────────────── */
:root {
    --bg-void:      #030508;
    --bg-deep:      #060a0f;
    --bg-panel:     #0a1018;
    --bg-card:      #0d1520;
    --bg-hover:     #111e2e;
    --border-dim:   rgba(32, 178, 170, 0.10);
    --border-mid:   rgba(32, 178, 170, 0.22);
    --border-glow:  rgba(32, 178, 170, 0.50);
    --accent-teal:  #20b2aa;
    --accent-cyan:  #00e5ff;
    --accent-amber: #ffab00;
    --accent-rose:  #ff4d6d;
    --accent-violet:#a855f7;
    --text-primary: #e8f4f8;
    --text-secondary:#7fa8b8;
    --text-muted:   #2a4a5a;
    --glow-teal:    0 0 20px rgba(32,178,170,0.35), 0 0 60px rgba(32,178,170,0.12);
    --font-display: 'Oxanium', sans-serif;
    --font-mono:    'JetBrains Mono', monospace;
}

/* ──────────────────────────────────────
   RESET / BASE
────────────────────────────────────── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main {
    background-color: var(--bg-void) !important;
    color: var(--text-primary);
    font-family: var(--font-display);
}

[data-testid="stAppViewBlockContainer"] {
    padding: 0 !important;
    max-width: 100% !important;
}

#MainMenu, footer, header { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }

/* ──────────────────────────────────────
   SCROLLBAR
────────────────────────────────────── */
::-webkit-scrollbar { width: 3px; height: 3px; }
::-webkit-scrollbar-track { background: var(--bg-void); }
::-webkit-scrollbar-thumb {
    background: var(--accent-teal);
    border-radius: 2px;
    box-shadow: var(--glow-teal);
}

/* ──────────────────────────────────────
   SCANLINE OVERLAY
────────────────────────────────────── */
body::after {
    content: '';
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 9999;
    background: repeating-linear-gradient(
        0deg,
        transparent,
        transparent 2px,
        rgba(0,0,0,0.025) 2px,
        rgba(0,0,0,0.025) 4px
    );
}

/* ──────────────────────────────────────
   TOP NAVBAR
────────────────────────────────────── */
.viz-navbar {
    position: sticky;
    top: 0;
    z-index: 100;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 48px;
    height: 60px;
    background: rgba(3, 5, 8, 0.92);
    backdrop-filter: blur(20px);
    border-bottom: 1px solid var(--border-dim);
}

.viz-navbar-logo {
    display: flex;
    align-items: center;
    gap: 12px;
}

.viz-navbar-logo-mark {
    width: 32px; height: 32px;
    border: 1.5px solid var(--accent-teal);
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    position: relative;
    box-shadow: var(--glow-teal);
    background: rgba(32,178,170,0.06);
    font-family: var(--font-display);
    font-weight: 800;
    font-size: 16px;
    color: var(--accent-teal);
}

.viz-navbar-wordmark {
    font-family: var(--font-display);
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-primary);
}

.viz-navbar-wordmark span { color: var(--accent-teal); }

.viz-navbar-status {
    display: flex;
    align-items: center;
    gap: 24px;
}

.viz-status-chip {
    display: flex;
    align-items: center;
    gap: 7px;
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--text-secondary);
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.viz-status-chip .led {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--accent-teal);
    box-shadow: 0 0 6px var(--accent-teal), 0 0 12px rgba(32,178,170,0.4);
    animation: led-blink 3s ease-in-out infinite;
}

.viz-status-chip .led.amber {
    background: var(--accent-amber);
    box-shadow: 0 0 6px var(--accent-amber);
    animation: none;
}

@keyframes led-blink {
    0%, 90%, 100% { opacity: 1; }
    95% { opacity: 0.2; }
}

.viz-navbar-version {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--text-muted);
    letter-spacing: 0.12em;
    border: 1px solid var(--border-dim);
    padding: 3px 8px;
    border-radius: 4px;
}

/* ──────────────────────────────────────
   HERO
────────────────────────────────────── */
.viz-hero {
    position: relative;
    padding: 72px 80px 56px;
    overflow: hidden;
    border-bottom: 1px solid var(--border-dim);
}

.viz-hero::before {
    content: '';
    position: absolute;
    inset: 0;
    background-image:
        linear-gradient(var(--border-dim) 1px, transparent 1px),
        linear-gradient(90deg, var(--border-dim) 1px, transparent 1px);
    background-size: 48px 48px;
    mask-image: radial-gradient(ellipse 80% 100% at 20% 50%, black 30%, transparent 80%);
    pointer-events: none;
}

.viz-hero::after {
    content: '';
    position: absolute;
    top: -100px; left: -100px;
    width: 600px; height: 600px;
    background: radial-gradient(circle, rgba(32,178,170,0.06) 0%, transparent 60%);
    pointer-events: none;
    animation: orb-drift 12s ease-in-out infinite alternate;
}

@keyframes orb-drift {
    from { transform: translate(0, 0) scale(1); }
    to   { transform: translate(80px, 40px) scale(1.15); }
}

.viz-hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-family: var(--font-mono);
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--accent-teal);
    margin-bottom: 24px;
    position: relative;
    z-index: 1;
}

.viz-hero-eyebrow::before {
    content: '';
    width: 28px; height: 1px;
    background: var(--accent-teal);
    box-shadow: 0 0 8px var(--accent-teal);
}

.viz-hero-h1 {
    font-family: var(--font-display);
    font-size: clamp(40px, 5.5vw, 76px);
    font-weight: 800;
    line-height: 0.95;
    letter-spacing: -0.03em;
    color: var(--text-primary);
    margin-bottom: 24px;
    position: relative;
    z-index: 1;
}

.viz-hero-h1 .line2 {
    display: block;
    background: linear-gradient(100deg, var(--accent-teal) 0%, var(--accent-cyan) 50%, var(--accent-violet) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    filter: drop-shadow(0 0 30px rgba(32,178,170,0.3));
}

.viz-hero-desc {
    font-family: var(--font-display);
    font-size: 15px;
    font-weight: 300;
    color: var(--text-secondary);
    max-width: 440px;
    line-height: 1.7;
    position: relative;
    z-index: 1;
}

.viz-hero-corner {
    position: absolute;
    top: 24px; right: 48px;
    font-family: var(--font-mono);
    font-size: 9px;
    color: var(--text-muted);
    letter-spacing: 0.1em;
    text-align: right;
    line-height: 1.8;
    z-index: 1;
}

/* ──────────────────────────────────────
   CONTENT WRAPPER
────────────────────────────────────── */
.viz-content { padding: 0 80px 80px; }

/* ──────────────────────────────────────
   SECTION HEADERS
────────────────────────────────────── */
.viz-sh {
    display: flex;
    align-items: center;
    gap: 16px;
    margin: 52px 0 24px;
}

.viz-sh-num {
    font-family: var(--font-mono);
    font-size: 9px;
    font-weight: 600;
    color: var(--accent-teal);
    letter-spacing: 0.15em;
    background: rgba(32,178,170,0.08);
    border: 1px solid rgba(32,178,170,0.18);
    padding: 3px 8px;
    border-radius: 3px;
    text-transform: uppercase;
    white-space: nowrap;
}

.viz-sh-title {
    font-family: var(--font-display);
    font-size: 20px;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: -0.01em;
    white-space: nowrap;
}

.viz-sh-line {
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, var(--border-mid), transparent 80%);
    position: relative;
    min-width: 20px;
}

.viz-sh-line::before {
    content: '';
    position: absolute;
    left: 0; top: -1px;
    width: 4px; height: 3px;
    background: var(--accent-teal);
    box-shadow: var(--glow-teal);
}

/* ──────────────────────────────────────
   FILE UPLOADER
────────────────────────────────────── */
[data-testid="stFileUploader"] > div {
    background: var(--bg-card) !important;
    border: 1px solid var(--border-mid) !important;
    border-radius: 16px !important;
    padding: 40px !important;
    transition: border-color 0.3s, box-shadow 0.3s !important;
}

[data-testid="stFileUploader"] > div:hover {
    border-color: var(--border-glow) !important;
    box-shadow: var(--glow-teal) !important;
}

[data-testid="stFileUploaderDropzone"] label,
[data-testid="stFileUploaderDropzone"] span {
    font-family: var(--font-display) !important;
    color: var(--text-secondary) !important;
    font-size: 14px !important;
}

[data-testid="stFileUploaderDropzone"] button,
[data-testid="stBaseButton-secondary"] {
    background: rgba(32,178,170,0.1) !important;
    color: var(--accent-teal) !important;
    border: 1px solid rgba(32,178,170,0.3) !important;
    border-radius: 8px !important;
    font-family: var(--font-mono) !important;
    font-size: 11px !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    transition: all 0.2s !important;
}

/* ──────────────────────────────────────
   KPI GRID
────────────────────────────────────── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
}

.kpi-card {
    background: var(--bg-card);
    border: 1px solid var(--border-dim);
    border-radius: 14px;
    padding: 22px 26px 20px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s, box-shadow 0.3s, transform 0.3s;
    cursor: default;
}

.kpi-card:hover {
    border-color: var(--border-glow);
    box-shadow: var(--glow-teal);
    transform: translateY(-3px);
}

.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--accent-teal), transparent);
    opacity: 0;
    transition: opacity 0.3s;
}

.kpi-card:hover::before { opacity: 1; }

.kpi-card::after {
    content: '';
    position: absolute;
    bottom: -20px; right: -20px;
    width: 80px; height: 80px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(32,178,170,0.07), transparent 70%);
}

.kpi-icon {
    font-size: 16px;
    margin-bottom: 12px;
    display: block;
    color: var(--accent-teal);
    opacity: 0.7;
}

.kpi-value {
    font-family: var(--font-mono);
    font-size: 32px;
    font-weight: 600;
    color: #ffffff;
    line-height: 1;
    margin-bottom: 7px;
    letter-spacing: -0.02em;
    animation: fade-up 0.8s ease forwards;
}

@keyframes fade-up {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}

.kpi-label {
    font-family: var(--font-display);
    font-size: 10px;
    font-weight: 500;
    color: var(--text-muted);
    letter-spacing: 0.18em;
    text-transform: uppercase;
}

.kpi-bar {
    position: absolute;
    bottom: 0; left: 0;
    height: 2px;
    border-radius: 0 2px 0 0;
    animation: bar-grow 1.4s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes bar-grow {
    from { width: 0 !important; }
}

/* ──────────────────────────────────────
   DATAFRAME
────────────────────────────────────── */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border-mid) !important;
    border-radius: 14px !important;
    overflow: hidden !important;
}

/* ──────────────────────────────────────
   INSIGHT CARDS
────────────────────────────────────── */
.insights-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
}

.insight-card {
    background: var(--bg-card);
    border: 1px solid var(--border-dim);
    border-radius: 14px;
    padding: 22px 22px 18px;
    position: relative;
    overflow: hidden;
    transition: all 0.3s;
}

.insight-card:hover {
    border-color: var(--border-glow);
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}

.insight-card::before {
    content: '';
    position: absolute;
    top: -1px; left: 20px;
    width: 60px; height: 2px;
    border-radius: 0 0 4px 4px;
}

.insight-card.c0::before { background: var(--accent-teal); box-shadow: 0 0 10px var(--accent-teal); }
.insight-card.c1::before { background: var(--accent-violet); box-shadow: 0 0 10px var(--accent-violet); }
.insight-card.c2::before { background: var(--accent-amber); box-shadow: 0 0 10px var(--accent-amber); }

.insight-card .ins-tag {
    font-family: var(--font-mono);
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-bottom: 10px;
    display: block;
}

.insight-card.c0 .ins-tag { color: var(--accent-teal); }
.insight-card.c1 .ins-tag { color: var(--accent-violet); }
.insight-card.c2 .ins-tag { color: var(--accent-amber); }

.insight-card .ins-body {
    font-family: var(--font-display);
    font-size: 13px;
    font-weight: 400;
    color: var(--text-secondary);
    line-height: 1.6;
}

.insight-card .ins-bar-wrap {
    margin-top: 14px;
    height: 2px;
    background: rgba(255,255,255,0.05);
    border-radius: 2px;
    overflow: hidden;
}

.insight-card .ins-bar {
    height: 100%;
    border-radius: 2px;
    animation: bar-grow 1.4s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

.insight-card.c0 .ins-bar { background: var(--accent-teal); }
.insight-card.c1 .ins-bar { background: var(--accent-violet); }
.insight-card.c2 .ins-bar { background: var(--accent-amber); }

/* ──────────────────────────────────────
   RECOMMENDATION CARDS
────────────────────────────────────── */
.rec-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
}

.rec-card {
    background: var(--bg-card);
    border: 1px solid var(--border-dim);
    border-radius: 16px;
    padding: 28px 28px 24px;
    position: relative;
    overflow: hidden;
    transition: all 0.35s cubic-bezier(0.16, 1, 0.3, 1);
}

.rec-card:hover {
    border-color: var(--border-glow);
    box-shadow: var(--glow-teal);
    transform: translateY(-4px);
    background: var(--bg-hover);
}

.rec-card::before {
    content: '';
    position: absolute;
    top: 0; right: 0;
    width: 180px; height: 180px;
    background: radial-gradient(ellipse at top right, rgba(32,178,170,0.08), transparent 60%);
    pointer-events: none;
}

.rec-card:nth-child(2)::before {
    background: radial-gradient(ellipse at top right, rgba(168,85,247,0.08), transparent 60%);
}

.rec-card::after {
    content: '';
    position: absolute;
    top: 12px; right: 12px;
    width: 14px; height: 14px;
    border-top: 1.5px solid var(--border-glow);
    border-right: 1.5px solid var(--border-glow);
    border-radius: 0 4px 0 0;
    opacity: 0;
    transition: opacity 0.3s;
}

.rec-card:hover::after { opacity: 1; }

.rec-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-family: var(--font-mono);
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--accent-teal);
    background: rgba(32,178,170,0.08);
    border: 1px solid rgba(32,178,170,0.2);
    border-radius: 6px;
    padding: 5px 12px;
    margin-bottom: 16px;
}

.rec-card:nth-child(2) .rec-badge {
    color: var(--accent-violet);
    background: rgba(168,85,247,0.08);
    border-color: rgba(168,85,247,0.25);
}

.rec-badge-dot {
    width: 5px; height: 5px;
    border-radius: 50%;
    background: currentColor;
    box-shadow: 0 0 6px currentColor;
}

.rec-cols {
    font-family: var(--font-display);
    font-size: 15px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 12px;
}

.rec-cols code {
    font-family: var(--font-mono);
    font-size: 12px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    padding: 2px 8px;
    border-radius: 5px;
    color: var(--accent-cyan);
    margin: 0 3px;
}

.rec-reason {
    font-family: var(--font-display);
    font-size: 12.5px;
    font-weight: 300;
    color: var(--text-secondary);
    line-height: 1.65;
}

.rec-score-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 18px;
}

.rec-score-label {
    font-family: var(--font-mono);
    font-size: 9px;
    color: var(--text-muted);
    letter-spacing: 0.12em;
    text-transform: uppercase;
    white-space: nowrap;
}

.rec-score-track {
    flex: 1;
    height: 3px;
    background: rgba(255,255,255,0.04);
    border-radius: 3px;
    overflow: hidden;
}

.rec-score-fill {
    height: 100%;
    border-radius: 3px;
    background: linear-gradient(90deg, var(--accent-teal), var(--accent-cyan));
    box-shadow: 0 0 8px rgba(32,178,170,0.5);
    animation: bar-grow 1.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

.rec-card:nth-child(2) .rec-score-fill {
    background: linear-gradient(90deg, var(--accent-violet), #d8b4fe);
    box-shadow: 0 0 8px rgba(168,85,247,0.4);
}

.rec-score-val {
    font-family: var(--font-mono);
    font-size: 10px;
    color: var(--accent-teal);
    font-weight: 600;
}

.rec-card:nth-child(2) .rec-score-val { color: var(--accent-violet); }

/* ──────────────────────────────────────
   CHART PANEL
────────────────────────────────────── */
.chart-panel {
    background: var(--bg-card);
    border: 1px solid var(--border-dim);
    border-radius: 16px;
    overflow: hidden;
    transition: border-color 0.3s, box-shadow 0.3s;
    margin-bottom: 4px;
}

.chart-panel:hover {
    border-color: var(--border-mid);
    box-shadow: 0 16px 48px rgba(0,0,0,0.5);
}

.chart-panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 18px;
    background: rgba(0,0,0,0.35);
    border-bottom: 1px solid var(--border-dim);
}

.chart-panel-meta { display: flex; flex-direction: column; gap: 3px; }

.chart-panel-type {
    font-family: var(--font-mono);
    font-size: 9px;
    font-weight: 600;
    color: var(--accent-teal);
    letter-spacing: 0.18em;
    text-transform: uppercase;
}

.chart-panel-cols {
    font-family: var(--font-mono);
    font-size: 9px;
    color: var(--text-muted);
    letter-spacing: 0.06em;
}

.chart-panel-controls {
    display: flex;
    gap: 6px;
    align-items: center;
}

.chart-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
}

.chart-dot.active {
    background: var(--accent-teal);
    box-shadow: 0 0 8px var(--accent-teal), 0 0 16px rgba(32,178,170,0.3);
    animation: led-blink 4s ease-in-out infinite;
}

.chart-dot.idle { background: rgba(255,255,255,0.08); }

.chart-panel-body { padding: 16px; }

/* ──────────────────────────────────────
   STREAMLIT IMAGE
────────────────────────────────────── */
[data-testid="stImage"] img {
    border-radius: 8px;
    width: 100% !important;
}

/* ──────────────────────────────────────
   EMPTY STATE
────────────────────────────────────── */
.viz-empty {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 96px 40px;
    text-align: center;
    border: 1px dashed var(--border-dim);
    border-radius: 20px;
    background: var(--bg-card);
    margin-top: 8px;
    overflow: hidden;
}

.viz-empty::before {
    content: '';
    position: absolute;
    inset: 0;
    background-image:
        linear-gradient(var(--border-dim) 1px, transparent 1px),
        linear-gradient(90deg, var(--border-dim) 1px, transparent 1px);
    background-size: 32px 32px;
    mask-image: radial-gradient(ellipse 80% 80% at 50% 50%, black, transparent);
}

.viz-empty-ring {
    position: relative;
    width: 80px; height: 80px;
    margin-bottom: 28px;
    z-index: 1;
}

.viz-empty-ring::before,
.viz-empty-ring::after {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 50%;
    border: 1px solid var(--border-mid);
    animation: ring-expand 3s ease-out infinite;
}

.viz-empty-ring::after { animation-delay: 1.5s; }

.viz-empty-icon-inner {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
    z-index: 2;
}

@keyframes ring-expand {
    0%   { transform: scale(0.6); opacity: 0.8; }
    100% { transform: scale(2.0); opacity: 0; }
}

.viz-empty-title {
    font-family: var(--font-display);
    font-size: 18px;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 10px;
    z-index: 1;
    position: relative;
}

.viz-empty-sub {
    font-family: var(--font-display);
    font-size: 13px;
    font-weight: 300;
    color: var(--text-muted);
    max-width: 360px;
    line-height: 1.7;
    z-index: 1;
    position: relative;
}

/* ──────────────────────────────────────
   COLUMNS GAP FIX
────────────────────────────────────── */
[data-testid="stHorizontalBlock"] { gap: 16px !important; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# NAVBAR
# ══════════════════════════════════════════════════════════════
st.markdown("""
<nav class="viz-navbar">
    <div class="viz-navbar-logo">
        <div class="viz-navbar-logo-mark">V</div>
        <span class="viz-navbar-wordmark">Viz<span>AI</span></span>
    </div>
    <div class="viz-navbar-status">
        <div class="viz-status-chip">
            <span class="led"></span>
            System Online
        </div>
        <div class="viz-status-chip">
            <span class="led amber"></span>
            Awaiting Input
        </div>
        <div class="viz-navbar-version">v2.0.0</div>
    </div>
</nav>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# HERO
# ══════════════════════════════════════════════════════════════
st.markdown("""
<div class="viz-hero">
    <div class="viz-hero-corner">
        INTELLIGENCE STUDIO<br>
        DATA ANALYTICS ENGINE<br>
        BUILD 2026.04
    </div>
    <div class="viz-hero-eyebrow">AI-Powered Visualization</div>
    <h1 class="viz-hero-h1">
        Smart Data<br>
        <span class="line2">Intelligence.</span>
    </h1>
    <p class="viz-hero-desc">
        Upload any dataset and get AI-curated chart recommendations, key insights, and an auto-generated visual dashboard — in seconds.
    </p>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# BODY
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="viz-content">', unsafe_allow_html=True)

st.markdown("""
<div class="viz-sh">
    <span class="viz-sh-num">01 · INPUT</span>
    <span class="viz-sh-title">Upload Dataset</span>
    <div class="viz-sh-line"></div>
</div>
""", unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Drag & drop a CSV file here, or click to browse",
    type=["csv"],
    label_visibility="visible",
)

# ══════════════════════════════════════════════════════════════
# DATA PIPELINE
# ══════════════════════════════════════════════════════════════
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    analysis = analyze_data(df)
    recommendations = recommend_charts(analysis)

    num_rows, num_cols = df.shape
    num_numeric = len(df.select_dtypes(include="number").columns)
    num_cat = num_cols - num_numeric
    null_pct = round(df.isnull().sum().sum() / (num_rows * num_cols) * 100, 1)

    # ── KPI Stats ───────────────────────────────────────────────
    st.markdown("""
    <div class="viz-sh" style="margin-top:36px;">
        <span class="viz-sh-num">02 · OVERVIEW</span>
        <span class="viz-sh-title">Dataset Statistics</span>
        <div class="viz-sh-line"></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <span class="kpi-icon">⬡</span>
            <div class="kpi-value">{num_rows:,}</div>
            <div class="kpi-label">Total Rows</div>
            <div class="kpi-bar" style="width:85%; background: linear-gradient(90deg, #20b2aa, #00e5ff);"></div>
        </div>
        <div class="kpi-card">
            <span class="kpi-icon">◈</span>
            <div class="kpi-value">{num_cols}</div>
            <div class="kpi-label">Columns</div>
            <div class="kpi-bar" style="width:60%; background: linear-gradient(90deg, #a855f7, #d8b4fe);"></div>
        </div>
        <div class="kpi-card">
            <span class="kpi-icon">◇</span>
            <div class="kpi-value">{num_numeric}</div>
            <div class="kpi-label">Numeric Fields</div>
            <div class="kpi-bar" style="width:70%; background: linear-gradient(90deg, #ffab00, #ffd166);"></div>
        </div>
        <div class="kpi-card">
            <span class="kpi-icon">✦</span>
            <div class="kpi-value">{null_pct}%</div>
            <div class="kpi-label">Missing Values</div>
            <div class="kpi-bar" style="width:{min(null_pct * 2, 95)}%; background: linear-gradient(90deg, #ff4d6d, #ff8fa3);"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Dataset Preview ──────────────────────────────────────────
    st.markdown("""
    <div class="viz-sh">
        <span class="viz-sh-num">03 · DATA</span>
        <span class="viz-sh-title">Dataset Preview</span>
        <div class="viz-sh-line"></div>
    </div>
    """, unsafe_allow_html=True)

    st.dataframe(df.head(6), use_container_width=True)

    # ── Key Insights ──────────────────────────────────────────────
    if "insights" in analysis and analysis["insights"]:
        st.markdown("""
        <div class="viz-sh">
            <span class="viz-sh-num">04 · INTEL</span>
            <span class="viz-sh-title">Key Insights</span>
            <div class="viz-sh-line"></div>
        </div>
        """, unsafe_allow_html=True)

        tags = ["STAT ANALYSIS", "TREND DETECTED", "PATTERN FOUND"]
        widths = ["78%", "55%", "91%"]
        html = '<div class="insights-grid">'
        for i, ins in enumerate(analysis["insights"][:3]):
            html += f"""
            <div class="insight-card c{i}">
                <span class="ins-tag">{tags[i % len(tags)]}</span>
                <div class="ins-body">{ins}</div>
                <div class="ins-bar-wrap">
                    <div class="ins-bar" style="width:{widths[i % len(widths)]};"></div>
                </div>
            </div>"""
        html += '</div>'
        st.markdown(html, unsafe_allow_html=True)

    # ── Filter best charts ────────────────────────────────────────
    best_charts = {}
    for rec in recommendations["recommended_charts"]:
        cols = tuple(rec["columns"])
        score = rec.get("priority_score", 0)
        if cols not in best_charts or score > best_charts[cols]["priority_score"]:
            best_charts[cols] = rec

    filtered = sorted(
        best_charts.values(),
        key=lambda x: x.get("priority_score", 0),
        reverse=True
    )[:2]

    # ── Recommendation Cards ──────────────────────────────────────
    st.markdown("""
    <div class="viz-sh">
        <span class="viz-sh-num">05 · RECOMMEND</span>
        <span class="viz-sh-title">AI Chart Recommendations</span>
        <div class="viz-sh-line"></div>
    </div>
    """, unsafe_allow_html=True)

    rec_html = '<div class="rec-grid">'
    for i, rec in enumerate(filtered):
        cols_str = " × ".join([f"<code>{c}</code>" for c in rec["columns"]])
        score = rec.get("priority_score", 0)
        score_pct = min(int(score * 10) if score <= 10 else int(score), 100)
        rec_html += f"""
        <div class="rec-card">
            <div class="rec-badge"><span class="rec-badge-dot"></span>{rec['chart_type'].replace('_', ' ')}</div>
            <div class="rec-cols">Columns: {cols_str}</div>
            <div class="rec-reason">{rec['reason']}</div>
            <div class="rec-score-row">
                <span class="rec-score-label">Relevance</span>
                <div class="rec-score-track">
                    <div class="rec-score-fill" style="width:{score_pct}%;"></div>
                </div>
                <span class="rec-score-val">{score_pct}%</span>
            </div>
        </div>"""
    rec_html += '</div>'
    st.markdown(rec_html, unsafe_allow_html=True)

    # ── Visual Dashboard ──────────────────────────────────────────
    st.markdown("""
    <div class="viz-sh">
        <span class="viz-sh-num">06 · VISUAL</span>
        <span class="viz-sh-title">Generated Dashboard</span>
        <div class="viz-sh-line"></div>
    </div>
    """, unsafe_allow_html=True)

    chart_paths = generate_visualizations(df, filtered)
    col1, col2 = st.columns(2, gap="medium")

    for i, path in enumerate(chart_paths):
        chart_type = filtered[i]["chart_type"].replace(
            "_", " ").upper() if i < len(filtered) else f"CHART {i+1}"
        cols_label = " × ".join(
            filtered[i]["columns"]) if i < len(filtered) else ""

        with (col1 if i % 2 == 0 else col2):
            st.markdown(f"""
            <div class="chart-panel">
                <div class="chart-panel-header">
                    <div class="chart-panel-meta">
                        <span class="chart-panel-type">{chart_type}</span>
                        <span class="chart-panel-cols">{cols_label}</span>
                    </div>
                    <div class="chart-panel-controls">
                        <div class="chart-dot active"></div>
                        <div class="chart-dot idle"></div>
                        <div class="chart-dot idle"></div>
                    </div>
                </div>
                <div class="chart-panel-body">
            """, unsafe_allow_html=True)
            st.image(path, use_container_width=True)
            st.markdown("</div></div>", unsafe_allow_html=True)

else:
    # ── Empty State ───────────────────────────────────────────────
    st.markdown("""
    <div class="viz-empty">
        <div class="viz-empty-ring">
            <div class="viz-empty-icon-inner">📡</div>
        </div>
        <div class="viz-empty-title">Awaiting Dataset</div>
        <div class="viz-empty-sub">
            Upload a CSV file above. VizAI will analyze your data, surface hidden insights, and generate a complete visual dashboard automatically.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)
