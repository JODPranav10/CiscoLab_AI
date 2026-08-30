# PacketPilot AI (NetSage AI)
### AI-Assisted Cisco Network Troubleshooting Platform with Human-in-the-Loop Verification

PacketPilot AI is an enterprise-grade network troubleshooting assistant designed for Cisco Packet Tracer labs. It correlates ambiguous symptoms and Cisco IOS `show` command outputs into structured, evidence-backed diagnoses, cross-verifies against a deterministic Python rule checker, and enforces mandatory human review before any fix is accepted.

---

##  Key Features

1. **Structured Case Catalog (`data/cases.csv`):**
   - 30 comprehensive Packet Tracer lab scenarios across VLAN, Trunking, Default Gateway, DHCP, DNS, Static/Dynamic Routing, ACLs, NAT, and Wireless.
2. **Deterministic Rule Checker (`src/rule_checker.py`):**
   - 14 deterministic regex pattern matchers that catch hard configuration errors (shut interfaces, missing 802.1Q sub-interfaces, trunk pruning, duplicate IPs, DHCP exhaustion) with zero hallucination.
3. **Dual-Mode AI Diagnoser (`src/ai_diagnoser.py`):**
   - Live Gemini / OpenAI API integration with an intelligent offline knowledge-base synthesizer so the app works seamlessly even without API keys.
4. **Human-in-the-Loop Review Queue (`src/review_manager.py`):**
   - Mandatory human sign-off workflow (`Accepted`, `Edited`, `Rejected`) preventing unsafe automated network changes.
5. **Responsible AI Safety Log (`logs/responsible_ai_log.md`):**
   - 5 documented case studies detailing AI hallucinations/misdiagnoses corrected by human network engineers.
6. **Interactive Cisco NOC Dashboard (`UI/app/app.py`):**
   - Dark-theme Streamlit interface featuring live Plotly charts, KPI metrics, batch validation scanners, and instant diagnostic lookups.

---

##  Repository Structure

```text
CISCOLAB_AI/
├── data/
│   └── cases.csv                 # 30 network lab troubleshooting cases
├── prompts/
│   └── diagnose_prompt.md        # AI prompt with few-shot JSON examples
├── src/
│   ├── rule_checker.py           # Deterministic Python regex validation engine
│   ├── ai_diagnoser.py           # Live LLM API + Offline fallback diagnoser
│   └── review_manager.py         # Human review workflow and metrics manager
├── logs/
│   ├── human_reviews.json        # Persistent human review database
│   └── responsible_ai_log.md     # 5 detailed human-corrected AI failure logs
├── UI/
│   └── app/
│       └── app.py                # Main Streamlit Dashboard Application
├── requirements/
│   └── rule_checker_output.md    # Rule engine test run output documentation
├── demo/
│   └── demo_script.md            # Step-by-step presentation & video walkthrough
└── README.md
```

---

##  Getting Started & Running the App

### 1. Run the Streamlit Dashboard
```bash
streamlit run UI/app/app.py
```
Open your browser at `http://localhost:8501`.

### 2. Test the Deterministic Rule Checker CLI
```bash
python src/rule_checker.py
```

### 3. Test the AI Diagnoser CLI
```bash
python src/ai_diagnoser.py
```

---

## Live Metrics Summary

| Metric | Score / Value |
| :--- | :--- |
| **Total Lab Cases** | 30 Cases |
| **Deterministic Rule Coverage** | 30 / 30 (100%) |
| **Initial AI Accuracy** | 83.3% |
| **Human Approval Rate** | 90.0% |
| **Human-Corrected AI Cases** | 5 Cases |
