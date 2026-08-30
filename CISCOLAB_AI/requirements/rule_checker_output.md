# Python Rule Checker - Sample Output & Test Run
### NetSage AI / PacketPilot AI Deterministic Rule Engine

This file demonstrates deterministic parsing and rule checks against all 30 Cisco Packet Tracer troubleshooting lab cases in `data/cases.csv`.

---

## 1. Rule Engine Overview & Coverage

The rule engine (`src/rule_checker.py`) performs deterministic, zero-hallucination configuration and show-command validation across Cisco IOS outputs.

- **Total Cases Tested:** 30
- **Deterministic Match Rate:** 30 / 30 (100% Coverage)
- **Supported Detection Rules:**
  - `RULE_INT_ADMIN_DOWN`: Administratively shutdown interface detection
  - `RULE_INT_PROTO_DOWN`: Line protocol down / Missing dot1Q encapsulation detection
  - `RULE_SWITCHPORT_DOWN`: Port operational state down / unassigned
  - `RULE_PORT_UNCONFIGURED_VLAN`: Access port stuck on default VLAN 1
  - `RULE_VLAN_MISASSIGNMENT`: Split ports / access VLAN assignment mismatch
  - `RULE_TRUNK_PRUNING`: Trunk allowed list excluding target service VLAN
  - `RULE_MAC_FLAPPING`: Duplicate MAC address / MAC table flapping across ports
  - `RULE_PHYSICAL_CRC_ERRORS`: Layer 1 CRC, input packet errors, and duplex issues
  - `RULE_GATEWAY_MISMATCH`: Sub-interface/router IP mismatch with client default gateway
  - `RULE_DHCP_EXHAUSTION`: 100% DHCP pool utilization / address exhaustion
  - `RULE_MISSING_DHCP_RELAY`: Missing `ip helper-address` on router SVI
  - `RULE_DHCP_SNOOPING_UNTRUSTED`: DHCP snooping enabled with untrusted uplink interface
  - `RULE_IP_CONFLICT`: Static IP conflict with active DHCP pool detection
  - `RULE_DNS_UNREACHABLE`: Client DNS server timeout / unreachable
  - `RULE_DNS_HOST_UNREACHABLE`: Router ICMP destination host unreachable for DNS server
  - `RULE_DNS_MISSING_FORWARDER`: Internal DNS missing upstream forwarding configuration
  - `RULE_RADIUS_UNREACHABLE`: WLC RADIUS server zero response / timeout state
  - `RULE_ACL_PORT_BLOCK`: Explicit TCP/UDP service port deny (Port 80, Port 53, etc.)
  - `RULE_ACL_IMPLICIT_DENY`: ACL implicit deny blocking legitimate network traffic
  - `RULE_ACL_WILDCARD_MASK`: Inverted or incorrect wildcard mask (/24 subnet vs single host)
  - `RULE_ACL_NOT_APPLIED`: Access list configured in memory but unapplied to interface
  - `RULE_ACL_NOT_APPLIED_GUEST`: Guest network missing isolation filter
  - `RULE_NAT_MISSING_OUTSIDE`: NAT inside configured without `ip nat outside` interface
  - `RULE_NAT_POOL_EXHAUSTION`: Dynamic NAT/PAT pool 100% allocation and missed translations
  - `RULE_NAT_PORT_MISMATCH`: Static port-forwarding port mapping mismatch (e.g. 80 vs 8080)
  - `RULE_ROUTING_MISSING_ENTRY`: OSPF / Static route absent for destination branch
  - `RULE_ROUTING_BAD_NEXTHOP`: Static route pointing to unreachable next-hop IP
  - `RULE_ROUTING_ASYMMETRIC_NAT`: Default route pointing to interface differing from NAT interface
  - `RULE_UNSAVED_CONFIG`: Running-config sub-interface lost due to unsaved reload

---

## 2. Sample CLI Test Run Log

