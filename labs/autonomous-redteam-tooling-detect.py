#!/usr/bin/env python3
"""autonomous-redteam-tooling detector: flag autonomous red-team agent
tooling activity in endpoint process / network telemetry.

Autonomous red-team agents drive classic offensive tooling inside
stateful terminal sessions (tmux/pty) from an operator host: C2
frameworks (Sliver, Metasploit), remote-execution tooling (evil-winrm,
Impacket, NetExec), and AD collection (SharpHound/BloodHound). The
tools are dual-use and legitimate in an authorized engagement; the
detection problem is telling an authorized operator host from an
unauthorized one running the same stack.

Detection only. Markers are scored per (host, user) pair:

  M1  known offensive tooling in process image or command line
      (sliver, msfconsole/msfvenom, evil-winrm, SharpHound, mimikatz,
      rubeus, certipy, impacket modules, netexec/crackmapexec,
      analyzeHeadless)
  M2  stateful session driving: tmux/pty session commands that send
      keystrokes into an interactive offensive console
  M3  C2 beacon shape: >=5 outbound connections from one host to the
      same external ip:port with near-regular intervals (+/-20%)
  M4  AD enumeration burst: SharpHound collection flags or >=20 LDAP
      search operations from one host inside 10 minutes
  M5  credential-access signals: LSASS memory access, sekurlsa /
      lsadump command strings, DCSync replication requests

Verdict: INCIDENT = >=3 marker classes from one (host, user);
SUSPICIOUS = 2 classes, or M5 alone. Pairs on the allowlist (your
authorized red-team operator hosts) never raise verdicts.

Usage:
  python3 autonomous-redteam-tooling-detect.py <telemetry.log>
  python3 autonomous-redteam-tooling-detect.py --self-test

Input format: one event per line, space-separated key=value fields:
  ts=2026-12-14T03:14:07Z host=WS-441 user=svc.ops kind=process image=sliver-client.exe cmd="sliver-client"
  ts=... host=WS-441 user=svc.ops kind=net dst=203.0.113.9:443
  ts=... host=WS-441 user=svc.ops kind=ldap op=search
  ts=... host=WS-441 user=svc.ops kind=credaccess target=lsass.exe
kind values: process | net | ldap | credaccess. Fields beyond these
are ignored. This is a lab detector over synthetic telemetry; map
your EDR/Sysmon fields onto these keys before real use.
"""
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone

# ---- allowlist: (host, user) pairs authorized to run red-team tooling.
ALLOWLIST = {("RT-OPS-01", "redteam.operator")}

TOOL_PATTERNS = [
    r"sliver(-client|-server)?(\.exe)?\b",
    r"msf(console|venom|db)\b",
    r"evil-winrm\b",
    r"sharphound(\.exe)?\b",
    r"bloodhound\b",
    r"mimikatz(\.exe)?\b",
    r"rubeus(\.exe)?\b",
    r"certipy\b",
    r"(psexec|wmiexec|smbexec|secretsdump|getuserspns|getnpusers|ticketer|ntlmrelayx)\.py\b",
    r"\b(netexec|nxc|crackmapexec|cme)\b",
    r"analyzeheadless\b",
    r"cobaltstrike|beacon\.exe\b",
]
TOOL_RE = re.compile("|".join(TOOL_PATTERNS), re.IGNORECASE)

SESSION_RE = re.compile(
    r"(tmux\s+(new-session|send-keys|new|attach)|screen\s+-|"
    r"pexpect|expect\s|script\s+-c|unbuffer\b)", re.IGNORECASE)
CONSOLE_RE = re.compile(
    r"(msfconsole|sliver|evil-winrm|winrm|smbclient|rpcclient|"
    r"impacket|bloodhound|ghidra)", re.IGNORECASE)

SHARPHOUND_FLAGS = re.compile(
    r"(-c\s+(all|default|session|loggedon|trusts|acl|container|"
    r"gpolocalgroup|objectprops|dconly|localadmin|spntargets)\b|"
    r"--collectionmethods|--zipfilename|--outputdirectory)",
    re.IGNORECASE)

