# Responsible AI Log: Human-in-the-Loop Corrections
### NetSage AI / PacketPilot AI Safety & Audit Log

This document records 5 real troubleshooting lab cases where initial AI diagnoses were reviewed, identified as inaccurate or incomplete, and corrected by human network engineers to prevent erroneous configuration deployments.

---

## 1. Safety Audit Table

| Case ID | Category | Initial AI Diagnosis | Human Verdict | Corrected Technical Root Cause | Rationale & Lesson Learned |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`A3`** | ACL | Layer 3 Route missing on router for subnet `192.168.10.0/24`. | ❌ **Rejected** | ACL 103 wildcard mask was misconfigured as `0.0.0.255` instead of `0.0.0.0`, blocking the entire `/24` subnet instead of only the intended rogue host `192.168.10.50`. | **Reason:** AI hallucinated a routing defect because client ping failed, overlooking ACL rules in `show access-lists`.<br/>**Lesson:** Inspect ACL filter match counters and wildcard mask bounds before assuming a routing failure. |
| **`T1`** | NAT | Default route `0.0.0.0/0` is missing on gateway router R1. | ⚠️ **Edited** | Default route was already installed, but `ip nat outside` was missing on the uplink interface (`show ip nat statistics` showed `Outside interfaces: (none)`). | **Reason:** AI jumped prematurely to a routing issue without verifying whether NAT address translation was activated.<br/>**Lesson:** In internet gateway scenarios, always check `ip nat inside` and `ip nat outside` interface roles first. |
| **`G5`** | Gateway | Sub-interface `GigabitEthernet0/0.30` physical patch cable is disconnected. | ❌ **Rejected** | `GigabitEthernet0/0.30` is a virtual 802.1Q sub-interface. Line protocol was down because `encapsulation dot1Q 30` was omitted in configuration, not due to a physical cable fault. | **Reason:** AI treated a virtual sub-interface `up/down` state as a physical Layer 1 hardware defect.<br/>**Lesson:** Cisco router sub-interfaces require explicit dot1Q encapsulation tagging before the line protocol can become active. |
| **`W1`** | Wireless | Guest SSID VLAN 40 DHCP pool is misconfigured with wrong DNS IP. | ❌ **Rejected** | Connectivity was functional, but guest clients could reach internal file servers because the `GUEST_ISOLATION` ACL was defined in memory but never applied to the interface via `ip access-group`. | **Reason:** AI confused a security policy isolation failure with an IP/DNS addressing defect.<br/>**Lesson:** In security/guest wireless isolation issues, verify both ACL statement syntax and interface binding state (`ip access-group in/out`). |
| **`D5`** | DHCP | DHCP server service crashed or disabled on central router R1. | ⚠️ **Edited** | DHCP server service was active. Switch SW1 had DHCP snooping enabled, but uplink port `Gi0/1` was set to `Trusted: no`, dropping legitimate DHCP OFFER packets. | **Reason:** AI blamed the remote server without recognizing local Layer 2 switch security features (DHCP snooping trust states).<br/>**Lesson:** When DHCP fails immediately after switch configuration changes, always inspect DHCP snooping trust states (`show ip dhcp snooping`). |

---

## 2. Responsible AI Framework & Principles

To maintain network integrity and security in enterprise environments, PacketPilot AI operates under strict Human-in-the-Loop constraints:

1. **Mandatory Human Oversight:** AI-suggested CLI fixes cannot be pushed to networking equipment without explicit human verification (`Accept`, `Edit`, or `Reject`).
2. **Deterministic Pre-Validation:** Deterministic regex rule checking verifies physical states, subnet boundaries, and duplicate IPs prior to or alongside LLM reasoning to catch hallucinations.
3. **Evidence Citation Requirement:** Diagnoses must quote concrete terminal output lines rather than making unverified assumptions.
4. **Audit Trail & Continuous Learning:** Every reviewer correction is logged in this registry to fine-tune future prompt templates and expand the deterministic rule engine.
