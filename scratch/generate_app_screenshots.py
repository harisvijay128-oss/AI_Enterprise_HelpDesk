import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

out_dir = Path("reports/screenshots")
out_dir.mkdir(parents=True, exist_ok=True)

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'

# -------------------------------------------------------------
# 1. Architecture Diagram
# -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 6), dpi=150)
fig.patch.set_facecolor('#f8fafc')
ax.set_facecolor('#f8fafc')
ax.axis('off')

# Title
ax.text(5, 9.3, "AI-Powered Enterprise Help Desk: Hybrid AI Architecture", 
        ha='center', va='center', fontsize=15, fontweight='bold', color='#00695c')
ax.text(5, 8.8, "Generative AI (Gemini) + RAG Knowledge Retrieval + Calibrated LinearSVC ML Classification", 
        ha='center', va='center', fontsize=10, color='#64748b')

def draw_box(x, y, w, h, title, subtitle, color, bg_color='#ffffff', text_color='#1e293b'):
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.15", 
                                  linewidth=1.5, edgecolor=color, facecolor=bg_color)
    ax.add_patch(rect)
    # top accent line
    accent = patches.Rectangle((x+0.05, y+h-0.08), w-0.1, 0.08, facecolor=color)
    ax.add_patch(accent)
    ax.text(x + w/2, y + h*0.62, title, ha='center', va='center', fontsize=10.5, fontweight='bold', color=text_color)
    ax.text(x + w/2, y + h*0.28, subtitle, ha='center', va='center', fontsize=8.5, color='#64748b', multialignment='center')

draw_box(0.5, 6.2, 2.5, 1.6, "1. Employee Portal", "Chatbot UI\nNatural Language Query", '#00897b')
draw_box(3.7, 6.2, 2.6, 1.6, "2. RAG Engine", "Knowledge Base\nTF-IDF Cosine Match", '#0284c7')
draw_box(6.9, 6.2, 2.6, 1.6, "3. Gemini Flash AI", "Grounded Response\nGuided Troubleshooting", '#7c3aed')

draw_box(0.5, 3.4, 2.5, 1.6, "4. Escalation Trigger", "Unresolved Problem\nStructured Extraction", '#ea580c')
draw_box(3.7, 3.4, 2.6, 1.6, "5. Scikit-Learn ML", "Word+Char LinearSVC\nQueue & Priority Pred.", '#0d9488')
draw_box(6.9, 3.4, 2.6, 1.6, "6. User Confirmation", "Calibrated Confidence\nHuman-in-the-Loop", '#e11d48')

draw_box(2.0, 0.8, 2.8, 1.6, "7. Smart Routing", "Workload-Aware\nTechnician Assignment", '#059669')
draw_box(5.5, 0.8, 2.8, 1.6, "8. Ticket Lifecycle", "PENDING ➔ ACCEPTED\nIN_PROGRESS ➔ RESOLVED", '#2563eb')

# Arrows
arrow_style = dict(facecolor='#64748b', edgecolor='#64748b', width=0.04, headwidth=0.2, headlength=0.15)
ax.annotate('', xy=(3.6, 7.0), xytext=(3.1, 7.0), arrowprops=arrow_style)
ax.annotate('', xy=(6.8, 7.0), xytext=(6.4, 7.0), arrowprops=arrow_style)
ax.annotate('', xy=(1.75, 5.1), xytext=(1.75, 6.1), arrowprops=arrow_style)
ax.annotate('', xy=(3.6, 4.2), xytext=(3.1, 4.2), arrowprops=arrow_style)
ax.annotate('', xy=(6.8, 4.2), xytext=(6.4, 4.2), arrowprops=arrow_style)
ax.annotate('', xy=(3.4, 2.5), xytext=(7.5, 3.3), arrowprops=arrow_style)
ax.annotate('', xy=(5.4, 1.6), xytext=(4.9, 1.6), arrowprops=arrow_style)

ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
plt.tight_layout()
plt.savefig(out_dir / "architecture_diagram.png", bbox_inches='tight')
plt.close()

