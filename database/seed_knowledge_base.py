"""Seed Knowledge Base table with enterprise IT troubleshooting procedures.

Populates MySQL `knowledge_base` table and syncs `rag/knowledge_base/knowledge_base.json`.
"""

import os
import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from flask import Flask
from config import Config
from database.database import mysql

app = Flask(__name__)
app.config.from_object(Config)
mysql.init_app(app)

ARTICLES = [
    {
        "id": "KB-NET-001",
        "title": "Wi-Fi and Local Network Connectivity Troubleshooting",
        "category": "Network",
        "keywords": ["wifi", "wi-fi", "internet", "network", "offline", "adapter", "dns", "ip address"],
        "symptoms": "Device connects to Wi-Fi but displays 'No Internet Access' or disconnects intermittently.",
        "resolution_steps": [
            "1. Verify Wi-Fi adapter is enabled: Press Win + X, select Network Connections, and ensure Wi-Fi adapter is Enabled.",
            "2. Flush DNS cache: Open Command Prompt as administrator and run: 'ipconfig /flushdns' followed by 'ipconfig /renew'.",
            "3. Disconnect from the office Wi-Fi network ('Enterprise-Secure'), forget the network, and reconnect with your domain credentials.",
            "4. Restart the network adapter: In Network Connections, right-click Wi-Fi -> Disable, wait 10 seconds, then Enable.",
            "5. If still unresolved, connect an Ethernet cable to verify if the issue is wireless-specific."
        ]
    },
    {
        "id": "KB-VPN-002",
        "title": "Enterprise VPN Connection and Authentication Failure",
        "category": "Network & Security",
        "keywords": ["vpn", "anyconnect", "globalprotect", "remote access", "tunnel", "mfa", "authenticator"],
        "symptoms": "VPN client fails to connect, times out, or reports 'Login failed / Certificate error'.",
        "resolution_steps": [
            "1. Check your primary internet connection by browsing to a public site like google.com.",
            "2. Ensure your domain password has not expired. If expired, reset it via the employee self-service portal.",
            "3. Verify Multi-Factor Authentication (MFA): Approve the notification prompt on your corporate Authenticator app within 60 seconds.",
            "4. Disconnect from personal hot-spots or captive portals (e.g., hotel/café Wi-Fi) that block port 443/IPsec.",
            "5. Restart the VPN client service or reboot your workstation."
        ]
    },
    {
        "id": "KB-PRT-003",
        "title": "Office Printer Connection and Print Queue Stalls",
        "category": "Hardware & Peripherals",
        "keywords": ["printer", "print", "spooler", "paper jam", "macbook", "driver", "laserjet"],
        "symptoms": "Documents remain stuck in print queue, printer shows offline, or error light is blinking.",
        "resolution_steps": [
            "1. Ensure you are connected to the corporate LAN or office Wi-Fi (guest Wi-Fi does not have printer access).",
            "2. Clear and restart the Windows Print Spooler: Open Services (services.msc), locate 'Print Spooler', click Restart.",
            "3. For Mac users: Navigate to System Settings -> Printers & Scanners, remove the printer (-), click (+) and re-add via AirPrint/IP.",
            "4. Check the physical printer status screen for paper jams, low toner, or error codes.",
            "5. Try printing from a different application (e.g. print a PDF test page) to rule out app-specific bugs."
        ]
    },
    {
        "id": "KB-O365-004",
        "title": "Microsoft 365, Outlook, and Office Apps Launch Issues",
        "category": "Software & Applications",
        "keywords": ["outlook", "excel", "word", "office", "license", "activation", "crash", "teams"],
        "symptoms": "Office applications fail to start, crash upon opening, or prompt 'Unlicensed Product'.",
        "resolution_steps": [
            "1. Sign out and sign back in: In any Office app, go to File -> Account -> Sign Out, then sign back in with your company email.",
            "2. Start in Safe Mode: Press Win + R, type 'outlook.exe /safe' or 'excel.exe /safe' and press Enter to check for faulty add-ins.",
            "3. Run Office Quick Repair: Open Settings -> Apps -> Installed Apps -> Microsoft 365 -> Modify -> select 'Quick Repair'.",
            "4. Check for Windows & Office updates: In Settings -> Windows Update, check for and install pending security updates.",
            "5. Restart your computer after applying updates."
        ]
    },
    {
        "id": "KB-SEC-005",
        "title": "Active Directory Account Lockout and Password Reset",
        "category": "Security & Access",
        "keywords": ["password", "lockout", "account locked", "login", "reset", "credentials", "active directory"],
        "symptoms": "User gets 'The referenced account is currently locked out and may not be logged on to.'",
        "resolution_steps": [
            "1. Wait 15 minutes: Standard enterprise policy automatically unlocks accounts after a 15-minute cool-down period.",
            "2. Disconnect secondary devices: Check mobile phones or tablets that might have saved an old expired password and are hammering login attempts.",
            "3. Use the self-service password portal (SSPR) if enrolled to verify your identity via SMS/Authenticator and unlock.",
            "4. Once unlocked, press Ctrl + Alt + Delete on your workstation to update to a compliant password (minimum 8 characters, uppercase, lowercase, numbers, symbol)."
        ]
    },
    {
        "id": "KB-HW-006",
        "title": "External Monitor, Projector, and Docking Station Detection",
        "category": "Hardware",
        "keywords": ["monitor", "display", "screen", "hdmi", "dock", "docking station", "projector", "usb-c"],
        "symptoms": "External screen displays 'No Signal' or docking station USB ports/monitors stop responding.",
        "resolution_steps": [
            "1. Power-cycle the docking station: Unplug the dock power adapter from the wall, wait 30 seconds, and plug it back in.",
            "2. Reconnect display cables: Unplug and firmly reseat the HDMI/DisplayPort/USB-C cables at both the monitor and computer.",
            "3. Toggle display output mode: Press Win + P and select 'Duplicate' or 'Extend'.",
            "4. Restart graphic drivers: Press Win + Ctrl + Shift + B to restart Windows graphics subsystem (screen will flicker briefly).",
            "5. Check monitor input source: Press the physical menu button on the monitor and ensure the correct input (HDMI 1, DP, USB-C) is selected."
        ]
    },
    {
        "id": "KB-AV-007",
        "title": "Microphone, Camera, and Audio in Microsoft Teams or Zoom",
        "category": "Audio & Video",
        "keywords": ["microphone", "mic", "camera", "webcam", "audio", "teams", "zoom", "sound", "headset"],
        "symptoms": "Colleagues cannot hear you, microphone is muted at system level, or camera is black.",
        "resolution_steps": [
            "1. Check physical privacy shutter on laptop webcam (ensure the slider is open).",
            "2. In Windows Settings -> Privacy & Security -> Camera / Microphone, ensure 'Let apps access your microphone/camera' is ON.",
            "3. In Teams/Zoom: Go to Settings -> Devices, confirm the correct Audio device and Camera are selected in the dropdown.",
            "4. If using a Bluetooth headset, disconnect and reconnect, or use a USB dongle for stable connection.",
            "5. Test using the Windows 'Voice Recorder' and 'Camera' built-in apps to verify if hardware is recognized."
        ]
    },
    {
        "id": "KB-WEB-008",
        "title": "Web Portal, SaaS Dashboard, and Browser Slowdown",
        "category": "Web Applications",
        "keywords": ["browser", "chrome", "edge", "slow", "cache", "cookies", "dashboard", "blank page"],
        "symptoms": "Enterprise web applications load blank pages, fail to authenticate, or have extreme latency.",
        "resolution_steps": [
            "1. Open the portal in an Incognito / InPrivate window (Ctrl + Shift + N) to test without cached state.",
            "2. Clear browser cache and cookies: Press Ctrl + Shift + Delete, select 'Cached images and files' and 'Cookies', click Clear data.",
            "3. Disable conflicting browser extensions, especially third-party ad-blockers on enterprise tools.",
            "4. Hard refresh the page: Press Ctrl + F5 (or Cmd + Shift + R on macOS).",
            "5. Try an alternate enterprise-approved browser (Edge / Chrome) to isolate browser-specific issues."
        ]
    },
    {
        "id": "KB-SEC-009",
        "title": "BitLocker Recovery Key Prompt and Disk Encryption Lock",
        "category": "Security & Access",
        "keywords": ["bitlocker", "encryption", "recovery key", "blue screen", "tpm", "startup", "bios"],
        "symptoms": "Workstation boots directly into blue BitLocker screen prompting for a 48-digit numerical recovery key.",
        "resolution_steps": [
            "1. Ensure no external USB drives, docking stations, or smartphones are plugged into USB ports during boot.",
            "2. Retrieve your BitLocker Recovery Key from the Microsoft Azure portal (https://myaccount.microsoft.com -> Devices -> View BitLocker Keys).",
            "3. If accessing via personal mobile, sign in with your enterprise corporate email credentials.",
            "4. Enter the 48-digit numeric recovery key and press Enter.",
            "5. If BitLocker prompts on every reboot, escalate a ticket to IT to suspend and re-seal the TPM platform PCR registers."
        ]
    },
    {
        "id": "KB-SYS-010",
        "title": "High CPU Utilization, System Freezing, and Overheating Fans",
        "category": "System Performance",
        "keywords": ["slow", "lag", "cpu", "fan", "heat", "freeze", "crash", "task manager", "memory"],
        "symptoms": "Laptop fan runs loudly at maximum speed, system UI stutters, or thermal throttling occurs.",
        "resolution_steps": [
            "1. Open Task Manager: Press Ctrl + Shift + Esc, click 'CPU' or 'Memory' column header to sort by highest resource consumers.",
            "2. Close heavy background tabs or stuck tasks by selecting the process and clicking 'End Task'.",
            "3. Ensure the laptop air intake vents and exhaust grills are elevated from flat surfaces or lap mats to maintain airflow.",
            "4. Perform a clean reboot: Go to Start -> Power -> Restart (do not just close laptop lid).",
            "5. Run Windows Memory Diagnostic: Press Win + R, type 'mdsched.exe' and choose 'Restart now and check for problems'."
        ]
    },
    {
        "id": "KB-SW-011",
        "title": "Corporate Software Portal and Administrative Elevation Requests",
        "category": "Software & Applications",
        "keywords": ["install", "software", "admin rights", "administrator", "uac", "permission", "portal"],
        "symptoms": "User prompted for Administrator credentials when attempting to install approved company software.",
        "resolution_steps": [
            "1. Search for 'Company Portal' or 'Software Center' in the Windows Start Menu.",
            "2. Browse the curated catalog of enterprise applications (VS Code, Chrome, Zoom, Git, PowerBI, etc.) that install without admin rights.",
            "3. For unlisted developer tools or specialized software, click 'Escalate to Ticket' below.",
            "4. Include vendor name, installer download URL, and business justification for IT Security approval.",
            "5. IT will remotely deploy the signed MSI package to your endpoint via Intune."
        ]
    },
    {
        "id": "KB-DEV-012",
        "title": "Bluetooth Headset, Mouse, and Keyboard Syncing Failures",
        "category": "Hardware & Peripherals",
        "keywords": ["bluetooth", "mouse", "keyboard", "dongle", "pairing", "wireless", "disconnect"],
        "symptoms": "Wireless mouse/keyboard stutters, disconnects, or headset fails to pair via Bluetooth.",
        "resolution_steps": [
            "1. Toggle Bluetooth off and on: In Windows Action Center (Win + A), turn Bluetooth off, wait 5 seconds, turn back on.",
            "2. Check battery level or plug peripheral into USB charging cable.",
            "3. Remove and re-pair: Go to Settings -> Bluetooth & devices -> Devices, find your device, click Remove, then 'Add device'.",
            "4. If using a dedicated 2.4GHz USB receiver dongle, move it away from high-traffic USB 3.0 ports to avoid signal interference.",
            "5. Restart Bluetooth Support Service: Win + R -> services.msc -> 'Bluetooth Support Service' -> Restart."
        ]
    },
    {
        "id": "KB-SEC-013",
        "title": "Suspicious Email, Phishing Alerts, and Spam Reporting",
        "category": "Security & Compliance",
        "keywords": ["phishing", "spam", "scam", "suspicious email", "hacked", "spoof", "security"],
        "symptoms": "Received unexpected email asking for credentials, urgent wire transfers, or gift card purchases.",
        "resolution_steps": [
            "1. DO NOT click any links, open attachments, or reply to the sender.",
            "2. Inspect the sender address: Check if the domain is slightly misspelled (e.g. '@c0mpany.com' instead of '@company.com').",
            "3. Report via Outlook PhishAlarm: Click the 'Report Phishing' / 'Report Message' icon in the Outlook Ribbon toolbar.",
            "4. If you already entered credentials or clicked a link, IMMEDIATELY change your domain password and contact IT Security.",
            "5. Forward message as attachment to security-incident@company.com if required."
        ]
    },
    {
        "id": "KB-ERP-014",
        "title": "SAP, Oracle, and Internal ERP Session Timeout and Access Errors",
        "category": "Enterprise Applications",
        "keywords": ["sap", "oracle", "erp", "session timeout", "transaction", "permission", "gui"],
        "symptoms": "ERP GUI reports 'Session terminated', 'RFC connection failed', or 'Authorization check failed'.",
        "resolution_steps": [
            "1. Confirm corporate VPN connection is active with full tunnel if connecting from home.",
            "2. Close stuck sessions: In SAP GUI / Oracle Portal, completely close all client windows and relaunch.",
            "3. Clear local SAP GUI / Java cache: Open Control Panel -> Java -> General -> Settings -> Delete Temporary Files.",
            "4. Verify security role permissions: If receiving 'Authorization check failed (SU53)', take a screenshot of transaction code /nSU53.",
            "5. Escalate to the ERP Support team with your user ID and transaction code screenshot."
        ]
    }
]


