"""PDF and CSV security reports."""
import csv
from io import BytesIO
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors


def build_csv(scan, chunks):
    output = BytesIO()
    text = __import__("io").TextIOWrapper(output, encoding="utf-8", newline="")
    writer = csv.DictWriter(text, fieldnames=[
        "chunk_id", "page_number", "category", "risk_score", "classification",
        "reason", "confidence", "original_text",
    ])
    writer.writeheader()
    for chunk in chunks:
        writer.writerow({
            "chunk_id": chunk["chunk_id"],
            "page_number": chunk["page_number"],
            "category": chunk["category"],
            "risk_score": chunk["risk_score"],
            "classification": chunk["classification"],
            "reason": chunk["reason"],
            "confidence": chunk["confidence"],
            "original_text": chunk["original_text"],
        })
    text.flush()
    return output.getvalue()


def build_pdf(scan, chunks):
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet()
    story = [Paragraph("Prompt Injection Shield - Security Report", styles["Title"]), Spacer(1, 12)]

    safe = sum(c["classification"] == "Safe" for c in chunks)
    suspicious = sum(c["classification"] == "Suspicious" for c in chunks)
    malicious = sum(c["classification"] == "Malicious" for c in chunks)
    quarantined = suspicious + malicious
    summary = [
        ["Uploaded PDF", scan["filename"]],
        ["Scan date", scan["scanned_at"]],
        ["Pages processed", str(scan["page_count"])],
        ["Chunks analyzed", str(scan["chunk_count"])],
        ["Safe chunks", str(safe)],
        ["Suspicious chunks", str(suspicious)],
        ["Malicious chunks", str(malicious)],
        ["Quarantined chunks", str(quarantined)],
    ]
    table = Table(summary, colWidths=[1.7 * inch, 4.7 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.whitesmoke),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story += [table, Spacer(1, 18), Paragraph("Detection Details", styles["Heading2"])]

    for chunk in chunks:
        if chunk["classification"] != "Safe":
            story += [
                Paragraph(
                    f"<b>{chunk['chunk_id']}</b> - Page {chunk['page_number']} - "
                    f"{chunk['classification']} - Risk {chunk['risk_score']}/100",
                    styles["Heading4"],
                ),
                Paragraph(f"Category: {chunk['category']}", styles["BodyText"]),
                Paragraph(f"Reason: {chunk['reason']}", styles["BodyText"]),
                Paragraph(chunk["original_text"][:1200].replace("&", "&amp;"), styles["BodyText"]),
                Spacer(1, 10),
            ]

    story += [
        Spacer(1, 12),
        Paragraph(
            "Final summary: Suspicious and malicious content was excluded from the protected document-agent context. "
            "Detection is heuristic and should be considered a confidence indicator, not a guarantee.",
            styles["BodyText"],
        )
    ]
    doc.build(story)
    return output.getvalue()
