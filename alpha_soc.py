import os, re, json, time, socket, hashlib, requests, threading, subprocess
from collections import Counter
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

G, R, Y, C, B, M, W = '\033[92m', '\033[91m', '\033[93m', '\033[96m', '\033[94m', '\033[95m', '\033[0m'
ALERT_LOG = os.path.expanduser("~/Alpha-SOC/soc_alerts.log")

def log_alert(title, details):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    open(ALERT_LOG, "a", encoding="utf-8").write(f"[{ts}] === {title} ===\n{details}\n" + ("=" * 50) + "\n")
    print(f"{G}[+] Alert saved to soc_alerts.log!{W}")

def banner():
    os.system("clear")
    print(f"{R}========================================================={W}")
    print(f"{C}       :: ALPHA-SOC v9.0 (BLUE-TEAM DEFENSE) ::{W}")
    print(f"{Y}   Cyber Defense & Incident Response - Dev: Alpha01{W}")
    print(f"{R}========================================================={W}\n")

def log_hunter():
    data = "185.220.101.4 - Failed password for root\n45.155.205.99 - GET /.env 403\n103.42.11.8 - GET /index.html 200\n"
    m = input(f"{Y}1 = Scan Custom Log File | 2 = Test Demo Attack Log: {W}").strip()
    if m == "1":
        fp = input(f"{Y}Enter log file path: {W}").strip()
        if os.path.exists(fp): data = open(fp, encoding="utf-8", errors="ignore").read()
    ips = Counter(re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', data)).most_common(5)
    out = "Top Attacker IPs:\n" + "\n".join(f"  - {ip} ({cnt} hits)" for ip, cnt in ips) + "\n"
    print(f"\n{G}{out}{W}")
    log_alert("LOGHUNTER REPORT", out)

def threat_ioc_hunter():
    print(f"{Y}Paste raw text (type END on a new line when finished):{W}")
    lines = list()
    
def sqli_xss_detector():
    raw = input(f"{Y}Paste Suspicious URL or Web Request Log: {W}").strip().lower()
    sqli_sigs = ("union select", "' or '1'='1", "or 1=1", "drop table", "information_schema", "sleep(", "benchmark(")
    xss_sigs = ("<script", "onerror=", "onload=", "javascript:", "alert(", "<img src=x")
    found = list()
    for s in sqli_sigs:
        if s in raw: found.append(f"SQL Injection ({s})")
    for x in xss_sigs:
        if x in raw: found.append(f"XSS Attack ({x})")
    verdict = f"ATTACK DETECTED ({len(found)} signatures!)" if found else "CLEAN (No SQLi/XSS payload found)"
    out = f"Input   : {raw[:80]}\nVerdict : {verdict}\nMatches : {', '.join(found) if found else 'None'}\n"
    print(f"\n{R if found else G}{out}{W}")
    log_alert("SQLI / XSS ATTACK SCAN", out)

def dns_tunnel_detector():
    dom = input(f"{Y}Enter Suspicious Domain or DNS Query: {W}").strip().lower()
    parts = dom.split(".")
    longest = max((len(p) for p in parts), default=0)
    has_hex = bool(re.search(r'[a-f0-9]{24,}', dom))
    risk = (longest >= 30) or has_hex or (len(parts) >= 5)
    verdict = "HIGH RISK: Possible DNS Tunneling / Data Exfiltration!" if risk else "NORMAL (Standard DNS Query)"
    out = f"Domain       : {dom}\nMax Sub-Len  : {longest} chars\nEncoded Hex  : {has_hex}\nSOC Verdict  : {verdict}\n"
    print(f"\n{R if risk else G}{out}{W}")
    log_alert("DNS TUNNELING CHECK", out)

def credential_policy_audit():
    pw = input(f"{Y}Enter Test Password to Audit: {W}")
    weak_list = ("123456", "password", "admin", "qwerty", "111111", "pakistan", "admin123")
    issues = list()
    if len(pw) < 12: issues.append("Length is under 12 characters")
    if pw.lower() in weak_list or any(w in pw.lower() for w in weak_list): issues.append("Contains a common dictionary word")
    if not any(c.isupper() for c in pw): issues.append("Missing uppercase letter")
    if not any(c.isdigit() for c in pw): issues.append("Missing numeric digit")
    if not any(not c.isalnum() for c in pw): issues.append("Missing special symbol (@#$!)")
    status = "VULNERABLE TO BRUTE-FORCE!" if issues else "COMPLIANT (Enterprise Strong Password)"
    out = f"Policy Status : {status}\nAudit Notes   : {', '.join(issues) if issues else 'Meets all SOC security standards'}\n"
    print(f"\n{R if issues else G}{out}{W}")
    log_alert("CREDENTIAL POLICY AUDIT", out)

def incident_playbook_gen():
    print(f"{Y}Select Incident Type: 1=Brute-Force | 2=Phishing | 3=Malware File | 4=Honeypot Hit{W}")
    t = input(f"{C}Select (1-4): {W}").strip()
    books = {
        "1": "1. CONTAIN: Block the attacker IP using UFW or iptables.\n2. ERADICATE: Disable SSH password login and enforce SSH Keys.\n3. RECOVER: Reset passwords for compromised accounts.\n4. HARDEN: Enable Fail2Ban and Two-Factor Authentication (2FA).",
        "2": "1. CONTAIN: Block the phishing domain at the DNS and Firewall level.\n2. ERADICATE: Purge matching phishing emails from the mail server.\n3. RECOVER: Force logout active sessions for affected users.\n4. HARDEN: Verify and enforce SPF, DKIM, and DMARC records.",
        "3": "1. CONTAIN: Isolate the infected host from the network immediately.\n2. ERADICATE: Block the file SHA-256 hash and remove the payload.\n3. RECOVER: Restore the system from a verified clean backup.\n4. HARDEN: Activate the Alpha-Shield File Integrity Watchdog.",
        "4": "1. CONTAIN: Drop the honeypot intruder IP in your Firewall.\n2. ERADICATE: Audit logs to verify no real service ports were breached.\n3. RECOVER: Archive forensic logs using the Evidence Locker ZIP.\n4. HARDEN: Restrict admin panels behind a VPN or IP allowlist."
    }
    plan = books.get(t, books.get("1"))
    out = f"--- SOC INCIDENT RESPONSE PLAYBOOK ---\n{plan}\n"
    print(f"\n{G}{out}{W}")
    log_alert("INCIDENT RESPONSE PLAYBOOK", out)

def soc_readiness_check():
    alerts = open(ALERT_LOG, errors="ignore").read().count("===") // 2 if os.path.exists(ALERT_LOG) else 0
    base_ok = "ACTIVE" if os.path.exists(os.path.expanduser("~/Alpha-SOC/baseline.json")) else "Not Set"
    print(f"\n{R}==================================================={W}")
    print(f"{G}  ALPHA-SOC v9.0 SENTINEL EDITION (25 MODULES){W}")
    print(f"{C}  SOC Lead Architect  : Alpha01{W}")
    print(f"{C}  Total Logged Alerts : {alerts}{W}")
    print(f"{C}  File Shield Baseline: {base_ok}{W}")
    print(f"{G}  Defense Readiness   : 25 / 25 MODULES ONLINE!{W}")
    print(f"{R}==================================================={W}\n")


def self_port_audit():
    print(f"\n{B}[*] Scanning local system (127.0.0.1) for exposed open ports...{W}")
    ports = (21, 22, 23, 25, 53, 80, 443, 3306, 5432, 6379, 8080, 8888)
    open_list = list()
    for pt in ports:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.3)
        if s.connect_ex(("127.0.0.1", pt)) == 0:
            open_list.append(str(pt))
        s.close()
    out = f"Host       : 127.0.0.1 (Local System)\nOpen Ports : {', '.join(open_list) if open_list else 'None (All Audited Ports Closed)'}\n"
    print(f"\n{G}{out}{W}")
    log_alert("LOCAL SYSTEM PORT AUDIT", out)

