import os
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


# Optional font registration for a more polished invoice
try:
    pdfmetrics.registerFont(TTFont("DejaVuSans", "C:/Windows/Fonts/arial.ttf"))
except Exception:
    try:
        pdfmetrics.registerFont(TTFont("DejaVuSans", "DejaVuSans.ttf"))
    except Exception:
        pdfmetrics.registerFont(TTFont("DejaVuSans", "DejaVuSans.ttf"))


def number_to_words(number: int) -> str:
    units = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]

    def two_digit_words(n: int) -> str:
        if n < 20:
            return units[n]
        return tens[n // 10] + (" " + units[n % 10] if n % 10 else "")

    def three_digit_words(n: int) -> str:
        if n < 100:
            return two_digit_words(n)
        hundred = n // 100
        rest = n % 100
        return units[hundred] + " Hundred" + (" " + two_digit_words(rest) if rest else "")

    if number == 0:
        return "Zero"

    parts = []
    crore = number // 10000000
    number %= 10000000
    if crore:
        parts.append(f"{number_to_words(crore)} Crore")

    lakh = number // 100000
    number %= 100000
    if lakh:
        parts.append(f"{number_to_words(lakh)} Lakh")

    thousand = number // 1000
    number %= 1000
    if thousand:
        parts.append(f"{number_to_words(thousand)} Thousand")

    if number:
        parts.append(three_digit_words(number))

    return " ".join(parts).strip()


def amount_to_words(amount: float) -> str:
    rupees = int(amount)
    paise = int(round((amount - rupees) * 100))
    words = number_to_words(rupees) + " Rupees"
    if paise:
        words += " and " + number_to_words(paise) + " Paise"
    return f"INR {words} Only"


def generate_invoice_pdf(invoice_data, output_path, logo_path=None, stamp_path=None):
    output_path = Path(output_path)
    output_path.parent.mkdir(exist_ok=True)

    doc = SimpleDocTemplate(str(output_path), pagesize=A4, rightMargin=0.5 * inch, leftMargin=0.5 * inch, topMargin=0.5 * inch, bottomMargin=0.5 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=20, textColor=colors.HexColor("#0f172a"), spaceAfter=6)
    section_style = ParagraphStyle("SectionStyle", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=colors.HexColor("#1f2937"), spaceAfter=4)
    normal_style = ParagraphStyle("NormalStyle", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=colors.HexColor("#111827"))
    small_style = ParagraphStyle("SmallStyle", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.5, leading=9, textColor=colors.HexColor("#374151"))
    right_style = ParagraphStyle("RightStyle", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=8, leading=10, alignment=TA_RIGHT)
    right_label_style = ParagraphStyle("RightLabelStyle", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7, leading=8, textColor=colors.HexColor("#1f2937"))
    right_value_style = ParagraphStyle("RightValueStyle", parent=styles["BodyText"], fontName="Helvetica", fontSize=7, leading=8, textColor=colors.HexColor("#111827"), alignment=TA_LEFT)

    story = []

    story.append(Paragraph(
        "<b>Tax Invoice</b>",
        ParagraphStyle("InvoiceTitle", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=20, alignment=TA_CENTER, spaceAfter=4)
    ))
    story.append(Spacer(1, 0.02 * inch))

    company_block = Paragraph(
        f"<b>From</b><br/><b>{invoice_data['company_name']}</b><br/>GSTIN: {invoice_data['company_gstin']}<br/>{invoice_data['company_address']}<br/>Phone: {invoice_data['company_phone']}<br/>Email: {invoice_data['company_email']}",
        ParagraphStyle("CompanyBlock", parent=normal_style, fontSize=9, leading=11)
    )
    buyer_block = Paragraph(
        f"<b>Billing To</b><br/><b>{invoice_data['customer_name']}</b><br/>{invoice_data['customer_address']}<br/>GSTIN: {invoice_data['customer_gstin']}<br/>State: {invoice_data['customer_state']}",
        ParagraphStyle("BuyerBlock", parent=normal_style, fontSize=9, leading=11)
    )

    right_block_data = [
        [Paragraph("Invoice No", right_label_style), Paragraph(invoice_data.get('invoice_no', ''), right_value_style)],
        [Paragraph("Dated", right_label_style), Paragraph(invoice_data.get('invoice_date', ''), right_value_style)],
        [Paragraph("Delivery Note", right_label_style), Paragraph(invoice_data.get('delivery_note', ''), right_value_style)],
        [Paragraph("Mode/Terms of Payment", right_label_style), Paragraph(invoice_data.get('mode_payment', ''), right_value_style)],
        [Paragraph("Reference No. & Date", right_label_style), Paragraph(invoice_data.get('reference', ''), right_value_style)],
        [Paragraph("Other References", right_label_style), Paragraph(invoice_data.get('other_reference', ''), right_value_style)],
        [Paragraph("Buyer's Order No.", right_label_style), Paragraph(invoice_data.get('buyer_order', ''), right_value_style)],
        [Paragraph("Dated", right_label_style), Paragraph(invoice_data.get('invoice_date', ''), right_value_style)],
        [Paragraph("Dispatch Doc No.", right_label_style), Paragraph(invoice_data.get('dispatch_doc', ''), right_value_style)],
        [Paragraph("Delivery Note Date", right_label_style), Paragraph(invoice_data.get('delivery_note_date', ''), right_value_style)],
        [Paragraph("Dispatched Through", right_label_style), Paragraph(invoice_data.get('dispatched_through', ''), right_value_style)],
        [Paragraph("Destination", right_label_style), Paragraph(invoice_data.get('destination', ''), right_value_style)],
        [Paragraph("Bill of Lading/LR-RR No.", right_label_style), Paragraph(invoice_data.get('bill_of_lading', ''), right_value_style)],
        [Paragraph("Motor Vehicle No.", right_label_style), Paragraph(invoice_data.get('vehicle_no', ''), right_value_style)],
    ]
    right_block_table = Table(right_block_data, colWidths=[1.8 * inch, 1.6 * inch], style=TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.2, colors.HexColor("#1f2937")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))

    left_block_table = Table(
        [[company_block], [buyer_block]],
        colWidths=[3.6 * inch],
        style=TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )

    header_table = Table(
        [[left_block_table, right_block_table]],
        colWidths=[3.6 * inch, 3.6 * inch],
        hAlign="LEFT",
        style=TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(header_table)
    story.append(Spacer(1, 0.08 * inch))
    story.append(Spacer(1, 0.08 * inch))

    description_style = ParagraphStyle("DescriptionStyle", parent=normal_style, leading=9, spaceAfter=1)
    header_style = ParagraphStyle("HeaderStyle", parent=normal_style, fontName="Helvetica-Bold", fontSize=7.5, leading=9, alignment=TA_CENTER)

    table_data = [
        [
            Paragraph("<b>Sl. No.</b>", header_style),
            Paragraph("<b>Description of Goods</b>", header_style),
            Paragraph("<b>HSN/SAC</b>", header_style),
            Paragraph("<b>Quantity</b>", header_style),
            Paragraph("<b>Rate</b>", header_style),
            Paragraph("<b>Per</b>", header_style),
            Paragraph("<b>Amount</b>", header_style),
        ]
    ]
    for idx, item in enumerate(invoice_data["items"], start=1):
        description = item["name"]
        if invoice_data.get("tax_type", "CGST/SGST") == "CGST/SGST":
            half_gst = item["gst"] / 2
            description += f"<br/><font size=7>{half_gst:.2f}% OUTPUT CGST</font><br/><font size=7>{half_gst:.2f}% OUTPUT SGST</font>"
        else:
            description += f"<br/><font size=7>{item['gst']:.2f}% OUTPUT IGST</font>"

        table_data.append([
            Paragraph(str(idx), ParagraphStyle("IndexStyle", parent=normal_style, alignment=TA_CENTER, fontSize=8)),
            Paragraph(description, description_style),
            Paragraph(item.get("hsn", ""), ParagraphStyle("CenterStyle", parent=normal_style, alignment=TA_CENTER, fontSize=8)),
            Paragraph(f"{item['quantity']:.2f}", ParagraphStyle("CenterStyle", parent=normal_style, alignment=TA_CENTER, fontSize=8)),
            Paragraph(f"{item['rate']:.2f}", ParagraphStyle("RightStyleSmall", parent=normal_style, alignment=TA_RIGHT, fontSize=8)),
            Paragraph(item.get("unit", ""), ParagraphStyle("CenterStyle", parent=normal_style, alignment=TA_CENTER, fontSize=8)),
            Paragraph(f"{item['amount']:.2f}", ParagraphStyle("RightStyleSmall", parent=normal_style, alignment=TA_RIGHT, fontSize=8)),
        ])

    table = Table(table_data, colWidths=[0.38 * inch, 2.4 * inch, 0.84 * inch, 0.65 * inch, 0.8 * inch, 0.58 * inch, 0.84 * inch], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eff6ff")),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#1f2937")),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (1, 0), (1, -1), "LEFT"),
        ("ALIGN", (2, 0), (2, -1), "CENTER"),
        ("ALIGN", (3, 0), (3, -1), "CENTER"),
        ("ALIGN", (4, 0), (4, -1), "RIGHT"),
        ("ALIGN", (5, 0), (5, -1), "CENTER"),
        ("ALIGN", (6, 0), (6, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.04 * inch))

    totals_data = [
        [Paragraph("<b>Subtotal</b>", normal_style), Paragraph(f"{invoice_data['subtotal']:.2f}", right_style)],
        [Paragraph("<b>CGST</b>", normal_style), Paragraph(f"{invoice_data['cgst']:.2f}", right_style)],
        [Paragraph("<b>SGST</b>", normal_style), Paragraph(f"{invoice_data['sgst']:.2f}", right_style)],
        [Paragraph("<b>IGST</b>", normal_style), Paragraph(f"{invoice_data['igst']:.2f}", right_style)],
        [Paragraph("<b>Grand Total</b>", section_style), Paragraph(f"₹ {invoice_data['grand_total']:.2f}", right_style)],
    ]
    totals_table = Table(totals_data, colWidths=[2.5 * inch, 2.5 * inch], hAlign="RIGHT")
    totals_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#1f2937")),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
    ]))
    story.append(totals_table)
    story.append(Spacer(1, 0.16 * inch))

    # HSN Summary section
    tax_type = invoice_data.get("tax_type", "CGST/SGST")
    summary_rows = []
    total_taxable_value = 0.0
    total_cgst_amount = 0.0
    total_sgst_amount = 0.0
    total_igst_amount = 0.0
    total_tax_amount = 0.0

    for item in invoice_data["items"]:
        taxable_value = item["amount"]
        tax_amount = taxable_value * item["gst"] / 100
        total_taxable_value += taxable_value
        total_tax_amount += tax_amount

        if tax_type == "IGST":
            total_igst_amount += tax_amount
            summary_rows.append([
                Paragraph(item.get("hsn", ""), normal_style),
                Paragraph(f"{taxable_value:.2f}", normal_style),
                Paragraph(f"{item['gst']:.2f}%", normal_style),
                Paragraph(f"{tax_amount:.2f}", normal_style),
                Paragraph(f"{tax_amount:.2f}", normal_style),
            ])
        else:
            cgst_amount = tax_amount / 2
            sgst_amount = tax_amount / 2
            half_rate = item['gst'] / 2
            total_cgst_amount += cgst_amount
            total_sgst_amount += sgst_amount
            summary_rows.append([
                Paragraph(item.get("hsn", ""), normal_style),
                Paragraph(f"{taxable_value:.2f}", normal_style),
                Paragraph(f"{half_rate:.2f}%", normal_style),
                Paragraph(f"{cgst_amount:.2f}", normal_style),
                Paragraph(f"{half_rate:.2f}%", normal_style),
                Paragraph(f"{sgst_amount:.2f}", normal_style),
                Paragraph(f"{tax_amount:.2f}", normal_style),
            ])

    if summary_rows:
        if tax_type == "IGST":
            hsn_header = [
                Paragraph("<b>HSN/SAC</b>", section_style),
                Paragraph("<b>Taxable Value</b>", section_style),
                Paragraph("<b>IGST Rate</b>", section_style),
                Paragraph("<b>IGST Amount</b>", section_style),
                Paragraph("<b>Total Tax Amount</b>", section_style),
            ]
            hsn_table = Table(
                [hsn_header] + summary_rows + [[
                    Paragraph("<b>Total</b>", section_style),
                    Paragraph(f"{total_taxable_value:.2f}", right_style),
                    Paragraph("", normal_style),
                    Paragraph(f"{total_igst_amount:.2f}", right_style),
                    Paragraph(f"{total_tax_amount:.2f}", right_style),
                ]],
                colWidths=[1.4 * inch, 1.4 * inch, 1.0 * inch, 1.0 * inch, 1.0 * inch],
                hAlign="LEFT",
                repeatRows=1,
            )
        else:
            hsn_header = [
                Paragraph("<b>HSN/SAC</b>", section_style),
                Paragraph("<b>Taxable Value</b>", section_style),
                Paragraph("<b>CGST Rate</b>", section_style),
                Paragraph("<b>CGST Amount</b>", section_style),
                Paragraph("<b>SGST Rate</b>", section_style),
                Paragraph("<b>SGST Amount</b>", section_style),
                Paragraph("<b>Total Tax Amount</b>", section_style),
            ]
            hsn_table = Table(
                [hsn_header] + summary_rows + [[
                    Paragraph("<b>Total</b>", section_style),
                    Paragraph(f"{total_taxable_value:.2f}", right_style),
                    Paragraph("", normal_style),
                    Paragraph(f"{total_cgst_amount:.2f}", right_style),
                    Paragraph("", normal_style),
                    Paragraph(f"{total_sgst_amount:.2f}", right_style),
                    Paragraph(f"{total_tax_amount:.2f}", right_style),
                ]],
                colWidths=[1.0 * inch, 1.2 * inch, 0.8 * inch, 0.8 * inch, 0.8 * inch, 0.8 * inch, 1.0 * inch],
                hAlign="LEFT",
                repeatRows=1,
            )

        hsn_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#1f2937")),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, 0), "CENTER"),
            ("ALIGN", (0, 1), (0, -1), "CENTER"),
            ("ALIGN", (1, 1), (1, -1), "RIGHT"),
            ("ALIGN", (2, 1), (2, -1), "CENTER"),
            ("ALIGN", (3, 1), (3, -1), "RIGHT"),
            ("ALIGN", (4, 1), (4, -1), "CENTER"),
            ("ALIGN", (5, 1), (5, -1), "RIGHT"),
            ("ALIGN", (6, 1), (6, -1), "RIGHT"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(hsn_table)
        story.append(Spacer(1, 0.16 * inch))

    amount_words = amount_to_words(invoice_data.get("grand_total", 0))
    tax_amount = invoice_data.get("cgst", 0) + invoice_data.get("sgst", 0) + invoice_data.get("igst", 0)
    tax_amount_words = amount_to_words(tax_amount)

    words_table = Table([
        [Paragraph("<b>Amount Chargeable (in words)</b>", section_style)],
        [Paragraph(amount_words, ParagraphStyle("AmountWords", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=colors.HexColor("#111827")))],
        [Spacer(1, 0.06 * inch, 0.06 * inch)],
        [Paragraph(f"<b>Tax Amount (in words):</b> {tax_amount_words}", normal_style)],
        [Spacer(1, 0.06 * inch, 0.06 * inch)],
        [Paragraph("<b>Declaration</b>", section_style)],
        [Paragraph("We declare that this invoice shows the actual price of the goods described and that all particulars are true and correct.", normal_style)],
        [Spacer(1, 0.06 * inch, 0.06 * inch)],
        [Paragraph("<b>E. & O.E</b>", small_style)],
    ], colWidths=[6.8 * inch])
    words_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.3, colors.HexColor("#1f2937")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f8fafc")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(words_table)
    story.append(Spacer(1, 0.12 * inch))

    signature_block = Table(
        [
            [Paragraph(f"<b>{invoice_data['company_name']}</b>", ParagraphStyle("AuthCompanyStyle", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=9, leading=10, alignment=TA_RIGHT))],
            [Paragraph("<b>Authorised Signatory</b>", ParagraphStyle("AuthSignStyle", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=9, leading=10, alignment=TA_RIGHT))]
        ],
        colWidths=[2.2 * inch]
    )

    auth_table = Table(
        [[Paragraph("", normal_style), signature_block]],
        colWidths=[4.6 * inch, 2.2 * inch],
        hAlign="LEFT"
    )
    auth_table.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(auth_table)
    story.append(Spacer(1, 0.08 * inch))

    if stamp_path and os.path.exists(stamp_path):
        story.append(Paragraph("<b>Company Stamp</b>", section_style))
        story.append(Image(str(stamp_path), width=1.0 * inch, height=0.6 * inch))

    doc_note_text = "This is a Computer Generated Invoice"

    def draw_page_border(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#1f2937"))
        canvas.setLineWidth(1)
        x0 = document.leftMargin
        y0 = document.bottomMargin
        x1 = A4[0] - document.rightMargin
        y1 = A4[1] - document.topMargin
        canvas.rect(x0, y0, x1 - x0, y1 - y0, stroke=1, fill=0)

        canvas.setFont("Helvetica-Bold", 8)
        note_x = A4[0] / 2
        note_y = y0 - 8
        canvas.drawCentredString(note_x, note_y, doc_note_text)
        canvas.restoreState()

    doc.build(story, onFirstPage=draw_page_border, onLaterPages=draw_page_border)
    return output_path


