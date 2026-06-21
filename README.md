# ☢ AI Cyber-Security Auditor v2.0

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Educational-orange)

AI Cyber-Security Auditor is a Python-based, GUI-driven reconnaissance and vulnerability scanning tool. It leverages basic machine learning (Random Forest) to calculate risk ratings based on discovered security vectors. 

**⚠ DISCLAIMER: This tool was developed for educational purposes and authorized auditing only. Do not scan targets without explicit permission.**

## 🚀 Features

* **Machine Learning Risk Prediction:** Uses `scikit-learn` to evaluate security features and predict a risk rating (LOW, MEDIUM, HIGH).
* **Vulnerability Checks:**
    * Detects missing security headers (CSP, HSTS, X-Frame-Options, X-Content-Type-Options).
    * Basic reflection checking for Cross-Site Scripting (XSS).
    * Scraping for SQL injection error leakage.
* **Deep-Dive Reconnaissance:**
    * Subdomain enumeration.
    * Admin panel path discovery.
    * Simple port scanning (FTP, SSH, HTTP, HTTPS, MySQL).
    * Sensitive file exposure checks (`.env`, `.git/config`, `phpinfo.php`, etc.).
    * DNS mapping and Clickjacking vulnerability checks.
* **Reporting & Logging:**
    * Generates shareable PDF reports using `reportlab`.
    * Maintains a local `scan_history.log` for audit trails.
* **Hacker-Aesthetic UI:** Built with `customtkinter` for a dark-mode, terminal-style interface.

## 🛠 Prerequisites

Ensure you have Python installed, then install the required dependencies:

```bash
pip install requests beautifulsoup4 customtkinter matplotlib scikit-learn reportlab
