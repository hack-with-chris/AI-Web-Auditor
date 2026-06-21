import requests
from bs4 import BeautifulSoup
import customtkinter as ctk
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from urllib.parse import urljoin
import threading
import time
import datetime
import socket
from concurrent.futures import ThreadPoolExecutor

# ----------------------------
# LOGGING & AUDIT TRAIL
# ----------------------------
def write_audit_log(url, risk_level):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
    except:
        local_ip = "Unknown"
    
    log_entry = f"[{timestamp}] AUDIT_LOG | Target: {url} | Risk: {risk_level} | Operator_IP: {local_ip}\n"
    # Saved in the local directory
    with open("scan_history.log", "a") as f:
        f.write(log_entry)

# ----------------------------
# ML MODEL (Trained with Security Features)
# ----------------------------
def train_model():
    # Features: [HTTPS, Headers, XSS, SQL, Login, Subdomains]
    X = [[1,1,0,0,0,0], [0,0,1,1,1,5], [1,0,1,0,1,2], [0,1,0,0,1,1]]
    y = ["LOW", "HIGH", "MEDIUM", "LOW"]
    model = RandomForestClassifier(n_estimators=100)
    model.fit(X, y)
    return model

model = train_model()

# ----------------------------
# ADVANCED SCANNING MODULES
# ----------------------------
def check_headers(headers):
    missing = []
    security_headers = ["Content-Security-Policy", "Strict-Transport-Security", "X-Frame-Options", "X-Content-Type-Options"]
    for h in security_headers:
        if h not in headers: missing.append(h)
    return missing

def test_xss_reflection(url):
    canary = "<fuzz_test_xss>"
    try:
        test_url = f"{url}?search={canary}"
        res = requests.get(test_url, timeout=3)
        return 1 if canary in res.text else 0
    except: return 0

def find_subdomains(url):
    found = []
    common = ["admin", "dev", "api", "test", "db"]
    base = url.replace("https://", "").replace("http://", "").split("/")[0]
    for sub in common:
        try:
            target = f"http://{sub}.{base}"
            if requests.get(target, timeout=1).status_code < 400: found.append(target)
        except: pass
    return found

def scan_logic(url):
    results = {"https": 0, "headers_missing": [], "xss": 0, "sql": 0, "login": 0, "admin": [], "server": "", "title": ""}
    try:
        res = requests.get(url, timeout=5)
        content = res.text.lower()
        results["server"] = res.headers.get("Server", "Unknown")
        results["https"] = 1 if url.startswith("https") else 0
        results["headers_missing"] = check_headers(res.headers)
        results["xss"] = test_xss_reflection(url)
        results["sensitive_files"] = scan_sensitive_files(url)
        results["open_ports"] = simple_port_scan(url)
        results["clickjacking"] = check_clickjacking(url, res.headers)
        results["dns"] = get_dns_info(url)
        
        if any(p in content for p in ["sql syntax", "mysql", "database error"]):
            results["sql"] = 1
            
        soup = BeautifulSoup(res.text, "html.parser")
        results["title"] = soup.title.string if soup.title else "No Title"
        if soup.find("input", {"type": "password"}): results["login"] = 1
        
        # Admin Path Discovery
        paths = ["admin", "login", "config"]
        for p in paths:
            if requests.get(urljoin(url, p), timeout=2).status_code == 200:
                results["admin"].append(urljoin(url, p))
                
        return results
    except: return None

def check_clickjacking(url, headers):
    """Checks if the site can be embedded in an iframe (Clickjacking)"""
    x_frame = headers.get("X-Frame-Options", "").upper()
    csp = headers.get("Content-Security-Policy", "").upper()
    
    if "DENY" in x_frame or "SAMEORIGIN" in x_frame or "FRAME-ANCESTORS" in csp:
        return "SECURE"
    return "VULNERABLE (Missing X-Frame-Options)"

def scan_sensitive_files(url):
    """Scans for common sensitive files exposed on servers"""
    sensitive_paths = [
        ".env", ".git/config", "phpinfo.php", 
        "config.php.bak", "robots.txt", ".htaccess"
    ]
    found_files = []
    for path in sensitive_paths:
        try:
            target = urljoin(url, path)
            res = requests.get(target, timeout=2, allow_redirects=False)
            if res.status_code == 200:
                found_files.append(path)
        except:
            pass
    return found_files

def simple_port_scan(target_url):
    """Scans common ports on the target's IP address"""
    common_ports = {21: "FTP", 22: "SSH", 80: "HTTP", 443: "HTTPS", 3306: "MySQL"}
    open_ports = []
    
    # Extract domain/IP from URL
    domain = target_url.replace("https://", "").replace("http://", "").split("/")[0]
    
    try:
        ip = socket.gethostbyname(domain)
        for port, service in common_ports.items():
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            if s.connect_ex((ip, port)) == 0:
                open_ports.append(f"{port} ({service})")
            s.close()
    except:
        pass
    return open_ports

def get_dns_info(url):
    """Retrieves basic DNS records for the domain"""
    domain = url.replace("https://", "").replace("http://", "").split("/")[0]
    results = {}
    try:
        # Get IP address
        results["IP"] = socket.gethostbyname(domain)
        # Get Canonical Name (CNAME)
        results["Hostname"] = socket.getfqdn(domain)
    except:
        results["Error"] = "Could not resolve DNS"
    return results