# -------------------------------------------------------------
# 2. Employee Chatbot & RAG UI Mockup
# -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 6.2), dpi=150)
fig.patch.set_facecolor('#ffffff')
ax.set_facecolor('#f8fafc')
ax.axis('off')

# Window frame
frame = patches.FancyBboxPatch((0.2, 0.2), 9.6, 5.8, boxstyle="round,pad=0.05,rounding_size=0.1", 
                              linewidth=1.2, edgecolor='#cbd5e1', facecolor='#f8fafc')
ax.add_patch(frame)

# Header
header = patches.Rectangle((0.2, 5.2), 9.6, 0.8, facecolor='#00897b')
ax.add_patch(header)
ax.text(0.6, 5.6, "AI Enterprise Help Desk — Employee Chat Support", fontsize=12, fontweight='bold', color='#ffffff', va='center')
ax.text(8.8, 5.6, "🟢 Online (RAG + Gemini)", fontsize=9, color='#a7f3d0', va='center')

# Message 1 (User)
u_box = patches.FancyBboxPatch((3.5, 4.2), 6.0, 0.75, boxstyle="round,pad=0.08,rounding_size=0.1", facecolor='#00897b')
ax.add_patch(u_box)
ax.text(3.7, 4.58, "Employee (You):", fontsize=8.5, fontweight='bold', color='#ccfbf1')
ax.text(3.7, 4.35, "My laptop connects to Wi-Fi but shows 'No Internet Access' and intranet is blocked.", fontsize=8.5, color='#ffffff')

# Message 2 (Bot / RAG Grounded)
b_box = patches.FancyBboxPatch((0.5, 1.8), 7.5, 2.1, boxstyle="round,pad=0.08,rounding_size=0.1", facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1)
ax.add_patch(b_box)
ax.text(0.7, 3.65, "AI Support Assistant (Grounded via RAG Knowledge Base):", fontsize=9, fontweight='bold', color='#00695c')
rag_text = (
    "Based on Corporate Network Troubleshooting Article #NW-104:\n"
    "1. Restart Network Adapter: Toggle Wi-Fi off, wait 10s, then reconnect.\n"
    "2. Flush DNS Cache: Open CMD as Admin and execute 'ipconfig /flushdns'.\n"
    "3. DHCP Lease: Run 'ipconfig /renew' to obtain a valid enterprise IP.\n"
    "Did this solve your problem, or would you like to escalate to a technician?"
)
ax.text(0.7, 2.5, rag_text, fontsize=8.2, color='#334155', linespacing=1.4)

# Action Buttons
btn_solved = patches.FancyBboxPatch((0.5, 1.1), 2.8, 0.5, boxstyle="round,pad=0.05,rounding_size=0.08", facecolor='#059669')
ax.add_patch(btn_solved)
ax.text(1.9, 1.35, "✔ Yes, Problem Solved", color='#ffffff', fontsize=8.5, fontweight='bold', ha='center', va='center')

btn_escalate = patches.FancyBboxPatch((3.5, 1.1), 3.2, 0.5, boxstyle="round,pad=0.05,rounding_size=0.08", facecolor='#ea580c')
ax.add_patch(btn_escalate)
ax.text(5.1, 1.35, "⚠ No, Escalate to Technician", color='#ffffff', fontsize=8.5, fontweight='bold', ha='center', va='center')

# Input bar
input_bar = patches.FancyBboxPatch((0.5, 0.4), 8.8, 0.5, boxstyle="round,pad=0.05,rounding_size=0.08", facecolor='#ffffff', edgecolor='#cbd5e1')
ax.add_patch(input_bar)
ax.text(0.8, 0.65, "Type your issue or follow-up question here...", color='#94a3b8', fontsize=8.5, va='center')

ax.set_xlim(0, 10)
ax.set_ylim(0, 6.2)
plt.tight_layout()
plt.savefig(out_dir / "employee_chatbot_ui.png", bbox_inches='tight')
plt.close()

