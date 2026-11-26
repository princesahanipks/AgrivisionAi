"""
PDF report generator using ReportLab for Disease, Crop, and Soil records.
"""

from io import BytesIO
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_report_pdf(report_type: str, record: dict[str, Any], user_name: str) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "AgriTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#14532d"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "AgriSub",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#4b5563"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "AgriSection",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#166534"),
        spaceBefore=10,
        spaceAfter=6,
    )
    body_style = styles["Normal"]

    elements = [
        Paragraph("AgriVision AI — Agricultural Analysis Report", title_style),
        Paragraph(
            f"Report Type: <b>{report_type.title()}</b> &nbsp;|&nbsp; Farmer: <b>{user_name}</b> &nbsp;|&nbsp; Generated: {record.get('created_at', '')}",
            subtitle_style,
        ),
    ]

    if report_type == "disease":
        rows = [
            ["Field", "Value"],
            ["Detected Plant", str(record.get("plant_name", ""))],
            ["Predicted Condition", str(record.get("disease_name", ""))],
            ["Status", "Healthy" if record.get("is_healthy") else "Diseased"],
            ["Confidence", f"{float(record.get('confidence', 0)) * 100:.1f}%"],
            ["Uncertain Flag", "Yes (Low confidence)" if record.get("is_uncertain") else "No"],
            ["Image File", str(record.get("image_filename", ""))],
        ]
        elements.append(_styled_table(rows))
        elements.append(_bullet_section("Possible Symptoms", record.get("symptoms", []), section_style, body_style))
        elements.append(
            _bullet_section("Suggested Management Practices", record.get("management_practices", []), section_style, body_style)
        )
        elements.append(
            _bullet_section("Prevention Recommendations", record.get("prevention_tips", []), section_style, body_style)
        )
        elements.append(Spacer(1, 12))
        elements.append(
            Paragraph(
                "<i>Disclaimer: AI screening result only — not a laboratory-grade diagnosis. Consult a local agricultural extension officer before applying treatments.</i>",
                subtitle_style,
            )
        )

    elif report_type == "crop":
        rows = [
            ["Parameter", "Value"],
            ["Recommended Crop", str(record.get("recommended_crop", ""))],
            ["Model Confidence", f"{float(record.get('confidence', 0)) * 100:.1f}%"],
            ["Nitrogen (N)", f"{record.get('nitrogen')} kg/ha"],
            ["Phosphorus (P)", f"{record.get('phosphorus')} kg/ha"],
            ["Potassium (K)", f"{record.get('potassium')} kg/ha"],
            ["Soil pH", str(record.get("ph"))],
            ["Temperature", f"{record.get('temperature')} °C"],
            ["Humidity", f"{record.get('humidity')} %"],
            ["Rainfall", f"{record.get('rainfall')} mm"],
        ]
        elements.append(_styled_table(rows))
        elements.append(
            _bullet_section("Cultivation Guidance", record.get("cultivation_guidance", []), section_style, body_style)
        )

    elif report_type == "soil":
        rows = [
            ["Parameter", "Value"],
            ["Fertility Status", str(record.get("fertility_status", ""))],
            ["Fertility Score", f"{record.get('fertility_score')} / 100"],
            ["pH Interpretation", str(record.get("ph_interpretation", ""))],
            ["Nitrogen (N)", f"{record.get('nitrogen')} kg/ha"],
            ["Phosphorus (P)", f"{record.get('phosphorus')} kg/ha"],
            ["Potassium (K)", f"{record.get('potassium')} kg/ha"],
            ["Soil pH", str(record.get("ph"))],
            ["Moisture", f"{record.get('moisture')} %" if record.get("moisture") is not None else "Not provided"],
            ["Soil Type", str(record.get("soil_type") or "Not provided")],
            ["Analysis Method", str(record.get("analysis_method", "agronomic_rule_based"))],
        ]
        elements.append(_styled_table(rows))
        elements.append(_bullet_section("Identified Deficiencies", record.get("deficiencies", []) or ["None detected"], section_style, body_style))
        elements.append(_bullet_section("Suitable Crops", record.get("suitable_crops", []), section_style, body_style))
        elements.append(_bullet_section("Improvement Recommendations", record.get("recommendations", []), section_style, body_style))

    doc.build(elements)
    return buffer.getvalue()


def _styled_table(rows: list[list[str]]) -> Table:
    table = Table(rows, colWidths=[6 * cm, 11 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#166534")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1d5db")),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f9fafb")),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def _bullet_section(title: str, items: list[str], section_style: ParagraphStyle, body_style: ParagraphStyle) -> Table:
    content = [[Paragraph(title, section_style)]]
    for item in items:
        content.append([Paragraph(f"• {item}", body_style)])
    t = Table(content, colWidths=[17 * cm])
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t