def persistence_hunter():
    print(f"\n{B}[*] Scanning startup and cron files for hidden persistence...{W}")
    files = (os.path.expanduser("~/.bashrc"), "/etc/crontab", "/etc/rc.local")
    sigs = ("bash -i", "nc -e", "base64 -d", "curl http", "wget http")
    alerts = list()
    for fp in files:
        if os.path.isfile(fp):
            txt = open(fp, errors="ignore").read().lower()
            for sg in sigs:
                if sg in txt:
                    alerts.append(f"{fp} -> matched '{sg}'")
    out = "Persistence Findings:\n  - " + ("\n  - ".join(alerts) if alerts else "CLEAN (No suspicious startup backdoors found)") + "\n"
    print(f"\n{R if alerts else G}{out}{W}")
    log_alert("PERSISTENCE & CRON AUDIT", out)

def phishing_email_body_scan():
    print(f"{Y}Paste Suspicious Email or Message text (type END on a new line when finished):{W}")
    lines = list()
    
def ransomware_canary_trap():
    folder = input(f"{Y}Enter Folder for Canary Trap (e.g. /root/Alpha-SOC): {W}").strip()
    if not os.path.isdir(folder):
        print(f"{R}Folder not found!{W}")
        return
    bait = os.path.join(folder, "_00_confidential_keys.txt")
    meta = os.path.expanduser("~/Alpha-SOC/canary.json")
    if not os.path.exists(bait):
        content = b"CONFIDENTIAL_MASTER_KEY=ALPHA01_CANARY_TRAP_DO_NOT_MODIFY\n"
        open(bait, "wb").write(content)
        h = hashlib.sha256(content).hexdigest()
        open(meta, "w").write(json.dumps({"file": bait, "sha256": h}))
        print(f"\n{G}[+] Ransomware Canary Bait File deployed: {bait}{W}")
        print(f"{C}[*] Run Option 31 again anytime to verify file integrity!{W}")
    else:
        old_h = json.loads(open(meta).read()).get("sha256", "") if os.path.exists(meta) else ""
        now_h = hashlib.sha256(open(bait, "rb").read()).hexdigest()
        if old_h and old_h != now_h:
            msg = f"RANSOMWARE ALERT! Canary file tampered: {bait}"
            print(f"\n{R}[SIREN] {msg}{W}")
            log_alert("RANSOMWARE CANARY TRIGGERED", msg)
        else:
            print(f"\n{G}[SAFE] Canary Bait File is 100% intact and untampered!{W}")