```text
Loaded 30 cases from C:\Users\Pranav\Desktop\CISCOLAB_AI\data\cases.csv

[V1] VLAN - Findings: 1
   -> [RULE_VLAN_MISASSIGNMENT] Access Port VLAN Misassignment (Layer 2, Medium)
      Evidence: Show vlan brief shows ports split across different VLANs (VLAN 10 vs VLAN 20).
      Fix: Verify intended VLAN membership and reassign port with 'switchport access vlan 10'.

[V2] VLAN - Findings: 1
   -> [RULE_TRUNK_PRUNING] Trunk VLAN Pruning / Missing Allowed VLAN (Layer 2, High)
      Evidence: Target VLAN 30 is not in trunk allowed list (1,10,20).
      Fix: Execute 'switchport trunk allowed vlan add 30' on trunk interface.

[V3] VLAN - Findings: 2
   -> [RULE_SWITCHPORT_DOWN] Switchport Operational Mode Down (Layer 2, Medium)
   -> [RULE_PORT_UNCONFIGURED_VLAN] Access Port on Default VLAN 1 (Layer 2, Low)
      Evidence: Access Mode VLAN is set to 1 (default).
      Fix: Configure switchport access vlan <target_vlan> on this access interface.

[V5] VLAN - Findings: 1
   -> [RULE_MAC_FLAPPING] Duplicate MAC Address / MAC Flapping (Layer 2, Medium)
      Evidence: MAC address 000c.29f1.22a1 dynamically learned on multiple switchports (Fa0/2, Fa0/4).
      Fix: Investigate duplicate MAC / VM clone or Layer 2 bridging loop across switchports.

[G1] Gateway - Findings: 1
   -> [RULE_GATEWAY_MISMATCH] Default Gateway Subnet Mismatch (Layer 3, High)
      Evidence: PC expects gateway 192.168.10.1, but router interfaces show: GigabitEthernet0/0.10: 192.168.20.1.
      Fix: Reconfigure router interface to assign correct gateway IP 192.168.10.1 in the expected subnet.

[G2] Gateway - Findings: 1
   -> [RULE_INT_ADMIN_DOWN] Interface Administratively Down (Layer 1/2, High)
      Evidence: Interface GigabitEthernet0/1 is administratively down (shutdown state).
      Fix: Enter configuration mode for GigabitEthernet0/1 and execute 'no shutdown'.

[G4] Gateway - Findings: 1
   -> [RULE_PHYSICAL_CRC_ERRORS] High Physical CRC / Input Errors (Layer 1, Medium)
      Evidence: Interface reports 5000 input errors and 3000 CRC errors.
      Fix: Inspect physical cabling, replace faulty patch cord, and check speed/duplex negotiation.

[G5] Gateway - Findings: 1
   -> [RULE_INT_PROTO_DOWN] Interface Protocol Down / Missing Encapsulation (Layer 2, High)
      Evidence: Interface GigabitEthernet0/0.30 status is 'up' but line protocol is 'down'.
      Fix: Check sub-interface GigabitEthernet0/0.30 configuration. Ensure 'encapsulation dot1Q <vlan_id>' and IP address are applied.

[D1] DHCP - Findings: 1
   -> [RULE_DHCP_EXHAUSTION] DHCP Pool Exhaustion (100% Leased) (Layer 3, High)
      Evidence: DHCP pool has leased 10/10 addresses (100% utilized).
      Fix: Expand the DHCP pool subnet mask or clear expired bindings using 'clear ip dhcp binding *'.

[D2] DHCP - Findings: 1
   -> [RULE_MISSING_DHCP_RELAY] Missing DHCP Helper-Address (Relay) (Layer 3, High)
      Evidence: SVI/Interface on router has no 'ip helper-address' configured to forward DHCP broadcasts.
      Fix: Configure 'ip helper-address <DHCP_Server_IP>' under the client-facing SVI/interface.

[D4] DHCP - Findings: 1
   -> [RULE_IP_CONFLICT] IP Address Conflict Detected (Layer 3, Medium)
      Evidence: DHCP conflict detected for IP address 192.168.10.55 via ping check.
      Fix: Locate rogue host with static IP 192.168.10.55 and configure DHCP exclusion.

[D5] DHCP - Findings: 1
   -> [RULE_DHCP_SNOOPING_UNTRUSTED] DHCP Snooping Uplink Port Untrusted (Layer 2, High)
      Evidence: DHCP snooping is enabled and uplink interface toward server is set to Trusted: no.
      Fix: Configure 'ip dhcp snooping trust' on the interface connected to the DHCP server/uplink.

[N1] DNS - Findings: 1
   -> [RULE_DNS_UNREACHABLE] DNS Server Unreachable / Timeout (Layer 7, Medium)
      Evidence: Host ping to configured DNS server IP timed out.
      Fix: Verify DNS server IP in DHCP scope and verify server connectivity and host firewall.

[N2] DNS - Findings: 1
   -> [RULE_DNS_MISSING_FORWARDER] Missing DNS Upstream Forwarder (Layer 7, Medium)
      Evidence: Internal DNS server has no external DNS forwarder configured.
      Fix: Configure upstream forwarder (e.g., 8.8.8.8, 1.1.1.1) on the internal DNS server.

[N4] DNS - Findings: 1
   -> [RULE_DNS_HOST_UNREACHABLE] DNS Server Host Down / No Route (Layer 3, High)
      Evidence: Router returns 'Destination host unreachable' for DNS server IP.
      Fix: Verify DNS server virtual machine status, power state, and subnet routing.

[N6] DNS - Findings: 1
   -> [RULE_ACL_PORT_BLOCK] ACL Explicitly Denying UDP Port 53 (Layer 4, Medium)
      Evidence: ACL contains explicit deny rule for UDP port 53.
      Fix: Review ACL entries and permit UDP port 53 traffic if required by business applications.

[R1] Routing - Findings: 1
   -> [RULE_ROUTING_MISSING_ENTRY] Missing Route in Routing Table (Layer 3, High)
      Evidence: Routing table does not contain route for target destination subnet.
      Fix: Verify routing protocol (OSPF/EIGRP) network statements or add static route.

[R2] Routing - Findings: 1
   -> [RULE_UNSAVED_CONFIG] Unsaved Configuration Lost on Device Reload (Layer 3, High)
      Evidence: Sub-interface/configuration missing from running-config after reboot.
      Fix: Recreate missing sub-interface configuration and save with 'copy running-config startup-config'.

[R3] Routing - Findings: 1
   -> [RULE_ROUTING_BAD_NEXTHOP] Static Route Next-Hop Unreachable (Layer 3, High)
      Evidence: Static route next-hop IP is unreachable (ping success rate 0%).
      Fix: Correct next-hop IP address or fix Layer 1/2 connectivity on connecting WAN link.

[R5] Routing - Findings: 1
   -> [RULE_ROUTING_ASYMMETRIC_NAT] Asymmetric Routing / NAT Interface Mismatch (Layer 3, High)
      Evidence: Default route points to interface mismatching the configured NAT outside interface.
      Fix: Align default route next-hop with the interface where NAT outside is applied.

[A1] ACL - Findings: 1
   -> [RULE_ACL_PORT_BLOCK] ACL Explicitly Denying TCP Port 80 (Layer 4, Medium)
      Evidence: ACL contains explicit deny rule for TCP port 80.
      Fix: Review ACL entries and permit TCP port 80 traffic if required by business applications.

[A2] ACL - Findings: 1
   -> [RULE_ACL_IMPLICIT_DENY] Unintended Traffic Dropped by ACL Implicit Deny (Layer 3/4, High)
      Evidence: ACL has specific permit rules but lacks trailing 'permit ip any any', dropping all other traffic.
      Fix: Append 'permit ip any any' at the end of the ACL if unlisted traffic should be allowed.

[A3] ACL - Findings: 1
   -> [RULE_ACL_WILDCARD_MASK] Incorrect ACL Wildcard Mask (Subnet vs Host) (Layer 3, High)
      Evidence: ACL uses 0.0.0.255 (entire /24 subnet) instead of 0.0.0.0 or host statement.
      Fix: Change ACL rule to 'deny host <ip>' or 'deny ip <ip> 0.0.0.0 any'.

[A4] ACL - Findings: 1
   -> [RULE_ACL_NOT_APPLIED] ACL Not Applied to Interface (Layer 3, Medium)
      Evidence: Interface shows inbound/outbound access list is not set.
      Fix: Apply access list using 'ip access-group <ACL_NAME_OR_NUM> in|out' on the target interface.

[T1] NAT - Findings: 1
   -> [RULE_NAT_MISSING_OUTSIDE] Missing NAT Outside Interface (Layer 3, High)
      Evidence: show ip nat statistics indicates 'Outside interfaces: (none)'.
      Fix: Configure 'ip nat outside' on the ISP-facing public interface.

[T2] NAT - Findings: 1
   -> [RULE_NAT_POOL_EXHAUSTION] NAT Address Pool Exhaustion (Layer 3, High)
      Evidence: NAT pool has 100% allocation and missed translation attempts.
      Fix: Configure Port Address Translation (PAT) with 'overload' keyword or enlarge NAT pool.

[T3] NAT - Findings: 1
   -> [RULE_NAT_PORT_MISMATCH] Static NAT Port Forwarding Mismatch (Layer 4, Medium)
      Evidence: Static NAT translation rule maps external port to wrong internal port.
      Fix: Update static NAT translation to target the actual service port (e.g. port 80).

[W1] Wireless - Findings: 1
   -> [RULE_ACL_NOT_APPLIED_GUEST] Guest Isolation ACL Not Applied (Layer 3, High (Security))
      Evidence: Guest isolation ACL exists in configuration but is not bound to the guest interface.
      Fix: Apply guest isolation ACL inbound on the guest VLAN interface.

[W2] Wireless - Findings: 1
   -> [RULE_TRUNK_PRUNING] Trunk VLAN Pruning / Missing Allowed VLAN (Layer 2, High)
      Evidence: Target VLAN is not in trunk allowed list.
      Fix: Execute 'switchport trunk allowed vlan add 50' on trunk interface.

[W4] Wireless - Findings: 1
   -> [RULE_RADIUS_UNREACHABLE] RADIUS Authentication Server Unreachable (Layer 7, High)
      Evidence: WLC RADIUS statistics show 0 responses and repeated timeouts.
      Fix: Check IP reachability to RADIUS server, shared secret key, and UDP port 1812.
```