def seed_database():
    """Create table if needed and insert/update all knowledge base articles."""
    with app.app_context():
        cursor = mysql.connection.cursor()
        
        # Ensure table exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kb_code VARCHAR(50) NOT NULL UNIQUE,
                title VARCHAR(255) NOT NULL,
                category VARCHAR(100) NOT NULL,
                keywords VARCHAR(500) DEFAULT NULL,
                symptoms TEXT DEFAULT NULL,
                resolution_steps JSON NOT NULL,
                views_count INT DEFAULT 0,
                helpful_count INT DEFAULT 0,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_kb_category (category),
                INDEX idx_kb_active (is_active),
                INDEX idx_kb_code (kb_code)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """)

        # Insert or update each article
        inserted = 0
        updated = 0
        for art in ARTICLES:
            kb_code = art["id"]
            title = art["title"]
            category = art["category"]
            keywords = ", ".join(art["keywords"]) if isinstance(art["keywords"], list) else art["keywords"]
            symptoms = art.get("symptoms", "")
            steps_json = json.dumps(art["resolution_steps"])

            cursor.execute("""
                INSERT INTO knowledge_base (kb_code, title, category, keywords, symptoms, resolution_steps, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, TRUE)
                ON DUPLICATE KEY UPDATE
                    title = VALUES(title),
                    category = VALUES(category),
                    keywords = VALUES(keywords),
                    symptoms = VALUES(symptoms),
                    resolution_steps = VALUES(resolution_steps),
                    is_active = TRUE
            """, (kb_code, title, category, keywords, symptoms, steps_json))

            if cursor.rowcount == 1:
                inserted += 1
            else:
                updated += 1

        mysql.connection.commit()
        cursor.close()
        print(f"[OK] Seeded {len(ARTICLES)} knowledge base articles into MySQL (Inserted: {inserted}, Updated: {updated}).")

        # Sync JSON fallback file
        json_path = PROJECT_ROOT / "rag" / "knowledge_base" / "knowledge_base.json"
        json_path.parent.mkdir(parents=True, exist_ok=True)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(ARTICLES, f, indent=2)
        print(f"[OK] Synced {len(ARTICLES)} articles to JSON fallback: {json_path}")


if __name__ == "__main__":
    seed_database()