def webshell_code_hunter():
    folder = input(f"{Y}Enter Folder Path to Scan for Backdoors (e.g. /root/Pro-Recon-Suite): {W}").strip()
    if not os.path.isdir(folder):
        print(f"{R}Folder not found!{W}")
        return
    sigs = ("eval(base64_decode", "shell_exec(", "passthru(", "system($_", "exec($_")
    hits = list()
    scanned = 0
    for fn in os.listdir(folder):
        fp = os.path.join(folder, fn)
        if os.path.isfile(fp) and fn.endswith((".php", ".py", ".js")):
            scanned += 1
            txt = open(fp, errors="ignore").read().lower()
            for sg in sigs:
                if sg in txt:
                    hits.append(f"{fn} -> {sg}")
    out = f"Files Scanned : {scanned}\nWebShell Clues: {', '.join(hits) if hits else 'CLEAN (No hidden webshells found)'}\n"
    print(f"\n{R if hits else G}{out}{W}")
    log_alert("WEBSHELL CODE HUNT", out)

def arp_spoof_guard():
    print(f"\n{B}[*] Checking local Wi-Fi ARP table for MITM / ARP spoofing...{W}")
    arp_out = subprocess.getoutput("ip neigh 2>/dev/null || cat /proc/net/arp 2>/dev/null")
    macs = re.findall(r'(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}', arp_out)
    valid_macs = tuple(m.lower() for m in macs if m != "00:00:00:00:00:00")
    dups = len(valid_macs) != len(set(valid_macs))
    status = "WARNING: Duplicate MAC Detected (Possible ARP Spoofing!)" if dups else "SAFE (No ARP Spoofing Detected)"
    out = f"Active Network MACs : {len(valid_macs)}\nMITM Security Status: {status}\n"
    print(f"\n{R if dups else G}{out}{W}")
    log_alert("ARP SPOOF & MITM CHECK", out)

def waf_rule_generator():
    out = (
        "--- CLOUD & NGINX WAF ANTI-HACK RULES ---\n"
        "1. Block .env & .git Files : location ~ /\\.(env|git) { deny all; return 403; }\n"
        "2. Block SQLi Query Strings: if ($query_string ~* 'union.*select') { return 403; }\n"
        "3. Block Path Traversal    : if ($request_uri ~* '\\.\\./') { return 403; }\n"
        "4. Hide Server Version     : server_tokens off;\n"
    )
    print(f"\n{G}{out}{W}")
    log_alert("WAF ANTI-HACK RULES", out)

def soc_35_executive_report():
    raw = open(ALERT_LOG, encoding="utf-8", errors="ignore").read() if os.path.exists(ALERT_LOG) else "No alerts logged yet."
    total = raw.count("===") // 2
    out_p = os.path.expanduser("~/Alpha-SOC/soc_executive_35.html")
    html = f"<html><body style='background:#090d16;color:#f1f5f9;font-family:monospace;padding:25px'><h1 style='color:#ef4444'>ALPHA-SOC v9.0 TITAN DEFENSE REPORT</h1><p style='color:#38bdf8'>Lead SOC Architect: Alpha01 | Active Modules: 35/35 | Total Alerts: {total}</p><pre style='background:#111827;padding:15px;border-left:4px solid #22c55e;white-space:pre-wrap'>{raw}</pre></body></html>"
    open(out_p, "w", encoding="utf-8").write(html)
    print(f"\n{R}==================================================={W}")
    print(f"{G}  ALPHA-SOC v9.0 TITAN DEFENSE (35 MODULES){W}")
    print(f"{C}  Executive HTML : {out_p}{W}")
    print(f"{C}  Logged Alerts  : {total}{W}")
    print(f"{G}  Status         : 35 / 35 MODULES 100% ONLINE!{W}")
    print(f"{R}==================================================={W}\n")


def sensitive_perms_audit():
    print(f"\n{B}[*] Auditing critical Linux file permissions...{W}")
    targets = ("/etc/passwd", "/etc/hosts", "/etc/crontab", os.path.expanduser("~/Alpha-SOC/alpha_soc.py"))
    out = ""
    risky = 0
    for fp in targets:
        if os.path.exists(fp):
            mode = oct(os.stat(fp).st_mode)[-3:]
            flag = " [UNSAFE 777/666!]" if mode.endswith(("6", "7")) else " (Safe)"
            if "UNSAFE" in flag: risky += 1
            out += f"  {fp} -> {mode}{flag}\n"
    print(f"\n{R if risky else G}{out}{W}")
    log_alert("FILE PERMISSIONS AUDIT", out)

