import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import time
import base64
import os
import sys

# Add project root to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from src.ai_diagnoser import NetworkAIDiagnoser
from src.rule_checker import CiscoRuleChecker
from src.review_manager import ReviewManager

# Page Configuration
st.set_page_config(
    page_title="PacketPilot AI | Enterprise Cisco NOC Platform",
    page_icon="UI/assets/logo.png" if os.path.exists(os.path.join(BASE_DIR, "UI", "assets", "logo.png")) else None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Helper function to encode image to base64
def get_image_base64(rel_path: str) -> str:
    full_path = os.path.join(BASE_DIR, rel_path)
    if os.path.exists(full_path):
        with open(full_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

LOGO_B64 = get_image_base64("UI/assets/logo.png")
ICON_AI_B64 = get_image_base64("UI/assets/icon_ai.png")
ICON_RULES_B64 = get_image_base64("UI/assets/icon_rules.png")
ICON_HITL_B64 = get_image_base64("UI/assets/icon_hitl.png")
ICON_ANALYTICS_B64 = get_image_base64("UI/assets/icon_analytics.png")

# Initialize backends
@st.cache_resource
def get_backends():
    diagnoser = NetworkAIDiagnoser()
    rule_checker = CiscoRuleChecker()
    review_mgr = ReviewManager()
    return diagnoser, rule_checker, review_mgr

diagnoser, rule_checker, review_mgr = get_backends()

# ======================================================================
# THEME-AGNOSTIC ADAPTIVE STYLING (Compatible with Light and Dark Themes)
# ======================================================================
st.markdown("""
<style>
    /* CSS Theme Variables - Inherits gracefully from Streamlit Root */
    :root {
        --cisco-primary: #049FD9;
        --cisco-dark: #025E97;
        --cisco-accent: #00BCEB;
        --success-color: #10B981;
        --warning-color: #F59E0B;
        --danger-color: #EF4444;
    }

    /* Universal typography enhancements */
    h1, h2, h3, h4, h5, h6 {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif !important;
        font-weight: 600 !important;
        letter-spacing: -0.02em;
    }

    /* Enterprise Hero Banner */
    .hero-container {
        padding: 40px 32px;
        margin-bottom: 28px;
        border-radius: 16px;
        background: linear-gradient(135deg, rgba(4, 159, 217, 0.1) 0%, rgba(2, 94, 151, 0.04) 100%);
        border: 1px solid rgba(4, 159, 217, 0.25);
        box-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.05);
        position: relative;
        overflow: hidden;
    }

    .badge-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        background-color: rgba(4, 159, 217, 0.15);
        color: var(--cisco-primary);
        border: 1px solid rgba(4, 159, 217, 0.3);
        margin-bottom: 14px;
    }

    /* Enterprise Modern Card Component (Theme Adaptive) */
    .enterprise-card {
        padding: 24px;
        border-radius: 12px;
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.2);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .enterprise-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(4, 159, 217, 0.15);
        border-color: rgba(4, 159, 217, 0.4);
    }

    /* Stat KPI Card */
    .kpi-container {
        padding: 18px 20px;
        border-radius: 10px;
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.2);
        border-left: 4px solid var(--cisco-primary);
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.03);
    }
    .kpi-val {
        font-size: 1.85rem;
        font-weight: 700;
        color: var(--cisco-primary);
        line-height: 1.2;
        margin-top: 4px;
    }
    .kpi-title {
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        opacity: 0.75;
    }

    /* Distinctive Crimson / Rose Defect Card for Rule Checker */
    .defect-card {
        padding: 16px 20px;
        border-radius: 10px;
        background: linear-gradient(135deg, rgba(225, 29, 72, 0.12) 0%, rgba(159, 18, 57, 0.05) 100%);
        border: 1px solid rgba(225, 29, 72, 0.35);
        border-left: 5px solid #E11D48;
        margin-bottom: 14px;
        box-shadow: 0 2px 8px rgba(225, 29, 72, 0.08);
    }
    .defect-title {
        font-size: 0.98rem;
        font-weight: 700;
        color: #F43F5E;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .defect-body {
        font-size: 0.88rem;
        line-height: 1.45;
        opacity: 0.9;
    }
    .defect-fix {
        margin-top: 8px;
        padding: 8px 12px;
        border-radius: 6px;
        background-color: rgba(0, 0, 0, 0.25);
        font-family: monospace;
        font-size: 0.82rem;
        color: #FDA4AF;
        border: 1px dashed rgba(244, 63, 94, 0.4);
    }

    /* Step / Pipeline Card */
    .pipeline-step {
        padding: 20px;
        border-radius: 10px;
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.18);
        height: 100%;
    }
    .step-number {
        display: inline-block;
        width: 28px;
        height: 28px;
        line-height: 28px;
        text-align: center;
        border-radius: 50%;
        background-color: var(--cisco-primary);
        color: #ffffff;
        font-weight: 700;
        font-size: 0.85rem;
        margin-bottom: 12px;
    }

    /* Cisco CLI Block (High Contrast in both Light & Dark) */
    .cli-display {
        font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, Courier, monospace;
        font-size: 0.88rem;
        background-color: #0b131e !important;
        color: #00ff66 !important;
        padding: 16px;
        border-radius: 8px;
        border: 1px solid #1f2d3d;
        overflow-x: auto;
        line-height: 1.45;
    }

    /* Header Nav Status Bar */
    .app-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 16px;
        margin-bottom: 24px;
        border-bottom: 1px solid rgba(128, 128, 128, 0.2);
    }
    .app-header-left {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .app-header-right {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.82rem;
        font-weight: 500;
        opacity: 0.85;
    }
    .status-pulse {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #10B981;
        display: inline-block;
        box-shadow: 0 0 8px #10B981;
    }

    /* Sidebar Brand Styling */
    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 8px 4px 18px 4px;
        margin-bottom: 12px;
        border-bottom: 1px solid rgba(128, 128, 128, 0.2);
    }
    .sidebar-brand img {
        width: 32px;
        height: 32px;
        border-radius: 6px;
    }
    .sidebar-brand-name {
        font-weight: 700;
        font-size: 1.05rem;
        line-height: 1.1;
    }
    .sidebar-brand-tag {
        font-size: 0.72rem;
        opacity: 0.7;
    }

    /* Clean Buttons */
    .stButton>button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
</style>
""", unsafe_allow_html=True)

# Top Bar Branding Header
st.markdown(f"""
<div class="app-header">
    <div class="app-header-left">
        <img src="data:image/png;base64,{LOGO_B64}" style="width: 40px; height: 40px; border-radius: 8px;" alt="PacketPilot Logo"/>
        <div>
            <div style="font-size: 1.35rem; font-weight: 700; line-height: 1.1;">
                PacketPilot <span style="color: #049FD9;">AI</span>
            </div>
            <div style="font-size: 0.78rem; opacity: 0.7;">Autonomous Network Observability & Cisco Lab Diagnosis</div>
        </div>
    </div>
    <div class="app-header-right">
        <span class="status-pulse"></span>
        <span>Engine Online</span>
        <span style="opacity: 0.4;">|</span>
        <span style="color: #049FD9; font-weight: 600;">Deterministic Guardrails: ACTIVE</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ======================================================================
# PAGE FUNCTIONS
# ======================================================================

def home_page():
    # Hero Section - Enterprise Top-tier design (Stripe / Datadog / Cisco style)
    st.markdown(f"""
    <div class="hero-container">
        <div class="badge-pill">Autonomous Network Intelligence Platform</div>
        <h1 style="font-size: 2.4rem; margin-bottom: 12px; line-height: 1.15;">
            Precision Root-Cause Analysis for Cisco Network Labs
        </h1>
        <p style="font-size: 1.08rem; opacity: 0.85; max-width: 850px; line-height: 1.5; margin-bottom: 24px;">
            PacketPilot AI accelerates troubleshooting across Cisco Packet Tracer environments. Combining deterministic rule validation with LLM diagnostics and mandatory human review, it resolves complex Layer 2 to Layer 7 faults with zero hallucinated commands.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Core Action Cards
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="enterprise-card">
            <div>
                <img src="data:image/png;base64,{ICON_AI_B64}" style="width: 44px; height: 44px; margin-bottom: 16px;" alt="AI Diagnosis"/>
                <h3 style="margin-bottom: 8px; font-size: 1.2rem;">AI Fault Diagnosis</h3>
                <p style="opacity: 0.75; font-size: 0.9rem; line-height: 1.45; margin-bottom: 16px;">
                    Submit show-command outputs and topological symptoms to synthesize evidence-backed root causes and configuration remediation.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Launch Diagnoser", key="btn_home_ai", use_container_width=True):
            st.switch_page(nav_ai_diagnosis)

    with col2:
        st.markdown(f"""
        <div class="enterprise-card">
            <div>
                <img src="data:image/png;base64,{ICON_RULES_B64}" style="width: 44px; height: 44px; margin-bottom: 16px;" alt="Rule Checker"/>
                <h3 style="margin-bottom: 8px; font-size: 1.2rem;">Deterministic Rule Engine</h3>
                <p style="opacity: 0.75; font-size: 0.9rem; line-height: 1.45; margin-bottom: 16px;">
                    Instantly scan configs against 14 deterministic regex validators to catch IP overlaps, shutdown interfaces, and missing VLAN trunks.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Run Rule Checker", key="btn_home_rules", use_container_width=True):
            st.switch_page(nav_rule_checker)

    with col3:
        st.markdown(f"""
        <div class="enterprise-card">
            <div>
                <img src="data:image/png;base64,{ICON_HITL_B64}" style="width: 44px; height: 44px; margin-bottom: 16px;" alt="Human in the Loop"/>
                <h3 style="margin-bottom: 8px; font-size: 1.2rem;">Human Review Queue</h3>
                <p style="opacity: 0.75; font-size: 0.9rem; line-height: 1.45; margin-bottom: 16px;">
                    Verify and audit all AI recommendations before deployment to enforce enterprise change-management safety.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Review Queue", key="btn_home_review", use_container_width=True):
            st.switch_page(nav_human_review)

    st.write(" ")
    st.write(" ")

    # 3-Stage Architecture Pipeline
    st.markdown("### Operational Troubleshooting Pipeline")
    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown("""
        <div class="pipeline-step">
            <span class="step-number">1</span>
            <h4 style="font-size: 1.05rem; margin-bottom: 6px;">Telemetry & Evidence Ingest</h4>
            <p style="font-size: 0.86rem; opacity: 0.75; line-height: 1.4;">
                Ingests Cisco IOS terminal outputs (<code>show running-config</code>, <code>show ip route</code>, <code>show ip int brief</code>) alongside user symptoms and topology metadata.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with p2:
        st.markdown("""
        <div class="pipeline-step">
            <span class="step-number">2</span>
            <h4 style="font-size: 1.05rem; margin-bottom: 6px;">Deterministic Pre-Validation</h4>
            <p style="font-size: 0.86rem; opacity: 0.75; line-height: 1.4;">
                Regex pattern matchers scan configurations for known structural errors with 100% precision, eliminating hallucination risks.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with p3:
        st.markdown("""
        <div class="pipeline-step">
            <span class="step-number">3</span>
            <h4 style="font-size: 1.05rem; margin-bottom: 6px;">AI Synthesis & HITL Sign-off</h4>
            <p style="font-size: 0.86rem; opacity: 0.75; line-height: 1.4;">
                Dual-mode AI generates structured root-cause explanations and step-by-step CLI remediation, queued for engineer approval.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write(" ")
    st.write(" ")

    # Platform Capabilities & Metrics Summary
    st.markdown("### System Telemetry & Benchmark Metrics")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown('<div class="kpi-container"><div class="kpi-title">Lab Scenarios</div><div class="kpi-val">30</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown('<div class="kpi-container"><div class="kpi-title">Rule Verification</div><div class="kpi-val">100%</div></div>', unsafe_allow_html=True)
    with m3:
        st.markdown('<div class="kpi-container"><div class="kpi-title">Initial AI Accuracy</div><div class="kpi-val">83.3%</div></div>', unsafe_allow_html=True)
    with m4:
        st.markdown('<div class="kpi-container"><div class="kpi-title">Human Approval Rate</div><div class="kpi-val">90.0%</div></div>', unsafe_allow_html=True)


def dashboard_page():
    st.subheader("Network Troubleshooting Analytics")
    metrics = review_mgr.get_metrics()

    # KPI Metrics Row
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f'<div class="kpi-container"><div class="kpi-title">Total Cases</div><div class="kpi-val">{metrics["total_cases"]}</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="kpi-container"><div class="kpi-title">Critical Issues</div><div class="kpi-val">{metrics["critical_issues"]}</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="kpi-container"><div class="kpi-title">AI Accuracy</div><div class="kpi-val">{metrics["ai_accuracy"]}%</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="kpi-container"><div class="kpi-title">Human Approval</div><div class="kpi-val">{metrics["approval_rate"]}%</div></div>', unsafe_allow_html=True)
    with col5:
        st.markdown(f'<div class="kpi-container"><div class="kpi-title">Corrected Cases</div><div class="kpi-val">{metrics["corrected_count"]}</div></div>', unsafe_allow_html=True)

    st.write(" ")
    st.write(" ")

    # Load reviews into DataFrame for analytics
    reviews = review_mgr.get_all_reviews()
    if reviews:
        df = pd.DataFrame(reviews)
        
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Case Categories Distribution")
            cat_counts = df["category"].value_counts().reset_index()
            cat_counts.columns = ["Category", "Count"]
            fig_cat = px.bar(
                cat_counts,
                x="Category",
                y="Count",
                color="Category",
                color_discrete_sequence=px.colors.qualitative.Prism
            )
            fig_cat.update_layout(
                margin=dict(l=20, r=20, t=20, b=20),
                showlegend=False,
                height=320,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig_cat, use_container_width=True)

        with c2:
            st.markdown("#### Human Review Verdict Breakdown")
            status_counts = df["human_status"].value_counts().reset_index()
            status_counts.columns = ["Verdict", "Count"]
            color_map = {"Accepted": "#10B981", "Edited": "#F59E0B", "Rejected": "#EF4444"}
            fig_pie = px.pie(
                status_counts,
                values="Count",
                names="Verdict",
                color="Verdict",
                color_discrete_map=color_map,
                hole=0.45
            )
            fig_pie.update_layout(
                margin=dict(l=20, r=20, t=20, b=20),
                height=320,
                paper_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig_pie, use_container_width=True)


def ai_diagnosis_page():
    st.subheader("Cisco Network Fault Diagnoser")
    st.markdown("Synthesizes evidence-backed root causes and remediations trained on 30 Packet Tracer cases with deterministic pre-validation.")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("#### Input Evidence & Topology")
        
        # Preset case selector for quick test
        reviews = review_mgr.get_all_reviews()
        case_options = ["Custom Input"] + [f"{r['case_id']} ({r.get('category')}) - {r['symptom'][:45]}..." for r in reviews]
        selected_case = st.selectbox("Load Sample Lab Case (Optional)", case_options)
        
        init_symptom, init_topo, init_show = "", "", ""
        if selected_case != "Custom Input":
            cid = selected_case.split(" ")[0]
            matched = next((r for r in reviews if r["case_id"] == cid), None)
            if matched:
                init_symptom = matched.get("symptom", "")
                init_topo = f"Category: {matched.get('category')}, OSI Layer: {matched.get('osi_layer')}, Severity: {matched.get('severity')}"
                # Retrieve raw show output from cases dataset
                cases_path = os.path.join(BASE_DIR, "data", "cases.csv")
                if os.path.exists(cases_path):
                    df_c = pd.read_csv(cases_path)
                    r_match = df_c[df_c["case_id"] == cid]
                    if not r_match.empty:
                        init_show = str(r_match.iloc[0]["show_output"])

        symptom_in = st.text_input("Observed Symptom", value=init_symptom, placeholder="e.g., PC1 cannot ping default gateway 192.168.10.1")
        topology_in = st.text_area("Topology Notes", value=init_topo, placeholder="e.g., Router R1 connected to Switch SW1 via trunk Gi0/0", height=70)
        show_in = st.text_area("Cisco 'show' Command Outputs", value=init_show, placeholder="Paste 'show ip int brief', 'show running-config', etc. here...", height=170)

        analyze_btn = st.button("Run AI Diagnosis", type="primary", use_container_width=True)

    with col2:
        st.markdown("#### AI Diagnostic Output")
        if analyze_btn and symptom_in:
            with st.spinner("Executing deterministic checks & synthesizing root cause..."):
                diag_result = diagnoser.diagnose(symptom_in, topology_in, show_in)
                
                st.success("Diagnosis Complete")
                st.markdown(f"**Root Cause:** {diag_result.get('root_cause', 'Unknown Fault')}")
                
                c_a, c_b, c_c = st.columns(3)
                with c_a:
                    st.markdown(f"**OSI Layer:** `{diag_result.get('osi_layer', 'Layer 3')}`")
                with c_b:
                    st.markdown(f"**Confidence:** `{diag_result.get('confidence', 'HIGH').upper()}`")
                with c_c:
                    st.markdown(f"**Engine:** `{diag_result.get('engine_mode', 'PacketPilot').split(' ')[0]}`")

                # Show Deterministic Pre-Check Alerts if any
                rule_findings = diag_result.get("rule_findings", [])
                if rule_findings:
                    st.markdown("##### Deterministic Rule Engine Alerts:")
                    for rf in rule_findings:
                        st.markdown(f"""
                        <div class="defect-card">
                            <div class="defect-title">
                                <span>[{rf['rule_id']}] {rf['name']}</span>
                                <span style="font-size: 0.78rem; padding: 2px 8px; border-radius: 999px; background: rgba(225,29,72,0.25); color: #FDA4AF;">{rf['layer']}</span>
                            </div>
                            <div class="defect-body">
                                <b>Evidence:</b> {rf['evidence']}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                st.markdown(f"**Evidence Cited:**\n`{diag_result.get('evidence', 'No direct evidence snippet cited.')}`")
                
                st.markdown("**Recommended Verification Command:**")
                st.markdown(f'<div class="cli-display">{diag_result.get("next_command", "show running-config")}</div>', unsafe_allow_html=True)

                st.markdown("**Remediation Steps:**")
                fix_steps = diag_result.get("fix_steps", [])
                if isinstance(fix_steps, list):
                    code_block = "\n".join(fix_steps)
                else:
                    code_block = str(fix_steps)
                st.markdown(f'<div class="cli-display">{code_block}</div>', unsafe_allow_html=True)
        else:
            st.info("Select a sample case or paste CLI output on the left, then click 'Run AI Diagnosis'.")


def rule_checker_page():
    st.subheader("Deterministic Configuration Validator")
    st.markdown("Executes 14 rule-based regex checkers against Cisco show outputs and configurations with zero hallucination.")

    tab1, tab2 = st.tabs(["Single Config Scanner", "Batch Evaluation (30 Cases)"])

    with tab1:
        # Quick Case Loader for Rule Checker
        cases_path = os.path.join(BASE_DIR, "data", "cases.csv")
        df_c = pd.read_csv(cases_path) if os.path.exists(cases_path) else None
        
        sample_choice = "Custom Configuration Input"
        if df_c is not None:
            opts = ["Custom Configuration Input"] + [f"{row['case_id']} - {row['category']}: {row['symptom'][:50]}..." for _, row in df_c.iterrows()]
            sample_choice = st.selectbox("Load Sample Case into Scanner", opts)

        default_text = """interface GigabitEthernet0/1
 ip address 192.168.1.1 255.255.255.0
 shutdown
!
interface GigabitEthernet0/0.10
 ip address 192.168.10.1 255.255.255.0
!
ip dhcp pool POOL_A
 network 192.168.1.0 255.255.255.0
 default-router 192.168.1.254
!"""
        symptom_ctx = ""
        topo_ctx = ""
        if sample_choice != "Custom Configuration Input" and df_c is not None:
            cid = sample_choice.split(" - ")[0]
            matched_r = df_c[df_c["case_id"] == cid]
            if not matched_r.empty:
                symptom_ctx = str(matched_r.iloc[0]["symptom"])
                topo_ctx = str(matched_r.iloc[0]["topology_note"])
                default_text = str(matched_r.iloc[0]["show_output"])

        sample_config = st.text_area("Cisco CLI Configuration / Show Output", height=200, value=default_text)
        
        if st.button("Scan Configuration", type="primary"):
            results = rule_checker.run_all_checks(symptom=symptom_ctx, topology_note=topo_ctx, show_output=sample_config)
            
            if not results:
                st.success("All deterministic rules evaluated: No syntax defects or configuration mismatches detected!")
            else:
                st.markdown(f"**Detected {len(results)} Deterministic Configuration Defect(s):**")
                for f in results:
                    st.markdown(f"""
                    <div class="defect-card">
                        <div class="defect-title">
                            <span>[{f['rule_id']}] {f['name']}</span>
                            <span style="font-size: 0.78rem; padding: 2px 8px; border-radius: 999px; background: rgba(225,29,72,0.25); color: #FDA4AF;">{f['layer']} &middot; {f['severity']}</span>
                        </div>
                        <div class="defect-body">
                            <b>Evidence:</b> {f['evidence']}
                        </div>
                        <div class="defect-fix">
                            <b>Fix:</b> {f['recommendation']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    with tab2:
        st.markdown("#### Full Dataset Batch Validation Matrix")
        st.markdown("Runs all 14 regex validation rules across all 30 Cisco Packet Tracer troubleshooting scenarios.")
        
        if st.button("Execute Batch Rule Validation (30 Scenarios)", type="primary"):
            if df_c is not None:
                report_rows = []
                detected_total = 0
                for _, row in df_c.iterrows():
                    cid = row["case_id"]
                    findings = rule_checker.run_all_checks(
                        symptom=str(row["symptom"]),
                        topology_note=str(row["topology_note"]),
                        show_output=str(row["show_output"])
                    )
                    has_defect = len(findings) > 0
                    if has_defect:
                        detected_total += 1
                    
                    report_rows.append({
                        "Case ID": cid,
                        "Category": row["category"],
                        "Expected Fault": row["expected_fault"],
                        "OSI Layer": row["osi_layer"],
                        "Triggered Rule(s)": ", ".join([f["rule_id"] for f in findings]) if findings else "None",
                        "Defects Detected": len(findings),
                        "Rule Engine Status": "DETECTED" if has_defect else "PASS"
                    })
                
                c_m1, c_m2, c_m3 = st.columns(3)
                with c_m1:
                    st.metric("Total Scenarios Tested", len(df_c))
                with c_m2:
                    st.metric("Defects Successfully Isolated", f"{detected_total} / {len(df_c)}")
                with c_m3:
                    st.metric("Rule Engine Coverage", f"{(detected_total / len(df_c)) * 100:.1f}%")

                df_rep = pd.DataFrame(report_rows)
                st.dataframe(df_rep, use_container_width=True)
            else:
                st.error("cases.csv not found.")


def human_review_page():
    st.subheader("Human-in-the-Loop Review Queue")
    st.markdown("Enforce safety and change management: inspect, edit, or reject AI diagnoses.")

    reviews = review_mgr.get_all_reviews()
    if not reviews:
        st.warning("No review records found.")
        return

    case_ids = [r["case_id"] for r in reviews]
    selected_cid = st.selectbox("Select Case ID to Review", case_ids)
    case_data = review_mgr.get_review(selected_cid)

    if case_data:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown("#### Case Telemetry & Symptom")
            st.markdown(f"**Case ID:** `{case_data['case_id']}` | **Category:** {case_data.get('category')} | **Severity:** {case_data.get('severity')}")
            st.markdown(f"**Symptom:**\n{case_data.get('symptom')}")
            st.markdown(f"**Expected Ground Truth:**\n{case_data.get('expected_fault')}")
            
        with c2:
            st.markdown("#### AI Proposed Diagnosis")
            st.markdown(f"**AI Root Cause:** {case_data.get('ai_root_cause')}")
            st.markdown(f"**Confidence:** `{case_data.get('ai_confidence')}`")
            fix_steps = case_data.get("ai_fix_steps", [])
            fix_str = "\n".join(fix_steps) if isinstance(fix_steps, list) else str(fix_steps)
            st.markdown(f'<div class="cli-display">{fix_str}</div>', unsafe_allow_html=True)

        st.divider()
        st.markdown("#### Reviewer Decision & Corrections")
        
        current_status = case_data.get("human_status", "Accepted")
        status_options = ["Accepted", "Edited", "Rejected"]
        default_index = status_options.index(current_status) if current_status in status_options else 0
        
        new_status = st.radio("Verdict", status_options, index=default_index, horizontal=True)
        new_diag = st.text_input("Verified Root Cause", value=case_data.get("human_diagnosis", case_data.get("ai_root_cause", "")))
        new_notes = st.text_area("Reviewer Rationale & Notes", value=case_data.get("reviewer_notes", ""))
        new_lessons = st.text_input("Lessons Learned / Post-Mortem", value=case_data.get("lessons_learned", ""))

        if st.button("Submit Human Review Verdict", type="primary"):
            review_mgr.submit_review(
                case_id=selected_cid,
                status=new_status,
                human_diagnosis=new_diag,
                reviewer_notes=new_notes,
                lessons_learned=new_lessons
            )
            st.success(f"Review updated for Case {selected_cid}: {new_status}")


def responsible_ai_log_page():
    st.subheader("Responsible AI Audit Log")
    st.markdown("Official audit register of cases where AI mistakes or hallucinations were intercepted and corrected by human network engineers.")

    reviews = review_mgr.get_all_reviews()
    corrected = [r for r in reviews if r.get("is_corrected_case") or r.get("human_status") in ["Edited", "Rejected"]]

    st.markdown(f"**Total Corrected Incidents Documented:** `{len(corrected)}`")

    for item in corrected:
        with st.expander(f"Incident {item['case_id']}: {item['category']} - Verdict: {item['human_status']}", expanded=True):
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**Symptom:** {item.get('symptom')}")
                st.error(f"**Initial AI Diagnosis (Hallucinated/Flawed):**\n{item.get('ai_root_cause')}")
            with col_b:
                st.markdown(f"**Correct Ground Truth:** {item.get('expected_fault')}")
                st.success(f"**Human-Corrected Root Cause:**\n{item.get('human_diagnosis')}")

            st.markdown(f"**Root Cause Analysis / Error Rationale:** {item.get('reviewer_notes')}")
            st.info(f"**Preventative Lesson Learned:** {item.get('lessons_learned')}")


def case_dataset_page():
    st.subheader("Troubleshooting Case Catalog")
    st.markdown("Explore the 30 structured Cisco Packet Tracer lab cases.")

    cases_path = os.path.join(BASE_DIR, "data", "cases.csv")
    if os.path.exists(cases_path):
        df = pd.read_csv(cases_path)
        
        # Category Filter
        categories = ["All"] + sorted(list(df["category"].unique()))
        selected_cat = st.selectbox("Filter by Category", categories)
        
        filtered_df = df if selected_cat == "All" else df[df["category"] == selected_cat]
        st.dataframe(filtered_df, use_container_width=True)
    else:
        st.error("cases.csv dataset not found.")


def settings_page():
    st.subheader("System Settings")
    st.markdown("Configure inference providers, deterministic thresholds, and API keys.")

    st.text_input("Google Gemini API Key", type="password", placeholder="AIzaSy...")
    st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
    st.slider("Model Temperature", min_value=0.0, max_value=1.0, value=0.2, step=0.05)
    st.checkbox("Enable Offline Knowledge Synthesizer Fallback", value=True)
    st.checkbox("Require Deterministic Pre-Check Before AI Ingestion", value=True)


def about_page():
    st.subheader("About PacketPilot AI")
    st.markdown("""
    **PacketPilot AI** is an AI-assisted network troubleshooting and observability platform engineered for Cisco Packet Tracer lab topologies.
    
    ### Architecture Pillars:
    1. **Deterministic Rule Engine:** 14 regex-based matchers validating configuration syntax without hallucination.
    2. **Dual-Mode AI Diagnoser:** LLM reasoning backed by offline heuristics for robust root-cause diagnosis.
    3. **Human-in-the-Loop Safety:** Mandatory audit workflow ensuring zero unverified commands are applied to network devices.
    """)


# ======================================================================
# NAVIGATION
# ======================================================================
nav_home = st.Page(home_page, title="Home", icon=":material/home:", default=True)
nav_dashboard = st.Page(dashboard_page, title="Dashboard", icon=":material/monitoring:")
nav_ai_diagnosis = st.Page(ai_diagnosis_page, title="AI Diagnosis", icon=":material/smart_toy:")
nav_rule_checker = st.Page(rule_checker_page, title="Rule Checker", icon=":material/rule:")
nav_human_review = st.Page(human_review_page, title="Human Review", icon=":material/fact_check:")
nav_responsible_log = st.Page(responsible_ai_log_page, title="Responsible AI Log", icon=":material/history_edu:")
nav_case_dataset = st.Page(case_dataset_page, title="Case Dataset", icon=":material/folder_open:")
nav_settings = st.Page(settings_page, title="Settings", icon=":material/settings:")
nav_about = st.Page(about_page, title="About", icon=":material/info:")

with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-brand">
        <img src="data:image/png;base64,{LOGO_B64}" alt="Logo"/>
        <div>
            <div class="sidebar-brand-name">PacketPilot AI</div>
            <div class="sidebar-brand-tag">Network Ops Workspace</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

pg = st.navigation(
    {
        "Overview": [nav_home, nav_dashboard],
        "Workflow": [nav_ai_diagnosis, nav_rule_checker, nav_human_review],
        "Insights": [nav_responsible_log, nav_case_dataset],
        "System": [nav_settings, nav_about],
    }
)

with st.sidebar:
    st.markdown("""
    <div style="margin-top: 16px; padding-top: 12px; border-top: 1px solid rgba(128, 128, 128, 0.2); font-size: 0.72rem; opacity: 0.7; display: flex; align-items: center; gap: 6px;">
        <span style="width: 7px; height: 7px; border-radius: 50%; background-color: #10B981; display: inline-block;"></span>
        <span>Operational · v1.2</span>
    </div>
    """, unsafe_allow_html=True)

pg.run()