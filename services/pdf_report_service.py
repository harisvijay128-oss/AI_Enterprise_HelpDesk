"""PDF Report Generation Service for Phoenix Softech AI Enterprise Help Desk.

Generates publication-grade Executive System Reports & Performance PDF documents
using ReportLab with comprehensive metrics, deflection rates, queue workloads,
machine learning benchmarks, and ticket/chat lifecycle logs.
"""

import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
    HRFlowable
)
from reportlab.pdfgen import canvas


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and print 'Page X of Y' on all pages."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))

        # Running header on pages > 1
        if self._pageNumber > 1:
            self.drawString(
                36, 756,
                "Phoenix Softech · Resolvix Executive Performance Report"
            )
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.5)
            self.line(36, 750, 576, 750)

        # Running footer on all pages
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(36, 42, 576, 42)

        self.drawString(
            36, 30,
            "Confidential · Phoenix Softech AI Help Desk (Google Gemini RAG + LinearSVC)"
        )
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(576, 30, page_str)
        self.restoreState()


def generate_executive_pdf_report(data: dict) -> bytes:
    """
    Generate an executive PDF report and return raw PDF bytes.

    :param data: Dictionary containing all aggregated analytics, distributions,
                 recent tickets, recent chat sessions, and date filter metadata.
    :return: bytes of the generated PDF document.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=46,
        bottomMargin=50
    )

    base_styles = getSampleStyleSheet()

    # Custom Typography Styles
    style_header_company = ParagraphStyle(
        "HeaderCompany",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=12,
        textColor=colors.HexColor("#2563eb")
    )
    style_report_title = ParagraphStyle(
        "ReportTitle",
        parent=base_styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0f172a"),
        alignment=0
    )
    style_report_subtitle = ParagraphStyle(
        "ReportSubtitle",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#475569")
    )
    style_section_h1 = ParagraphStyle(
        "SectionH1",
        parent=base_styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#1e3a8a"),
        spaceAfter=6,
        keepWithNext=True
    )
    style_card_label = ParagraphStyle(
        "CardLabel",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#64748b")
    )
    style_card_value = ParagraphStyle(
        "CardValue",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=17,
        textColor=colors.HexColor("#0f172a")
    )
    style_card_sub = ParagraphStyle(
        "CardSub",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#059669")
    )
    style_th = ParagraphStyle(
        "TableHeader",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.white
    )
    style_td = ParagraphStyle(
        "TableCell",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#1e293b")
    )
    style_td_bold = ParagraphStyle(
        "TableCellBold",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#0f172a")
    )
    style_td_mono = ParagraphStyle(
        "TableCellMono",
        parent=base_styles["Normal"],
        fontName="Courier-Bold",
        fontSize=7,
        leading=9,
        textColor=colors.HexColor("#2563eb")
    )

    elements = []

    # -------------------------------------------------------------
    # 1. HEADER & REPORT METADATA
    # -------------------------------------------------------------
    date_filter = data.get("date_filter", {})
    gen_time_str = data.get("generated_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    manager_name = data.get("manager_name", "Phoenix Softech Manager (Admin)")

    header_table_data = [
        [
            Paragraph("<b>PHOENIX SOFTECH</b> &middot; ENTERPRISE IT HELPDESK PLATFORM", style_header_company),
            Paragraph(f"<b>Generated:</b> {gen_time_str}", style_report_subtitle)
        ],
        [
            Paragraph("Executive System Reports & Performance Audit", style_report_title),
            Paragraph(f"<b>Filter Window:</b> {date_filter.get('label', 'All Time')}<br/><b>Auditor:</b> {manager_name}", style_report_subtitle)
        ]
    ]

    header_table = Table(header_table_data, colWidths=[340, 200])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2563eb"), spaceAfter=12))

    # -------------------------------------------------------------
    # 2. EXECUTIVE KPI CARDS GRID (4 Key Pillars)
    # -------------------------------------------------------------
    summary = data.get("summary", {})
    total_chats = summary.get("total_chats", 0)
    deflection_rate = summary.get("deflection_rate", 0.0)
    resolved_by_ai = summary.get("resolved_by_ai", 0)
    escalated_to_ticket = summary.get("escalated_to_ticket", 0)
    total_tickets = summary.get("total_tickets", 0)
    resolved_tickets = summary.get("resolved_tickets", 0)
    avg_res_time = summary.get("avg_resolution_time_str", "N/A")
    avg_queue_conf = summary.get("avg_queue_conf", 0.0)

    kpi_card_1 = [
        Paragraph("TOTAL COMPLAINTS LOGGED", style_card_label),
        Paragraph(f"{total_chats:,}", style_card_value),
        Paragraph(f"Inquiries received via AI Portal", style_card_sub)
    ]
    kpi_card_2 = [
        Paragraph("AI SELF-SERVICE DEFLECTION", style_card_label),
        Paragraph(f"{deflection_rate:.1f}%", style_card_value),
        Paragraph(f"{resolved_by_ai} solved by Gemini / RAG", style_card_sub)
    ]
    kpi_card_3 = [
        Paragraph("TOTAL SUPPORT TICKETS", style_card_label),
        Paragraph(f"{total_tickets:,}", style_card_value),
        Paragraph(f"{resolved_tickets} resolved / closed", style_card_sub)
    ]
    kpi_card_4 = [
        Paragraph("MEAN TIME TO RESOLVE (MTTR)", style_card_label),
        Paragraph(f"{avg_res_time}", style_card_value),
        Paragraph(f"ML Confidence: {avg_queue_conf:.1f}%", style_card_sub)
    ]

    kpi_table = Table([[kpi_card_1, kpi_card_2, kpi_card_3, kpi_card_4]], colWidths=[135, 135, 135, 135])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), colors.HexColor("#f0f9ff")),
        ('BACKGROUND', (1, 0), (1, 0), colors.HexColor("#f0fdf4")),
        ('BACKGROUND', (2, 0), (2, 0), colors.HexColor("#eff6ff")),
        ('BACKGROUND', (3, 0), (3, 0), colors.HexColor("#fefce8")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(kpi_table)
    elements.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 3. WORKLOAD DISTRIBUTIONS (Queue & Priority)
    # -------------------------------------------------------------
    elements.append(Paragraph("1. Support Queues & Ticket Priority Distribution", style_section_h1))

    queue_dist = data.get("queue_distribution", [])
    prio_dist = data.get("priority_distribution", [])

    # Format side-by-side tables
    q_rows = [[Paragraph("Support Queue", style_th), Paragraph("Count", style_th), Paragraph("Share", style_th)]]
    for q in queue_dist:
        share = f"{(q['count'] / total_tickets * 100):.1f}%" if total_tickets > 0 else "0.0%"
        q_rows.append([
            Paragraph(str(q.get("queue_name") or "General"), style_td_bold),
            Paragraph(str(q.get("count", 0)), style_td),
            Paragraph(share, style_td)
        ])
    if len(q_rows) == 1:
        q_rows.append([Paragraph("No queue data", style_td), Paragraph("0", style_td), Paragraph("0%", style_td)])

    p_rows = [[Paragraph("Priority Level", style_th), Paragraph("Count", style_th), Paragraph("Share", style_th)]]
    for p in prio_dist:
        share = f"{(p['count'] / total_tickets * 100):.1f}%" if total_tickets > 0 else "0.0%"
        p_rows.append([
            Paragraph(str(p.get("priority_name") or "MEDIUM"), style_td_bold),
            Paragraph(str(p.get("count", 0)), style_td),
            Paragraph(share, style_td)
        ])
    if len(p_rows) == 1:
        p_rows.append([Paragraph("No priority data", style_td), Paragraph("0", style_td), Paragraph("0%", style_td)])

    t_q = Table(q_rows, colWidths=[150, 55, 55])
    t_q.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))

    t_p = Table(p_rows, colWidths=[150, 55, 55])
    t_p.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0369a1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))

    dist_container = Table([[t_q, t_p]], colWidths=[265, 275])
    dist_container.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(dist_container)
    elements.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 4. MACHINE LEARNING & AI PERFORMANCE AUDIT
    # -------------------------------------------------------------
    elements.append(Paragraph("2. AI Decision Pipeline & Machine Learning Performance", style_section_h1))
    ml_data = [
        [Paragraph("Pipeline Component", style_th), Paragraph("Architecture & Model", style_th), Paragraph("Accuracy / Metrics", style_th), Paragraph("Status", style_th)],
        [
            Paragraph("Conversational Troubleshooting", style_td_bold),
            Paragraph("Google Gemini 1.5 Flash + RAG Knowledge Vector Engine", style_td),
            Paragraph(f"{deflection_rate:.1f}% Deflection ({resolved_by_ai} resolved)", style_td),
            Paragraph("Online / Active", style_td)
        ],
        [
            Paragraph("Queue Auto-Routing", style_td_bold),
            Paragraph("LinearSVC (Calibrated Classifier, TF-IDF N-grams 1-2)", style_td),
            Paragraph(f"{avg_queue_conf:.1f}% Mean Inference Confidence", style_td),
            Paragraph("Calibrated", style_td)
        ],
        [
            Paragraph("Priority Prediction", style_td_bold),
            Paragraph("LinearSVC (Dual Multi-Class Urgency Classifier)", style_td),
            Paragraph(f"{summary.get('avg_prio_conf', 0.0):.1f}% Mean Priority Confidence", style_td),
            Paragraph("Calibrated", style_td)
        ],
        [
            Paragraph("Knowledge Base Retrieval", style_td_bold),
            Paragraph("Cosine Similarity Vector Matching across 8 IT Domains", style_td),
            Paragraph("14 Verified Articles Active", style_td),
            Paragraph("Indexed", style_td)
        ]
    ]
    ml_table = Table(ml_data, colWidths=[140, 190, 140, 70])
    ml_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#334155")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(ml_table)
    elements.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 5. RECENT SUPPORT TICKETS AUDIT LOG (Sample of recent records)
    # -------------------------------------------------------------
    recent_tickets = data.get("recent_tickets", [])
    if recent_tickets:
        elements.append(Paragraph(f"3. Recent Support Tickets Lifecycle Log ({len(recent_tickets)} records)", style_section_h1))
        t_headers = [
            Paragraph("Ticket #", style_th),
            Paragraph("Subject", style_th),
            Paragraph("Queue", style_th),
            Paragraph("Priority", style_th),
            Paragraph("Status", style_th),
            Paragraph("Technician", style_th),
            Paragraph("Duration", style_th)
        ]
        t_data_rows = [t_headers]
        for t in recent_tickets[:15]:
            dur = f"{t.get('duration_mins', 0)}m" if t.get('duration_mins') else "-"
            t_data_rows.append([
                Paragraph(str(t.get("ticket_number") or ""), style_td_mono),
                Paragraph(str(t.get("subject") or "")[:28], style_td),
                Paragraph(str(t.get("queue") or "General"), style_td),
                Paragraph(str(t.get("priority") or "MED"), style_td_bold),
                Paragraph(str(t.get("status") or "").replace("_", " "), style_td),
                Paragraph(str(t.get("technician_name") or "Unassigned")[:18], style_td),
                Paragraph(dur, style_td)
            ])
        t_log_table = Table(t_data_rows, colWidths=[70, 135, 75, 55, 70, 85, 50])
        t_log_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ('TOPPADDING', (0, 0), (-1, -1), 3.5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ]))
        elements.append(KeepTogether(t_log_table))
        elements.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 6. EMPLOYEE CHAT COMPLAINTS & DEFLECTION LOG
    # -------------------------------------------------------------
    recent_chats = data.get("recent_chats", [])
    if recent_chats:
        elements.append(Paragraph(f"4. Employee Chat Inquiries & Deflection Log ({len(recent_chats)} records)", style_section_h1))
        c_headers = [
            Paragraph("Session ID", style_th),
            Paragraph("Employee", style_th),
            Paragraph("Initial Complaint / Symptom", style_th),
            Paragraph("Outcome", style_th),
            Paragraph("Msgs", style_th)
        ]
        c_data_rows = [c_headers]
        for c in recent_chats[:12]:
            c_data_rows.append([
                Paragraph(str(c.get("session_id") or "")[:12], style_td_mono),
                Paragraph(str(c.get("employee_name") or "")[:18], style_td_bold),
                Paragraph(str(c.get("initial_complaint") or "")[:42], style_td),
                Paragraph(str(c.get("resolution_status") or "ACTIVE"), style_td),
                Paragraph(str(c.get("msg_count", 0)), style_td)
            ])
        c_log_table = Table(c_data_rows, colWidths=[70, 105, 230, 85, 50])
        c_log_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#065f46")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ('TOPPADDING', (0, 0), (-1, -1), 3.5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
        ]))
        elements.append(KeepTogether(c_log_table))

    # Build the document using the NumberedCanvas
    doc.build(elements, canvasmaker=NumberedCanvas)
    return buffer.getvalue()
