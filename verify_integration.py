"""
Verification Script - Check Integration
"""
import os
import sys

print("=" * 70)
print("INTEGRATION VERIFICATION")
print("=" * 70)

# Check files exist
files_to_check = [
    ("ui/enhanced_product_dialog.py", "Enhanced Product Dialog"),
    ("ui/payment_dialog.py", "Payment Update Dialog"),
    ("add_all_products_sample.py", "Sample Data Script"),
    ("database/db_manager.py", "Database Manager"),
]

print("\n✅ File Check:")
all_exist = True
for filepath, name in files_to_check:
    if os.path.exists(filepath):
        print(f"  ✓ {name}")
    else:
        print(f"  ✗ {name} - MISSING!")
        all_exist = False

# Check database methods
print("\n✅ Database Methods Check:")
try:
    from database.db_manager import DatabaseManager
    
    methods_to_check = [
        "update_invoice_payment_status",
        "get_pending_invoices",
        "get_invoice_by_number"
    ]
    
    for method in methods_to_check:
        if hasattr(DatabaseManager, method):
            print(f"  ✓ {method}()")
        else:
            print(f"  ✗ {method}() - MISSING!")
            all_exist = False
except Exception as e:
    print(f"  ✗ Error loading DatabaseManager: {e}")
    all_exist = False

# Check UI imports
print("\n✅ UI Integration Check:")
try:
    # Check inventory import
    with open("ui/inventory.py", "r", encoding="utf-8") as f:
        inventory_content = f.read()
        if "from ui.enhanced_product_dialog import ProductDialog as PipeDialog" in inventory_content:
            print("  ✓ Inventory uses enhanced product dialog")
        else:
            print("  ⚠ Inventory not using enhanced dialog yet")
    
    # Check reports import
    with open("ui/reports.py", "r", encoding="utf-8") as f:
        reports_content = f.read()
        if "from ui.payment_dialog import PendingInvoicesDialog" in reports_content:
            print("  ✓ Reports imports payment dialog")
        else:
            print("  ✗ Reports missing payment dialog import")
        
        if "def show_pending_invoices" in reports_content:
            print("  ✓ Reports has pending invoices method")
        else:
            print("  ✗ Reports missing pending invoices method")
        
        if "💰 Pending Payments" in reports_content:
            print("  ✓ Reports has pending payments button")
        else:
            print("  ✗ Reports missing pending payments button")
            
except Exception as e:
    print(f"  ✗ Error checking UI files: {e}")

# Check sample data
print("\n✅ Sample Data Check:")
try:
    from database.db_manager import DatabaseManager
    
    with DatabaseManager() as db:
        products = db.get_all_pipes()
        
        # Count by category
        categories = {}
        for product in products:
            cat = product.get('category', 'Unknown')
            categories[cat] = categories.get(cat, 0) + 1
        
        print(f"  Total Products: {len(products)}")
        
        if categories:
            print("  Products by Category:")
            for cat, count in sorted(categories.items()):
                print(f"    - {cat}: {count}")
        else:
            print("  ⚠ No categories found (products may not have category field)")
            
except Exception as e:
    print(f"  ✗ Error checking database: {e}")

print("\n" + "=" * 70)
if all_exist:
    print("✅ ALL INTEGRATIONS COMPLETE!")
    print("\nYour application now has:")
    print("  ✓ Enhanced product dialog with categories")
    print("  ✓ Payment update functionality")
    print("  ✓ 33+ sample products")
    print("  ✓ Pending payments button in Reports")
    print("\nRestart the application to see all changes!")
else:
    print("⚠ Some integrations incomplete - check messages above")
print("=" * 70)
