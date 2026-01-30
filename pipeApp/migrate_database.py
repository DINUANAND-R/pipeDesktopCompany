"""
Database Migration Script
Adds new columns to existing database for enhanced features
"""
import sqlite3
import os
import config

def migrate_database():
    """Add new columns to existing tables"""
    print("Starting database migration...")
    
    conn = sqlite3.connect(config.DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if pipes table needs migration
        cursor.execute("PRAGMA table_info(pipes)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'image_path' not in columns:
            print("Adding image_path column to pipes table...")
            cursor.execute("ALTER TABLE pipes ADD COLUMN image_path TEXT")
        
        if 'cost_price' not in columns:
            print("Adding cost_price column to pipes table...")
            cursor.execute("ALTER TABLE pipes ADD COLUMN cost_price REAL DEFAULT 0")
        
        # Check if invoices table needs migration
        cursor.execute("PRAGMA table_info(invoices)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'subtotal' not in columns:
            print("Adding GST and discount columns to invoices table...")
            cursor.execute("ALTER TABLE invoices ADD COLUMN subtotal REAL DEFAULT 0")
            cursor.execute("ALTER TABLE invoices ADD COLUMN discount_type TEXT DEFAULT 'none'")
            cursor.execute("ALTER TABLE invoices ADD COLUMN discount_value REAL DEFAULT 0")
            cursor.execute("ALTER TABLE invoices ADD COLUMN discount_amount REAL DEFAULT 0")
            cursor.execute("ALTER TABLE invoices ADD COLUMN gst_amount REAL DEFAULT 0")
            cursor.execute("ALTER TABLE invoices ADD COLUMN cgst_amount REAL DEFAULT 0")
            cursor.execute("ALTER TABLE invoices ADD COLUMN sgst_amount REAL DEFAULT 0")
            
            # Update existing invoices to have subtotal = total_amount
            cursor.execute("UPDATE invoices SET subtotal = total_amount WHERE subtotal = 0")
        
        # Create users table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        """)
        
        # Create settings table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create default admin user if not exists
        cursor.execute("SELECT COUNT(*) as count FROM users")
        if cursor.fetchone()[0] == 0:
            print("Creating default admin user...")
            import hashlib
            default_password = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute("""
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES ('admin', ?, 'Administrator', 'admin')
            """, (default_password,))
        
        conn.commit()
        print("✅ Database migration completed successfully!")
        print("\nDefault login credentials:")
        print("  Username: admin")
        print("  Password: admin123")
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
