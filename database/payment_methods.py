"""
Add these methods to DatabaseManager class in db_manager.py
Place them after the invoice-related methods (around line 400)
"""

def update_invoice_payment_status(self, invoice_id: int, payment_status: str, payment_method: str = None) -> bool:
    """Update payment status of an invoice"""
    if payment_method:
        self.cursor.execute("""
            UPDATE invoices 
            SET payment_status = ?, payment_method = ?
            WHERE id = ?
        """, (payment_status, payment_method, invoice_id))
    else:
        self.cursor.execute("""
            UPDATE invoices 
            SET payment_status = ?
            WHERE id = ?
        """, (payment_status, invoice_id))
    
    self.connection.commit()
    return self.cursor.rowcount > 0

def get_pending_invoices(self) -> list:
    """Get all invoices with pending payment"""
    self.cursor.execute("""
        SELECT i.*, c.name as customer_name, c.phone as customer_phone
        FROM invoices i
        JOIN customers c ON i.customer_id = c.id
        WHERE i.payment_status = 'Pending'
        ORDER BY i.date DESC
    """)
    return [dict(row) for row in self.cursor.fetchall()]

def get_invoice_by_number(self, invoice_number: str):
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
