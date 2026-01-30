"""
Database Manager for Pipe Inventory & Billing System
Handles all database operations and CRUD functionality
"""
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import config


class DatabaseManager:
    def __init__(self, db_path: str = config.DATABASE_PATH):
        """Initialize database connection"""
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        
    def connect(self):
        """Establish database connection"""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
        
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if self.connection:
            if exc_type is None:
                self.connection.commit()
            else:
                self.connection.rollback()
            self.close()
    
    def initialize_database(self):
        """Create all tables if they don't exist"""
        self.connect()
        
        # Pipes/Products table with flexible support
        # We're keeping the table name 'pipes' for backward compatibility
        # but extending it to support all products
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS pipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT DEFAULT 'Pipes',
                type TEXT NOT NULL,
                brand TEXT,
                diameter REAL DEFAULT 0,
                length REAL DEFAULT 0,
                material TEXT NOT NULL,
                specifications TEXT,
                unit_price REAL NOT NULL,
                cost_price REAL DEFAULT 0,
                stock_quantity INTEGER NOT NULL DEFAULT 0,
                reorder_level INTEGER NOT NULL DEFAULT 10,
                image_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Check if we need to migrate existing table
        self._check_and_migrate_schema()
        
    def _check_and_migrate_schema(self):
        """Check if existing tables need columns added"""
        try:
            # Check pipes table columns
            self.cursor.execute("PRAGMA table_info(pipes)")
            columns = [info['name'] for info in self.cursor.fetchall()]
            
            # Add category if missing
            if 'category' not in columns:
                print("Migrating database: Adding category column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN category TEXT DEFAULT 'Pipes'")
            
            # Add brand if missing
            if 'brand' not in columns:
                print("Migrating database: Adding brand column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN brand TEXT")
                
            # Add specifications if missing
            if 'specifications' not in columns:
                print("Migrating database: Adding specifications column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN specifications TEXT")
                
        except Exception as e:
            print(f"Migration warning: {e}")

        
        # Customers table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Invoices table with GST and discount
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                invoice_number TEXT UNIQUE NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                subtotal REAL NOT NULL,
                discount_type TEXT DEFAULT 'none',
                discount_value REAL DEFAULT 0,
                discount_amount REAL DEFAULT 0,
                gst_amount REAL DEFAULT 0,
                cgst_amount REAL DEFAULT 0,
                sgst_amount REAL DEFAULT 0,
                total_amount REAL NOT NULL,
                payment_status TEXT NOT NULL DEFAULT 'Pending',
                payment_method TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)
        
        # Invoice items table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                pipe_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id),
                FOREIGN KEY (pipe_id) REFERENCES pipes(id)
            )
        """)
        
        # Transactions table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                payment_method TEXT NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id)
            )
        """)
        
        # Users table for authentication
        self.cursor.execute("""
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
        
        # Settings table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create default admin user if not exists
        self.cursor.execute("SELECT COUNT(*) as count FROM users")
        if self.cursor.fetchone()['count'] == 0:
            import hashlib
            default_password = hashlib.sha256("admin123".encode()).hexdigest()
            self.cursor.execute("""
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES ('admin', ?, 'Administrator', 'admin')
            """, (default_password,))
        
        self.connection.commit()
        self.close()
    
    # ==================== PIPE OPERATIONS ====================
    
    def add_pipe(self, name: str, type_: str, diameter: float = 0, length: float = 0, 
                 material: str = "", unit_price: float = 0, stock_quantity: int = 0, 
                 reorder_level: int = 10, image_path: str = "", cost_price: float = 0,
                 category: str = "Pipes", brand: str = "", specifications: str = "") -> int:
        """Add a new product to inventory"""
        self.cursor.execute("""
            INSERT INTO pipes (name, type, diameter, length, material, unit_price, 
                             stock_quantity, reorder_level, image_path, cost_price,
                             category, brand, specifications)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, type_, diameter, length, material, unit_price, 
              stock_quantity, reorder_level, image_path, cost_price,
              category, brand, specifications))
        self.connection.commit()
        return self.cursor.lastrowid
    
    def get_all_pipes(self) -> List[Dict]:
        """Get all pipes from inventory"""
        self.cursor.execute("SELECT * FROM pipes ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_pipe_by_id(self, pipe_id: int) -> Optional[Dict]:
        """Get a specific pipe by ID"""
        self.cursor.execute("SELECT * FROM pipes WHERE id = ?", (pipe_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def update_pipe(self, pipe_id: int, **kwargs) -> bool:
        """Update product information"""
        allowed_fields = ['name', 'type', 'diameter', 'length', 'material', 
                         'unit_price', 'stock_quantity', 'reorder_level', 'image_path', 
                         'cost_price', 'category', 'brand', 'specifications']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [pipe_id]
        
        self.cursor.execute(f"UPDATE pipes SET {set_clause} WHERE id = ?", values)
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def delete_pipe(self, pipe_id: int) -> bool:
        """Delete a pipe from inventory"""
        self.cursor.execute("DELETE FROM pipes WHERE id = ?", (pipe_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def search_pipes(self, search_term: str) -> List[Dict]:
        """Search pipes by name, type, or material"""
        search_pattern = f"%{search_term}%"
        self.cursor.execute("""
            SELECT * FROM pipes 
            WHERE name LIKE ? OR type LIKE ? OR material LIKE ? OR brand LIKE ? OR category LIKE ?
            ORDER BY name
        """, (search_pattern, search_pattern, search_pattern, search_pattern, search_pattern))
        return [dict(row) for row in self.cursor.fetchall()]

    def search_pipes_advanced(self, search_term: str = "", category: str = "", brand: str = ""):
        """Advanced search with category and brand filters"""
        query = "SELECT * FROM pipes WHERE 1=1"
        params = []
        
        if search_term:
            query += " AND (name LIKE ? OR type LIKE ? OR material LIKE ? OR description LIKE ?)"
            search_pattern = f"%{search_term}%"
            params.extend([search_pattern, search_pattern, search_pattern, search_pattern])
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        if brand:
            query += " AND brand = ?"
            params.append(brand)
        
        query += " ORDER BY name"
        
        self.cursor.execute(query, params)
        return [dict(row) for row in self.cursor.fetchall()]

    def get_pipes_by_category(self, category: str):
        """Get all products by category"""
        self.cursor.execute("""
            SELECT * FROM pipes 
            WHERE category = ?
            ORDER BY name
        """, (category,))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_all_categories(self):
        """Get list of all categories in use"""
        self.cursor.execute("""
            SELECT DISTINCT category FROM pipes 
            WHERE category IS NOT NULL AND category != ''
            ORDER BY category
        """)
        return [row['category'] for row in self.cursor.fetchall()]
    
    def get_low_stock_pipes(self) -> List[Dict]:
        """Get pipes with low stock (below or at reorder level)"""
        self.cursor.execute("""
            SELECT * FROM pipes 
            WHERE stock_quantity <= reorder_level * ?
            ORDER BY stock_quantity ASC
        """, (config.LOW_STOCK_MULTIPLIER,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def update_stock(self, pipe_id: int, quantity_change: int) -> bool:
        """Update stock quantity (positive to add, negative to reduce)"""
        self.cursor.execute("""
            UPDATE pipes 
            SET stock_quantity = stock_quantity + ? 
            WHERE id = ?
        """, (quantity_change, pipe_id))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    # ==================== CUSTOMER OPERATIONS ====================
    
    def add_customer(self, name: str, phone: str, email: str = "", address: str = "") -> int:
        """Add a new customer"""
        self.cursor.execute("""
            INSERT INTO customers (name, phone, email, address)
            VALUES (?, ?, ?, ?)
        """, (name, phone, email, address))
        self.connection.commit()
        return self.cursor.lastrowid
    
    def get_all_customers(self) -> List[Dict]:
        """Get all customers"""
        self.cursor.execute("SELECT * FROM customers ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_customer_by_id(self, customer_id: int) -> Optional[Dict]:
        """Get a specific customer by ID"""
        self.cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def update_customer(self, customer_id: int, **kwargs) -> bool:
        """Update customer information"""
        allowed_fields = ['name', 'phone', 'email', 'address']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [customer_id]
        
        self.cursor.execute(f"UPDATE customers SET {set_clause} WHERE id = ?", values)
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def delete_customer(self, customer_id: int) -> bool:
        """Delete a customer"""
        self.cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def search_customers(self, search_term: str) -> List[Dict]:
        """Search customers by name or phone"""
        search_pattern = f"%{search_term}%"
        self.cursor.execute("""
            SELECT * FROM customers 
            WHERE name LIKE ? OR phone LIKE ?
            ORDER BY name
        """, (search_pattern, search_pattern))
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ==================== INVOICE OPERATIONS ====================
    
    def create_invoice(self, customer_id: int, items: List[Dict], 
                      payment_status: str = "Pending", payment_method: str = "",
                      discount_type: str = "none", discount_value: float = 0) -> Tuple[int, str]:
        """
        Create a new invoice with items, GST, and discount support
        items: List of dicts with keys: pipe_id, quantity, unit_price
        discount_type: 'none', 'percentage', or 'fixed'
        discount_value: discount percentage (0-100) or fixed amount
        Returns: (invoice_id, invoice_number)
        """
        # Generate invoice number
        self.cursor.execute("SELECT COUNT(*) as count FROM invoices")
        count = self.cursor.fetchone()['count']
        invoice_number = f"{config.INVOICE_PREFIX}{count + 1:06d}"
        
        # Calculate subtotal
        subtotal = sum(item['quantity'] * item['unit_price'] for item in items)
        
        # Calculate discount
        discount_amount = 0
        if discount_type == "percentage" and discount_value > 0:
            discount_amount = subtotal * (discount_value / 100)
        elif discount_type == "fixed" and discount_value > 0:
            discount_amount = discount_value
        
        # Amount after discount
        amount_after_discount = subtotal - discount_amount
        
        # Calculate GST
        gst_amount = 0
        cgst_amount = 0
        sgst_amount = 0
        
        if config.ENABLE_GST:
            cgst_amount = amount_after_discount * config.CGST_RATE
            sgst_amount = amount_after_discount * config.SGST_RATE
            gst_amount = cgst_amount + sgst_amount
        
        # Calculate total
        total_amount = amount_after_discount + gst_amount
        
        # Create invoice
        self.cursor.execute("""
            INSERT INTO invoices (customer_id, invoice_number, subtotal,
                                discount_type, discount_value, discount_amount,
                                gst_amount, cgst_amount, sgst_amount, total_amount,
                                payment_status, payment_method)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (customer_id, invoice_number, subtotal, discount_type, discount_value,
              discount_amount, gst_amount, cgst_amount, sgst_amount, total_amount,
              payment_status, payment_method))
        invoice_id = self.cursor.lastrowid
        
        # Add invoice items and update stock
        for item in items:
            subtotal_item = item['quantity'] * item['unit_price']
            self.cursor.execute("""
                INSERT INTO invoice_items (invoice_id, pipe_id, quantity, unit_price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """, (invoice_id, item['pipe_id'], item['quantity'], item['unit_price'], subtotal_item))
            
            # Reduce stock
            self.update_stock(item['pipe_id'], -item['quantity'])
        
        self.connection.commit()
        return invoice_id, invoice_number
    
    def get_all_invoices(self) -> List[Dict]:
        """Get all invoices with customer information"""
        self.cursor.execute("""
            SELECT i.*, c.name as customer_name, c.phone as customer_phone
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            ORDER BY i.date DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_invoice_by_id(self, invoice_id: int) -> Optional[Dict]:
        """Get invoice details with customer and items"""
        self.cursor.execute("""
            SELECT i.*, c.name as customer_name, c.phone as customer_phone,
                   c.email as customer_email, c.address as customer_address
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            WHERE i.id = ?
        """, (invoice_id,))
        invoice = self.cursor.fetchone()
        
        if not invoice:
            return None
        
        invoice_dict = dict(invoice)
        
        # Get invoice items
        self.cursor.execute("""
            SELECT ii.*, p.name as pipe_name, p.type as pipe_type,
                   p.diameter, p.length, p.material
            FROM invoice_items ii
            JOIN pipes p ON ii.pipe_id = p.id
            WHERE ii.invoice_id = ?
        """, (invoice_id,))
        invoice_dict['items'] = [dict(row) for row in self.cursor.fetchall()]
        
        return invoice_dict
    
    def update_invoice_payment(self, invoice_id: int, payment_status: str, 
                              payment_method: str = "") -> bool:
        """Update invoice payment status"""
        self.cursor.execute("""
            UPDATE invoices 
            SET payment_status = ?, payment_method = ?
            WHERE id = ?
        """, (payment_status, payment_method, invoice_id))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def get_pending_invoices(self) -> List[Dict]:
        """Get all invoices with pending payment"""
        self.cursor.execute("""
            SELECT i.*, c.name as customer_name, c.phone as customer_phone
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            WHERE i.payment_status = 'Pending'
            ORDER BY i.date DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_invoice_by_number(self, invoice_number: str) -> Optional[Dict]:
        """Get invoice by invoice number"""
        self.cursor.execute("""
            SELECT i.*, c.name as customer_name, c.phone as customer_phone,
                   c.email as customer_email, c.address as customer_address
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            WHERE i.invoice_number = ?
        """, (invoice_number,))
        invoice = self.cursor.fetchone()
        
        if not invoice:
            return None
        
        invoice_dict = dict(invoice)
        
        # Get invoice items
        self.cursor.execute("""
            SELECT ii.*, p.name as pipe_name, p.type as pipe_type, 
                   p.material, p.diameter, p.length
            FROM invoice_items ii
            JOIN pipes p ON ii.pipe_id = p.id
            WHERE ii.invoice_id = ?
        """, (invoice_dict['id'],))
        
        invoice_dict['items'] = [dict(row) for row in self.cursor.fetchall()]
        
        return invoice_dict
    
    def get_invoices_by_date_range(self, start_date: str, end_date: str) -> List[Dict]:
        """Get invoices within a date range"""
        self.cursor.execute("""
            SELECT i.*, c.name as customer_name
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            WHERE DATE(i.date) BETWEEN ? AND ?
            ORDER BY i.date DESC
        """, (start_date, end_date))
        return [dict(row) for row in self.cursor.fetchall()]
    
    # ==================== ANALYTICS & REPORTS ====================
    
    def get_total_inventory_value(self) -> float:
        """Calculate total value of inventory"""
        self.cursor.execute("""
            SELECT SUM(stock_quantity * unit_price) as total_value
            FROM pipes
        """)
        result = self.cursor.fetchone()
        return result['total_value'] if result['total_value'] else 0.0
    
    def get_sales_summary(self, start_date: str = None, end_date: str = None) -> Dict:
        """Get sales summary for a period"""
        if start_date and end_date:
            self.cursor.execute("""
                SELECT 
                    COUNT(*) as total_invoices,
                    SUM(total_amount) as total_sales,
                    AVG(total_amount) as average_sale,
                    SUM(CASE WHEN payment_status = 'Paid' THEN total_amount ELSE 0 END) as paid_amount,
                    SUM(CASE WHEN payment_status = 'Pending' THEN total_amount ELSE 0 END) as pending_amount
                FROM invoices
                WHERE DATE(date) BETWEEN ? AND ?
            """, (start_date, end_date))
        else:
            self.cursor.execute("""
                SELECT 
                    COUNT(*) as total_invoices,
                    SUM(total_amount) as total_sales,
                    AVG(total_amount) as average_sale,
                    SUM(CASE WHEN payment_status = 'Paid' THEN total_amount ELSE 0 END) as paid_amount,
                    SUM(CASE WHEN payment_status = 'Pending' THEN total_amount ELSE 0 END) as pending_amount
                FROM invoices
            """)
        
        result = self.cursor.fetchone()
        return dict(result) if result else {}
    
    def get_top_selling_pipes(self, limit: int = 10) -> List[Dict]:
        """Get top selling pipes"""
        self.cursor.execute("""
            SELECT p.name, p.type, p.material, 
                   SUM(ii.quantity) as total_sold,
                   SUM(ii.subtotal) as total_revenue
            FROM invoice_items ii
            JOIN pipes p ON ii.pipe_id = p.id
            GROUP BY p.id
            ORDER BY total_sold DESC
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_recent_invoices(self, limit: int = 10) -> List[Dict]:
        """Get recent invoices"""
        self.cursor.execute("""
            SELECT i.*, c.name as customer_name
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            ORDER BY i.date DESC
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_invoice_by_number(self, invoice_number: str) -> Optional[Dict]:
        """Get invoice by invoice number"""
        self.cursor.execute("""
            SELECT i.*, c.name as customer_name, c.phone as customer_phone,
                   c.email as customer_email, c.address as customer_address
            FROM invoices i
            JOIN customers c ON i.customer_id = c.id
            WHERE i.invoice_number = ?
        """, (invoice_number,))
        invoice = self.cursor.fetchone()
        
        if not invoice:
            return None
        
        invoice_dict = dict(invoice)
        
        # Get invoice items
        self.cursor.execute("""
            SELECT ii.*, p.name as pipe_name, p.type as pipe_type,
                   p.diameter, p.length, p.material
            FROM invoice_items ii
            JOIN pipes p ON ii.pipe_id = p.id
            WHERE ii.invoice_id = ?
        """, (invoice_dict['id'],))
        invoice_dict['items'] = [dict(row) for row in self.cursor.fetchall()]
        
        return invoice_dict
    
    # ==================== USER OPERATIONS ====================
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user data if successful"""
        import hashlib
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        self.cursor.execute("""
            SELECT * FROM users 
            WHERE username = ? AND password_hash = ? AND is_active = 1
        """, (username, password_hash))
        user = self.cursor.fetchone()
        
        if user:
            # Update last login
            self.cursor.execute("""
                UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
            """, (user['id'],))
            self.connection.commit()
            return dict(user)
        return None
    
    def create_user(self, username: str, password: str, full_name: str, role: str = 'user') -> int:
        """Create a new user"""
        import hashlib
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        self.cursor.execute("""
            INSERT INTO users (username, password_hash, full_name, role)
            VALUES (?, ?, ?, ?)
        """, (username, password_hash, full_name, role))
        self.connection.commit()
        return self.cursor.lastrowid
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        self.cursor.execute("SELECT id, username, full_name, role, is_active, created_at, last_login FROM users")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def update_user_password(self, user_id: int, new_password: str) -> bool:
        """Update user password"""
        import hashlib
        password_hash = hashlib.sha256(new_password.encode()).hexdigest()
        
        self.cursor.execute("""
            UPDATE users SET password_hash = ? WHERE id = ?
        """, (password_hash, user_id))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def toggle_user_status(self, user_id: int) -> bool:
        """Toggle user active status"""
        self.cursor.execute("""
            UPDATE users SET is_active = NOT is_active WHERE id = ?
        """, (user_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    # ==================== SETTINGS OPERATIONS ====================
    
    def get_setting(self, key: str, default: str = "") -> str:
        """Get a setting value"""
        self.cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        result = self.cursor.fetchone()
        return result['value'] if result else default
    
    def set_setting(self, key: str, value: str) -> None:
        """Set a setting value"""
        self.cursor.execute("""
            INSERT OR REPLACE INTO settings (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        """, (key, value))
        self.connection.commit()
    
    def get_all_settings(self) -> Dict[str, str]:
        """Get all settings as a dictionary"""
        self.cursor.execute("SELECT key, value FROM settings")
        return {row['key']: row['value'] for row in self.cursor.fetchall()}
    
    # ==================== BACKUP & RESTORE ====================
    
    def backup_database(self, backup_path: str) -> bool:
        """Create a backup of the database"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            return True
        except Exception as e:
            print(f"Backup error: {e}")
            return False
    
    def get_profit_report(self, start_date: str = None, end_date: str = None) -> Dict:
        """Calculate profit based on cost price and selling price"""
        if start_date and end_date:
            self.cursor.execute("""
                SELECT 
                    SUM(ii.subtotal) as total_revenue,
                    SUM(ii.quantity * p.cost_price) as total_cost,
                    SUM(ii.subtotal - (ii.quantity * p.cost_price)) as total_profit
                FROM invoice_items ii
                JOIN pipes p ON ii.pipe_id = p.id
                JOIN invoices i ON ii.invoice_id = i.id
                WHERE DATE(i.date) BETWEEN ? AND ?
            """, (start_date, end_date))
        else:
            self.cursor.execute("""
                SELECT 
                    SUM(ii.subtotal) as total_revenue,
                    SUM(ii.quantity * p.cost_price) as total_cost,
                    SUM(ii.subtotal - (ii.quantity * p.cost_price)) as total_profit
                FROM invoice_items ii
                JOIN pipes p ON ii.pipe_id = p.id
            """)
        
        result = self.cursor.fetchone()
        return {
            'total_revenue': result['total_revenue'] or 0,
            'total_cost': result['total_cost'] or 0,
            'total_profit': result['total_profit'] or 0
        }
