# Pipe Inventory & Billing Desktop Application

A comprehensive standalone desktop application for pipe selling companies, featuring inventory management, customer management, billing system, and PDF invoice generation.

## Features

### 📦 Inventory Management
- Add, edit, and delete pipe items
- Track stock levels with automatic low stock alerts
- Search and filter pipes by name, type, or material
- Real-time stock quantity tracking
- Configurable reorder levels

### 👥 Customer Management
- Maintain customer database
- Store customer contact information and addresses
- Search customers by name or phone
- View complete customer details

### 🧾 Billing System
- Create invoices with multiple items
- Real-time cart management
- Multiple payment methods (Cash, Card, UPI, Bank Transfer, Cheque)
- Payment status tracking (Paid, Pending, Partial)
- Automatic stock deduction on invoice creation
- Professional PDF invoice generation

### 📈 Reports & Analytics
- **Sales Reports**: View sales summary with date range filtering
- **Inventory Reports**: Track inventory value and stock levels
- **Invoice History**: Complete invoice history with status filtering
- **Top Selling Products**: Identify best-performing items

### 📊 Dashboard
- Real-time inventory value tracking
- Low stock alerts
- Recent invoices display
- Sales summary statistics

## Technology Stack

- **UI Framework**: CustomTkinter (Modern, professional-looking interface)
- **Database**: SQLite (Lightweight, no server required)
- **PDF Generation**: ReportLab
- **Date Picker**: tkcalendar
- **Charts**: Matplotlib (for future analytics)

## Installation

### Prerequisites
- Python 3.8 or higher

### Setup Steps

1. **Navigate to the project directory**:
   ```bash
   cd e:\pipeApp
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

## Adding Sample Data

To test the application with sample data:

```bash
python add_sample_data.py
```

This will populate the database with:
- 8 sample pipe items
- 5 sample customers
- 3 sample invoices

## Project Structure

```
e:/pipeApp/
├── main.py                 # Application entry point
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── add_sample_data.py    # Sample data generator
├── database/
│   ├── __init__.py
│   ├── db_manager.py      # Database operations
│   └── models.py          # Database schema (not needed with SQLite)
├── ui/
│   ├── __init__.py
│   ├── main_window.py     # Main application window
│   ├── dashboard.py       # Dashboard view
│   ├── inventory.py       # Inventory management
│   ├── billing.py         # Billing/invoice creation
│   ├── customers.py       # Customer management
│   └── reports.py         # Reports and analytics
├── utils/
│   ├── __init__.py
│   ├── pdf_generator.py   # PDF invoice generation
│   └── validators.py      # Input validation
├── invoices/              # Generated PDF invoices (auto-created)
└── pipe_inventory.db      # SQLite database (auto-created)
```

## Configuration

Edit `config.py` to customize:

- **Company Information**: Name, address, phone, email
- **Currency**: Change currency symbol (default: ₹)
- **Tax Rate**: Set applicable tax rate
- **Theme**: Switch between dark/light mode
- **Invoice Prefix**: Customize invoice numbering
- **Low Stock Alert**: Adjust stock alert threshold

## Usage Guide

### Starting the Application

1. Run `python main.py`
2. The application will initialize the database on first run
3. The dashboard will be displayed by default

### Managing Inventory

1. Click **"Inventory"** in the sidebar
2. Click **"Add Pipe"** to add new items
3. Use the search bar to find specific pipes
4. Click **"Edit"** to modify pipe details
5. Click **"Delete"** to remove items (with confirmation)

### Managing Customers

1. Click **"Customers"** in the sidebar
2. Click **"Add Customer"** to add new customers
3. Use **"View"** to see complete customer details
4. Use **"Edit"** to update customer information

### Creating Invoices

1. Click **"Billing"** in the sidebar
2. Select a customer from the dropdown (or click ➕ to add new)
3. Search and select pipes to add to cart
4. Enter quantity and click **"Add to Cart"**
5. Review cart items and total amount
6. Select payment method and status
7. Click **"Generate Invoice"** to create and save PDF

### Viewing Reports

1. Click **"Reports"** in the sidebar
2. **Sales Report**: Select date range and view sales analytics
3. **Inventory Report**: View current stock levels and values
4. **Invoice History**: Filter invoices by payment status

## Database Schema

### Pipes Table
- id, name, type, diameter, length, material
- unit_price, stock_quantity, reorder_level, created_at

### Customers Table
- id, name, phone, email, address, created_at

### Invoices Table
- id, customer_id, invoice_number, date
- total_amount, payment_status, payment_method

### Invoice Items Table
- id, invoice_id, pipe_id, quantity, unit_price, subtotal

## Features in Detail

### Automatic Stock Management
- Stock is automatically reduced when invoices are created
- Low stock alerts appear on dashboard when stock falls below reorder level
- Stock status indicators (green/orange/red) for easy monitoring

### PDF Invoice Generation
- Professional invoice layout with company header
- Itemized list with specifications
- Automatic total calculation
- Payment status and method included
- Invoices saved in `invoices/` folder

### Input Validation
- Phone number validation (10-15 digits)
- Email format validation
- Positive number validation for prices and quantities
- Required field validation

### Theme Toggle
- Switch between dark and light modes
- Click **"Toggle Theme"** button in sidebar
- Preference is not persisted (resets on restart)

## Troubleshooting

### Application won't start
- Ensure Python 3.8+ is installed
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check for error messages in console

### Database errors
- Delete `pipe_inventory.db` and restart to recreate database
- Ensure write permissions in application directory

### PDF generation fails
- Ensure `invoices/` directory exists (created automatically)
- Check write permissions
- Verify ReportLab is installed correctly

## Future Enhancements

Potential features for future versions:
- User authentication and multi-user support
- Barcode/QR code generation for pipes
- Advanced analytics with charts and graphs
- Export reports to Excel/CSV
- Backup and restore functionality
- Email invoice delivery
- Multi-currency support
- Purchase order management

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the usage guide
3. Verify configuration settings in `config.py`

## License

This application is provided as-is for use by pipe selling companies.

## Version

Current Version: 1.0.0

---

**Developed with Python and CustomTkinter**
