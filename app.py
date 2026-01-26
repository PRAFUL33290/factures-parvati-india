"""
PARVATI INDIA Invoice SaaS - Main Application
Flask web application for invoice management
"""
import os
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify

from config import Config, validate_email_config
from models import db, Client, Invoice, init_db
from pdf_generator import generate_invoice_pdf, download_logo
from email_sender import send_invoice_email, send_test_email

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = Config.DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
init_db(app)

# Download logo on startup
with app.app_context():
    download_logo()


@app.route('/')
def index():
    """Home page - Dashboard with recent invoices"""
    recent_invoices = Invoice.query.order_by(Invoice.created_at.desc()).limit(10).all()
    clients = Client.query.all()
    total_invoices = Invoice.query.count()
    total_amount = db.session.query(db.func.sum(Invoice.amount_ttc)).scalar() or 0
    
    # Check email configuration
    email_configured, _ = validate_email_config()
    
    return render_template('index.html',
                         recent_invoices=recent_invoices,
                         clients=clients,
                         total_invoices=total_invoices,
                         total_amount=total_amount,
                         email_configured=email_configured,
                         company_name=Config.COMPANY_NAME)


@app.route('/invoices')
def list_invoices():
    """List all invoices"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    invoices = Invoice.query.order_by(Invoice.date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('invoices.html',
                         invoices=invoices,
                         company_name=Config.COMPANY_NAME)


@app.route('/invoice/new', methods=['GET', 'POST'])
def new_invoice():
    """Create a new invoice"""
    clients = Client.query.all()
    
    if request.method == 'POST':
        try:
            # Get form data
            client_id = request.form.get('client_id', type=int)
            invoice_date = request.form.get('date')
            description = request.form.get('description')
            amount_ht = request.form.get('amount_ht', type=float)
            
            # Validate input
            if not all([client_id, invoice_date, description, amount_ht]):
                flash('Veuillez remplir tous les champs obligatoires.', 'error')
                return render_template('new_invoice.html', clients=clients, company_name=Config.COMPANY_NAME)
            
            if amount_ht <= 0:
                flash('Le montant doit être positif.', 'error')
                return render_template('new_invoice.html', clients=clients, company_name=Config.COMPANY_NAME)
            
            # Get client
            client = Client.query.get(client_id)
            if not client:
                flash('Client non trouvé.', 'error')
                return render_template('new_invoice.html', clients=clients, company_name=Config.COMPANY_NAME)
            
            # Create invoice
            invoice = Invoice(
                invoice_number=Invoice.generate_invoice_number(),
                client_id=client_id,
                date=datetime.strptime(invoice_date, '%Y-%m-%d').date(),
                description=description,
                amount_ht=amount_ht,
                tva_rate=Config.TVA_RATE
            )
            invoice.calculate_amounts()
            
            # Generate PDF
            pdf_path = generate_invoice_pdf(invoice, client)
            invoice.pdf_path = pdf_path
            
            # Save to database
            db.session.add(invoice)
            db.session.commit()
            
            flash(f'Facture {invoice.invoice_number} créée avec succès!', 'success')
            return redirect(url_for('view_invoice', invoice_id=invoice.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erreur lors de la création de la facture: {str(e)}', 'error')
            return render_template('new_invoice.html', clients=clients, company_name=Config.COMPANY_NAME)
    
    return render_template('new_invoice.html',
                         clients=clients,
                         company_name=Config.COMPANY_NAME,
                         today=date.today().isoformat())


@app.route('/invoice/<int:invoice_id>')
def view_invoice(invoice_id):
    """View a specific invoice"""
    invoice = Invoice.query.get_or_404(invoice_id)
    email_configured, _ = validate_email_config()
    
    return render_template('view_invoice.html',
                         invoice=invoice,
                         email_configured=email_configured,
                         company_name=Config.COMPANY_NAME)


@app.route('/invoice/<int:invoice_id>/download')
def download_invoice(invoice_id):
    """Download invoice PDF"""
    invoice = Invoice.query.get_or_404(invoice_id)
    
    if not invoice.pdf_path or not os.path.exists(invoice.pdf_path):
        # Regenerate PDF if not found
        client = Client.query.get(invoice.client_id)
        pdf_path = generate_invoice_pdf(invoice, client)
        invoice.pdf_path = pdf_path
        db.session.commit()
    
    return send_file(
        invoice.pdf_path,
        as_attachment=True,
        download_name=f'{invoice.invoice_number}.pdf'
    )


@app.route('/invoice/<int:invoice_id>/send', methods=['POST'])
def send_invoice(invoice_id):
    """Send invoice by email"""
    invoice = Invoice.query.get_or_404(invoice_id)
    client = Client.query.get(invoice.client_id)
    
    # Check if PDF exists, regenerate if needed
    if not invoice.pdf_path or not os.path.exists(invoice.pdf_path):
        pdf_path = generate_invoice_pdf(invoice, client)
        invoice.pdf_path = pdf_path
        db.session.commit()
    
    # Send email
    success, message = send_invoice_email(invoice, client, invoice.pdf_path)
    
    if success:
        # Update invoice with send information
        invoice.sent_at = datetime.utcnow()
        invoice.sent_to = ', '.join(client.get_emails_list())
        db.session.commit()
        flash(message, 'success')
    else:
        flash(message, 'error')
    
    return redirect(url_for('view_invoice', invoice_id=invoice_id))


@app.route('/invoice/<int:invoice_id>/regenerate', methods=['POST'])
def regenerate_invoice(invoice_id):
    """Regenerate invoice PDF"""
    invoice = Invoice.query.get_or_404(invoice_id)
    client = Client.query.get(invoice.client_id)
    
    try:
        pdf_path = generate_invoice_pdf(invoice, client)
        invoice.pdf_path = pdf_path
        db.session.commit()
        flash('PDF régénéré avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la régénération: {str(e)}', 'error')
    
    return redirect(url_for('view_invoice', invoice_id=invoice_id))


@app.route('/clients')
def list_clients():
    """List all clients"""
    clients = Client.query.all()
    return render_template('clients.html',
                         clients=clients,
                         company_name=Config.COMPANY_NAME)


@app.route('/client/<int:client_id>')
def view_client(client_id):
    """View a specific client"""
    client = Client.query.get_or_404(client_id)
    invoices = Invoice.query.filter_by(client_id=client_id).order_by(Invoice.date.desc()).all()
    total_amount = sum(inv.amount_ttc for inv in invoices)
    
    return render_template('view_client.html',
                         client=client,
                         invoices=invoices,
                         total_amount=total_amount,
                         company_name=Config.COMPANY_NAME)


@app.route('/client/new', methods=['GET', 'POST'])
def new_client():
    """Add a new client"""
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            website = request.form.get('website')
            emails = request.form.get('emails')
            
            if not name:
                flash('Le nom du client est obligatoire.', 'error')
                return render_template('new_client.html', company_name=Config.COMPANY_NAME)
            
            # Check if client already exists
            existing = Client.query.filter_by(name=name).first()
            if existing:
                flash('Un client avec ce nom existe déjà.', 'error')
                return render_template('new_client.html', company_name=Config.COMPANY_NAME)
            
            client = Client(
                name=name,
                website=website,
                emails=emails
            )
            
            db.session.add(client)
            db.session.commit()
            
            flash(f'Client {name} ajouté avec succès!', 'success')
            return redirect(url_for('view_client', client_id=client.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Erreur lors de l\'ajout du client: {str(e)}', 'error')
    
    return render_template('new_client.html', company_name=Config.COMPANY_NAME)


@app.route('/settings')
def settings():
    """Application settings page"""
    email_configured, missing = validate_email_config()
    
    return render_template('settings.html',
                         email_configured=email_configured,
                         missing_config=missing,
                         smtp_server=Config.SMTP_SERVER,
                         smtp_port=Config.SMTP_PORT,
                         company_name=Config.COMPANY_NAME,
                         company_website=Config.COMPANY_WEBSITE,
                         tva_rate=Config.TVA_RATE * 100)


@app.route('/settings/test-email', methods=['POST'])
def test_email():
    """Send a test email"""
    email = request.form.get('email')
    
    if not email:
        flash('Veuillez fournir une adresse email.', 'error')
        return redirect(url_for('settings'))
    
    success, message = send_test_email(email)
    flash(message, 'success' if success else 'error')
    
    return redirect(url_for('settings'))


@app.route('/api/invoices', methods=['GET'])
def api_list_invoices():
    """API endpoint to list invoices"""
    invoices = Invoice.query.order_by(Invoice.date.desc()).all()
    return jsonify([{
        'id': inv.id,
        'invoice_number': inv.invoice_number,
        'client': inv.client.name,
        'date': inv.date.isoformat(),
        'amount_ht': inv.amount_ht,
        'amount_tva': inv.amount_tva,
        'amount_ttc': inv.amount_ttc,
        'sent': inv.sent_at is not None
    } for inv in invoices])


@app.route('/api/invoice/<int:invoice_id>', methods=['GET'])
def api_get_invoice(invoice_id):
    """API endpoint to get a specific invoice"""
    invoice = Invoice.query.get_or_404(invoice_id)
    return jsonify({
        'id': invoice.id,
        'invoice_number': invoice.invoice_number,
        'client': {
            'id': invoice.client.id,
            'name': invoice.client.name,
            'website': invoice.client.website,
            'emails': invoice.client.get_emails_list()
        },
        'date': invoice.date.isoformat(),
        'description': invoice.description,
        'amount_ht': invoice.amount_ht,
        'tva_rate': invoice.tva_rate,
        'amount_tva': invoice.amount_tva,
        'amount_ttc': invoice.amount_ttc,
        'pdf_path': invoice.pdf_path,
        'sent_at': invoice.sent_at.isoformat() if invoice.sent_at else None,
        'sent_to': invoice.sent_to
    })


# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('error.html',
                         error_code=404,
                         error_message="Page non trouvée",
                         company_name=Config.COMPANY_NAME), 404


@app.errorhandler(500)
def internal_error(error):
    try:
        db.session.rollback()
    except Exception:
        pass  # Ignore rollback errors to ensure error page is shown
    return render_template('error.html',
                         error_code=500,
                         error_message="Erreur interne du serveur",
                         company_name=Config.COMPANY_NAME), 500


if __name__ == '__main__':
    # Note: host='0.0.0.0' is needed for container deployments
    # In production, use a proper WSGI server like gunicorn (see Procfile)
    host = '127.0.0.1' if Config.DEBUG else '0.0.0.0'
    app.run(host=host, port=int(os.getenv('PORT', 5000)), debug=Config.DEBUG)
