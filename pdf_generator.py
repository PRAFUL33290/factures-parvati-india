"""
PDF Invoice Generator for PARVATI INDIA
Generates professional PDF invoices with company branding
"""
import os
import io
import requests
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from PIL import Image as PILImage

from config import Config


def download_logo():
    """Download and cache the company logo with validation"""
    logo_dir = os.path.join(os.path.dirname(__file__), 'static', 'images')
    logo_path = os.path.join(logo_dir, 'logo.png')
    
    # Create directory if it doesn't exist
    os.makedirs(logo_dir, exist_ok=True)
    
    # Download logo if not cached
    if not os.path.exists(logo_path):
        try:
            response = requests.get(Config.COMPANY_LOGO_URL, timeout=10)
            response.raise_for_status()
            
            # Validate content type
            content_type = response.headers.get('Content-Type', '')
            if not content_type.startswith('image/'):
                print(f"Invalid content type for logo: {content_type}")
                return None
            
            # Validate file size (max 5MB)
            max_size = 5 * 1024 * 1024  # 5MB
            if len(response.content) > max_size:
                print(f"Logo file too large: {len(response.content)} bytes")
                return None
            
            # Save the logo
            with open(logo_path, 'wb') as f:
                f.write(response.content)
            
            print(f"Logo downloaded successfully to {logo_path}")
        except Exception as e:
            print(f"Error downloading logo: {e}")
            return None
    
    return logo_path


def generate_invoice_pdf(invoice, client):
    """
    Generate a PDF invoice
    
    Args:
        invoice: Invoice object with all invoice details
        client: Client object with client information
    
    Returns:
        str: Path to the generated PDF file
    """
    # Create invoices directory
    invoices_dir = os.path.join(os.path.dirname(__file__), 'invoices')
    os.makedirs(invoices_dir, exist_ok=True)
    
    # Generate filename
    filename = f"{invoice.invoice_number}.pdf"
    filepath = os.path.join(invoices_dir, filename)
    
    # Create the PDF document
    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2C3E50'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2C3E50'),
        spaceBefore=20,
        spaceAfter=10
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#333333'),
        spaceAfter=5
    )
    
    small_style = ParagraphStyle(
        'CustomSmall',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#666666'),
        alignment=TA_CENTER
    )
    
    right_style = ParagraphStyle(
        'RightAlign',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_RIGHT
    )
    
    # Build the PDF content
    elements = []
    
    # Logo
    logo_path = download_logo()
    if logo_path and os.path.exists(logo_path):
        try:
            logo = Image(logo_path, width=5*cm, height=2.5*cm)
            elements.append(logo)
            elements.append(Spacer(1, 0.5*cm))
        except Exception as e:
            print(f"Error adding logo to PDF: {e}")
    
    # Company Header
    elements.append(Paragraph(Config.COMPANY_NAME, title_style))
    elements.append(Paragraph(f'<link href="{Config.COMPANY_WEBSITE}">{Config.COMPANY_WEBSITE}</link>', small_style))
    elements.append(Spacer(1, 1*cm))
    
    # Invoice Title
    elements.append(Paragraph(f"FACTURE N° {invoice.invoice_number}", heading_style))
    elements.append(Spacer(1, 0.5*cm))
    
    # Date
    invoice_date = invoice.date if isinstance(invoice.date, datetime) else datetime.strptime(str(invoice.date), '%Y-%m-%d')
    formatted_date = invoice_date.strftime('%d/%m/%Y')
    elements.append(Paragraph(f"<b>Date :</b> {formatted_date}", normal_style))
    elements.append(Spacer(1, 0.5*cm))
    
    # Client Information
    elements.append(Paragraph("CLIENT", heading_style))
    elements.append(Paragraph(f"<b>{client.name}</b>", normal_style))
    if client.website:
        elements.append(Paragraph(f'Site web : <link href="{client.website}">{client.website}</link>', normal_style))
    elements.append(Spacer(1, 1*cm))
    
    # Invoice Details Table
    elements.append(Paragraph("DÉTAILS DE LA PRESTATION", heading_style))
    
    # Description and amounts table
    table_data = [
        ['Description', 'Montant HT'],
        [invoice.description, f"{invoice.amount_ht:.2f} €"]
    ]
    
    table = Table(table_data, colWidths=[12*cm, 4*cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ECF0F1')),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
        ('TOPPADDING', (0, 1), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Totals table
    tva_percentage = int(invoice.tva_rate * 100)
    totals_data = [
        ['Sous-total HT', f"{invoice.amount_ht:.2f} €"],
        [f'TVA ({tva_percentage}%)', f"{invoice.amount_tva:.2f} €"],
        ['TOTAL TTC', f"{invoice.amount_ttc:.2f} €"]
    ]
    
    totals_table = Table(totals_data, colWidths=[12*cm, 4*cm])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('LINEABOVE', (0, 0), (-1, 0), 1, colors.HexColor('#BDC3C7')),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#2C3E50')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.whitesmoke),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
    ]))
    elements.append(totals_table)
    elements.append(Spacer(1, 2*cm))
    
    # Payment Information
    elements.append(Paragraph("CONDITIONS DE PAIEMENT", heading_style))
    elements.append(Paragraph("Paiement à réception de la facture.", normal_style))
    elements.append(Paragraph("Merci de votre confiance.", normal_style))
    elements.append(Spacer(1, 1*cm))
    
    # Footer
    footer_text = f"""
    {Config.COMPANY_NAME}<br/>
    <link href="{Config.COMPANY_WEBSITE}">{Config.COMPANY_WEBSITE}</link><br/>
    <br/>
    <i>TVA applicable selon l'article 293 B du CGI</i>
    """
    elements.append(Paragraph(footer_text, small_style))
    
    # Build PDF
    doc.build(elements)
    
    return filepath
