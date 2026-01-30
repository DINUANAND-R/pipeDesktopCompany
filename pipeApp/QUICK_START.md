# Quick Start Guide - Pipe Inventory & Billing System

## 🚀 Getting Started

### First Time Setup
1. Open terminal/command prompt
2. Navigate to the project folder:
   ```
   cd e:\pipeApp
   ```
3. Install dependencies (if not already done):
   ```
   pip install -r requirements.txt
   ```
4. Run the application:
   ```
   python main.py
   ```

### Adding Sample Data (Recommended for Testing)
```
python add_sample_data.py
```
This adds 8 pipes, 5 customers, and 3 invoices for testing.

---

## 📋 Common Tasks

### Adding a New Pipe to Inventory
1. Click **"Inventory"** in the sidebar
2. Click **"Add Pipe"** button
3. Fill in the details:
   - Pipe Name (e.g., "PVC Pipe - Standard")
   - Type (e.g., "PVC")
   - Material (e.g., "Polyvinyl Chloride")
   - Diameter in mm (e.g., 25.4)
   - Length in meters (e.g., 6.0)
   - Unit Price (e.g., 150.00)
   - Stock Quantity (e.g., 100)
   - Reorder Level (e.g., 20)
4. Click **"Save"**

### Adding a New Customer
1. Click **"Customers"** in the sidebar
2. Click **"Add Customer"** button
3. Fill in the details:
   - Customer Name (required)
   - Phone Number (required, 10-15 digits)
   - Email (optional)
   - Address (optional)
4. Click **"Save"**

### Creating an Invoice
1. Click **"Billing"** in the sidebar
2. Select a customer from dropdown (or click ➕ to add new)
3. Search for pipes in the left panel
4. Enter quantity and click **"Add to Cart"**
5. Repeat for all items
6. Review cart in right panel
7. Select payment method (Cash/Card/UPI/etc.)
8. Select payment status (Paid/Pending/Partial)
9. Click **"Generate Invoice"**
10. PDF will be saved in `invoices/` folder
11. Click "Yes" to open the PDF immediately

### Viewing Reports
1. Click **"Reports"** in the sidebar
2. Choose a tab:
   - **Sales Report**: Select date range and click "Generate Report"
   - **Inventory Report**: View automatically
   - **Invoice History**: Filter by payment status

---

## 💡 Tips & Tricks

### Search Functionality
- **Inventory**: Type in search box to filter by name, type, or material
- **Customers**: Search by name or phone number
- **Billing**: Search pipes while creating invoice

### Stock Alerts
- Dashboard shows low stock items automatically
- Orange/Red indicators show items needing reorder
- Configure alert threshold in `config.py`

### Theme Toggle
- Click **"Toggle Theme"** button in sidebar
- Switch between dark and light modes
- Preference resets on restart

### Invoice Numbering
- Invoices are automatically numbered (INV000001, INV000002, etc.)
- Change prefix in `config.py` (INVOICE_PREFIX)

---

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# Company Information
COMPANY_NAME = "Your Pipe Company"
COMPANY_ADDRESS = "123 Business Street, City, State, ZIP"
COMPANY_PHONE = "+1 (555) 123-4567"
COMPANY_EMAIL = "info@pipecompany.com"

# Currency
CURRENCY_SYMBOL = "₹"  # Change to $ or other

# Tax Rate
TAX_RATE = 0.0  # 0% tax, change to 0.18 for 18% GST

# Invoice Prefix
INVOICE_PREFIX = "INV"  # Change to "PI" for "PI000001"

# Theme
THEME_MODE = "dark"  # or "light"
```

---

## 🔧 Troubleshooting

### Application won't start
- Check Python version: `python --version` (need 3.8+)
- Reinstall dependencies: `pip install -r requirements.txt`

### Can't generate PDF
- Check if `invoices/` folder exists (created automatically)
- Ensure write permissions in application folder

### Database errors
- Delete `pipe_inventory.db` file
- Restart application (database will be recreated)

### Stock not updating
- Stock reduces automatically when invoice is created
- Check if invoice was successfully generated
- Verify in Inventory view

---

## 📁 File Locations

- **Database**: `e:\pipeApp\pipe_inventory.db`
- **Invoices**: `e:\pipeApp\invoices\`
- **Configuration**: `e:\pipeApp\config.py`

---

## 🎯 Workflow Example

**Complete workflow for a sale:**

1. **Add Customer** (if new)
   - Customers → Add Customer → Fill details → Save

2. **Check Inventory**
   - Inventory → Search for required pipes
   - Verify stock availability

3. **Create Invoice**
   - Billing → Select customer
   - Add items to cart
   - Set payment details
   - Generate Invoice

4. **Verify**
   - Dashboard shows updated stock
   - Invoice appears in Reports → Invoice History
   - PDF saved in invoices folder

---

## 📞 Quick Reference

| Action | Location | Button |
|--------|----------|--------|
| Add Pipe | Inventory | ➕ Add Pipe |
| Add Customer | Customers | ➕ Add Customer |
| Create Invoice | Billing | Generate Invoice |
| View Sales | Reports | Sales Report tab |
| Check Stock | Dashboard | Low Stock Alerts |
| Search Pipes | Inventory | 🔍 Search box |

---

## 🎨 UI Elements

- **Green** = Good stock level
- **Orange** = Low stock (near reorder level)
- **Red** = Out of stock or critical
- **Paid** = Green text
- **Pending** = Orange text

---

**Need Help?** Check the full README.md for detailed documentation.
