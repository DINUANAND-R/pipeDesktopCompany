"""
Database Manager for Ajantha plast & Sri Ambal Pipes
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
            
            # Manufacturing-specific fields
            if 'pressure_rating' not in columns:
                print("Migrating database: Adding pressure_rating column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN pressure_rating TEXT")
            
            if 'color' not in columns:
                print("Migrating database: Adding color column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN color TEXT")
            
            if 'manufacturer_batch_no' not in columns:
                print("Migrating database: Adding manufacturer_batch_no column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN manufacturer_batch_no TEXT")
            
            if 'gst_percent' not in columns:
                print("Migrating database: Adding gst_percent column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN gst_percent REAL DEFAULT 18.0")
            
            if 'warehouse_location' not in columns:
                print("Migrating database: Adding warehouse_location column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN warehouse_location TEXT")
            
            if 'last_updated' not in columns:
                print("Migrating database: Adding last_updated column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN last_updated TIMESTAMP")
            
            if 'damaged_quantity' not in columns:
                print("Migrating database: Adding damaged_quantity column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN damaged_quantity INTEGER DEFAULT 0")
            
            if 'returned_quantity' not in columns:
                print("Migrating database: Adding returned_quantity column...")
                self.cursor.execute("ALTER TABLE pipes ADD COLUMN returned_quantity INTEGER DEFAULT 0")
            
            # Check customers table columns
            self.cursor.execute("PRAGMA table_info(customers)")
            customer_columns = [info['name'] for info in self.cursor.fetchall()]
            
            if 'customer_type' not in customer_columns:
                print("Migrating database: Adding customer_type column...")
                self.cursor.execute("ALTER TABLE customers ADD COLUMN customer_type TEXT DEFAULT 'Farmer'")
            
            if 'gst_number' not in customer_columns:
                print("Migrating database: Adding gst_number column...")
                self.cursor.execute("ALTER TABLE customers ADD COLUMN gst_number TEXT")
            
            if 'outstanding_balance' not in customer_columns:
                print("Migrating database: Adding outstanding_balance column...")
                self.cursor.execute("ALTER TABLE customers ADD COLUMN outstanding_balance REAL DEFAULT 0")
            
            if 'total_purchases' not in customer_columns:
                print("Migrating database: Adding total_purchases column...")
                self.cursor.execute("ALTER TABLE customers ADD COLUMN total_purchases REAL DEFAULT 0")
            
            # Check users table columns
            self.cursor.execute("PRAGMA table_info(users)")
            user_columns = [info['name'] for info in self.cursor.fetchall()]
            
            if 'permissions' not in user_columns:
                print("Migrating database: Adding permissions column...")
                self.cursor.execute("ALTER TABLE users ADD COLUMN permissions TEXT")
                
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
        
        # ==================== MANUFACTURING TABLES ====================
        
        # Suppliers table for raw material management
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT,
                material_type TEXT NOT NULL,
                rate_per_kg REAL NOT NULL,
                pending_payment REAL DEFAULT 0,
                total_supplied REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Production logs table for manufacturing tracking
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS production_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                production_code TEXT UNIQUE NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                pipe_id INTEGER NOT NULL,
                raw_material_used REAL NOT NULL,
                output_quantity INTEGER NOT NULL,
                wastage REAL DEFAULT 0,
                operator_name TEXT,
                shift TEXT,
                notes TEXT,
                FOREIGN KEY (pipe_id) REFERENCES pipes(id)
            )
        """)
        
        # Quality checks table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS quality_checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                production_id INTEGER NOT NULL,
                check_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                pressure_test INTEGER DEFAULT 0,
                leakage_test INTEGER DEFAULT 0,
                thickness_check INTEGER DEFAULT 0,
                qc_status TEXT NOT NULL,
                inspector_name TEXT,
                remarks TEXT,
                FOREIGN KEY (production_id) REFERENCES production_logs(id)
            )
        """)
        
        # Scrap management table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS scrap_management (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                scrap_source TEXT,
                scrap_generated REAL NOT NULL,
                recycled_quantity REAL DEFAULT 0,
                loss_amount REAL DEFAULT 0,
                notes TEXT
            )
        """)
        
        # Stock movements table for tracking inventory changes
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pipe_id INTEGER NOT NULL,
                movement_type TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reference TEXT,
                notes TEXT,
                FOREIGN KEY (pipe_id) REFERENCES pipes(id)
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
        
        # ==================== NEW BUSINESS MODULE TABLES ====================
        
        # Purchase Orders table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchase_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_id INTEGER NOT NULL,
                order_number TEXT UNIQUE NOT NULL,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_amount REAL NOT NULL DEFAULT 0,
                status TEXT DEFAULT 'Completed',
                notes TEXT,
                FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
            )
        """)
        
        # Purchase Order Items table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchase_order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                purchase_order_id INTEGER NOT NULL,
                pipe_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                purchase_price REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (purchase_order_id) REFERENCES purchase_orders(id),
                FOREIGN KEY (pipe_id) REFERENCES pipes(id)
            )
        """)
        
        # Quotations table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS quotations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                quotation_number TEXT UNIQUE NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_amount REAL NOT NULL DEFAULT 0,
                status TEXT DEFAULT 'Pending',
                notes TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)
        
        # Quotation Items table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS quotation_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quotation_id INTEGER NOT NULL,
                pipe_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (quotation_id) REFERENCES quotations(id),
                FOREIGN KEY (pipe_id) REFERENCES pipes(id)
            )
        """)
        
        # Expenses table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                description TEXT,
                amount REAL NOT NULL,
                expense_date DATE DEFAULT (DATE('now')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Payments table (for customer credit system)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER,
                customer_id INTEGER NOT NULL,
                amount_paid REAL NOT NULL,
                payment_method TEXT NOT NULL DEFAULT 'Cash',
                payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notes TEXT,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id),
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)
        
        # Migrate: add credit columns to customers if missing
        try:
            self.cursor.execute("PRAGMA table_info(customers)")
            cust_cols = [r['name'] for r in self.cursor.fetchall()]
            if 'credit_limit' not in cust_cols:
                self.cursor.execute("ALTER TABLE customers ADD COLUMN credit_limit REAL DEFAULT 0")
            if 'credit_balance' not in cust_cols:
                self.cursor.execute("ALTER TABLE customers ADD COLUMN credit_balance REAL DEFAULT 0")
            if 'gst_number' not in cust_cols:
                self.cursor.execute("ALTER TABLE customers ADD COLUMN gst_number TEXT")
        except Exception as e:
            print(f"Customer migration warning: {e}")
        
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
    
    def get_outstanding_balance_total(self) -> float:
        """Calculate total outstanding balance across all pending invoices"""
        self.cursor.execute("""
            SELECT SUM(total_amount) as outstanding
            FROM invoices
            WHERE payment_status = 'Pending'
        """)
        result = self.cursor.fetchone()
        return result['outstanding'] if result and result['outstanding'] else 0.0
    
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
    
    # ==================== SUPPLIER OPERATIONS ====================
    
    def add_supplier(self, name: str, phone: str, material_type: str, rate_per_kg: float,
                    contact_person: str = "", email: str = "", address: str = "") -> int:
        """Add a new supplier"""
        # Generate supplier code
        self.cursor.execute("SELECT COUNT(*) as count FROM suppliers")
        count = self.cursor.fetchone()['count']
        supplier_code = f"SUP{count + 1:05d}"
        
        self.cursor.execute("""
            INSERT INTO suppliers (supplier_code, name, contact_person, phone, email, address, material_type, rate_per_kg)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (supplier_code, name, contact_person, phone, email, address, material_type, rate_per_kg))
        self.connection.commit()
        return self.cursor.lastrowid
    
    def get_all_suppliers(self) -> List[Dict]:
        """Get all suppliers"""
        self.cursor.execute("SELECT * FROM suppliers ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_supplier_by_id(self, supplier_id: int) -> Optional[Dict]:
        """Get a specific supplier by ID"""
        self.cursor.execute("SELECT * FROM suppliers WHERE id = ?", (supplier_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def update_supplier(self, supplier_id: int, **kwargs) -> bool:
        """Update supplier information"""
        allowed_fields = ['name', 'contact_person', 'phone', 'email', 'address', 
                         'material_type', 'rate_per_kg', 'pending_payment', 'total_supplied']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [supplier_id]
        
        self.cursor.execute(f"UPDATE suppliers SET {set_clause} WHERE id = ?", values)
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def delete_supplier(self, supplier_id: int) -> bool:
        """Delete a supplier"""
        self.cursor.execute("DELETE FROM suppliers WHERE id = ?", (supplier_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def search_suppliers(self, search_term: str) -> List[Dict]:
        """Search suppliers by name or material type"""
        search_pattern = f"%{search_term}%"
        self.cursor.execute("""
            SELECT * FROM suppliers 
            WHERE name LIKE ? OR material_type LIKE ? OR supplier_code LIKE ?
            ORDER BY name
        """, (search_pattern, search_pattern, search_pattern))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_supplier_payment_summary(self) -> Dict:
        """Get supplier payment summary"""
        self.cursor.execute("""
            SELECT 
                COUNT(*) as total_suppliers,
                SUM(pending_payment) as total_pending,
                SUM(total_supplied) as total_supplied
            FROM suppliers
        """)
        result = self.cursor.fetchone()
        return dict(result) if result else {}
    
    # ==================== PRODUCTION OPERATIONS ====================
    
    def add_production_log(self, pipe_id: int, raw_material_used: float, output_quantity: int,
                          wastage: float = 0, operator_name: str = "", shift: str = "", notes: str = "") -> int:
        """Add a new production log"""
        # Generate production code
        self.cursor.execute("SELECT COUNT(*) as count FROM production_logs")
        count = self.cursor.fetchone()['count']
        from datetime import datetime
        production_code = f"PROD-{datetime.now().year}-{count + 1:05d}"
        
        self.cursor.execute("""
            INSERT INTO production_logs (production_code, pipe_id, raw_material_used, output_quantity, 
                                        wastage, operator_name, shift, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (production_code, pipe_id, raw_material_used, output_quantity, wastage, operator_name, shift, notes))
        
        
        
        self.connection.commit()
        return self.cursor.lastrowid
    
    def get_all_production_logs(self) -> List[Dict]:
        """Get all production logs with pipe details"""
        self.cursor.execute("""
            SELECT pl.*, p.name as pipe_name, p.type as pipe_type, p.material
            FROM production_logs pl
            JOIN pipes p ON pl.pipe_id = p.id
            ORDER BY pl.date DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_production_by_id(self, production_id: int) -> Optional[Dict]:
        """Get a specific production log by ID"""
        self.cursor.execute("""
            SELECT pl.*, p.name as pipe_name, p.type as pipe_type, p.material
            FROM production_logs pl
            JOIN pipes p ON pl.pipe_id = p.id
            WHERE pl.id = ?
        """, (production_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def get_production_by_date_range(self, start_date: str, end_date: str) -> List[Dict]:
        """Get production logs within a date range"""
        self.cursor.execute("""
            SELECT pl.*, p.name as pipe_name, p.type as pipe_type
            FROM production_logs pl
            JOIN pipes p ON pl.pipe_id = p.id
            WHERE DATE(pl.date) BETWEEN ? AND ?
            ORDER BY pl.date DESC
        """, (start_date, end_date))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def update_production_log(self, production_id: int, **kwargs) -> bool:
        """Update production log"""
        allowed_fields = ['raw_material_used', 'output_quantity', 'wastage', 'operator_name', 'shift', 'notes']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [production_id]
        
        self.cursor.execute(f"UPDATE production_logs SET {set_clause} WHERE id = ?", values)
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    def delete_production_log(self, production_id: int) -> bool:
        """Delete a production log"""
        self.cursor.execute("DELETE FROM production_logs WHERE id = ?", (production_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    # ==================== QUALITY CHECK OPERATIONS ====================
    
    def add_quality_check(self, production_id: int, pressure_test: bool, leakage_test: bool,
                         thickness_check: bool, qc_status: str, inspector_name: str = "", remarks: str = "") -> int:
        """Add a quality check record"""
        self.cursor.execute("""
            INSERT INTO quality_checks (production_id, pressure_test, leakage_test, thickness_check,
                                       qc_status, inspector_name, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (production_id, int(pressure_test), int(leakage_test), int(thickness_check), 
              qc_status, inspector_name, remarks))
        
        # If approved, update the inventory
        if qc_status == "Approved":
            self.cursor.execute("""
                SELECT pipe_id, output_quantity, production_code 
                FROM production_logs 
                WHERE id = ?
            """, (production_id,))
            result = self.cursor.fetchone()
            
            if result:
                pipe_id = result['pipe_id']
                quantity = result['output_quantity']
                prod_code = result['production_code']
                
                # Update pipe stock quantity
                self.update_stock(pipe_id, quantity)
                
                # Record stock movement
                self.record_stock_movement(pipe_id, "QC Approved", quantity, prod_code, 
                                           f"Inventory added after QC approval for {prod_code}")
                                           
        self.connection.commit()
        return self.cursor.lastrowid
    
    def get_quality_checks_by_production(self, production_id: int) -> List[Dict]:
        """Get quality checks for a specific production"""
        self.cursor.execute("""
            SELECT * FROM quality_checks WHERE production_id = ? ORDER BY check_date DESC
        """, (production_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_failed_quality_checks(self) -> List[Dict]:
        """Get all failed quality checks"""
        self.cursor.execute("""
            SELECT qc.*, pl.production_code, p.name as pipe_name
            FROM quality_checks qc
            JOIN production_logs pl ON qc.production_id = pl.id
            JOIN pipes p ON pl.pipe_id = p.id
            WHERE qc.qc_status = 'Rejected'
            ORDER BY qc.check_date DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]
    
    def update_quality_check(self, qc_id: int, **kwargs) -> bool:
        """Update quality check"""
        allowed_fields = ['pressure_test', 'leakage_test', 'thickness_check', 'qc_status', 'inspector_name', 'remarks']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [qc_id]
        
        self.cursor.execute(f"UPDATE quality_checks SET {set_clause} WHERE id = ?", values)
        self.connection.commit()
        return self.cursor.rowcount > 0
    
    # ==================== SCRAP MANAGEMENT OPERATIONS ====================
    
    def add_scrap_record(self, scrap_generated: float, recycled_quantity: float = 0,
                        loss_amount: float = 0, scrap_source: str = "", notes: str = "") -> int:
        """Add a scrap management record"""
        self.cursor.execute("""
            INSERT INTO scrap_management (scrap_source, scrap_generated, recycled_quantity, loss_amount, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (scrap_source, scrap_generated, recycled_quantity, loss_amount, notes))
        self.connection.commit()
        return self.cursor.lastrowid
    
    def get_all_scrap_records(self) -> List[Dict]:
        """Get all scrap records"""
        self.cursor.execute("SELECT * FROM scrap_management ORDER BY date DESC")
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_scrap_summary(self, start_date: str = None, end_date: str = None) -> Dict:
        """Get scrap summary for a period"""
        if start_date and end_date:
            self.cursor.execute("""
                SELECT 
                    SUM(scrap_generated) as total_scrap,
                    SUM(recycled_quantity) as total_recycled,
                    SUM(loss_amount) as total_loss
                FROM scrap_management
                WHERE DATE(date) BETWEEN ? AND ?
            """, (start_date, end_date))
        else:
            self.cursor.execute("""
                SELECT 
                    SUM(scrap_generated) as total_scrap,
                    SUM(recycled_quantity) as total_recycled,
                    SUM(loss_amount) as total_loss
                FROM scrap_management
            """)
        
        result = self.cursor.fetchone()
        return {
            'total_scrap': result['total_scrap'] or 0,
            'total_recycled': result['total_recycled'] or 0,
            'total_loss': result['total_loss'] or 0
        }
    
    # ==================== STOCK MOVEMENT OPERATIONS ====================
    
    def record_stock_movement(self, pipe_id: int, movement_type: str, quantity: int,
                             reference: str = "", notes: str = "") -> int:
        """Record a stock movement"""
        self.cursor.execute("""
            INSERT INTO stock_movements (pipe_id, movement_type, quantity, reference, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (pipe_id, movement_type, quantity, reference, notes))
        self.connection.commit()
        return self.cursor.lastrowid
    
    def get_stock_movements_by_pipe(self, pipe_id: int) -> List[Dict]:
        """Get stock movement history for a specific pipe"""
        self.cursor.execute("""
            SELECT * FROM stock_movements WHERE pipe_id = ? ORDER BY date DESC
        """, (pipe_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_stock_movements_by_date(self, start_date: str, end_date: str) -> List[Dict]:
        """Get stock movements within a date range"""
        self.cursor.execute("""
            SELECT sm.*, p.name as pipe_name, p.type as pipe_type
            FROM stock_movements sm
            JOIN pipes p ON sm.pipe_id = p.id
            WHERE DATE(sm.date) BETWEEN ? AND ?
            ORDER BY sm.date DESC
        """, (start_date, end_date))
        return [dict(row) for row in self.cursor.fetchall()]


    # ==================== PURCHASE ORDER OPERATIONS ====================

    def create_purchase_order(self, supplier_id: int, items: list, notes: str = ""):
        """Create a purchase order and auto-increase inventory stock. Returns (order_id, order_number)."""
        self.cursor.execute("SELECT COUNT(*) as count FROM purchase_orders")
        count = self.cursor.fetchone()['count']
        order_number = f"PO{count + 1:06d}"
        total_amount = sum(item['quantity'] * item['purchase_price'] for item in items)

        self.cursor.execute("""
            INSERT INTO purchase_orders (supplier_id, order_number, total_amount, notes)
            VALUES (?, ?, ?, ?)
        """, (supplier_id, order_number, total_amount, notes))
        order_id = self.cursor.lastrowid

        for item in items:
            subtotal = item['quantity'] * item['purchase_price']
            self.cursor.execute("""
                INSERT INTO purchase_order_items (purchase_order_id, pipe_id, quantity, purchase_price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """, (order_id, item['pipe_id'], item['quantity'], item['purchase_price'], subtotal))
            self.update_stock(item['pipe_id'], item['quantity'])
            self.record_stock_movement(item['pipe_id'], "Purchase", item['quantity'],
                                       order_number, f"Stock added via Purchase Order {order_number}")

        self.connection.commit()
        return order_id, order_number

    def get_all_purchase_orders(self) -> list:
        """Get all purchase orders with supplier info"""
        self.cursor.execute("""
            SELECT po.*, s.name as supplier_name, s.phone as supplier_phone
            FROM purchase_orders po
            JOIN suppliers s ON po.supplier_id = s.id
            ORDER BY po.order_date DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]

    def get_purchase_order_by_id(self, order_id: int):
        """Get a purchase order with all items"""
        self.cursor.execute("""
            SELECT po.*, s.name as supplier_name, s.phone as supplier_phone,
                   s.address as supplier_address, s.email as supplier_email
            FROM purchase_orders po
            JOIN suppliers s ON po.supplier_id = s.id
            WHERE po.id = ?
        """, (order_id,))
        order = self.cursor.fetchone()
        if not order:
            return None
        order_dict = dict(order)
        self.cursor.execute("""
            SELECT poi.*, p.name as pipe_name, p.type as pipe_type, p.material
            FROM purchase_order_items poi
            JOIN pipes p ON poi.pipe_id = p.id
            WHERE poi.purchase_order_id = ?
        """, (order_id,))
        order_dict['items'] = [dict(row) for row in self.cursor.fetchall()]
        return order_dict

    def get_purchase_orders_by_supplier(self, supplier_id: int) -> list:
        """Get all purchase orders for a specific supplier"""
        self.cursor.execute("""
            SELECT po.*, s.name as supplier_name
            FROM purchase_orders po
            JOIN suppliers s ON po.supplier_id = s.id
            WHERE po.supplier_id = ?
            ORDER BY po.order_date DESC
        """, (supplier_id,))
        return [dict(row) for row in self.cursor.fetchall()]

    def delete_purchase_order(self, order_id: int) -> bool:
        """Delete a purchase order"""
        self.cursor.execute("DELETE FROM purchase_order_items WHERE purchase_order_id = ?", (order_id,))
        self.cursor.execute("DELETE FROM purchase_orders WHERE id = ?", (order_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0

    # ==================== QUOTATION OPERATIONS ====================

    def create_quotation(self, customer_id: int, items: list, notes: str = ""):
        """Create a quotation. Returns (quotation_id, quotation_number)."""
        self.cursor.execute("SELECT COUNT(*) as count FROM quotations")
        count = self.cursor.fetchone()['count']
        quotation_number = f"QOT{count + 1:05d}"
        total_amount = sum(item['quantity'] * item['price'] for item in items)

        self.cursor.execute("""
            INSERT INTO quotations (customer_id, quotation_number, total_amount, status, notes)
            VALUES (?, ?, ?, 'Pending', ?)
        """, (customer_id, quotation_number, total_amount, notes))
        quotation_id = self.cursor.lastrowid

        for item in items:
            subtotal = item['quantity'] * item['price']
            self.cursor.execute("""
                INSERT INTO quotation_items (quotation_id, pipe_id, quantity, price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """, (quotation_id, item['pipe_id'], item['quantity'], item['price'], subtotal))

        self.connection.commit()
        return quotation_id, quotation_number

    def get_all_quotations(self) -> list:
        """Get all quotations with customer info"""
        self.cursor.execute("""
            SELECT q.*, c.name as customer_name, c.phone as customer_phone
            FROM quotations q
            JOIN customers c ON q.customer_id = c.id
            ORDER BY q.date DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]

    def get_quotation_by_id(self, quotation_id: int):
        """Get quotation with all items"""
        self.cursor.execute("""
            SELECT q.*, c.name as customer_name, c.phone as customer_phone,
                   c.email as customer_email, c.address as customer_address
            FROM quotations q
            JOIN customers c ON q.customer_id = c.id
            WHERE q.id = ?
        """, (quotation_id,))
        quotation = self.cursor.fetchone()
        if not quotation:
            return None
        quotation_dict = dict(quotation)
        self.cursor.execute("""
            SELECT qi.*, p.name as pipe_name, p.type as pipe_type, p.material
            FROM quotation_items qi
            JOIN pipes p ON qi.pipe_id = p.id
            WHERE qi.quotation_id = ?
        """, (quotation_id,))
        quotation_dict['items'] = [dict(row) for row in self.cursor.fetchall()]
        return quotation_dict

    def convert_quotation_to_invoice(self, quotation_id: int, payment_status: str = "Pending",
                                      payment_method: str = ""):
        """Convert a quotation into an invoice and mark quotation as Converted"""
        quotation = self.get_quotation_by_id(quotation_id)
        if not quotation:
            return None
        items = [{'pipe_id': i['pipe_id'], 'quantity': i['quantity'], 'unit_price': i['price']}
                 for i in quotation['items']]
        invoice_id, invoice_number = self.create_invoice(
            quotation['customer_id'], items,
            payment_status=payment_status, payment_method=payment_method
        )
        self.cursor.execute("UPDATE quotations SET status = 'Converted' WHERE id = ?", (quotation_id,))
        self.connection.commit()
        return invoice_id, invoice_number

    def update_quotation_status(self, quotation_id: int, status: str) -> bool:
        """Update quotation status"""
        self.cursor.execute("UPDATE quotations SET status = ? WHERE id = ?", (status, quotation_id))
        self.connection.commit()
        return self.cursor.rowcount > 0

    def delete_quotation(self, quotation_id: int) -> bool:
        """Delete a quotation"""
        self.cursor.execute("DELETE FROM quotation_items WHERE quotation_id = ?", (quotation_id,))
        self.cursor.execute("DELETE FROM quotations WHERE id = ?", (quotation_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0

    # ==================== EXPENSE OPERATIONS ====================

    def add_expense(self, category: str, amount: float, description: str = "",
                    expense_date: str = None) -> int:
        """Add an expense record"""
        if not expense_date:
            from datetime import date
            expense_date = date.today().isoformat()
        self.cursor.execute("""
            INSERT INTO expenses (category, description, amount, expense_date)
            VALUES (?, ?, ?, ?)
        """, (category, description, amount, expense_date))
        self.connection.commit()
        return self.cursor.lastrowid

    def get_all_expenses(self) -> list:
        """Get all expenses"""
        self.cursor.execute("SELECT * FROM expenses ORDER BY expense_date DESC, created_at DESC")
        return [dict(row) for row in self.cursor.fetchall()]

    def get_expenses_by_month(self, year: int, month: int) -> list:
        """Get expenses for a specific month"""
        month_str = f"{year}-{month:02d}"
        self.cursor.execute("""
            SELECT * FROM expenses
            WHERE strftime('%Y-%m', expense_date) = ?
            ORDER BY expense_date DESC
        """, (month_str,))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_expense_summary_by_category(self, year: int = None, month: int = None) -> list:
        """Get expense summary grouped by category"""
        if year and month:
            month_str = f"{year}-{month:02d}"
            self.cursor.execute("""
                SELECT category, SUM(amount) as total_amount, COUNT(*) as count
                FROM expenses WHERE strftime('%Y-%m', expense_date) = ?
                GROUP BY category ORDER BY total_amount DESC
            """, (month_str,))
        else:
            self.cursor.execute("""
                SELECT category, SUM(amount) as total_amount, COUNT(*) as count
                FROM expenses GROUP BY category ORDER BY total_amount DESC
            """)
        return [dict(row) for row in self.cursor.fetchall()]

    def get_monthly_expense_totals(self, year: int = None) -> list:
        """Get total expenses per month"""
        if not year:
            from datetime import datetime
            year = datetime.now().year
        self.cursor.execute("""
            SELECT strftime('%m', expense_date) as month,
                   SUM(amount) as total_amount, COUNT(*) as count
            FROM expenses WHERE strftime('%Y', expense_date) = ?
            GROUP BY strftime('%m', expense_date) ORDER BY month
        """, (str(year),))
        return [dict(row) for row in self.cursor.fetchall()]

    def update_expense(self, expense_id: int, **kwargs) -> bool:
        """Update an expense record"""
        allowed_fields = ['category', 'description', 'amount', 'expense_date']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        if not updates:
            return False
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [expense_id]
        self.cursor.execute(f"UPDATE expenses SET {set_clause} WHERE id = ?", values)
        self.connection.commit()
        return self.cursor.rowcount > 0

    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense"""
        self.cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        self.connection.commit()
        return self.cursor.rowcount > 0

    def get_total_expenses(self, year: int = None, month: int = None) -> float:
        """Get total expenses, optionally filtered"""
        if year and month:
            month_str = f"{year}-{month:02d}"
            self.cursor.execute("SELECT SUM(amount) as total FROM expenses WHERE strftime('%Y-%m', expense_date) = ?", (month_str,))
        elif year:
            self.cursor.execute("SELECT SUM(amount) as total FROM expenses WHERE strftime('%Y', expense_date) = ?", (str(year),))
        else:
            self.cursor.execute("SELECT SUM(amount) as total FROM expenses")
        result = self.cursor.fetchone()
        return result['total'] if result and result['total'] else 0.0

    # ==================== CUSTOMER CREDIT & PAYMENT OPERATIONS ====================

    def update_customer_credit(self, customer_id: int, credit_limit: float = None,
                                credit_balance: float = None) -> bool:
        """Update customer credit limit and/or balance"""
        updates = {}
        if credit_limit is not None:
            updates['credit_limit'] = credit_limit
        if credit_balance is not None:
            updates['credit_balance'] = credit_balance
        if not updates:
            return False
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [customer_id]
        self.cursor.execute(f"UPDATE customers SET {set_clause} WHERE id = ?", values)
        self.connection.commit()
        return self.cursor.rowcount > 0

    def record_customer_payment(self, customer_id: int, amount_paid: float,
                                 payment_method: str = "Cash", invoice_id: int = None,
                                 notes: str = "") -> int:
        """Record a payment from customer and reduce their credit balance"""
        self.cursor.execute("""
            INSERT INTO payments (invoice_id, customer_id, amount_paid, payment_method, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (invoice_id, customer_id, amount_paid, payment_method, notes))
        payment_id = self.cursor.lastrowid
        self.cursor.execute("""
            UPDATE customers SET credit_balance = MAX(0, credit_balance - ?) WHERE id = ?
        """, (amount_paid, customer_id))
        if invoice_id:
            self.cursor.execute("SELECT total_amount FROM invoices WHERE id = ?", (invoice_id,))
            inv = self.cursor.fetchone()
            if inv:
                self.cursor.execute("""
                    SELECT SUM(amount_paid) as total_paid FROM payments WHERE invoice_id = ?
                """, (invoice_id,))
                paid_row = self.cursor.fetchone()
                total_paid = paid_row['total_paid'] if paid_row and paid_row['total_paid'] else 0
                if total_paid >= inv['total_amount']:
                    self.cursor.execute("UPDATE invoices SET payment_status = 'Paid' WHERE id = ?", (invoice_id,))
        self.connection.commit()
        return payment_id

    def get_customer_payments(self, customer_id: int) -> list:
        """Get all payments for a customer"""
        self.cursor.execute("""
            SELECT p.*, i.invoice_number
            FROM payments p
            LEFT JOIN invoices i ON p.invoice_id = i.id
            WHERE p.customer_id = ?
            ORDER BY p.payment_date DESC
        """, (customer_id,))
        return [dict(row) for row in self.cursor.fetchall()]

    def get_all_payments(self) -> list:
        """Get all payments with customer names"""
        self.cursor.execute("""
            SELECT p.*, c.name as customer_name, i.invoice_number
            FROM payments p
            JOIN customers c ON p.customer_id = c.id
            LEFT JOIN invoices i ON p.invoice_id = i.id
            ORDER BY p.payment_date DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]

    def add_credit_sale(self, customer_id: int, amount: float) -> bool:
        """Increase customer credit_balance for a credit sale"""
        self.cursor.execute("""
            UPDATE customers SET credit_balance = credit_balance + ? WHERE id = ?
        """, (amount, customer_id))
        self.connection.commit()
        return self.cursor.rowcount > 0

    def get_customers_with_credit(self) -> list:
        """Get customers who have outstanding credit balances"""
        self.cursor.execute("""
            SELECT * FROM customers WHERE credit_balance > 0 ORDER BY credit_balance DESC
        """)
        return [dict(row) for row in self.cursor.fetchall()]