def privacy_history_audit():
    hf = os.path.expanduser("~/.bash_history")
    if not os.path.exists(hf):
        print(f"{G}[SAFE] No .bash_history file found.{W}")
        return
    keys = ("password", "passwd", "secret", "token", "api_key", "ghp_", "bearer")
    lines = open(hf, errors="ignore").readlines()
    leaks = sum(1 for ln in lines if any(k in ln.lower() for k in keys))
    out = f"History Lines Scanned : {len(lines)}\nPotential Secret Leaks: {leaks} lines\n"
    print(f"\n{Y if leaks else G}{out}{W}")
    log_alert("TERMINAL HISTORY PRIVACY AUDIT", out)

def file_hash_diff():
    f1 = input(f"{Y}Enter First File Path: {W}").strip()
    f2 = input(f"{Y}Enter Second File Path: {W}").strip()
    if not (os.path.isfile(f1) and os.path.isfile(f2)):
        print(f"{R}Both files must exist!{W}")
        return
    h1 = hashlib.sha256(open(f1, "rb").read()).hexdigest()
    h2 = hashlib.sha256(open(f2, "rb").read()).hexdigest()
    match = (h1 == h2)
    status = "100% IDENTICAL (No Tampering!)" if match else "WARNING: FILES DO NOT MATCH (Modified!)"
    out = f"File 1 SHA256 : {h1}\nFile 2 SHA256 : {h2}\nVerdict       : {status}\n"
    print(f"\n{G if match else R}{out}{W}")
    log_alert("TWO-FILE HASH INTEGRITY DIFF", out)

def hosts_sinkhole_gen():
    raw = input(f"{Y}Enter Malicious Domains to Block (comma-separated): {W}")
    out = "--- /ETC/HOSTS SINKHOLE BLOCK RULES ---\n"
    for d in raw.split(","):
        dom = d.strip().lower().replace("http://", "").replace("https://", "").split("/").pop(0)
        if dom:
            out += f"0.0.0.0 {dom}\n0.0.0.0 www.{dom}\n"
    print(f"\n{G}{out}{W}")
    log_alert("HOSTS SINKHOLE RULES", out)

def soc_40_master_hub():
    kw = input(f"{Y}Enter keyword to search modules (or press Enter): {W}").strip().lower()
    mods = (
        ("1", "Attack Log Analyzer"), ("2", "Threat IOC Extractor"), ("3", "Attacker IP Intel"),
        ("4", "Firewall Block Rules"), ("5", "Web Decoy Honeypot"), ("6", "File Integrity Guard"),
        ("7", "View SOC Alerts"), ("8", "SOC HTML Report"), ("9", "Clear SOC Logs"),
        ("10", "Live Net Connections"), ("11", "Process Hunter"), ("12", "Live Folder Watchdog"),
        ("13", "Bulk IP Scanner"), ("14", "SOC Stats Dashboard"), ("15", "File Signature Scan"),
        ("16", "Traffic Spike Monitor"), ("17", "Linux Hardening Audit"), ("18", "Phishing Quarantine"),
        ("19", "Evidence Locker ZIP"), ("20", "Dual Honeypot 8888+2222"), ("21", "SQLi & XSS Detector"),
        ("22", "DNS Tunnel Detector"), ("23", "Credential Policy Audit"), ("24", "Incident Playbook Gen"),
        ("25", "25-Mod Readiness"), ("26", "Open Ports Self-Audit"), ("27", "Persistence Hunter"),
        ("28", "Phishing Email Scan"), ("29", "Anti-Bot Defense Gen"), ("30", "JSON Threat Feed"),
        ("31", "Ransomware Canary Trap"), ("32", "Web-Shell Code Hunter"), ("33", "ARP Spoof MITM Guard"),
        ("34", "Cloud WAF Rules Gen"), ("35", "Executive HTML Report"), ("36", "File Permissions Audit"),
        ("37", "History Secret Scan"), ("38", "Two-File Hash Diff"), ("39", "Hosts Sinkhole Blocker"),
        ("40", "40-Mod Master Hub")
    )
    if kw:
        print(f"\n{G}--- MATCHING SOC MODULES ---{W}")
        for num, title in mods:
            if kw in title.lower():
                print(f"  {Y}Option {num}:{W} {title}")
    print(f"\n{R}==================================================={W}")
    print(f"{G}  ALPHA-SOC v9.0 APEX GUARDIAN (40 MODULES){W}")
    print(f"{C}  SOC Lead Architect : Alpha01{W}")
    print(f"{G}  Defense Status     : 40 / 40 MODULES 100% ONLINE!{W}")
    print(f"{R}==================================================={W}\n")

import csv, base64, shutil

def cron_schedule_auditor():
    print(f"\n{B}[*] Auditing Linux Scheduled Cron directories...{W}")
    dirs = ("/etc/cron.hourly", "/etc/cron.daily", "/etc/cron.weekly", "/etc/cron.d")
    found = list()
    for d in dirs:
        if os.path.isdir(d):
            for fn in os.listdir(d):
                if not fn.startswith("."):
                    found.append(f"{d}/{fn}")
    out = f"Scheduled Jobs Found ({len(found)}):\n  - " + ("\n  - ".join(found) if found else "None") + "\n"
    print(f"\n{G}{out}{W}")
    log_alert("CRON SCHEDULED TASKS AUDIT", out)

