"""
Configuration module for PARVATI INDIA Invoice SaaS
Loads configuration from environment variables for security
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Application Configuration
class Config:
    # Flask Configuration
    # Generate a random secret key if not provided (for development only)
    # In production, always set the SECRET_KEY environment variable
    SECRET_KEY = os.getenv('SECRET_KEY') or os.urandom(32).hex()
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Database Configuration
    DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///invoices.db')
    
    # Email Configuration (SMTP)
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    SENDER_EMAIL = os.getenv('SENDER_EMAIL', '')
    
    # Company Information
    COMPANY_NAME = "PARVATI INDIA"
    COMPANY_WEBSITE = "https://parvati-india.fr/"
    COMPANY_LOGO_URL = "https://parvati-india.fr/wp-content/uploads/2023/10/LOGO-PARVATI-INDIA-2.png"
    
    # TVA Rate (French VAT)
    TVA_RATE = 0.20  # 20%
    
    # Clients Configuration
    CLIENTS = {
        "ASPM DANSE": {
            "website": "https://www.aspm-danse.com/",
            "emails": ["mucignatothierry@aol.com", "aspm.danse33@gmail.com"]
        },
        "MJC CL2V": {
            "website": "https://mjccl2v.fr/",
            "emails": ["direction@mjccl2v.fr", "secretariat@mjccl2v.fr"]
        }
    }


# Validate required email configuration
def validate_email_config():
    """Check if email configuration is complete"""
    required = ['SMTP_USERNAME', 'SMTP_PASSWORD', 'SENDER_EMAIL']
    missing = [var for var in required if not getattr(Config, var)]
    return len(missing) == 0, missing
