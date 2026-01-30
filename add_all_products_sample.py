"""
Add sample products for all categories
Run this to populate your database with diverse products
"""
from database.db_manager import DatabaseManager

def add_sample_products():
    """Add sample products across all categories"""
    
    products = [
        # Pipes
        {"name": "PVC Pipe ½\"", "type_": "PVC", "category": "Pipes", "brand": "Astral", 
         "material": "PVC", "diameter": 0.5, "length": 6, "unit_price": 45.00, "cost_price": 35.00, 
         "stock_quantity": 100, "reorder_level": 20, "description": "Standard PVC pipe for water supply"},
        
        {"name": "CPVC Pipe 1\"", "type_": "CPVC", "category": "Pipes", "brand": "Supreme", 
         "material": "CPVC", "diameter": 1, "length": 6, "unit_price": 120.00, "cost_price": 95.00, 
         "stock_quantity": 75, "reorder_level": 15, "description": "Hot water resistant CPVC pipe"},
        
        {"name": "GI Pipe 2\"", "type_": "GI (Galvanized Iron)", "category": "Pipes", "brand": "Prince", 
         "material": "Galvanized Iron", "diameter": 2, "length": 6, "unit_price": 350.00, "cost_price": 280.00, 
         "stock_quantity": 40, "reorder_level": 10, "description": "Heavy duty galvanized iron pipe"},
        
        # Fittings
        {"name": "PVC Elbow 90° ½\"", "type_": "Elbow 90°", "category": "Fittings", "brand": "Astral", 
         "material": "PVC", "diameter": 0.5, "length": 0, "unit_price": 8.50, "cost_price": 6.00, 
         "stock_quantity": 200, "reorder_level": 50, "description": "90 degree elbow fitting"},
        
        {"name": "PVC Elbow 45° 1\"", "type_": "Elbow 45°", "category": "Fittings", "brand": "Finolex", 
         "material": "PVC", "diameter": 1, "length": 0, "unit_price": 12.00, "cost_price": 9.00, 
         "stock_quantity": 150, "reorder_level": 40, "description": "45 degree elbow fitting"},
        
        {"name": "PVC Tee 1\"", "type_": "Tee", "category": "Fittings", "brand": "Finolex", 
         "material": "PVC", "diameter": 1, "length": 0, "unit_price": 15.00, "cost_price": 11.00, 
         "stock_quantity": 150, "reorder_level": 40, "description": "T-junction fitting"},
        
        {"name": "CPVC Coupler ¾\"", "type_": "Coupler/Socket", "category": "Fittings", "brand": "Supreme", 
         "material": "CPVC", "diameter": 0.75, "length": 0, "unit_price": 12.00, "cost_price": 9.00, 
         "stock_quantity": 180, "reorder_level": 45, "description": "Pipe coupler/socket"},
        
        {"name": "PVC Union 1\"", "type_": "Union", "category": "Fittings", "brand": "Astral", 
         "material": "PVC", "diameter": 1, "length": 0, "unit_price": 25.00, "cost_price": 18.00, 
         "stock_quantity": 100, "reorder_level": 25, "description": "Union fitting for easy disconnection"},
        
        {"name": "PVC End Cap ½\"", "type_": "End Cap", "category": "Fittings", "brand": "Astral", 
         "material": "PVC", "diameter": 0.5, "length": 0, "unit_price": 5.00, "cost_price": 3.50, 
         "stock_quantity": 250, "reorder_level": 60, "description": "End cap for pipe termination"},
        
        # Valves
        {"name": "Ball Valve ½\"", "type_": "Ball Valve", "category": "Valves", "brand": "Ashirvad", 
         "material": "Brass", "diameter": 0.5, "length": 0, "unit_price": 85.00, "cost_price": 65.00, 
         "stock_quantity": 50, "reorder_level": 10, "description": "Brass ball valve with lever"},
        
        {"name": "Ball Valve 1\"", "type_": "Ball Valve", "category": "Valves", "brand": "Ashirvad", 
         "material": "Brass", "diameter": 1, "length": 0, "unit_price": 150.00, "cost_price": 115.00, 
         "stock_quantity": 35, "reorder_level": 8, "description": "1 inch brass ball valve"},
        
        {"name": "Gate Valve 1\"", "type_": "Gate Valve", "category": "Valves", "brand": "Prince", 
         "material": "Cast Iron", "diameter": 1, "length": 0, "unit_price": 150.00, "cost_price": 120.00, 
         "stock_quantity": 30, "reorder_level": 8, "description": "Heavy duty gate valve"},
        
        {"name": "Non-return Valve ¾\"", "type_": "Non-return Valve (NRV)", "category": "Valves", "brand": "Ashirvad", 
         "material": "Brass", "diameter": 0.75, "length": 0, "unit_price": 120.00, "cost_price": 95.00, 
         "stock_quantity": 40, "reorder_level": 10, "description": "Prevents backflow"},
        
        # Accessories
        {"name": "Pipe Clamp ½\"", "type_": "Pipe Clamp", "category": "Accessories", "brand": "Other", 
         "material": "Metal", "diameter": 0.5, "length": 0, "unit_price": 5.00, "cost_price": 3.50, 
         "stock_quantity": 300, "reorder_level": 100, "description": "Metal pipe clamp"},
        
        {"name": "Pipe Clamp 1\"", "type_": "Pipe Clamp", "category": "Accessories", "brand": "Other", 
         "material": "Metal", "diameter": 1, "length": 0, "unit_price": 8.00, "cost_price": 6.00, 
         "stock_quantity": 250, "reorder_level": 80, "description": "1 inch metal pipe clamp"},
        
        {"name": "Thread Tape", "type_": "Thread Tape (PTFE)", "category": "Accessories", "brand": "Other", 
         "material": "PTFE", "diameter": 0, "length": 0, "unit_price": 15.00, "cost_price": 10.00, 
         "stock_quantity": 250, "reorder_level": 75, "description": "PTFE thread sealing tape"},
        
        {"name": "Rubber Gasket Set", "type_": "Rubber Gasket", "category": "Accessories", "brand": "Other", 
         "material": "Rubber", "diameter": 0, "length": 0, "unit_price": 20.00, "cost_price": 14.00, 
         "stock_quantity": 200, "reorder_level": 50, "description": "Assorted rubber gaskets"},
        
        # Adhesives
        {"name": "PVC Solvent Cement 100ml", "type_": "PVC Solvent Cement", "category": "Adhesives", "brand": "Other", 
         "material": "Chemical", "diameter": 0, "length": 0, "unit_price": 45.00, "cost_price": 35.00, 
         "stock_quantity": 100, "reorder_level": 25, "description": "PVC pipe solvent cement"},
        
        {"name": "CPVC Glue 50ml", "type_": "CPVC Glue", "category": "Adhesives", "brand": "Other", 
         "material": "Chemical", "diameter": 0, "length": 0, "unit_price": 55.00, "cost_price": 42.00, 
         "stock_quantity": 80, "reorder_level": 20, "description": "CPVC pipe adhesive"},
        
        {"name": "M-Seal", "type_": "M-Seal", "category": "Adhesives", "brand": "Other", 
         "material": "Epoxy", "diameter": 0, "length": 0, "unit_price": 25.00, "cost_price": 18.00, 
         "stock_quantity": 150, "reorder_level": 40, "description": "Multipurpose sealant"},
        
        {"name": "Silicone Sealant", "type_": "Silicone Sealant", "category": "Adhesives", "brand": "Other", 
         "material": "Silicone", "diameter": 0, "length": 0, "unit_price": 65.00, "cost_price": 50.00, 
         "stock_quantity": 90, "reorder_level": 25, "description": "Waterproof silicone sealant"},
        
        # Tanks
        {"name": "Water Tank 500L", "type_": "Water Tank", "category": "Tanks", "brand": "Sintex", 
         "material": "Plastic", "diameter": 0, "length": 0, "unit_price": 3500.00, "cost_price": 3000.00, 
         "stock_quantity": 10, "reorder_level": 3, "description": "500 liter overhead water tank"},
        
        {"name": "Water Tank 1000L", "type_": "Overhead Tank", "category": "Tanks", "brand": "Sintex", 
         "material": "Plastic", "diameter": 0, "length": 0, "unit_price": 6000.00, "cost_price": 5200.00, 
         "stock_quantity": 5, "reorder_level": 2, "description": "1000 liter overhead tank"},
        
        {"name": "Float Valve", "type_": "Float Valve", "category": "Tanks", "brand": "Other", 
         "material": "Plastic", "diameter": 0, "length": 0, "unit_price": 120.00, "cost_price": 90.00, 
         "stock_quantity": 40, "reorder_level": 10, "description": "Automatic water level controller"},
        
        # Sanitary
        {"name": "Basin Tap", "type_": "Tap/Faucet", "category": "Sanitary", "brand": "Jain", 
         "material": "Brass", "diameter": 0, "length": 0, "unit_price": 250.00, "cost_price": 200.00, 
         "stock_quantity": 40, "reorder_level": 10, "description": "Chrome plated basin tap"},
        
        {"name": "Kitchen Tap", "type_": "Tap/Faucet", "category": "Sanitary", "brand": "Jain", 
         "material": "Brass", "diameter": 0, "length": 0, "unit_price": 350.00, "cost_price": 280.00, 
         "stock_quantity": 30, "reorder_level": 8, "description": "Kitchen sink tap"},
        
        {"name": "Health Faucet", "type_": "Health Faucet", "category": "Sanitary", "brand": "Jain", 
         "material": "Stainless Steel", "diameter": 0, "length": 0, "unit_price": 180.00, "cost_price": 140.00, 
         "stock_quantity": 60, "reorder_level": 15, "description": "Stainless steel health faucet"},
        
        {"name": "Shower Head", "type_": "Shower", "category": "Sanitary", "brand": "Jain", 
         "material": "Plastic", "diameter": 0, "length": 0, "unit_price": 220.00, "cost_price": 170.00, 
         "stock_quantity": 35, "reorder_level": 10, "description": "Overhead shower head"},
        
        {"name": "Bottle Trap", "type_": "Bottle Trap", "category": "Sanitary", "brand": "Other", 
         "material": "PVC", "diameter": 0, "length": 0, "unit_price": 85.00, "cost_price": 65.00, 
         "stock_quantity": 50, "reorder_level": 15, "description": "Wash basin bottle trap"},
        
        # Tools
        {"name": "Pipe Cutter", "type_": "Pipe Cutter", "category": "Tools", "brand": "Other", 
         "material": "Steel", "diameter": 0, "length": 0, "unit_price": 350.00, "cost_price": 280.00, 
         "stock_quantity": 15, "reorder_level": 5, "description": "Professional pipe cutting tool"},
        
        {"name": "Hacksaw with Blade", "type_": "Hacksaw", "category": "Tools", "brand": "Other", 
         "material": "Steel", "diameter": 0, "length": 0, "unit_price": 180.00, "cost_price": 140.00, 
         "stock_quantity": 25, "reorder_level": 8, "description": "Metal hacksaw with blade"},
        
        {"name": "Measuring Tape 5m", "type_": "Measuring Tape", "category": "Tools", "brand": "Other", 
         "material": "Steel", "diameter": 0, "length": 0, "unit_price": 120.00, "cost_price": 90.00, 
         "stock_quantity": 30, "reorder_level": 10, "description": "5 meter measuring tape"},
        
        {"name": "Plumbing Wrench Set", "type_": "Plumbing Wrench", "category": "Tools", "brand": "Other", 
         "material": "Steel", "diameter": 0, "length": 0, "unit_price": 450.00, "cost_price": 360.00, 
         "stock_quantity": 12, "reorder_level": 4, "description": "Professional wrench set"},
    ]
    
    print("=" * 60)
    print("Adding Sample Products Across All Categories")
    print("=" * 60)
    
    with DatabaseManager() as db:
        added_count = 0
        failed_count = 0
        
        for product in products:
            try:
                db.add_pipe(**product)
                print(f"✓ Added: {product['name']} ({product['category']})")
                added_count += 1
            except Exception as e:
                print(f"✗ Failed to add {product['name']}: {e}")
                failed_count += 1
    
    print("=" * 60)
    print(f"✅ Successfully added: {added_count} products")
    if failed_count > 0:
        print(f"❌ Failed: {failed_count} products")
    print("=" * 60)
    print("\nProduct Summary by Category:")
    print("  - Pipes: 3 products")
    print("  - Fittings: 6 products")
    print("  - Valves: 4 products")
    print("  - Accessories: 4 products")
    print("  - Adhesives: 4 products")
    print("  - Tanks: 3 products")
    print("  - Sanitary: 5 products")
    print("  - Tools: 4 products")
    print("\nYour inventory is now ready with diverse products!")

if __name__ == "__main__":
    add_sample_products()