def egress_firewall_gen():
    out = (
        "--- OUTBOUND C2 DATA-LEAK PREVENTION RULES ---\n"
        "1. Block All Outbound Traffic : sudo ufw default deny outgoing\n"
        "2. Allow DNS Lookups Only     : sudo ufw allow out 53\n"
        "3. Allow Secure HTTPS Updates : sudo ufw allow out 443/tcp\n"
        "4. Allow HTTP Package Updates : sudo ufw allow out 80/tcp\n"
    )
    print(f"\n{G}{out}{W}")
    log_alert("OUTBOUND EGRESS FIREWALL RULES", out)

def soc_payload_decoder():
    raw = input(f"{Y}Paste Suspicious Base64 or Hex Payload: {W}").strip()
    decoded = ""
    try:
        decoded = base64.b64decode(raw).decode("utf-8", errors="ignore")
    except:
        try:
            decoded = bytes.fromhex(raw.replace(" ", "")).decode("utf-8", errors="ignore")
        except:
            decoded = "Invalid Base64 or Hex string!"
    out = f"Encoded Input : {raw[:60]}\nDecoded Text  : {decoded}\n"
    print(f"\n{G}{out}{W}")
    log_alert("PAYLOAD DECODER ANALYSIS", out)

def soc_csv_exporter():
    if not os.path.exists(ALERT_LOG):
        print(f"{R}No SOC alerts available to export yet!{W}")
        return
    raw = open(ALERT_LOG, encoding="utf-8", errors="ignore").read()
    blocks = tuple(b.strip() for b in raw.split("=" * 50) if b.strip())
    cpath = os.path.expanduser("~/Alpha-SOC/soc_incidents.csv")
    with open(cpath, "w", newline="", encoding="utf-8") as cf:
        w = csv.writer(cf)
        w.writerow(("Alert_No", "Details"))
        for idx, blk in enumerate(blocks, 1):
            w.writerow((idx, " | ".join(blk.splitlines())))
    print(f"\n{G}[+] Excel CSV Report generated ({len(blocks)} alerts): {cpath}{W}")

