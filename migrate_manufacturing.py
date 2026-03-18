"""
Database Migration Script for Manufacturing Modules
Migrates existing database to add all manufacturing tables and fields
"""
from database.db_manager import DatabaseManager

def migrate_manufacturing_schema():
    """Run migration to add manufacturing tables and fields"""
    print("=" * 60)
    print("MANUFACTURING SCHEMA MIGRATION")
    print("=" * 60)
    
    try:
        # Initialize database with new schema
        db = DatabaseManager()
        db.initialize_database()
        
        print("\n✅ Migration completed successfully!")
        print("\nNew tables created:")
        print("  - suppliers")
        print("  - production_logs")
        print("  - quality_checks")
        print("  - scrap_management")
        print("  - stock_movements")
        
        print("\nNew columns added to pipes table:")
        print("  - pressure_rating")
        print("  - color")
        print("  - manufacturer_batch_no")
        print("  - gst_percent")
        print("  - warehouse_location")
        print("  - last_updated")
        print("  - damaged_quantity")
        print("  - returned_quantity")
        
        print("\nNew columns added to customers table:")
        print("  - customer_type")
        print("  - gst_number")
        print("  - outstanding_balance")
        print("  - total_purchases")
        
        print("\nNew columns added to users table:")
        print("  - permissions")
        
        print("\n" + "=" * 60)
        print("Database is ready for manufacturing operations!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    migrate_manufacturing_schema()
