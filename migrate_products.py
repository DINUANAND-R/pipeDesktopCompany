"""
Enhanced Database Migration Script
Adds category, brand, and description columns for expanded product support
"""
import sqlite3
import config

def migrate_to_products():
    """Add product category and brand support"""
    print("Starting enhanced product migration...")
    
    conn = sqlite3.connect(config.DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if pipes table needs new columns
        cursor.execute("PRAGMA table_info(pipes)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'category' not in columns:
            print("Adding category column to pipes table...")
            cursor.execute("ALTER TABLE pipes ADD COLUMN category TEXT DEFAULT 'Pipes'")
            # Set all existing items to 'Pipes' category
            cursor.execute("UPDATE pipes SET category = 'Pipes' WHERE category IS NULL")
        
        if 'brand' not in columns:
            print("Adding brand column to pipes table...")
            cursor.execute("ALTER TABLE pipes ADD COLUMN brand TEXT DEFAULT ''")
        
        if 'description' not in columns:
            print("Adding description column to pipes table...")
            cursor.execute("ALTER TABLE pipes ADD COLUMN description TEXT DEFAULT ''")
        
        if 'size_display' not in columns:
            print("Adding size_display column to pipes table...")
            cursor.execute("ALTER TABLE pipes ADD COLUMN size_display TEXT DEFAULT ''")
        
        conn.commit()
        print("✅ Product migration completed successfully!")
        print("\nNew features added:")
        print("  - Product categories (Pipes, Fittings, Valves, etc.)")
        print("  - Brand support")
        print("  - Product descriptions")
        print("  - Size display field")
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_to_products()
