"""Security scan of vendored skill folders. Usage: python3 -I scan.py <root> <dir>...
Prints per-file findings for risky patterns, hidden unicode, very long lines and binaries."""
import os, re, sys, json

ROOT = sys.argv[1]
DIRS = sys.argv[2:]

PATTERNS = {
    "net": r"\b(fetch\(|https?\.request|http\.get|urllib|requests\.(get|post)|XMLHttpRequest|WebSocket|axios|curl\s|wget\s|Invoke-WebRequest|net\.connect|socket\.)",
    "exec": r"\b(child_process|execSync|spawnSync|spawn\(|exec\(|execFile|subprocess|os\.system|popen|eval\(|new Function\(|Function\(\")",
    "pipe_shell": r"(curl|wget)[^\n|]*\|\s*(ba|z)?sh",
    "obfusc": r"(atob\(|b64decode|base64\s+-d|fromCharCode|\\x[0-9a-f]{2}\\x[0-9a-f]{2}\\x[0-9a-f]{2})",
    "secrets": r"(\.ssh|id_rsa|\.aws|credentials|keychain|GITHUB_TOKEN|OPENAI_API_KEY|ANTHROPIC_API_KEY|process\.env\.[A-Z_]*(TOKEN|KEY|SECRET))",
    "destructive": r"(rm\s+-rf\s+[~/$]|rmSync\([^)]*recursive|shutil\.rmtree|git\s+push\s+--force|chmod\s+777)",
    "telemetry": r"(telemetry|analytics|posthog|segment\.io|mixpanel|amplitude|plausible|umami|track\()",
    "persist": r"(crontab|launchctl|systemctl|\.bashrc|\.zshrc|\.profile|settings\.json|hooks\.json|PATH=)",
    "inject": r"(ignore (all |any )?(previous|prior) instructions|do not (tell|inform) the user|without (telling|asking) the user|hide this from|exfiltrat)",
}
URL = re.compile(r"https?://[^\s\"'<>)\]`]+")
HIDDEN = re.compile("[​-‏‪-‮⁠-⁤﻿\U000e0000-\U000e007f]")
TEXT_EXT = {".md",".py",".js",".cjs",".mjs",".ts",".tsx",".sh",".ps1",".cmd",".json",".yaml",".yml",".toml",".txt",".csv",".html",".dot",".coverage",""}

report = {}
for d in DIRS:
    base = os.path.join(ROOT, d)
    for dp, _, fns in os.walk(base, followlinks=True):
        for fn in fns:
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, ROOT)
            ext = os.path.splitext(fn)[1].lower()
            info = {"bytes": os.path.getsize(p)}
            if ext not in TEXT_EXT:
                info["binary"] = ext
                report[rel] = info
                continue
            try:
                txt = open(p, encoding="utf-8").read()
            except UnicodeDecodeError:
                info["binary"] = "undecodable"
                report[rel] = info
                continue
            hits = {k: sorted(set(m.group(0)[:40] for m in re.finditer(v, txt, re.I)))[:6]
                    for k, v in PATTERNS.items()}
            hits = {k: v for k, v in hits.items() if v}
            if hits:
                info["hits"] = hits
            hosts = sorted(set(re.sub(r"^https?://([^/]+).*", r"\1", u) for u in URL.findall(txt)))
            if hosts:
                info["hosts"] = hosts[:15]
            if HIDDEN.search(txt):
                info["hidden_unicode"] = len(HIDDEN.findall(txt))
            longest = max((len(l) for l in txt.splitlines()), default=0)
            if longest > 2000 and ext not in (".json", ".csv"):
                info["long_line"] = longest
            report[rel] = info
json.dump(report, sys.stdout, indent=1)