# -------------------------------------------------------------
# 3. ML Prediction Modal UI Mockup
# -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 6.2), dpi=150)
fig.patch.set_facecolor('#ffffff')
ax.set_facecolor('#f1f5f9')
ax.axis('off')

# Modal container
modal = patches.FancyBboxPatch((1.2, 0.5), 7.6, 5.2, boxstyle="round,pad=0.1,rounding_size=0.15", 
                               facecolor='#ffffff', edgecolor='#00897b', linewidth=2)
ax.add_patch(modal)

# Modal Header
m_head = patches.Rectangle((1.2, 5.0), 7.6, 0.7, facecolor='#00897b')
ax.add_patch(m_head)
ax.text(5.0, 5.35, "🤖 AI Ticket Escalation & Prediction Review", fontsize=12, fontweight='bold', color='#ffffff', ha='center', va='center')

# Details
ax.text(1.6, 4.5, "Summary Extracted by NLP:", fontsize=9.5, fontweight='bold', color='#1e293b')
ax.text(1.6, 4.15, "Subject: Wi-Fi Connected but No Internet Access / Intranet Blocked", fontsize=8.8, color='#475569')

# Predicted Queue Card
q_card = patches.FancyBboxPatch((1.6, 2.7), 3.2, 1.2, boxstyle="round,pad=0.08,rounding_size=0.1", facecolor='#f0fdf4', edgecolor='#16a34a', linewidth=1.5)
ax.add_patch(q_card)
ax.text(3.2, 3.65, "Predicted Support Queue", fontsize=8.5, fontweight='bold', color='#15803d', ha='center')
ax.text(3.2, 3.3, "IT Support", fontsize=13, fontweight='bold', color='#166534', ha='center')
ax.text(3.2, 2.95, "Confidence: 87.4% (Softmax LinearSVC)", fontsize=7.8, color='#14532d', ha='center')

# Predicted Priority Card
p_card = patches.FancyBboxPatch((5.2, 2.7), 3.2, 1.2, boxstyle="round,pad=0.08,rounding_size=0.1", facecolor='#fff7ed', edgecolor='#ea580c', linewidth=1.5)
ax.add_patch(p_card)
ax.text(6.8, 3.65, "Predicted Ticket Priority", fontsize=8.5, fontweight='bold', color='#c2410c', ha='center')
ax.text(6.8, 3.3, "HIGH", fontsize=13, fontweight='bold', color='#9a3412', ha='center')
ax.text(6.8, 2.95, "Confidence: 91.2% (Calibrated)", fontsize=7.8, color='#7c2d12', ha='center')

# Human in the loop notice
ax.text(5.0, 2.2, "ℹ Human-in-the-Loop: You can adjust the Queue and Priority above before submission.", 
        fontsize=8.2, color='#64748b', ha='center')

# Confirm button
btn_confirm = patches.FancyBboxPatch((2.2, 1.1), 5.6, 0.6, boxstyle="round,pad=0.05,rounding_size=0.1", facecolor='#00897b')
ax.add_patch(btn_confirm)
ax.text(5.0, 1.4, "Confirm & Generate Ticket (Auto-Route)", color='#ffffff', fontsize=10, fontweight='bold', ha='center', va='center')

ax.set_xlim(0, 10)
ax.set_ylim(0, 6.2)
plt.tight_layout()
plt.savefig(out_dir / "ml_prediction_modal_ui.png", bbox_inches='tight')
plt.close()

# -------------------------------------------------------------
# 4. Technician Dashboard UI Mockup
# -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 6.2), dpi=150)
fig.patch.set_facecolor('#ffffff')
ax.set_facecolor('#f8fafc')
ax.axis('off')

# Frame & Nav
nav = patches.Rectangle((0.2, 5.2), 9.6, 0.8, facecolor='#1e293b')
ax.add_patch(nav)
ax.text(0.6, 5.6, "Technician Workspace — Assigned Queue: IT Support", fontsize=11, fontweight='bold', color='#ffffff', va='center')
ax.text(8.8, 5.6, "Technician1 (Active)", fontsize=9, color='#38bdf8', va='center')

