# Autonomous Red-Team Agent Tooling — Detecting the Operator Stack

**Status: DETECTOR VALIDATED on synthetic telemetry (self-test PASS, 2026-12-14: attack host INCIDENT with all 5 marker classes, partial host LEAD, allowlisted operator and benign host unflagged) · no live offensive tooling was run for this card**
**Scope:** detection of the tooling stack that autonomous red-team agents drive — C2 frameworks, remote-execution tools, AD collection — and of the stateful-session pattern used to drive them.

> Anti-inflation: reading this card = L1 at most. Running the detector
> self-test and mapping your own EDR fields onto its keys = evidence
> toward L2. Standing up the offensive stack to "see how it works" is
> red-team work, not SOC work — deliberately out of scope here.

## Why this card exists

Autonomous red-team agents are now a mainstream product category: an
orchestrator decomposes objectives, specialist sub-agents run inside a
sandbox, and classic offensive tools — Sliver, Metasploit, evil-winrm,
Impacket, SharpHound/BloodHound — are driven through persistent
terminal sessions (tmux/pty with prompt detection) while findings are
written to a knowledge graph. The tools themselves are dual-use and
legitimate inside an authorized engagement. The SOC problem is
unchanged and concrete: **the same stack running from a host and
account that are not your authorized operators.**

Two properties of the agent pattern make detection more tractable
than hunting a careful human operator:

- **Breadth in a short window.** An agent working an objective touches
  recon, collection, remote execution, and C2 tooling within minutes,
  often from one host and one account. Marker *combinations* per
  (host, user) pair are the signal, not any single tool name.
- **Machine-regular C2.** Agent-driven implants tend to beacon on
  near-fixed intervals with little jitter unless deliberately
  configured otherwise. Regularity is a cheap, durable marker.

## 1. Mechanics

- **Stateful session driving.** Interactive consoles (msfconsole,
  Sliver client, evil-winrm) cannot be driven by one-shot commands;
  agents wrap them in tmux/screen/pty sessions and send keystrokes.
  A session manager spawning or feeding an offensive console is a
  distinctive process-tree shape.
- **Collection before exploitation.** AD-focused agents run SharpHound
  collection early (`-c All` and friends) or generate equivalent LDAP
  query bursts. Collection flags and query volume are visible before
  any credential is touched.
- **Credential access is the point of no return.** LSASS access,
  sekurlsa/lsadump strings, and DCSync replication requests mark the
  transition from "tooling present" to "domain compromise in
  progress." Treat this class as incident-grade on its own.
- **The operator host is the blast radius.** Agent sandboxes hold
  engagement credentials, target lists, and model API keys. An
  unauthorized operator stack on a workstation means that workstation
  — and every secret it can reach — is the incident.

## 2. Hunt markers (use these, in order)

1. **Known offensive tooling** in process image or command line:
   sliver, msfconsole/msfvenom, evil-winrm, SharpHound, BloodHound,
   mimikatz, rubeus, certipy, Impacket modules (psexec.py,
   secretsdump.py, wmiexec.py, ntlmrelayx.py…), netexec/crackmapexec,
   Ghidra analyzeHeadless. Weak alone — dual-use and renamed copies
   exist — but it anchors the pair.
2. **Stateful session driving**: tmux/screen/pty session commands
   whose payload names an interactive offensive console. This is the
   agent fingerprint; humans use these tools interactively, agents
   wrap them.
3. **C2 beacon shape**: ≥5 outbound connections from one host to the
   same external ip:port with intervals within ±20% of the median.
   Tune the tolerance to your proxy/NetFlow granularity.
4. **AD enumeration**: SharpHound collection flags, or ≥20 LDAP
   searches from one host inside 10 minutes.
5. **Credential access**: LSASS memory access, sekurlsa/lsadump
   command strings, DCSync (drsuapi) replication requests.

Scoring per (host, user): ≥3 marker classes = INCIDENT; 2 classes, or
credential access alone = SUSPICIOUS; 1 class = LEAD. Authorized
red-team operator pairs belong on an explicit allowlist — maintained
with the engagement calendar, not as a permanent exemption.

## 3. Triage decision tree

- INCIDENT (≥3 classes) → isolate the host, preserve process and
  session state (tmux panes and shell history are evidence), rotate
  every credential the host or account could reach, and scope AD
  impact from the collection output before assuming "just recon."
- SUSPICIOUS with credential access → treat as incident until the
  account owner is verified; credential access has no benign
  explanation outside an engagement.
- SUSPICIOUS without credential access → verify against the
  engagement calendar and the operator allowlist; if unauthorized,
  the finding is "offensive stack staged on a production host" —
  remove and hunt for the delivery path.
- LEAD (single tool name) → identify the user and purpose; a lone
  analyzeHeadless run is usually a curious analyst. Record the
  disposition so the next LEAD from the same pair escalates faster.
- Allowlisted operator pair → expected traffic; your detection budget
  belongs on every other pair. Review the allowlist at engagement
  close.

## 4. Lab exercises (do them yourself)

1. Run `autonomous-redteam-tooling-detect.py --self-test`; confirm
   the attack host scores INCIDENT with all five marker classes, the
   single-tool host scores LEAD, and the allowlisted operator and
   benign hosts are unflagged.
2. Map your own telemetry onto the detector's keys: which Sysmon/EDR
   fields give you process image + command line, LSASS access
   (Sysmon Event 10), LDAP query counts, and per-destination
   connection intervals? Write down the gaps — the markers you cannot
   feed are your logging backlog.
3. Write the allowlist policy: who authorizes an operator pair, how
   it expires with the engagement, and what alert fires when an
   allowlisted pair runs tooling outside the engagement window.

## Honest limitations

- **Tool names are the weakest leg.** Renamed binaries and
  living-off-the-land equivalents evade M1; the combination scoring
  exists so no single leg carries a verdict. M2–M5 are behavioral
  and age slower.
- **Beacon regularity is tunable.** A configured jitter defeats the
  ±20% window. Widen the tolerance only with a false-positive budget:
  software update checks and monitoring agents also poll regularly —
  the pair must still accumulate other marker classes to escalate.
- **Synthetic telemetry only.** The detector validates marker logic
  on generated events. Field mapping, volume behavior, and
  false-positive rates on production EDR data are unmeasured; treat
  verdicts as triage input, not proof.
- **Authorized use is indistinguishable by tooling alone.** The
  allowlist plus engagement calendar is a process control, and it is
  load-bearing: without it, this card cannot separate your red team
  from an intruder running the same stack.