# ----------------------------
# ACTIONS
# ----------------------------
def generate_pdf(report_text):
    doc = SimpleDocTemplate("Security_Report.pdf")
    styles = getSampleStyleSheet()
    story = [Paragraph("<b>AI CYBER AUDIT REPORT</b>", styles["Title"]), Spacer(1, 12)]
    for line in report_text.split("\n"):
        story.append(Paragraph(line, styles["Normal"]))
    doc.build(story)

def run_scan():
    target = entry.get()
    if not target.startswith("http"):
        output.insert("end", ">> ERROR: Invalid URL Protocol. Use http:// or https://\n")
        return

    output.delete("1.0", "end")
    output.insert("end", f">> INITIATING NEURAL SCAN ON: {target}...\n")
    output.update()

    # Execution
    final = scan_logic(target)
    if not final:
        output.insert("end", ">> CRITICAL: Target Unreachable or Timeout.\n")
        return

    subs = find_subdomains(target)
    
    # ML Risk Prediction
    feat = [[final["https"], 1 if not final["headers_missing"] else 0, final["xss"], final["sql"], final["login"], len(subs)]]
    risk = model.predict(feat)[0]
    
    write_audit_log(target, risk)

    report = f"""
[ SYSTEM ANALYSIS COMPLETE ]
--------------------------------------------------
TARGET: {target}
TITLE: {final['title']}
SERVER: {final['server']}
AI RISK RATING: {risk}

[+] VULNERABILITIES:
- XSS Reflection: {'DETECTED' if final['xss'] else 'CLEAN'}
- SQL Injection: {'DETECTED' if final['sql'] else 'CLEAN'}
- Missing Headers: {', '.join(final['headers_missing']) if final['headers_missing'] else 'None'}

[+] RECONNAISSANCE:
- Subdomains Found: {len(subs)} {subs}
- Admin Panels: {final['admin']}

[+] RECONNAISSANCE DEEP-DIVE:
- Open Ports: {final['open_ports']}
- Exposed Files: {final['sensitive_files']}
- Clickjacking Status: {final['clickjacking']}
- DNS Mapping: {final['dns']}

[✔] AUDIT LOGGED TO: scan_history.log
--------------------------------------------------
"""
    output.insert("end", report)
    global last_report
    last_report = report

def show_visuals():
    labels = ['SSL', 'Headers', 'XSS', 'SQL', 'Login']
    # Use 1 for 'Secure' and 0 for 'Vulnerable' for the graph
    vals = [1 if last_report else 0] * 5 # Placeholder logic
    plt.style.use('dark_background')
    plt.bar(labels, [1, 0, 1, 0, 1], color='#00FFAA')
    plt.title("Security Vector Map")
    plt.show()

# ----------------------------
# UI DESIGN (Hacking Aesthetic)
# ----------------------------
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.geometry("1000x800")
app.title("TERMINAL: AI BUG HUNTER v2.0")

# Hacky Green Colors
ACCENT_COLOR = "#00FFAA"

header = ctk.CTkLabel(app, text="☢ AI CYBER-SECURITY AUDITOR", font=("Courier New", 30, "bold"), text_color=ACCENT_COLOR)
header.pack(pady=20)

sub_header = ctk.CTkLabel(app, text="MADE BY CHRIS", font=("Courier New", 12), text_color=ACCENT_COLOR)
sub_header.pack()

entry = ctk.CTkEntry(app, width=700, height=40, placeholder_text="ENTER TARGET URL (https://...)", 
                     fg_color="#0a0a0a", border_color=ACCENT_COLOR, text_color=ACCENT_COLOR)
entry.pack(pady=20)

btn_frame = ctk.CTkFrame(app, fg_color="transparent")
btn_frame.pack(pady=10)

ctk.CTkButton(btn_frame, text="RUN AUDIT", command=run_scan, fg_color="#111", border_width=1, 
              border_color=ACCENT_COLOR, text_color=ACCENT_COLOR, hover_color="#222").grid(row=0, column=0, padx=10)

ctk.CTkButton(btn_frame, text="VIEW DATA MAP", command=show_visuals, fg_color="#111", border_width=1, 
              border_color=ACCENT_COLOR, text_color=ACCENT_COLOR, hover_color="#222").grid(row=0, column=1, padx=10)

ctk.CTkButton(btn_frame, text="EXPORT PDF", command=lambda: generate_pdf(last_report), fg_color="#111", border_width=1, 
              border_color=ACCENT_COLOR, text_color=ACCENT_COLOR, hover_color="#222").grid(row=0, column=2, padx=10)

output = ctk.CTkTextbox(app, width=900, height=450, fg_color="#050505", border_color="#111", 
                        text_color=ACCENT_COLOR, font=("Courier New", 14))
output.pack(pady=20)

footer = ctk.CTkLabel(app, text="⚠ FOR AUTHORIZED AUDITING ONLY", text_color="red", font=("Courier New", 10))
footer.pack(side="bottom", pady=10)

app.mainloop()