# Stats cards
def draw_stat(x, y, w, h, num, label, col):
    b = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.08", facecolor='#ffffff', edgecolor='#e2e8f0')
    ax.add_patch(b)
    ax.text(x+w/2, y+h*0.62, num, fontsize=14, fontweight='bold', color=col, ha='center', va='center')
    ax.text(x+w/2, y+h*0.25, label, fontsize=8, color='#64748b', ha='center', va='center')

draw_stat(0.5, 4.1, 2.0, 0.9, "1", "Pending Tickets", '#ea580c')
draw_stat(2.8, 4.1, 2.0, 0.9, "2", "In Progress", '#0284c7')
draw_stat(5.1, 4.1, 2.0, 0.9, "14", "Resolved Today", '#059669')
draw_stat(7.4, 4.1, 2.0, 0.9, "18 min", "Avg Resolution Time", '#7c3aed')

# Ticket Row 1
t1 = patches.FancyBboxPatch((0.5, 2.2), 9.0, 1.6, boxstyle="round,pad=0.08,rounding_size=0.1", facecolor='#ffffff', edgecolor='#cbd5e1')
ax.add_patch(t1)
ax.text(0.8, 3.45, "TKT-849201 — Wi-Fi Connected but No Internet Access", fontsize=10, fontweight='bold', color='#0f172a')
badge_high = patches.FancyBboxPatch((7.8, 3.3), 1.4, 0.35, boxstyle="round,pad=0.03,rounding_size=0.05", facecolor='#fee2e2')
ax.add_patch(badge_high)
ax.text(8.5, 3.47, "HIGH PRIORITY", fontsize=7, fontweight='bold', color='#dc2626', ha='center', va='center')

ax.text(0.8, 3.05, "Assigned to: Technician1 | Requester: Employee1 (IT Dept) | Status: PENDING", fontsize=8, color='#475569')
ax.text(0.8, 2.65, "AI Summary: Employee unable to renew DHCP lease. Troubleshooting steps tried.", fontsize=8, color='#64748b')

# Lifecycle Buttons
b_acc = patches.FancyBboxPatch((5.8, 2.35), 1.4, 0.45, boxstyle="round,pad=0.04,rounding_size=0.06", facecolor='#0284c7')
ax.add_patch(b_acc)
ax.text(6.5, 2.57, "Accept Ticket", color='#ffffff', fontsize=7.5, fontweight='bold', ha='center', va='center')

b_res = patches.FancyBboxPatch((7.5, 2.35), 1.7, 0.45, boxstyle="round,pad=0.04,rounding_size=0.06", facecolor='#059669')
ax.add_patch(b_res)
ax.text(8.35, 2.57, "Mark In Progress", color='#ffffff', fontsize=7.5, fontweight='bold', ha='center', va='center')

# Ticket Row 2
t2 = patches.FancyBboxPatch((0.5, 0.4), 9.0, 1.5, boxstyle="round,pad=0.08,rounding_size=0.1", facecolor='#ffffff', edgecolor='#cbd5e1')
ax.add_patch(t2)
ax.text(0.8, 1.55, "TKT-849188 — Network Printer Paper Jam & Driver Offline", fontsize=10, fontweight='bold', color='#0f172a')
ax.text(0.8, 1.15, "Assigned to: Technician1 | Status: IN_PROGRESS | Priority: MEDIUM", fontsize=8, color='#475569')
ax.text(0.8, 0.75, "Resolution Note: Replaced feed roller and cleared spooler.", fontsize=8, color='#64748b')

b_done = patches.FancyBboxPatch((7.5, 0.6), 1.7, 0.45, boxstyle="round,pad=0.04,rounding_size=0.06", facecolor='#059669')
ax.add_patch(b_done)
ax.text(8.35, 0.82, "Mark Resolved", color='#ffffff', fontsize=7.5, fontweight='bold', ha='center', va='center')

