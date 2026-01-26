"""
Email Sender module for PARVATI INDIA Invoice SaaS
Handles sending invoices via email using SMTP
"""
import os
import ssl
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime

from config import Config, validate_email_config


def create_email_content(invoice, client):
    """
    Create the email subject and body for an invoice
    
    Args:
        invoice: Invoice object
        client: Client object
    
    Returns:
        tuple: (subject, html_body, text_body)
    """
    invoice_date = invoice.date if isinstance(invoice.date, datetime) else datetime.strptime(str(invoice.date), '%Y-%m-%d')
    formatted_date = invoice_date.strftime('%d/%m/%Y')
    month_year = invoice_date.strftime('%B %Y')
    
    subject = f"Facture {invoice.invoice_number} - {Config.COMPANY_NAME} - {month_year}"
    
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333333;
            }}
            .header {{
                background-color: #2C3E50;
                color: white;
                padding: 20px;
                text-align: center;
            }}
            .content {{
                padding: 20px;
            }}
            .invoice-details {{
                background-color: #ECF0F1;
                padding: 15px;
                border-radius: 5px;
                margin: 20px 0;
            }}
            .amount {{
                font-size: 18px;
                font-weight: bold;
                color: #2C3E50;
            }}
            .footer {{
                margin-top: 30px;
                padding-top: 20px;
                border-top: 1px solid #BDC3C7;
                font-size: 12px;
                color: #666666;
            }}
            a {{
                color: #3498DB;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>{Config.COMPANY_NAME}</h1>
            <p><a href="{Config.COMPANY_WEBSITE}" style="color: white;">{Config.COMPANY_WEBSITE}</a></p>
        </div>
        
        <div class="content">
            <p>Bonjour,</p>
            
            <p>Veuillez trouver ci-joint votre facture <strong>{invoice.invoice_number}</strong> 
            du {formatted_date}.</p>
            
            <div class="invoice-details">
                <h3>Détails de la facture</h3>
                <p><strong>Client :</strong> {client.name}</p>
                <p><strong>Site web :</strong> <a href="{client.website}">{client.website}</a></p>
                <p><strong>Description :</strong> {invoice.description}</p>
                <p><strong>Montant HT :</strong> {invoice.amount_ht:.2f} €</p>
                <p><strong>TVA (20%) :</strong> {invoice.amount_tva:.2f} €</p>
                <p class="amount"><strong>Montant TTC :</strong> {invoice.amount_ttc:.2f} €</p>
            </div>
            
            <p>Le paiement est attendu à réception de cette facture.</p>
            
            <p>N'hésitez pas à nous contacter si vous avez des questions.</p>
            
            <p>Cordialement,<br>
            L'équipe {Config.COMPANY_NAME}</p>
        </div>
        
        <div class="footer">
            <p>{Config.COMPANY_NAME}<br>
            <a href="{Config.COMPANY_WEBSITE}">{Config.COMPANY_WEBSITE}</a></p>
        </div>
    </body>
    </html>
    """
    
    text_body = f"""
{Config.COMPANY_NAME}
{Config.COMPANY_WEBSITE}

Bonjour,

Veuillez trouver ci-joint votre facture {invoice.invoice_number} du {formatted_date}.

DÉTAILS DE LA FACTURE
---------------------
Client : {client.name}
Site web : {client.website}
Description : {invoice.description}
Montant HT : {invoice.amount_ht:.2f} €
TVA (20%) : {invoice.amount_tva:.2f} €
Montant TTC : {invoice.amount_ttc:.2f} €

Le paiement est attendu à réception de cette facture.

N'hésitez pas à nous contacter si vous avez des questions.

Cordialement,
L'équipe {Config.COMPANY_NAME}

---
{Config.COMPANY_NAME}
{Config.COMPANY_WEBSITE}
    """
    
    return subject, html_body, text_body


def send_invoice_email(invoice, client, pdf_path, recipient_emails=None):
    """
    Send an invoice email with PDF attachment
    
    Args:
        invoice: Invoice object
        client: Client object
        pdf_path: Path to the PDF invoice file
        recipient_emails: List of email addresses (optional, uses client emails if not provided)
    
    Returns:
        tuple: (success: bool, message: str)
    """
    # Validate email configuration
    is_valid, missing = validate_email_config()
    if not is_valid:
        return False, f"Email configuration incomplete. Missing: {', '.join(missing)}"
    
    # Get recipient emails
    if recipient_emails is None:
        recipient_emails = client.get_emails_list()
    
    if not recipient_emails:
        return False, "No recipient email addresses provided"
    
    # Check if PDF exists
    if not os.path.exists(pdf_path):
        return False, f"PDF file not found: {pdf_path}"
    
    try:
        # Create email content
        subject, html_body, text_body = create_email_content(invoice, client)
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = Config.SENDER_EMAIL
        msg['To'] = ', '.join(recipient_emails)
        msg['Subject'] = subject
        
        # Attach text and HTML versions
        msg.attach(MIMEText(text_body, 'plain', 'utf-8'))
        msg.attach(MIMEText(html_body, 'html', 'utf-8'))
        
        # Attach PDF
        with open(pdf_path, 'rb') as f:
            pdf_attachment = MIMEBase('application', 'pdf')
            pdf_attachment.set_payload(f.read())
            encoders.encode_base64(pdf_attachment)
            
            filename = os.path.basename(pdf_path)
            pdf_attachment.add_header(
                'Content-Disposition',
                f'attachment; filename="{filename}"'
            )
            msg.attach(pdf_attachment)
        
        # Send email with proper TLS certificate validation
        context = ssl.create_default_context()
        with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT) as server:
            server.starttls(context=context)
            server.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD)
            server.send_message(msg)
        
        return True, f"Email sent successfully to: {', '.join(recipient_emails)}"
    
    except smtplib.SMTPAuthenticationError:
        return False, "SMTP authentication failed. Please check your email credentials."
    except smtplib.SMTPException as e:
        return False, f"SMTP error: {str(e)}"
    except Exception as e:
        return False, f"Error sending email: {str(e)}"


def send_test_email(recipient_email):
    """
    Send a test email to verify SMTP configuration
    
    Args:
        recipient_email: Email address to send test to
    
    Returns:
        tuple: (success: bool, message: str)
    """
    # Validate email configuration
    is_valid, missing = validate_email_config()
    if not is_valid:
        return False, f"Email configuration incomplete. Missing: {', '.join(missing)}"
    
    try:
        msg = MIMEMultipart()
        msg['From'] = Config.SENDER_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = f"Test Email - {Config.COMPANY_NAME} Invoice System"
        
        body = f"""
This is a test email from the {Config.COMPANY_NAME} invoice system.

If you received this email, your SMTP configuration is working correctly.

Configuration:
- SMTP Server: {Config.SMTP_SERVER}
- SMTP Port: {Config.SMTP_PORT}
- Sender Email: {Config.SENDER_EMAIL}

Best regards,
{Config.COMPANY_NAME}
{Config.COMPANY_WEBSITE}
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email with proper TLS certificate validation
        context = ssl.create_default_context()
        with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT) as server:
            server.starttls(context=context)
            server.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD)
            server.send_message(msg)
        
        return True, f"Test email sent successfully to: {recipient_email}"
    
    except Exception as e:
        return False, f"Error sending test email: {str(e)}"