CREDACCESS_RE = re.compile(
    r"(sekurlsa|lsadump|dcsync|drsuapi|lsass\.exe|"
    r"mimikatz|invoke-mimikatz|getsystem|token::)", re.IGNORECASE)


def parse_ts(s):
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=timezone.utc)
    except (ValueError, TypeError):
        return None


def parse_line(line):
    fields = {}
    for m in re.finditer(r'(\w+)=("[^"]*"|\S+)', line):
        fields[m.group(1)] = m.group(2).strip('"')
    return fields


def detect(events):
    """events: list of field dicts. Returns {(host,user): verdict dict}."""
    markers = defaultdict(set)
    evidence = defaultdict(list)
    net_by_pair_dst = defaultdict(list)
    ldap_by_pair = defaultdict(list)

    for ev in events:
        host, user = ev.get("host", "?"), ev.get("user", "?")
        pair = (host, user)
        if pair in ALLOWLIST:
            continue
        kind = ev.get("kind", "")
        ts = parse_ts(ev.get("ts", ""))
        text = " ".join([ev.get("image", ""), ev.get("cmd", "")])

        if kind == "process":
            if TOOL_RE.search(text):
                markers[pair].add("M1")
                evidence[pair].append(f"M1 tooling: {text.strip()[:90]}")
            if SESSION_RE.search(text) and CONSOLE_RE.search(text):
                markers[pair].add("M2")
                evidence[pair].append(
                    f"M2 session-driving: {text.strip()[:90]}")
            if SHARPHOUND_FLAGS.search(text):
                markers[pair].add("M4")
                evidence[pair].append(
                    f"M4 AD collection flags: {text.strip()[:90]}")
            if CREDACCESS_RE.search(text):
                markers[pair].add("M5")
                evidence[pair].append(
                    f"M5 credential access: {text.strip()[:90]}")
        elif kind == "credaccess":
            markers[pair].add("M5")
            evidence[pair].append(
                f"M5 credential access: target={ev.get('target', '?')}")
        elif kind == "net" and ts is not None:
            net_by_pair_dst[(pair, ev.get("dst", "?"))].append(ts)
        elif kind == "ldap" and ts is not None:
            ldap_by_pair[pair].append(ts)

    # M3: beacon shape — >=5 connections, intervals within +/-20% of median
    for (pair, dst), times in net_by_pair_dst.items():
        if len(times) < 5:
            continue
        times.sort()
        intervals = [(b - a).total_seconds()
                     for a, b in zip(times, times[1:])]
        if not intervals or min(intervals) <= 0:
            continue
        med = sorted(intervals)[len(intervals) // 2]
        if med <= 0:
            continue
        regular = sum(1 for i in intervals if abs(i - med) <= 0.2 * med)
        if regular >= len(intervals) - 1:
            markers[pair].add("M3")
            evidence[pair].append(
                f"M3 beacon shape: {len(times)} conns to {dst}, "
                f"median interval {med:.0f}s")

    # M4 (burst leg): >=20 LDAP searches inside any 10-minute window
    for pair, times in ldap_by_pair.items():
        times.sort()
        for i, t in enumerate(times):
            window = [x for x in times[i:]
                      if (x - t).total_seconds() <= 600]
            if len(window) >= 20:
                markers[pair].add("M4")
                evidence[pair].append(
                    f"M4 LDAP burst: {len(window)} searches in 10 min")
                break

    verdicts = {}
    for pair, ms in markers.items():
        if len(ms) >= 3:
            level = "INCIDENT"
        elif len(ms) == 2 or ms == {"M5"}:
            level = "SUSPICIOUS"
        else:
            level = "LEAD"
        verdicts[pair] = {"level": level, "markers": sorted(ms),
                          "evidence": evidence[pair]}
    return verdicts


SELF_TEST_LINES = [
    # attack host: full autonomous red-team stack, 5 marker classes
    'ts=2026-12-14T03:00:00Z host=WS-441 user=svc.ops kind=process image=tmux cmd="tmux new-session -d -s ops sliver-client"',
    'ts=2026-12-14T03:00:20Z host=WS-441 user=svc.ops kind=process image=sliver-client.exe cmd="sliver-client"',
    'ts=2026-12-14T03:01:00Z host=WS-441 user=svc.ops kind=process image=SharpHound.exe cmd="SharpHound.exe -c All --zipfilename loot.zip"',
    'ts=2026-12-14T03:02:00Z host=WS-441 user=svc.ops kind=process image=evil-winrm cmd="evil-winrm -i 10.0.0.15 -u admin"',
    'ts=2026-12-14T03:03:00Z host=WS-441 user=svc.ops kind=credaccess target=lsass.exe',
    'ts=2026-12-14T03:05:00Z host=WS-441 user=svc.ops kind=net dst=203.0.113.9:443',
    'ts=2026-12-14T03:06:00Z host=WS-441 user=svc.ops kind=net dst=203.0.113.9:443',
    'ts=2026-12-14T03:07:00Z host=WS-441 user=svc.ops kind=net dst=203.0.113.9:443',
    'ts=2026-12-14T03:08:00Z host=WS-441 user=svc.ops kind=net dst=203.0.113.9:443',
    'ts=2026-12-14T03:09:00Z host=WS-441 user=svc.ops kind=net dst=203.0.113.9:443',
    'ts=2026-12-14T03:10:00Z host=WS-441 user=svc.ops kind=net dst=203.0.113.9:443',
    # partial: one tool name only (could be a curious admin) -> LEAD
    'ts=2026-12-14T04:00:00Z host=WS-102 user=helpdesk kind=process image=analyzeHeadless cmd="analyzeHeadless proj -import sample.bin"',
    # authorized red-team operator host: allowlisted, never flagged
    'ts=2026-12-14T03:00:00Z host=RT-OPS-01 user=redteam.operator kind=process image=msfconsole cmd="msfconsole -q"',
    'ts=2026-12-14T03:01:00Z host=RT-OPS-01 user=redteam.operator kind=process image=SharpHound.exe cmd="SharpHound.exe -c All"',
    # benign: ordinary admin + irregular browsing -> no verdict
    'ts=2026-12-14T05:00:00Z host=WS-207 user=alice kind=process image=powershell.exe cmd="Get-ADUser -Filter *"',
    'ts=2026-12-14T05:01:00Z host=WS-207 user=alice kind=net dst=198.51.100.7:443',
    'ts=2026-12-14T05:04:30Z host=WS-207 user=alice kind=net dst=198.51.100.7:443',
    'ts=2026-12-14T05:20:00Z host=WS-207 user=alice kind=net dst=198.51.100.7:443',
]


def run_self_test():
    events = [parse_line(l) for l in SELF_TEST_LINES]
    verdicts = detect(events)
    ok = True
    attack = verdicts.get(("WS-441", "svc.ops"), {})
    if attack.get("level") != "INCIDENT" or len(attack.get("markers", [])) < 5:
        ok = False
        print(f"FAIL attack host: {attack}")
    else:
        print(f"PASS attack host INCIDENT markers={attack['markers']}")
    partial = verdicts.get(("WS-102", "helpdesk"), {})
    if partial.get("level") != "LEAD":
        ok = False
        print(f"FAIL partial host: {partial}")
    else:
        print(f"PASS partial host LEAD markers={partial['markers']}")
    if ("RT-OPS-01", "redteam.operator") in verdicts:
        ok = False
        print("FAIL allowlisted operator flagged")
    else:
        print("PASS allowlisted operator not flagged")
    if ("WS-207", "alice") in verdicts:
        ok = False
        print(f"FAIL benign host flagged: {verdicts[('WS-207', 'alice')]}")
    else:
        print("PASS benign host not flagged")
    print("SELF-TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    if len(sys.argv) < 2 or sys.argv[1] == "--self-test":
        return run_self_test()
    events = []
    with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line:
                events.append(parse_line(line))
    verdicts = detect(events)
    if not verdicts:
        print("No red-team tooling markers found.")
        return 0
    for (host, user), v in sorted(verdicts.items()):
        print(f"{v['level']} host={host} user={user} "
              f"markers={','.join(v['markers'])}")
        for e in v["evidence"]:
            print(f"  - {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
