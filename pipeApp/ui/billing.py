"""
Billing View for Pipe Inventory & Billing System
"""
import customtkinter as ctk
from tkinter import messagebox, filedialog
from database.db_manager import DatabaseManager
from utils.pdf_generator import generate_invoice_pdf
import config
from datetime import datetime
import os


class BillingView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.selected_customer = None
        self.cart_items = []  # List of {pipe_id, pipe_name, quantity, unit_price, subtotal}
        
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        """Create billing widgets"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        title = ctk.CTkLabel(
            header_frame,
            text="🧾 Create Invoice",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(anchor="w")
        
        # Main content - two columns
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        content_frame.grid_columnconfigure(0, weight=2)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Left column - Item selection
        self.create_item_selection(content_frame)
        
        # Right column - Cart and checkout
        self.create_cart_section(content_frame)
    
    def create_item_selection(self, parent):
        """Create item selection section"""
        section = ctk.CTkFrame(parent)
        section.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        section.grid_rowconfigure(2, weight=1)
        section.grid_columnconfigure(0, weight=1)
        
        # Customer selection
        customer_frame = ctk.CTkFrame(section)
        customer_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        customer_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            customer_frame,
            text="Select Customer:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")
        
        self.customer_combo = ctk.CTkComboBox(
            customer_frame,
            values=["Select a customer..."],
            command=self.on_customer_selected,
            height=35,
            state="readonly"
        )
        self.customer_combo.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.customer_combo.set("Select a customer...")
        
        add_customer_btn = ctk.CTkButton(
            customer_frame,
            text="➕",
            command=self.quick_add_customer,
            width=40,
            height=35
        )
        add_customer_btn.grid(row=0, column=2)
        
        # Search pipes
        search_frame = ctk.CTkFrame(section, fg_color="transparent")
        search_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search pipes...",
            height=35
        )
        self.search_entry.pack(fill="x")
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_pipes())
        
        # Available pipes list
        ctk.CTkLabel(
            section,
            text="Available Pipes:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=2, column=0, padx=20, pady=(10, 5), sticky="w")
        
        self.pipes_scroll = ctk.CTkScrollableFrame(section)
        self.pipes_scroll.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.pipes_scroll.grid_columnconfigure(0, weight=1)
    
    def create_cart_section(self, parent):
        """Create cart and checkout section"""
        section = ctk.CTkFrame(parent)
        section.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        section.grid_rowconfigure(1, weight=1)
        section.grid_columnconfigure(0, weight=1)
        
        # Cart header
        cart_header = ctk.CTkLabel(
            section,
            text="🛒 Cart",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        cart_header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Cart items
        self.cart_scroll = ctk.CTkScrollableFrame(section)
        self.cart_scroll.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="nsew")
        self.cart_scroll.grid_columnconfigure(0, weight=1)
        
        # Total section
        total_frame = ctk.CTkFrame(section)
        total_frame.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        ctk.CTkLabel(
            total_frame,
            text="Total Amount:",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(side="left", padx=10, pady=10)
        
        self.total_label = ctk.CTkLabel(
            total_frame,
            text=f"{config.CURRENCY_SYMBOL}0.00",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="green"
        )
        self.total_label.pack(side="right", padx=10, pady=10)
        
        # Payment method
        payment_frame = ctk.CTkFrame(section, fg_color="transparent")
        payment_frame.grid(row=3, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        ctk.CTkLabel(
            payment_frame,
            text="Payment Method:",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", pady=(0, 5))
        
        self.payment_combo = ctk.CTkComboBox(
            payment_frame,
            values=["Cash", "Card", "UPI", "Bank Transfer", "Cheque"],
            height=35,
            state="readonly"
        )
        self.payment_combo.pack(fill="x")
        self.payment_combo.set("Cash")
        
        # Payment status
        status_frame = ctk.CTkFrame(section, fg_color="transparent")
        status_frame.grid(row=4, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        ctk.CTkLabel(
            status_frame,
            text="Payment Status:",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", pady=(0, 5))
        
        self.status_combo = ctk.CTkComboBox(
            status_frame,
            values=["Paid", "Pending", "Partial"],
            height=35,
            state="readonly"
        )
        self.status_combo.pack(fill="x")
        self.status_combo.set("Paid")
        
        # Action buttons
        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.grid(row=5, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        clear_btn = ctk.CTkButton(
            btn_frame,
            text="Clear Cart",
            command=self.clear_cart,
            fg_color="transparent",
            border_width=2,
            height=40
        )
        clear_btn.pack(fill="x", pady=(0, 5))
        
        generate_btn = ctk.CTkButton(
            btn_frame,
            text="Generate Invoice",
            command=self.generate_invoice,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        generate_btn.pack(fill="x")
    
    def load_data(self):
        """Load customers and pipes"""
        with DatabaseManager() as db:
            # Load customers
            customers = db.get_all_customers()
            self.customers = customers
            customer_names = [f"{c['name']} ({c['phone']})" for c in customers]
            if customer_names:
                self.customer_combo.configure(values=customer_names)
            
            # Load pipes
            pipes = db.get_all_pipes()
            self.all_pipes = pipes
            self.display_pipes(pipes)
    
    def search_pipes(self):
        """Search and filter pipes"""
        search_term = self.search_entry.get().strip().lower()
        
        if not search_term:
            self.display_pipes(self.all_pipes)
            return
        
        filtered = [
            p for p in self.all_pipes
            if search_term in p['name'].lower() or
               search_term in p['type'].lower() or
               search_term in p['material'].lower()
        ]
        self.display_pipes(filtered)
    
    def display_pipes(self, pipes):
        """Display available pipes"""
        # Clear existing
        for widget in self.pipes_scroll.winfo_children():
            widget.destroy()
        
        if not pipes:
            no_items = ctk.CTkLabel(
                self.pipes_scroll,
                text="No pipes available",
                font=ctk.CTkFont(size=13)
            )
            no_items.pack(pady=20)
            return
        
        # Add pipe items
        for pipe in pipes:
            if pipe['stock_quantity'] <= 0:
                continue  # Skip out of stock items
            
            self.create_pipe_item(pipe)
    
    def create_pipe_item(self, pipe):
        """Create a selectable pipe item"""
        item_frame = ctk.CTkFrame(self.pipes_scroll)
        item_frame.pack(fill="x", padx=5, pady=5)
        item_frame.grid_columnconfigure(0, weight=1)
        
        # Pipe info
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        name_label = ctk.CTkLabel(
            info_frame,
            text=pipe['name'],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        name_label.pack(anchor="w")
        
        details = f"{pipe['type']} | {pipe['material']} | Ø{pipe['diameter']} x {pipe['length']}"
        details_label = ctk.CTkLabel(
            info_frame,
            text=details,
            font=ctk.CTkFont(size=10),
            anchor="w"
        )
        details_label.pack(anchor="w")
        
        price_stock = f"Price: {config.CURRENCY_SYMBOL}{pipe['unit_price']:.2f} | Stock: {pipe['stock_quantity']}"
        price_label = ctk.CTkLabel(
            info_frame,
            text=price_stock,
            font=ctk.CTkFont(size=10),
            anchor="w"
        )
        price_label.pack(anchor="w")
        
        # Quantity and add button
        action_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        action_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        ctk.CTkLabel(
            action_frame,
            text="Qty:",
            font=ctk.CTkFont(size=11)
        ).pack(side="left", padx=(0, 5))
        
        qty_entry = ctk.CTkEntry(action_frame, width=60, height=28)
        qty_entry.pack(side="left", padx=(0, 10))
        qty_entry.insert(0, "1")
        
        add_btn = ctk.CTkButton(
            action_frame,
            text="Add to Cart",
            command=lambda p=pipe, q=qty_entry: self.add_to_cart(p, q),
            height=28,
            width=100
        )
        add_btn.pack(side="left")
    
    def add_to_cart(self, pipe, qty_entry):
        """Add item to cart"""
        try:
            quantity = int(qty_entry.get())
            if quantity <= 0:
                messagebox.showerror("Error", "Quantity must be greater than 0")
                return
            
            if quantity > pipe['stock_quantity']:
                messagebox.showerror("Error", f"Only {pipe['stock_quantity']} units available in stock")
                return
            
            # Check if item already in cart
            for item in self.cart_items:
                if item['pipe_id'] == pipe['id']:
                    item['quantity'] += quantity
                    item['subtotal'] = item['quantity'] * item['unit_price']
                    self.update_cart_display()
                    return
            
            # Add new item
            cart_item = {
                'pipe_id': pipe['id'],
                'pipe_name': pipe['name'],
                'pipe_type': pipe['type'],
                'material': pipe['material'],
                'diameter': pipe['diameter'],
                'length': pipe['length'],
                'quantity': quantity,
                'unit_price': pipe['unit_price'],
                'subtotal': quantity * pipe['unit_price']
            }
            self.cart_items.append(cart_item)
            self.update_cart_display()
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity")
    
    def update_cart_display(self):
        """Update cart display"""
        # Clear cart
        for widget in self.cart_scroll.winfo_children():
            widget.destroy()
        
        if not self.cart_items:
            empty_label = ctk.CTkLabel(
                self.cart_scroll,
                text="Cart is empty",
                font=ctk.CTkFont(size=12)
            )
            empty_label.pack(pady=20)
            self.total_label.configure(text=f"{config.CURRENCY_SYMBOL}0.00")
            return
        
        # Display cart items
        total = 0
        for idx, item in enumerate(self.cart_items):
            item_frame = ctk.CTkFrame(self.cart_scroll)
            item_frame.pack(fill="x", padx=5, pady=5)
            
            # Item info
            name_label = ctk.CTkLabel(
                item_frame,
                text=item['pipe_name'],
                font=ctk.CTkFont(size=11, weight="bold"),
                anchor="w"
            )
            name_label.pack(padx=10, pady=(10, 2), anchor="w")
            
            qty_price = f"Qty: {item['quantity']} × {config.CURRENCY_SYMBOL}{item['unit_price']:.2f}"
            qty_label = ctk.CTkLabel(
                item_frame,
                text=qty_price,
                font=ctk.CTkFont(size=10),
                anchor="w"
            )
            qty_label.pack(padx=10, pady=(0, 2), anchor="w")
            
            subtotal_label = ctk.CTkLabel(
                item_frame,
                text=f"Subtotal: {config.CURRENCY_SYMBOL}{item['subtotal']:.2f}",
                font=ctk.CTkFont(size=10),
                anchor="w"
            )
            subtotal_label.pack(padx=10, pady=(0, 5), anchor="w")
            
            # Remove button
            remove_btn = ctk.CTkButton(
                item_frame,
                text="Remove",
                command=lambda i=idx: self.remove_from_cart(i),
                height=25,
                width=80,
                fg_color="red",
                hover_color="darkred",
                font=ctk.CTkFont(size=10)
            )
            remove_btn.pack(padx=10, pady=(0, 10), anchor="e")
            
            total += item['subtotal']
        
        # Update total
        self.total_label.configure(text=f"{config.CURRENCY_SYMBOL}{total:,.2f}")
    
    def remove_from_cart(self, index):
        """Remove item from cart"""
        if 0 <= index < len(self.cart_items):
            self.cart_items.pop(index)
            self.update_cart_display()
    
    def clear_cart(self):
        """Clear all items from cart"""
        if self.cart_items:
            confirm = messagebox.askyesno("Confirm", "Clear all items from cart?")
            if confirm:
                self.cart_items = []
                self.update_cart_display()
    
    def on_customer_selected(self, choice):
        """Handle customer selection"""
        if choice == "Select a customer...":
            self.selected_customer = None
            return
        
        # Extract customer from choice
        for customer in self.customers:
            if f"{customer['name']} ({customer['phone']})" == choice:
                self.selected_customer = customer
                break
    
    def quick_add_customer(self):
        """Quick add customer"""
        from ui.customers import CustomerDialog
        
        dialog = CustomerDialog(self, title="Add New Customer")
        self.wait_window(dialog)
        
        if dialog.result:
            with DatabaseManager() as db:
                customer_id = db.add_customer(**dialog.result)
                # Reload customers
                self.load_data()
                # Select the new customer
                new_customer = db.get_customer_by_id(customer_id)
                if new_customer:
                    self.customer_combo.set(f"{new_customer['name']} ({new_customer['phone']})")
                    self.selected_customer = new_customer
    
    def generate_invoice(self):
        """Generate invoice"""
        # Validate
        if not self.selected_customer:
            messagebox.showerror("Error", "Please select a customer")
            return
        
        if not self.cart_items:
            messagebox.showerror("Error", "Cart is empty. Add items to cart first.")
            return
        
        try:
            # Create invoice in database
            with DatabaseManager() as db:
                invoice_items = [
                    {
                        'pipe_id': item['pipe_id'],
                        'quantity': item['quantity'],
                        'unit_price': item['unit_price']
                    }
                    for item in self.cart_items
                ]
                
                invoice_id, invoice_number = db.create_invoice(
                    customer_id=self.selected_customer['id'],
                    items=invoice_items,
                    payment_status=self.status_combo.get(),
                    payment_method=self.payment_combo.get()
                )
                
                # Get full invoice data for PDF
                invoice_data = db.get_invoice_by_id(invoice_id)
            
            # Generate PDF
            pdf_path = generate_invoice_pdf(invoice_data, output_dir="invoices")
            
            if pdf_path:
                # Ask user if they want to open the PDF
                result = messagebox.askyesno(
                    "Success",
                    f"Invoice {invoice_number} generated successfully!\n\nDo you want to open the PDF?"
                )
                
                if result:
                    os.startfile(pdf_path)
                
                # Clear cart and reset
                self.cart_items = []
                self.update_cart_display()
                self.customer_combo.set("Select a customer...")
                self.selected_customer = None
                self.load_data()
            else:
                messagebox.showerror("Error", "Failed to generate PDF invoice")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate invoice:\n{str(e)}")
    
    def refresh(self):
        """Refresh view"""
        self.load_data()
