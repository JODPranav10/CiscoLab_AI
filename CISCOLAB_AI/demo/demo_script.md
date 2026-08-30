# PacketPilot AI / NetSage AI - Final Demo Guide & Walkthrough
### End-to-End Broken Lab Scenario: Diagnosis, Review, Fix, and Verification

This document provides the script and step-by-step walkthrough for your 5–10 minute final presentation and demo video.

---

## 1. Demo Scenario Overview

- **Case ID:** `V2` (Trunk VLAN Pruning)
- **Topology:** Switch `SW1` connects via trunk port `Gi0/1` to Switch `SW2`. PC1 is on VLAN 30 on `SW1`. File Server is on VLAN 30 on `SW2`.
- **Symptom:** *"PCs on VLAN 30 cannot reach the file server on VLAN 30, but ping their own default gateway fine."*
- **Root Cause:** Trunk port `Gi0/1` allowed list is `1,10,20`. VLAN 30 is pruned/missing from the trunk allowed list.

---

## 2. Step-by-Step Demo Script (5 to 10 Minutes)

### Step 1: Introduction (1 minute)
- Introduce the project: **PacketPilot AI (NetSage AI)** — an AI network troubleshooting assistant with mandatory human review.
- Explain the problem: Junior engineers struggle to correlate symptoms with root causes (VLAN vs ACL vs Routing).
- Show the architecture: **Deterministic Rule Checker $\rightarrow$ AI Diagnosis $\rightarrow$ Human-in-the-Loop Review $\rightarrow$ Safe CLI Execution**.

### Step 2: Show the Dashboard & Analytics (1.5 minutes)
- Open `📊 Dashboard` page on the Streamlit web app (`http://localhost:8501`).
- Highlight KPIs:
  - Total Cases: **30**
  - AI Accuracy: **83.3%**
  - Human Approval Rate: **90.0%**
- Walk through the interactive charts: Category breakdown (VLAN, Routing, DHCP, ACL, NAT, etc.), OSI Layer distribution, and Human Review verdicts.

### Step 3: Run the Deterministic Rule Checker (1.5 minutes)
- Navigate to `🛠 Rule Checker` page.
- Explain how deterministic regex rules check for duplicate IPs, missing `ip helper-address`, shut down interfaces, and trunk pruning.
- Click **Execute Full Dataset Rule Scan** to show all 30 cases being evaluated deterministically in real time.

### Step 4: Live Diagnosis of the Broken Case (2 minutes)
- Navigate to `🤖 AI Diagnosis` page.
- Select Case `V2` from the quick selector or paste the show output:
  ```text
  SW1#show interfaces trunk
  Port     Mode   Encapsulation  Status       Native vlan
  Gi0/1    on     802.1q         trunking     1

  Vlans allowed and active in management domain
  Port     Vlans allowed
  Gi0/1    1,10,20
  ```
- Click **Run AI Diagnosis 🚀**.
- Observe the structured JSON-backed card:
  - **Root Cause:** *VLAN 30 is not permitted on the trunk link (allowed list only has 1,10,20)...*
  - **Confidence:** `HIGH`
  - **OSI Layer:** `Layer 2`
  - **Evidence Citation:** Cites the exact line from `show interfaces trunk`.
  - **Fix Steps:** `switchport trunk allowed vlan add 30`

### Step 5: Human-in-the-Loop Review & Responsible AI (2 minutes)
- Navigate to `👨 Human Review` page.
- Show how the human engineer verifies the diagnosis and selects **Accepted**, **Edited**, or **Rejected**.
- Navigate to `📜 Responsible AI Log` page.
- Showcase the **5 documented human corrections** (e.g. Case `A3` where AI hallucinated routing when it was an ACL wildcard mask error, or Case `G5` where AI blamed a physical cable for an 802.1Q sub-interface encapsulation missing error).
- Click **Download Official responsible_ai_log.md**.

### Step 6: Apply Fix & Verify in Packet Tracer (1 minute)
- Show applying the fix in Packet Tracer:
  ```cisco
  SW1(config)# interface GigabitEthernet0/1
  SW1(config-if)# switchport trunk allowed vlan add 30
  ```
- Verify:
  ```cisco
  SW1# show interfaces trunk
  ! Gi0/1 allowed VLANs now shows: 1,10,20,30
  PC1> ping 192.168.30.50
  ! Ping to File Server SUCCESSFUL!
  ```

---

## 3. Deliverables Checklist Summary

- [x] **`cases.csv`**: 30 comprehensive Packet Tracer cases across 8 fault categories.
- [x] **`diagnose_prompt.md`**: Structured prompt with few-shot worked examples.
- [x] **`src/rule_checker.py`**: Deterministic Python regex validation script with 100% test coverage.
- [x] **`src/ai_diagnoser.py`**: Dual-mode AI diagnosis engine (Live API + Offline Fallback).
- [x] **`src/review_manager.py`**: Human review state manager and metrics engine.
- [x] **`logs/responsible_ai_log.md`**: 5 in-depth human-corrected AI failure case studies.
- [x] **`UI/app/app.py`**: Dark-theme Cisco NOC Streamlit dashboard.
