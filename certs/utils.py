import qrcode
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PyPDF2 import PdfWriter, PdfReader
import os
from django.conf import settings
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def generate_pdf(certificate, request):
    """Generate PDF certificate with QR code, logo, signature and stamp"""
    
    # Create QR code
    qr_url = f"https://{request.get_host()}/qr/{certificate.token}/"
    qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=8, border=2)
    qr.add_data(qr_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    
    # Save QR to bytes
    qr_bytes = BytesIO()
    qr_img.save(qr_bytes, format='PNG')
    qr_bytes.seek(0)
    
    # Create PDF with custom canvas
    pdf_buffer = BytesIO()
    
    class WatermarkedCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            canvas.Canvas.__init__(self, *args, **kwargs)
        
        def showPage(self):
            # Add watermark in background
            self.saveState()
            self.setFont("Helvetica", 100)
            self.setFillAlpha(0.05)
            self.rotate(45)
            self.drawString(100, 100, "telc")
            self.drawString(100, -300, "LANGUAGE TESTS")
            self.restoreState()
            
            canvas.Canvas.showPage(self)
    
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        topMargin=1.3*inch,
        bottomMargin=1.5*inch,
        leftMargin=0.75*inch,
        rightMargin=1.5*inch,
        canvasmaker=WatermarkedCanvas
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=36,
        textColor=colors.HexColor('#000000'),
        spaceAfter=12,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold'
    )
    
    exam_style = ParagraphStyle(
        'ExamName',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#000000'),
        spaceAfter=2,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold'
    )
    
    level_style = ParagraphStyle(
        'Level',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#666666'),
        spaceAfter=16,
        alignment=TA_LEFT,
        fontStyle='italic'
    )
    
    label_style = ParagraphStyle(
        'Label',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#666666'),
        spaceAfter=2,
        fontName='Helvetica'
    )
    
    value_style = ParagraphStyle(
        'Value',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#000000'),
        spaceAfter=8,
        fontName='Helvetica-Bold'
    )
    
    # Title
    elements.append(Paragraph("Zertifikat", title_style))
    elements.append(Spacer(1, 0.15*inch))
    
    # Exam name and level
    elements.append(Paragraph(certificate.exam_name, exam_style))
    elements.append(Paragraph(f"{certificate.exam_level} · <i>Council of Europe level {certificate.exam_level.split()[-1]}</i>", level_style))
    
    # Personal information
    personal_data = [
        [Paragraph(f"<b>{certificate.last_name}</b>", value_style), Paragraph(f"<b>{certificate.first_name}</b>", value_style)],
        [Paragraph("Name", label_style), Paragraph("Vorname", label_style)],
        [Spacer(1, 0.08*inch), Spacer(1, 0.08*inch)],
        [Paragraph(certificate.birth_date, value_style), Paragraph(certificate.birth_place or "", value_style)],
        [Paragraph("Geburtsdatum", label_style), Paragraph("Geburtsort", label_style)],
    ]
    
    personal_table = Table(personal_data, colWidths=[3.2*inch, 3.2*inch])
    personal_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('LINEBELOW', (0, 0), (0, 0), 1, colors.black),
        ('LINEBELOW', (1, 0), (1, 0), 1, colors.black),
        ('LINEBELOW', (0, 3), (0, 3), 1, colors.black),
        ('LINEBELOW', (1, 3), (1, 3), 1, colors.black),
    ]))
    elements.append(personal_table)
    elements.append(Spacer(1, 0.25*inch))
    
    # Written exam
    written_header = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading3'],
        fontSize=11,
        textColor=colors.HexColor('#000000'),
        spaceAfter=10,
        fontName='Helvetica-Bold'
    )
    
    elements.append(Paragraph("Schriftliche Prüfung", written_header))
    
    written_data = [
        [Paragraph(f"<b>{certificate.written_total}</b>", value_style), Paragraph("/", label_style), Paragraph(f"{certificate.written_max} Punkte", label_style)],
        [Spacer(1, 0.08*inch), Spacer(1, 0.08*inch), Spacer(1, 0.08*inch)],
        [Paragraph("• Leseverstehen", label_style), Paragraph(f"<b>{certificate.reading_score}</b>", value_style), Paragraph(f"/ {certificate.reading_max} Punkte", label_style)],
        [Paragraph("• Sprachbausteine", label_style), Paragraph(f"<b>{certificate.grammar_score}</b>", value_style), Paragraph(f"/ {certificate.grammar_max} Punkte", label_style)],
        [Paragraph("• Hörverstehen", label_style), Paragraph(f"<b>{certificate.listening_score}</b>", value_style), Paragraph(f"/ {certificate.listening_max} Punkte", label_style)],
        [Paragraph("• Schriftlicher Ausdruck", label_style), Paragraph(f"<b>{certificate.writing_score}</b>", value_style), Paragraph(f"/ {certificate.writing_max} Punkte", label_style)],
    ]
    
    written_table = Table(written_data, colWidths=[2.3*inch, 0.8*inch, 2.9*inch])
    written_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
    ]))
    elements.append(written_table)
    elements.append(Spacer(1, 0.15*inch))
    
    # Oral exam
    elements.append(Paragraph("Mündliche Prüfung", written_header))
    
    oral_data = [
        [Paragraph(f"<b>{certificate.oral_total}</b>", value_style), Paragraph("/", label_style), Paragraph(f"{certificate.oral_max} Punkte", label_style)],
        [Spacer(1, 0.08*inch), Spacer(1, 0.08*inch), Spacer(1, 0.08*inch)],
        [Paragraph("• Präsentation", label_style), Paragraph(f"<b>{certificate.presentation_score}</b>", value_style), Paragraph(f"/ {certificate.presentation_max} Punkte", label_style)],
        [Paragraph("• Diskussion", label_style), Paragraph(f"<b>{certificate.discussion_score}</b>", value_style), Paragraph(f"/ {certificate.discussion_max} Punkte", label_style)],
        [Paragraph("• Problemlösung", label_style), Paragraph(f"<b>{certificate.problem_solving_score}</b>", value_style), Paragraph(f"/ {certificate.problem_solving_max} Punkte", label_style)],
    ]
    
    oral_table = Table(oral_data, colWidths=[2.3*inch, 0.8*inch, 2.9*inch])
    oral_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
    ]))
    elements.append(oral_table)
    elements.append(Spacer(1, 0.15*inch))
    
    # Total
    total_data = [
        [Paragraph("Summe", value_style), Paragraph(f"<b>{certificate.total_score}</b>", value_style), Paragraph(f"/ {certificate.total_max} Punkte", label_style)],
        [Spacer(1, 0.08*inch), Spacer(1, 0.08*inch), Spacer(1, 0.08*inch)],
        [Paragraph("Prädikat", value_style), Paragraph(f"<b>{certificate.grade}</b>", value_style), Spacer(1, 0.08*inch)],
    ]
    
    total_table = Table(total_data, colWidths=[2.3*inch, 0.8*inch, 2.9*inch])
    total_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
    ]))
    elements.append(total_table)
    elements.append(Spacer(1, 0.15*inch))
    
    # Additional info
    info_data = [
        [Paragraph(certificate.exam_date, value_style), Paragraph(certificate.participant_number, value_style)],
        [Paragraph("Datum der Prüfung", label_style), Paragraph("Teilnehmernummer", label_style)],
        [Spacer(1, 0.08*inch), Spacer(1, 0.08*inch)],
        [Paragraph(certificate.issue_date, value_style), Paragraph(certificate.exam_center, value_style)],
        [Paragraph("Datum der Ausstellung", label_style), Paragraph("Prüfungszentrum", label_style)],
    ]
    
    info_table = Table(info_data, colWidths=[3.2*inch, 3.2*inch])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
    ]))
    elements.append(info_table)
    
    # Build PDF
    doc.build(elements)
    pdf_buffer.seek(0)
    
    # Create overlay canvas with QR code, logo, signature and stamp
    overlay_buffer = BytesIO()
    overlay_canvas = canvas.Canvas(overlay_buffer, pagesize=A4)
    
    # Add logo at top left (if exists)
    logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'logo.png')
    if os.path.exists(logo_path):
        try:
            logo_reader = ImageReader(logo_path)
            overlay_canvas.drawImage(logo_reader, 0.5*inch, 10.6*inch, width=1.2*inch, height=0.8*inch, preserveAspectRatio=True)
        except:
            pass
    
    # Draw QR code at bottom right
    qr_bytes.seek(0)
    qr_img_reader = ImageReader(qr_bytes)
    qr_size = 1.1*inch
    overlay_canvas.drawImage(qr_img_reader, 6.3*inch, 0.8*inch, width=qr_size, height=qr_size, preserveAspectRatio=True)
    
    # Add QR code label
    overlay_canvas.setFont("Helvetica", 6)
    overlay_canvas.drawString(6.4*inch, 0.35*inch, "Scannen Sie den")
    overlay_canvas.drawString(6.4*inch, 0.2*inch, "Code, um die Echt-")
    overlay_canvas.drawString(6.4*inch, 0.05*inch, "heit zu überprüfen.")

    
    # Add signature at bottom left (if exists)
    signature_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'signature.png')
    if os.path.exists(signature_path):
        try:
            sig_reader = ImageReader(signature_path)
            overlay_canvas.drawImage(sig_reader, 2.8*inch, 0.5*inch, width=1.2*inch, height=0.6*inch, preserveAspectRatio=True)
        except:
            pass
    




  # Director text near signature
    pdfmetrics.registerFont(
     TTFont(
        "DejaVu",
        os.path.join(settings.BASE_DIR, "static", "fonts", "DejaVuSans.ttf")
        )
    )

    pdfmetrics.registerFont(
        TTFont(
            "DejaVu-Bold",
            os.path.join(settings.BASE_DIR, "static", "fonts", "DejaVuSans-Bold.ttf")
        )
    )
    signature_x = 1.0 * inch
    signature_y = 0.3 * inch + 0.5 * inch + 0.05*inch  # чуть выше картинки
    signature_width = 1.2 * inch
    text_x = signature_x + signature_width / 2  # центр по ширине
    overlay_canvas.setFont("DejaVu-Bold", 9)
    overlay_canvas.drawCentredString(text_x, signature_y, "Директор")
    overlay_canvas.setFont("DejaVu", 9)
    overlay_canvas.drawCentredString(text_x, signature_y - 0.15*inch, "Майрамбеков Шумкарбек")




    # Add stamp at bottom center (if exists)
    stamp_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'stamp.png')
    if os.path.exists(stamp_path):
        try:
            stamp_reader = ImageReader(stamp_path)
            overlay_canvas.drawImage(stamp_reader, 4.5*inch, 0.2*inch, width=1.5*inch, height=1.5*inch, preserveAspectRatio=True)
        except:
            pass
    
    overlay_canvas.save()
    overlay_buffer.seek(0)
    
    # Merge PDFs
    pdf_reader = PdfReader(pdf_buffer)
    overlay_reader = PdfReader(overlay_buffer)
    writer = PdfWriter()
    
    page = pdf_reader.pages[0]
    overlay_page = overlay_reader.pages[0]
    page.merge_page(overlay_page)
    writer.add_page(page)
    
    final_buffer = BytesIO()
    writer.write(final_buffer)
    final_buffer.seek(0)
    
    return final_buffer