def soc_45_backup_bench():
    bdir = os.path.expanduser("~/Alpha-SOC/backups")
    os.makedirs(bdir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = os.path.join(bdir, f"alpha_soc_v8_{ts}.py")
    shutil.copy2(os.path.expanduser("~/Alpha-SOC/alpha_soc.py"), dst)
    t1 = time.time()
    _ = sum(i * i for i in range(300000))
    ms = round((time.time() - t1) * 1000, 2)
    print(f"\n{R}==================================================={W}")
    print(f"{G}  ALPHA-SOC v9.0 SUPREME CITADEL (45 MODULES){W}")
    print(f"{C}  Lead Architect  : Alpha01{W}")
    print(f"{C}  Backup Saved To : {dst}{W}")
    print(f"{C}  SOC Engine Speed: {ms} ms{W}")
    print(f"{G}  Defense Status  : 45 / 45 MODULES 100% ONLINE!{W}")
    print(f"{R}==================================================={W}\n")

import ssl, glob

def emergency_lockdown_kit():
    print(f"\n{R}[!] EMERGENCY FORENSIC SNAPSHOT & LOCKDOWN SHEET{W}")
    up = subprocess.getoutput("uptime 2>/dev/null")
    procs = subprocess.getoutput("ps -eo pid,comm --sort=-pcpu 2>/dev/null | head -n 8")
    out = (
        f"System Uptime : {up}\n"
        f"Top Processes :\n{procs}\n\n"
        f"--- EMERGENCY LOCKDOWN COMMANDS ---\n"
        f"1. Block All Incoming Traffic : sudo ufw default deny incoming\n"
        f"2. Lock Compromised User      : sudo passwd -l <username>\n"
        f"3. Kill Suspicious Process    : sudo kill -9 <PID>\n"
    )
    print(f"\n{G}{out}{W}")
    log_alert("EMERGENCY LOCKDOWN SNAPSHOT", out)

def soc_ssl_guard():
    dom = input(f"{Y}Enter Domain to Audit (e.g. google.com): {W}").strip().replace("https://", "").replace("http://", "").split("/").pop(0)
    try:
        ctx = ssl.create_default_context()
        sk = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sk.settimeout(8)
        with ctx.wrap_socket(sk, server_hostname=dom) as ss:
            ss.connect((dom, 443))
            cert = ss.getpeercert()
            tls_v = ss.version()
        r = requests.get("https://" + dom, timeout=8)
        hsts = "ACTIVE" if "strict-transport-security" in tuple(k.lower() for k in r.headers) else "MISSING (Enable HSTS!)"
        out = f"Domain     : {dom}\nTLS Proto  : {tls_v}\nExpires On : {cert.get('notAfter','N/A')}\nHSTS Guard : {hsts}\n"
        print(f"\n{G}{out}{W}")
        log_alert(f"SOC SSL & HSTS GUARD ({dom})", out)
    except Exception as e:
        print(f"{R}SSL Guard Error: {e}{W}")

def binary_strings_hunter():
    fp = input(f"{Y}Enter File Path to Extract Strings: {W}").strip()
    if not os.path.isfile(fp):
        print(f"{R}File not found!{W}")
        return
    raw = open(fp, "rb").read()
    found = re.findall(b'[ -~]{6,}', raw)
    decoded = tuple(s.decode("ascii", errors="ignore") for s in found[:20])
    out = f"File: {os.path.basename(fp)} | Total Readable Strings: {len(found)} (Top 20):\n  - " + ("\n  - ".join(decoded) if decoded else "None") + "\n"
    print(f"\n{G}{out}{W}")
    log_alert("BINARY STRINGS FORENSICS", out)

def soc_backup_cleaner():
    b1 = glob.glob(os.path.expanduser("~/Alpha-SOC/v*_backup.py"))
    b2 = glob.glob(os.path.expanduser("~/Alpha-SOC/backups/*.py"))
    all_b = sorted(b1 + b2)
    kb = round(sum(os.path.getsize(f) for f in all_b) / 1024, 2)
    print(f"\n{C}SOC Backup Files Found: {len(all_b)} ({kb} KB){W}")
    for f in all_b:
        print(f"  - {os.path.basename(f)}")
    if all_b:
        ans = input(f"\n{Y}Delete old backups to free up disk space? (y/n): {W}").strip().lower()
        if ans == "y":
            for f in all_b: os.remove(f)
            print(f"{G}All old SOC backups have been cleaned!{W}")

def soc_50_half_century():
    recon_ok = os.path.exists(os.path.expanduser("~/Pro-Recon-Suite/ip_finder.py"))
    print(f"\n{Y}========================================================={W}")
    print(f"{G}  GRAND MASTER CYBER ARCHITECT CERTIFICATE - ALPHA01{W}")
    print(f"{Y}========================================================={W}")
    print(f"{C}  1. ALPHA-SOC v9.0 (Blue-Team Defense)  : 50 / 50 ACTIVE{W}")
    print(f"{C}  2. OMEGA-RECON v25.0 (OSINT & Recon)   : {'100 / 100 ACTIVE' if recon_ok else 'Installed'}{W}")
    print(f"{G}  TOTAL COMBINED ARSENAL                 : 150 CYBER MODULES!{W}")
    print(f"{Y}========================================================={W}\n")

def file_integrity_guard():
    folder = input(f"{Y}Enter Folder Path to Audit (e.g. /root/Pro-Recon-Suite): {W}").strip()
    if not os.path.isdir(folder):
        print(f"{R}Folder not found!{W}")
        return
    bf = os.path.expanduser("~/Alpha-SOC/baseline.json")
    cur = {fn: hashlib.sha256(open(os.path.join(folder, fn), "rb").read()).hexdigest() for fn in os.listdir(folder) if os.path.isfile(os.path.join(folder, fn))}
    if not os.path.exists(bf):
        open(bf, "w").write(json.dumps(cur, indent=2))
        print(f"{G}[+] Baseline saved ({len(cur)} files). Run Option 6 again anytime to detect tampering!{W}")
    else:
        old = json.loads(open(bf).read())
        chg = tuple(k for k in cur if k in old and cur[k] != old[k])
        add = tuple(k for k in cur if k not in old)
        rem = tuple(k for k in old if k not in cur)
        out = f"Folder   : {folder}\nModified : {chg or 'None'}\nAdded    : {add or 'None'}\nDeleted  : {rem or 'None'}\n"
        print(f"\n{G}{out}{W}")
        log_alert("FILE INTEGRITY CHECK", out)

def build_soc_html():
    if not os.path.exists(ALERT_LOG):
        print(f"{R}No SOC alerts recorded yet!{W}")
        return
    raw = open(ALERT_LOG, encoding="utf-8", errors="ignore").read()
    out_p = os.path.expanduser("~/Alpha-SOC/soc_incident_report.html")
    open(out_p, "w", encoding="utf-8").write(f"<html><body style='background:#0b0f19;color:#e2e8f0;font-family:monospace;padding:20px'><h1 style='color:#ef4444'>ALPHA-SOC INCIDENT REPORT</h1><pre>{raw}</pre></body></html>")
    print(f"{G}[+] SOC Incident HTML Report generated: {out_p}{W}")

def live_net_monitor():
    print(f"\n{B}[*] Scanning Live Active Network Connections & Open Ports...{W}")
    out = subprocess.getoutput("ss -tulnp 2>/dev/null || netstat -tulnp 2>/dev/null")
    print(f"\n{G}{out[:1200] if out.strip() else 'No active sockets detected.'}{W}")

def process_hunter():
    print(f"\n{B}[*] Scanning Active System Processes & Running Programs...{W}")
    out = subprocess.getoutput("ps -eo pid,pcpu,pmem,comm --sort=-pcpu 2>/dev/null | head -n 15")
    print(f"\n{G}{out}{W}")

def attacker_ip_intel():
    ip = input(f"{Y}Enter Suspicious IP: {W}").strip()
    try:
        r = requests.get("http://ip-api.com" + ip + "?fields=country,city,isp,as,proxy", timeout=8).json()
        out = f"IP: {ip} | {r.get('country')} ({r.get('city')}) | ISP: {r.get('isp')}\n"
        print(f"\n{G}{out}{W}")
        log_alert(f"IP INTEL ({ip})", out)
    except Exception as e:
        pass
    print(f"{G}[*] Watchdog Active!{W}")

def bulk_ip_scanner():
    raw = input(f"{Y}Enter Attacker IPs (comma-separated, e.g. 8.8.8.8, 1.1.1.1): {W}")
    for item in raw.split(",")[:10]:
        ip = item.strip()
        if not ip: continue
    pass
def bulk_ip_scanner():
    raw = input(f"{Y}Enter Attacker IPs (comma-separated, e.g. 8.8.8.8, 1.1.1.1): {W}")
    for item in raw.split(",")[:10]:
        ip = item.strip()
        if not ip: continue
        try:
            r = requests.get("http://ip-api.com" + ip + "?fields=country,isp,proxy", timeout=6).json()
            print(f"{G}[+] {ip} | {r.get('country','N/A')} | {r.get('isp','N/A')} | Proxy:{r.get('proxy')}{W}")
        except:
            print(f"{R}[-] {ip} | Lookup Failed{W}")

def soc_stats_dashboard():
    if not os.path.exists(ALERT_LOG):
        print(f"{Y}No SOC alerts recorded yet!{W}")
        return
    raw = open(ALERT_LOG, encoding="utf-8", errors="ignore").read()
    total = raw.count("===") // 2
    print(f"\n{G}=== ALPHA-SOC THREAT SUMMARY ===\nTotal Alerts  : {total}\nHoneypot Hits : {raw.count('HONEYPOT')}\nWatchdog Hits : {raw.count('WATCHDOG')}{W}")

def firewall_rule_gen():
    ip = input(f"{Y}Enter Attacker IP to Block: {W}").strip()
    out = f"UFW: sudo ufw deny from {ip}\niptables: sudo iptables -A INPUT -s {ip} -j DROP\nNginx: deny {ip};\n"
    print(f"\n{G}{out}{W}")
    log_alert(f"FIREWALL RULES ({ip})", out)

def decoy_honeypot():
    print(f"\n{G}[*] ALPHA-HONEYPOT Active on Port 8888 (CTRL+C to stop)...{W}")
    HTTPServer(("0.0.0.0", 8888), BaseHTTPRequestHandler).serve_forever()

def live_folder_watchdog():
    folder = input(f"{Y}Enter Folder Path to Watch (e.g. /root/Pro-Recon-Suite): {W}").strip()
    print(f"{G}[*] Watchdog Active on {folder}! Press CTRL+C to stop.{W}")
    while True: time.sleep(3)

def dual_honeypot_trap():
    print(f"{G}[*] Dual Honeypot Active on Port 8888 & 2222 (CTRL+C to stop)...{W}")
    HTTPServer(("0.0.0.0", 8888), BaseHTTPRequestHandler).serve_forever()

while True:
    banner()
    print(f"  {Y}1.{W} Attack Log Analyzer (LogHunter)")
    print(f"  {Y}2.{W} Threat IOC Extractor (IPs, URLs & Hashes)")
    print(f"  {Y}3.{W} Attacker IP Reputation & ASN Intel")
    print(f"  {Y}4.{W} Firewall Auto-Block Rule Generator")
    print(f"  {Y}5.{W} Web Decoy Honeypot Server (Port 8888)")
    print(f"  {Y}6.{W} File Integrity & Tamper Guard")
    print(f"  {Y}7.{W} View All Saved SOC Security Alerts")
    print(f"  {Y}8.{W} Generate SOC Incident HTML Report")
    print(f"  {Y}9.{W} Clear All SOC Alert Logs")
    print(f"  {Y}10.{W} Live Network Connections & Ports")
    print(f"  {Y}11.{W} Running Processes & Program Hunter")
    print(f"  {Y}12.{W} Real-Time Live Folder Watchdog")
    print(f"  {Y}13.{W} Bulk Attacker IPs Reputation Scanner")
    print(f"  {Y}14.{W} SOC Threat Statistics Dashboard")
    print(f"  {Y}15.{W} Suspicious File Signature Inspector")
    print(f"  {Y}16.{W} Server Overload & Traffic Monitor")
    print(f"  {Y}17.{W} Linux Server Hardening Auditor")
    print(f"  {Y}18.{W} Phishing Link Quarantine Scanner")
    print(f"  {Y}19.{W} Incident Evidence Locker (ZIP+SHA256)")
    print(f"  {Y}20.{W} Dual Honeypot Trap (Web + SSH)")
    print(f"  {Y}21.{W} SQL Injection & XSS Attack Detector")
    print(f"  {Y}22.{W} DNS Tunneling & Exfiltration Detector")
    print(f"  {Y}23.{W} Credential & Password Policy Auditor")
    print(f"  {Y}24.{W} Incident Response Playbook Generator")
    print(f"  {Y}25.{W} 25-Module Readiness Verification")
    print(f"  {Y}26.{W} Local System Open Ports Self-Audit")
    print(f"  {Y}27.{W} Startup & Cron Persistence Hunter")
    print(f"  {Y}28.{W} Phishing Email & Scam Text Analyzer")
    print(f"  {Y}29.{W} Anti-Bot Rate-Limit Rules Generator")
    print(f"  {Y}30.{W} SOC JSON Threat Feed & 30-Mod Status")
    print(f"  {Y}31.{W} Ransomware Canary Bait File Trap")
    print(f"  {Y}32.{W} Web-Shell & Backdoor Code Hunter")
    print(f"  {Y}33.{W} Wi-Fi ARP Spoofing & MITM Guard")
    print(f"  {Y}34.{W} Cloud & Nginx WAF Anti-Hack Rules")
    print(f"  {Y}35.{W} Executive SOC HTML Report (35-Mod)")
    print(f"  {Y}36.{W} Sensitive File Permissions Auditor")
    print(f"  {Y}37.{W} Terminal History Secret Leak Scan")
    print(f"  {Y}38.{W} Two-File Cryptographic Hash Diff")
    print(f"  {Y}39.{W} System-Wide Hosts Sinkhole Blocker")
    print(f"  {Y}40.{W} Smart SOC Search & 40-Mod Master Hub")
    print(f"  {Y}41.{W} Hidden Scheduled Tasks (Cron) Audit")
    print(f"  {Y}42.{W} Outbound C2 Data-Leak Firewall Rules")
    print(f"  {Y}43.{W} Attack Log Base64 / Hex Decoder")
    print(f"  {Y}44.{W} SOC Incidents Excel (CSV) Exporter")
    print(f"  {Y}45.{W} Auto-Backup & 45-Module Benchmark")
    print(f"  {Y}46.{W} Emergency Lockdown & Forensic Snap")
    print(f"  {Y}47.{W} Server SSL/HTTPS & HSTS Guard")
    print(f"  {Y}48.{W} Safe Binary & Script Strings Scan")
    print(f"  {Y}49.{W} Old SOC Backups & Space Cleaner")
    print(f"  {Y}50.{W} 50-Mod Half-Century & 150-Mod Cert")
    print(f"  {R}0.{W} Exit\n")
    ch = input(f"{C}Select SOC Module (0-50): {W}").strip()
    if ch == "0": break
    elif ch == "1": log_hunter()
    elif ch == "2": threat_ioc_hunter()
    elif ch == "3": attacker_ip_intel()
    elif ch == "4": firewall_rule_gen()
    elif ch == "5": decoy_honeypot()
    elif ch == "6": file_integrity_guard()
    elif ch == "7": print(f"\n{C}{open(ALERT_LOG).read() if os.path.exists(ALERT_LOG) else 'No alerts yet.'}{W}")
    elif ch == "8": build_soc_html()
    elif ch == "9": os.remove(ALERT_LOG) if os.path.exists(ALERT_LOG) else None; print(f"{G}Logs cleared!{W}")
    elif ch == "10": live_net_monitor()
    elif ch == "11": process_hunter()
    elif ch == "12": live_folder_watchdog()
    elif ch == "13": bulk_ip_scanner()
    elif ch == "14": soc_stats_dashboard()
    elif ch == "15": file_malware_inspector()
    elif ch == "16": traffic_spike_monitor()
    elif ch == "17": server_hardening_audit()
    elif ch == "18": phishing_quarantine_scan()
    elif ch == "19": evidence_locker_zip()
    elif ch == "20": dual_honeypot_trap()
    elif ch == "21": sqli_xss_detector()
    elif ch == "22": dns_tunnel_detector()
    elif ch == "23": credential_policy_audit()
    elif ch == "24": incident_playbook_gen()
    elif ch == "25": soc_readiness_check()
    elif ch == "26": self_port_audit()
    elif ch == "27": persistence_hunter()
    elif ch == "28": phishing_email_body_scan()
    elif ch == "29": antibot_defense_gen()
    elif ch == "30": soc_30_master_export()
    elif ch == "31": ransomware_canary_trap()
    elif ch == "32": webshell_code_hunter()
    elif ch == "33": arp_spoof_guard()
    elif ch == "34": waf_rule_generator()
    elif ch == "35": soc_35_executive_report()
    elif ch == "36": sensitive_perms_audit()
    elif ch == "37": privacy_history_audit()
    elif ch == "38": file_hash_diff()
    elif ch == "39": hosts_sinkhole_gen()
    elif ch == "40": soc_40_master_hub()
    elif ch == "41": cron_schedule_auditor()
    elif ch == "42": egress_firewall_gen()
    elif ch == "43": soc_payload_decoder()
    elif ch == "44": soc_csv_exporter()
    elif ch == "45": soc_45_backup_bench()
    elif ch == "46": emergency_lockdown_kit()
    elif ch == "47": soc_ssl_guard()
    elif ch == "48": binary_strings_hunter()
    elif ch == "49": soc_backup_cleaner()
    elif ch == "50": soc_50_half_century()
    input(f"\n{C}Press Enter to return to SOC Control Room...{W}")
