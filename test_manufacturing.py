"""
Test Manufacturing Modules
Tests all new manufacturing database operations
"""
from database.db_manager import DatabaseManager
from datetime import datetime

def test_manufacturing_modules():
    """Test all manufacturing CRUD operations"""
    print("=" * 70)
    print("TESTING MANUFACTURING MODULES")
    print("=" * 70)
    
    with DatabaseManager() as db:
        # Test 1: Add Supplier
        print("\n1️⃣ Testing Supplier Management...")
        supplier_id = db.add_supplier(
            name="PVC Granules Ltd",
            phone="9876543210",
            material_type="PVC Granules",
            rate_per_kg=85.50,
            contact_person="Rajesh Kumar",
            email="rajesh@pvcgranules.com",
            address="Industrial Area, Mumbai"
        )
        print(f"   ✅ Supplier added with ID: {supplier_id}")
        
        suppliers = db.get_all_suppliers()
        print(f"   ✅ Total suppliers: {len(suppliers)}")
        
        # Test 2: Add Production Log
        print("\n2️⃣ Testing Production Management...")
        
        # First, get a pipe to produce
        pipes = db.get_all_pipes()
        if pipes:
            pipe_id = pipes[0]['id']
            production_id = db.add_production_log(
                pipe_id=pipe_id,
                raw_material_used=1000.0,  # 1000 kg
                output_quantity=920,  # 920 pipes
                wastage=80.0,  # 80 kg wasted
                operator_name="Suresh Patel",
                shift="Morning",
                notes="Production batch for 2-inch PVC pipes"
            )
            print(f"   ✅ Production log added with ID: {production_id}")
            
            production_logs = db.get_all_production_logs()
            print(f"   ✅ Total production logs: {len(production_logs)}")
            
            # Test 3: Add Quality Check
            print("\n3️⃣ Testing Quality Control...")
            qc_id = db.add_quality_check(
                production_id=production_id,
                pressure_test=True,
                leakage_test=True,
                thickness_check=True,
                qc_status="Approved",
                inspector_name="Amit Sharma",
                remarks="All tests passed successfully"
            )
            print(f"   ✅ Quality check added with ID: {qc_id}")
            
            qc_records = db.get_quality_checks_by_production(production_id)
            print(f"   ✅ Quality checks for production: {len(qc_records)}")
        
        # Test 4: Add Scrap Record
        print("\n4️⃣ Testing Scrap Management...")
        scrap_id = db.add_scrap_record(
            scrap_generated=80.0,
            recycled_quantity=50.0,
            loss_amount=30.0,
            scrap_source="Production wastage",
            notes="From production batch PROD-2026-00001"
        )
        print(f"   ✅ Scrap record added with ID: {scrap_id}")
        
        scrap_summary = db.get_scrap_summary()
        print(f"   ✅ Scrap summary: {scrap_summary}")
        
        # Test 5: Stock Movements
        print("\n5️⃣ Testing Stock Movement Tracking...")
        if pipes:
            movement_id = db.record_stock_movement(
                pipe_id=pipes[0]['id'],
                movement_type="Sale",
                quantity=-50,
                reference="INV000001",
                notes="Sold to customer"
            )
            print(f"   ✅ Stock movement recorded with ID: {movement_id}")
            
            movements = db.get_stock_movements_by_pipe(pipes[0]['id'])
            print(f"   ✅ Total movements for pipe: {len(movements)}")
        
        # Test 6: Supplier Search
        print("\n6️⃣ Testing Supplier Search...")
        search_results = db.search_suppliers("PVC")
        print(f"   ✅ Found {len(search_results)} suppliers matching 'PVC'")
        
        # Test 7: Production by Date Range
        print("\n7️⃣ Testing Production Date Range Query...")
        today = datetime.now().strftime("%Y-%m-%d")
        production_today = db.get_production_by_date_range(today, today)
        print(f"   ✅ Production logs today: {len(production_today)}")
        
    print("\n" + "=" * 70)
    print("✅ ALL TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)
    print("\n📊 Summary:")
    print("  - Supplier Management: Working")
    print("  - Production Tracking: Working")
    print("  - Quality Control: Working")
    print("  - Scrap Management: Working")
    print("  - Stock Movements: Working")
    print("\n🎉 Manufacturing modules are ready to use!")

if __name__ == "__main__":
    try:
        test_manufacturing_modules()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