ax.set_xlim(0, 10)
ax.set_ylim(0, 6.2)
plt.tight_layout()
plt.savefig(out_dir / "technician_dashboard_ui.png", bbox_inches='tight')
plt.close()

# -------------------------------------------------------------
# 5. Admin Analytics Dashboard UI Mockup
# -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 6.2), dpi=150)
fig.patch.set_facecolor('#ffffff')
ax.set_facecolor('#f8fafc')
ax.axis('off')

# Nav
nav = patches.Rectangle((0.2, 5.2), 9.6, 0.8, facecolor='#0f172a')
ax.add_patch(nav)
ax.text(0.6, 5.6, "Enterprise Help Desk Administration — Analytics & Intelligence", fontsize=11, fontweight='bold', color='#ffffff', va='center')
ax.text(8.8, 5.6, "System Admin", fontsize=9, color='#38bdf8', va='center')

# Stat meters
draw_stat(0.5, 4.1, 2.0, 0.9, "1,248", "Total Tickets", '#0f172a')
draw_stat(2.8, 4.1, 2.0, 0.9, "74.2%", "AI Deflection Rate", '#059669')
draw_stat(5.1, 4.1, 2.0, 0.9, "68.1%", "ML Model Accuracy", '#0284c7')
draw_stat(7.4, 4.1, 2.0, 0.9, "14.5 min", "MTTR (Mean Time)", '#7c3aed')

# Chart 1: Queue Distribution (Bar chart preview)
c1 = patches.FancyBboxPatch((0.5, 0.5), 4.3, 3.3, boxstyle="round,pad=0.08,rounding_size=0.1", facecolor='#ffffff', edgecolor='#cbd5e1')
ax.add_patch(c1)
ax.text(0.8, 3.45, "Tickets by Support Queue", fontsize=9.5, fontweight='bold', color='#1e293b')

queues = ['IT Supp.', 'Tech Supp.', 'Product', 'Billing', 'Customer']
counts = [35, 28, 18, 12, 7]
y_pos = [2.8, 2.3, 1.8, 1.3, 0.8]
for q, c, yp in zip(queues, counts, y_pos):
    ax.text(0.8, yp+0.1, q, fontsize=8, color='#475569')
    bar_w = (c / 35.0) * 2.2
    b = patches.Rectangle((2.2, yp), bar_w, 0.22, facecolor='#00897b')
    ax.add_patch(b)
    ax.text(2.3 + bar_w, yp+0.05, f"{c}%", fontsize=7.5, color='#0f172a', va='center')

# Chart 2: Resolution Status Donut Mockup
c2 = patches.FancyBboxPatch((5.2, 0.5), 4.3, 3.3, boxstyle="round,pad=0.08,rounding_size=0.1", facecolor='#ffffff', edgecolor='#cbd5e1')
ax.add_patch(c2)
ax.text(5.5, 3.45, "Ticket Resolution Health", fontsize=9.5, fontweight='bold', color='#1e293b')

circle_outer = patches.Circle((7.35, 2.0), 1.0, facecolor='#059669')
ax.add_patch(circle_outer)
wedge = patches.Wedge((7.35, 2.0), 1.0, 0, 75, facecolor='#0284c7')
ax.add_patch(wedge)
wedge2 = patches.Wedge((7.35, 2.0), 1.0, 75, 110, facecolor='#ea580c')
ax.add_patch(wedge2)
circle_inner = patches.Circle((7.35, 2.0), 0.6, facecolor='#ffffff')
ax.add_patch(circle_inner)
ax.text(7.35, 2.0, "94.8%\nResolved", fontsize=8.5, fontweight='bold', color='#059669', ha='center', va='center')

ax.text(5.5, 0.8, "🟢 Resolved: 72%  🔵 In Progress: 20%  🟠 Pending: 8%", fontsize=7.5, color='#475569')

ax.set_xlim(0, 10)
ax.set_ylim(0, 6.2)
plt.tight_layout()
plt.savefig(out_dir / "admin_analytics_ui.png", bbox_inches='tight')
plt.close()

print("All mockup screenshots generated successfully in reports/screenshots!")
