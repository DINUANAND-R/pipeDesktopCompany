"""
Sample Data Generator for Pipe Inventory & Billing System
Run this script to populate the database with sample data for testing
"""
from database.db_manager import DatabaseManager


def add_sample_data():
    """Add sample data to the database"""
    print("Adding sample data to database...")
    
    with DatabaseManager() as db:
        # Add sample pipes
        print("Adding sample pipes...")
        pipes_data = [
            {
                'name': 'PVC Pipe - Standard',
                'type_': 'PVC',
                'diameter': 25.4,
                'length': 6.0,
                'material': 'Polyvinyl Chloride',
                'unit_price': 150.00,
                'stock_quantity': 100,
                'reorder_level': 20
            },
            {
                'name': 'Steel Pipe - Heavy Duty',
                'type_': 'Steel',
                'diameter': 50.8,
                'length': 6.0,
                'material': 'Galvanized Steel',
                'unit_price': 450.00,
                'stock_quantity': 50,
                'reorder_level': 10
            },
            {
                'name': 'Copper Pipe - Premium',
                'type_': 'Copper',
                'diameter': 15.0,
                'length': 3.0,
                'material': 'Pure Copper',
                'unit_price': 850.00,
                'stock_quantity': 30,
                'reorder_level': 15
            },
            {
                'name': 'PVC Pipe - Large Diameter',
                'type_': 'PVC',
                'diameter': 100.0,
                'length': 6.0,
                'material': 'Polyvinyl Chloride',
                'unit_price': 650.00,
                'stock_quantity': 25,
                'reorder_level': 10
            },
            {
                'name': 'Steel Pipe - Standard',
                'type_': 'Steel',
                'diameter': 25.4,
                'length': 6.0,
                'material': 'Galvanized Steel',
                'unit_price': 350.00,
                'stock_quantity': 75,
                'reorder_level': 15
            },
            {
                'name': 'HDPE Pipe',
                'type_': 'HDPE',
                'diameter': 32.0,
                'length': 6.0,
                'material': 'High-Density Polyethylene',
                'unit_price': 280.00,
                'stock_quantity': 8,  # Low stock
                'reorder_level': 20
            },
            {
                'name': 'Brass Pipe',
                'type_': 'Brass',
                'diameter': 20.0,
                'length': 3.0,
                'material': 'Brass Alloy',
                'unit_price': 720.00,
                'stock_quantity': 5,  # Low stock
                'reorder_level': 10
            },
            {
                'name': 'PVC Pipe - Small',
                'type_': 'PVC',
                'diameter': 12.7,
                'length': 3.0,
                'material': 'Polyvinyl Chloride',
                'unit_price': 95.00,
                'stock_quantity': 150,
                'reorder_level': 30
            }
        ]
        
        pipe_ids = []
        for pipe_data in pipes_data:
            pipe_id = db.add_pipe(**pipe_data)
            pipe_ids.append(pipe_id)
        
        print(f"Added {len(pipe_ids)} sample pipes")
        
        # Add sample customers
        print("Adding sample customers...")
        customers_data = [
            {
                'name': 'ABC Construction Ltd.',
                'phone': '+91 9876543210',
                'email': 'contact@abcconstruction.com',
                'address': '123 Builder Street, Mumbai, Maharashtra 400001'
            },
            {
                'name': 'XYZ Plumbing Services',
                'phone': '+91 9876543211',
                'email': 'info@xyzplumbing.com',
                'address': '456 Pipe Lane, Delhi, Delhi 110001'
            },
            {
                'name': 'Rajesh Kumar',
                'phone': '+91 9876543212',
                'email': 'rajesh.kumar@email.com',
                'address': '789 Home Avenue, Bangalore, Karnataka 560001'
            },
            {
                'name': 'Sharma Enterprises',
                'phone': '+91 9876543213',
                'email': 'sharma@enterprises.com',
                'address': '321 Business Park, Pune, Maharashtra 411001'
            },
            {
                'name': 'Priya Builders',
                'phone': '+91 9876543214',
                'email': '',
                'address': '654 Construction Road, Chennai, Tamil Nadu 600001'
            }
        ]
        
        customer_ids = []
        for customer_data in customers_data:
            customer_id = db.add_customer(**customer_data)
            customer_ids.append(customer_id)
        
        print(f"Added {len(customer_ids)} sample customers")
        
        # Add sample invoices
        print("Adding sample invoices...")
        
        # Invoice 1
        invoice_items_1 = [
            {'pipe_id': pipe_ids[0], 'quantity': 10, 'unit_price': 150.00},
            {'pipe_id': pipe_ids[1], 'quantity': 5, 'unit_price': 450.00}
        ]
        invoice_id_1, invoice_num_1 = db.create_invoice(
            customer_id=customer_ids[0],
            items=invoice_items_1,
            payment_status='Paid',
            payment_method='Cash'
        )
        print(f"Created invoice: {invoice_num_1}")
        
        # Invoice 2
        invoice_items_2 = [
            {'pipe_id': pipe_ids[2], 'quantity': 8, 'unit_price': 850.00},
        ]
        invoice_id_2, invoice_num_2 = db.create_invoice(
            customer_id=customer_ids[1],
            items=invoice_items_2,
            payment_status='Paid',
            payment_method='UPI'
        )
        print(f"Created invoice: {invoice_num_2}")
        
        # Invoice 3
        invoice_items_3 = [
            {'pipe_id': pipe_ids[3], 'quantity': 3, 'unit_price': 650.00},
            {'pipe_id': pipe_ids[4], 'quantity': 7, 'unit_price': 350.00}
        ]
        invoice_id_3, invoice_num_3 = db.create_invoice(
            customer_id=customer_ids[2],
            items=invoice_items_3,
            payment_status='Pending',
            payment_method=''
        )
        print(f"Created invoice: {invoice_num_3}")
    
    print("\n✅ Sample data added successfully!")
    print("You can now test the application with this data.")


if __name__ == "__main__":
    add_sample_data()
