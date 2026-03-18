"""
Configuration settings for Pipe Inventory & Billing Application
"""
import os

# Application Information
APP_NAME = "Ajantha plast & Sri Ambal Pipes"
APP_VERSION = "2.0.0"
COMPANY_NAME = "Ajantha Irrigations & Sri Ambal Pipes"
COMPANY_ADDRESS = "123 Business Street, City, State, ZIP"
COMPANY_PHONE = "+1 (555) 123-4567"
COMPANY_EMAIL = "info@pipecompany.com"
COMPANY_LOGO_PATH = ""  # Path to company logo image (optional)

# Database Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "pipe_inventory.db")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")

# UI Theme Configuration
THEME_MODE = "dark"  # "dark" or "light"
COLOR_THEME = "blue"  # "blue", "green", "dark-blue"

# Application Window Settings
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 800
MIN_WINDOW_WIDTH = 1200
MIN_WINDOW_HEIGHT = 700

# Invoice Settings
INVOICE_PREFIX = "INV"
CURRENCY_SYMBOL = "₹"  # Change to $ or other currency as needed

# Tax Settings (GST)
ENABLE_GST = True
GST_RATE = 0.18  # 18% GST (change as needed)
CGST_RATE = 0.09  # 9% CGST (half of GST)
SGST_RATE = 0.09  # 9% SGST (half of GST)
IGST_RATE = 0.18  # 18% IGST (for inter-state)

# Discount Settings
ENABLE_DISCOUNT = True
MAX_DISCOUNT_PERCENT = 50  # Maximum discount percentage allowed

# Low Stock Alert Threshold
LOW_STOCK_MULTIPLIER = 1.5  # Alert when stock is 1.5x reorder level or below

# Date Format
DATE_FORMAT = "%Y-%m-%d"
DISPLAY_DATE_FORMAT = "%d-%m-%Y"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DISPLAY_DATETIME_FORMAT = "%d-%m-%Y %I:%M %p"

# PDF Settings
PDF_PAGE_SIZE = "A4"
PDF_FONT = "Helvetica"
PDF_FONT_SIZE = 10

# Image Settings
IMAGES_DIR = os.path.join(BASE_DIR, "product_images")
MAX_IMAGE_SIZE_MB = 5  # Maximum image file size in MB
ALLOWED_IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif']

# Security Settings
SESSION_TIMEOUT_MINUTES = 60
PASSWORD_MIN_LENGTH = 6
ENABLE_AUTHENTICATION = True  # Set to False to disable login

# Product Categories and Options
PRODUCT_CATEGORIES = {
    'Pipes': ['PVC', 'CPVC', 'UPVC', 'GI (Galvanized Iron)', 'HDPE', 'PPR'],
    'Fittings': ['Elbow 90°', 'Elbow 45°', 'Tee', 'Reducer', 'Coupler/Socket', 'Union', 
                 'End Cap', 'Cross', 'Bend', 'Bush', 'Nipple', 'Flange'],
    'Valves': ['Ball Valve', 'Gate Valve', 'Non-return Valve (NRV)', 'Check Valve', 
               'Angle Valve', 'Stop Cock'],
    'Accessories': ['Pipe Clamp', 'Pipe Hanger', 'Rubber Gasket', 'Washer', 'O-ring', 
                    'Thread Tape (PTFE)', 'Screws & Fasteners'],
    'Adhesives': ['PVC Solvent Cement', 'CPVC Glue', 'Thread Sealant', 'Silicone Sealant', 'M-Seal'],
    'Tanks': ['Water Tank', 'Overhead Tank', 'Underground Tank', 'Float Valve', 'Tank Connector'],
    'Sanitary': ['Tap/Faucet', 'Shower', 'Health Faucet', 'Sink Pipe', 'Bottle Trap', 
                 'Floor Trap', 'WC Connector'],
    'Tools': ['Pipe Cutter', 'Threading Tool', 'Hacksaw', 'Measuring Tape', 'Plumbing Wrench']
}

# Common Brands
BRANDS = [
    'Astral',
    'Supreme',
    'Finolex',
    'Ashirvad',
    'Prince',
    'Jain',
    'Sintex',
    'Other'
]

# Standard Pipe/Fitting Sizes
STANDARD_SIZES = [
    '½"',
    '¾"',
    '1"',
    '1½"',
    '2"',
    '3"',
    '4"',
    '6"',
    'Custom'
]

# Standard Pipe Lengths (in meters)
STANDARD_LENGTHS = [3.0, 6.0]
