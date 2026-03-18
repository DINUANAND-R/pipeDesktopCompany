"""
Quick test script to check dashboard data
"""
from database.db_manager import DatabaseManager

print("=" * 60)
print("DASHBOARD DATA TEST")
print("=" * 60)

with DatabaseManager() as db:
    # Check products
    pipes = db.get_all_pipes()
    print(f"\n📦 Total products in inventory: {len(pipes)}")
    
    # Check low stock
    low_stock = db.get_low_stock_pipes()
    print(f"⚠️  Low stock items: {len(low_stock)}")
    
    if low_stock:
        print("\nLow Stock Items:")
        for pipe in low_stock[:5]:
            print(f"  - {pipe['name']}: Stock={pipe['stock_quantity']}, Reorder={pipe['reorder_level']}")
    
    # Check invoices
    invoices = db.get_recent_invoices(limit=8)
    print(f"\n📋 Recent invoices: {len(invoices)}")
    
    if invoices:
        print("\nRecent Transactions:")
        for inv in invoices[:5]:
            print(f"  - {inv['invoice_number']}: {inv['customer_name']} - ₹{inv['total_amount']:,.2f} ({inv['payment_status']})")
    
    # Check health metrics
    print(f"\n💰 Total inventory value: ₹{db.get_total_inventory_value():,.2f}")
    
    sales = db.get_sales_summary()
    print(f"📈 Total sales: ₹{sales.get('total_sales', 0) or 0:,.2f}")
    print(f"🔔 Pending payments: ₹{sales.get('pending_amount', 0) or 0:,.2f}")

print("\n" + "=" * 60)
print("If all counts are 0, you need to:")
print("  1. Add products via Product Inventory menu")
print("  2. Create invoices via Create Invoice menu")
print("=" * 60)
