"""
Professional Billing View for Ajantha plast & Sri Ambal Pipes
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
from utils.pdf_generator import generate_invoice_pdf
import config
from datetime import datetime
import os
from utils.animations import AnimationHelper


class BillingView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.selected_customer = None
        self.cart_items = []
        
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        """Create professional billing widgets"""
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
        content_frame.grid_columnconfigure(0, weight=3)
        content_frame.grid_columnconfigure(1, weight=2)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Left column - Product selection
        self.create_product_selection(content_frame)
        
        # Right column - Cart and checkout
        self.create_cart_section(content_frame)
    
    def create_product_selection(self, parent):
        """Create product selection section"""
        section = ctk.CTkFrame(parent)
        section.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        section.grid_rowconfigure(3, weight=1)
        section.grid_columnconfigure(0, weight=1)
        
        # Customer selection
        customer_frame = ctk.CTkFrame(section)
        customer_frame.grid(row=0, column=0, padx=20, pady=(20, 15), sticky="ew")
        customer_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            customer_frame,
            text="Customer:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")
        
        self.customer_combo = ctk.CTkComboBox(
            customer_frame,
            values=["Select customer..."],
            command=self.on_customer_selected,
            height=38,
            state="readonly",
            font=ctk.CTkFont(size=13)
        )
        self.customer_combo.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.customer_combo.set("Select customer...")
        
        add_customer_btn = ctk.CTkButton(
            customer_frame,
            text="+ New",
            command=self.quick_add_customer,
            width=80,
            height=38,
            font=ctk.CTkFont(size=12)
        )
        add_customer_btn.grid(row=0, column=2)
        
        # Search products
        search_frame = ctk.CTkFrame(section, fg_color="transparent")
        search_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search products by name, type, or material...",
            height=38,
            font=ctk.CTkFont(size=13)
        )
        self.search_entry.pack(fill="x")
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_products())
        
        # Products header
        header_label = ctk.CTkLabel(
            section,
            text="📦 Available Products",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        header_label.grid(row=2, column=0, padx=20, pady=(10, 5), sticky="w")
        
        # Products list
        self.products_scroll = ctk.CTkScrollableFrame(section)
        self.products_scroll.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.products_scroll.grid_columnconfigure(0, weight=1)
    
    def create_cart_section(self, parent):
        """Create cart and checkout section"""
        section = ctk.CTkFrame(parent, fg_color=("gray90", "gray13"))
        section.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        section.grid_rowconfigure(1, weight=1)
        section.grid_columnconfigure(0, weight=1)
        
        # Cart header
        cart_header_frame = ctk.CTkFrame(section, fg_color="transparent")
        cart_header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        ctk.CTkLabel(
            cart_header_frame,
            text="🛒 Cart",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left")
        
        self.cart_count_label = ctk.CTkLabel(
            cart_header_frame,
            text="(0 items)",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        self.cart_count_label.pack(side="left", padx=10)
        
        # Cart items
        self.cart_scroll = ctk.CTkScrollableFrame(section, fg_color="transparent")
        self.cart_scroll.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="nsew")
        self.cart_scroll.grid_columnconfigure(0, weight=1)
        
        # Totals section
        totals_frame = ctk.CTkFrame(section)
        totals_frame.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        # Subtotal
        subtotal_row = ctk.CTkFrame(totals_frame, fg_color="transparent")
        subtotal_row.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(subtotal_row, text="Subtotal:", font=ctk.CTkFont(size=13)).pack(side="left")
        self.subtotal_label = ctk.CTkLabel(subtotal_row, text=f"{config.CURRENCY_SYMBOL}0.00", font=ctk.CTkFont(size=13))
        self.subtotal_label.pack(side="right")
        
        # GST
        if config.ENABLE_GST:
            gst_row = ctk.CTkFrame(totals_frame, fg_color="transparent")
            gst_row.pack(fill="x", padx=15, pady=5)
            ctk.CTkLabel(gst_row, text=f"GST ({config.GST_RATE*100:.0f}%):", font=ctk.CTkFont(size=13)).pack(side="left")
            self.gst_label = ctk.CTkLabel(gst_row, text=f"{config.CURRENCY_SYMBOL}0.00", font=ctk.CTkFont(size=13))
            self.gst_label.pack(side="right")
        
        # Separator
        separator = ctk.CTkFrame(totals_frame, height=2, fg_color="gray")
        separator.pack(fill="x", padx=15, pady=10)
        
        # Total
        total_row = ctk.CTkFrame(totals_frame, fg_color="transparent")
        total_row.pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(total_row, text="Total:", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left")
        self.total_label = ctk.CTkLabel(
            total_row,
            text=f"{config.CURRENCY_SYMBOL}0.00",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=("green", "lightgreen")
        )
        self.total_label.pack(side="right")
        
        # Payment details
        payment_frame = ctk.CTkFrame(section, fg_color="transparent")
        payment_frame.grid(row=3, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        # Payment method
        ctk.CTkLabel(
            payment_frame,
            text="Payment Method:",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.payment_combo = ctk.CTkComboBox(
            payment_frame,
            values=["Cash", "Card", "UPI", "Bank Transfer", "Cheque"],
            height=35,
            state="readonly"
        )
        self.payment_combo.pack(fill="x", pady=(0, 10))
        self.payment_combo.set("Cash")
        
        # Payment status
        ctk.CTkLabel(
            payment_frame,
            text="Payment Status:",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.status_combo = ctk.CTkComboBox(
            payment_frame,
            values=["Paid", "Pending", "Partial"],
            height=35,
            state="readonly"
        )
        self.status_combo.pack(fill="x")
        self.status_combo.set("Paid")
        
        # Action buttons
        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        clear_btn = ctk.CTkButton(
            btn_frame,
            text="🗑️ Clear Cart",
            command=self.clear_cart,
            fg_color="transparent",
            border_width=2,
            height=42,
            font=ctk.CTkFont(size=13)
        )
        clear_btn.pack(fill="x", pady=(0, 8))
        
        generate_btn = ctk.CTkButton(
            btn_frame,
            text="✓ Generate Invoice",
            command=self.generate_invoice,
            height=50,
            font=ctk.CTkFont(size=15, weight="bold")
        )
        generate_btn.pack(fill="x")
    
    def load_data(self):
        """Load customers and products"""
        with DatabaseManager() as db:
            # Load customers
            customers = db.get_all_customers()
            self.customers = customers
            customer_names = [f"{c['name']} - {c['phone']}" for c in customers]
            if customer_names:
                self.customer_combo.configure(values=customer_names)
            
            # Load products
            products = db.get_all_pipes()
            self.all_products = products
            self.display_products(products)
    
    def search_products(self):
        """Search and filter products"""
        search_term = self.search_entry.get().strip().lower()
        
        if not search_term:
            self.display_products(self.all_products)
            return
        
        filtered = [
            p for p in self.all_products
            if search_term in p['name'].lower() or
               search_term in p['type'].lower() or
               search_term in p['material'].lower() or
               search_term in p.get('brand', '').lower() or
               search_term in p.get('category', '').lower()
        ]
        self.display_products(filtered)
    
    def display_products(self, products):
        """Display available products in a professional card layout"""
        # Clear existing
        for widget in self.products_scroll.winfo_children():
            widget.destroy()
        
        if not products:
            no_items = ctk.CTkLabel(
                self.products_scroll,
                text="No products available",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            )
            no_items.pack(pady=40)
            return
        
        # Add product cards
        for product in products:
            if product['stock_quantity'] <= 0:
                continue  # Skip out of stock items
            
            self.create_product_card(product)
    
    def create_product_card(self, product):
        """Create a professional product card with hover effect"""
        card = ctk.CTkFrame(self.products_scroll, fg_color=("white", "gray20"), corner_radius=8)
        card.pack(fill="x", padx=5, pady=8)
        
        # Add hover effect to card
        self.add_product_card_hover(card)
        
        # Main content frame
        content_frame = ctk.CTkFrame(card, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=15, pady=12)
        
        # Product name with category badge
        header_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 8))
        
        name_label = ctk.CTkLabel(
            header_frame,
            text=product['name'],
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        name_label.pack(side="left", fill="x", expand=True)
        
        # Category badge
        if product.get('category'):
            category_badge = ctk.CTkLabel(
                header_frame,
                text=product['category'],
                font=ctk.CTkFont(size=9),
                fg_color=("gray70", "gray30"),
                corner_radius=4,
                padx=8,
                pady=2
            )
            category_badge.pack(side="right", padx=(5, 0))
        
        # Product details
        details_text = f"Type: {product['type']} | Material: {product['material']}"
        if product.get('diameter') and product.get('length'):
            details_text += f" | Ø{product['diameter']}mm × {product['length']}m"
        
        if product.get('brand'):
            details_text = f"🏷️ {product['brand']} | " + details_text
        
        details_label = ctk.CTkLabel(
            content_frame,
            text=details_text,
            font=ctk.CTkFont(size=11),
            anchor="w",
            text_color="gray"
        )
        details_label.pack(fill="x", pady=(0, 8))
        
        # Price and stock row
        bottom_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        bottom_frame.pack(fill="x")
        
        # Price
        price_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        price_frame.pack(side="left", fill="x", expand=True)
        
        price_label = ctk.CTkLabel(
            price_frame,
            text=f"{config.CURRENCY_SYMBOL}{product['unit_price']:.2f}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("green", "lightgreen")
        )
        price_label.pack(side="left")
        
        # Stock indicator
        stock_qty = product['stock_quantity']
        stock_color = "green" if stock_qty > product['reorder_level'] else "orange"
        stock_label = ctk.CTkLabel(
            price_frame,
            text=f"Stock: {stock_qty}",
            font=ctk.CTkFont(size=11),
            text_color=stock_color
        )
        stock_label.pack(side="left", padx=(15, 0))
        
        # Quantity and add button
        action_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        action_frame.pack(side="right")
        
        ctk.CTkLabel(
            action_frame,
            text="Qty:",
            font=ctk.CTkFont(size=11)
        ).pack(side="left", padx=(0, 5))
        
        qty_entry = ctk.CTkEntry(action_frame, width=50, height=32)
        qty_entry.pack(side="left", padx=(0, 8))
        qty_entry.insert(0, "1")
        
        add_btn = ctk.CTkButton(
            action_frame,
            text="+ Add",
            command=lambda p=product, q=qty_entry: self.add_to_cart(p, q),
            height=32,
            width=80,
            font=ctk.CTkFont(size=12, weight="bold"),
            corner_radius=6
        )
        add_btn.pack(side="left")
        
        # Add hover effect to button
        self.add_button_hover(add_btn)
    
    def add_product_card_hover(self, card):
        """Add hover effect to product card"""
        original_fg = card.cget("fg_color")
        
        def on_enter(e):
            if ctk.get_appearance_mode() == "Dark":
                card.configure(fg_color=("gray92", "gray18"))
            else:
                card.configure(fg_color=("gray98", "gray22"))
        
        def on_leave(e):
            card.configure(fg_color=original_fg)
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
    
    def add_button_hover(self, button):
        """Add hover effect to button"""
        def on_enter(e):
            button.configure(cursor="hand2")
        
        def on_leave(e):
            button.configure(cursor="")
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
    
    def add_to_cart(self, product, qty_entry):
        """Add item to cart"""
        try:
            quantity = int(qty_entry.get())
            if quantity <= 0:
                messagebox.showerror("Error", "Quantity must be greater than 0")
                return
            
            if quantity > product['stock_quantity']:
                messagebox.showerror("Error", f"Only {product['stock_quantity']} units available")
                return
            
            # Check if item already in cart
            for item in self.cart_items:
                if item['pipe_id'] == product['id']:
                    item['quantity'] += quantity
                    item['subtotal'] = item['quantity'] * item['unit_price']
                    self.update_cart_display()
                    qty_entry.delete(0, 'end')
                    qty_entry.insert(0, "1")
                    return
            
            # Add new item
            cart_item = {
                'pipe_id': product['id'],
                'pipe_name': product['name'],
                'pipe_type': product['type'],
                'material': product['material'],
                'diameter': product.get('diameter'),
                'length': product.get('length'),
                'quantity': quantity,
                'unit_price': product['unit_price'],
                'subtotal': quantity * product['unit_price']
            }
            self.cart_items.append(cart_item)
            self.update_cart_display()
            
            # Flash effect when item added
            AnimationHelper.flash_widget(qty_entry, color=("green", "lightgreen"), duration=300)
            
            qty_entry.delete(0, 'end')
            qty_entry.insert(0, "1")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity")
    
    def update_cart_display(self):
        """Update cart display with totals"""
        # Clear cart
        for widget in self.cart_scroll.winfo_children():
            widget.destroy()
        
        if not self.cart_items:
            empty_label = ctk.CTkLabel(
                self.cart_scroll,
                text="Cart is empty\n\nAdd products to get started",
                font=ctk.CTkFont(size=13),
                text_color="gray"
            )
            empty_label.pack(pady=40)
            self.cart_count_label.configure(text="(0 items)")
            self.subtotal_label.configure(text=f"{config.CURRENCY_SYMBOL}0.00")
            if config.ENABLE_GST:
                self.gst_label.configure(text=f"{config.CURRENCY_SYMBOL}0.00")
            self.total_label.configure(text=f"{config.CURRENCY_SYMBOL}0.00")
            return
        
        # Update cart count
        total_items = sum(item['quantity'] for item in self.cart_items)
        self.cart_count_label.configure(text=f"({total_items} items)")
        
        # Display cart items with animation
        subtotal = 0
        for idx, item in enumerate(self.cart_items):
            item_card = ctk.CTkFrame(self.cart_scroll, fg_color=("white", "gray20"), corner_radius=6)
            item_card.pack(fill="x", padx=5, pady=5)
            
            # Animate cart item appearance
            AnimationHelper.fade_in(item_card, duration=200, delay=idx * 30)
            
            content = ctk.CTkFrame(item_card, fg_color="transparent")
            content.pack(fill="both", expand=True, padx=12, pady=10)
            
            # Item name
            name_label = ctk.CTkLabel(
                content,
                text=item['pipe_name'],
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w"
            )
            name_label.pack(fill="x", pady=(0, 4))
            
            # Quantity controls and price
            qty_row = ctk.CTkFrame(content, fg_color="transparent")
            qty_row.pack(fill="x", pady=(0, 4))
            
            # Decrease button
            decrease_btn = ctk.CTkButton(
                qty_row,
                text="−",
                command=lambda i=idx: self.decrease_quantity(i),
                width=24,
                height=24,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color=("gray70", "gray30"),
                hover_color=("gray60", "gray40")
            )
            decrease_btn.pack(side="left", padx=(0, 4))
            
            # Quantity display
            qty_label = ctk.CTkLabel(
                qty_row,
                text=f"{item['quantity']}",
                font=ctk.CTkFont(size=12, weight="bold"),
                width=30
            )
            qty_label.pack(side="left", padx=2)
            
            # Increase button
            increase_btn = ctk.CTkButton(
                qty_row,
                text="+",
                command=lambda i=idx: self.increase_quantity(i),
                width=24,
                height=24,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color=("gray70", "gray30"),
                hover_color=("gray60", "gray40")
            )
            increase_btn.pack(side="left", padx=(4, 8))
            
            # Price per unit
            price_label = ctk.CTkLabel(
                qty_row,
                text=f"× {config.CURRENCY_SYMBOL}{item['unit_price']:.2f}",
                font=ctk.CTkFont(size=11),
                text_color="gray"
            )
            price_label.pack(side="left")
            
            # Bottom row: subtotal and remove button
            bottom_row = ctk.CTkFrame(content, fg_color="transparent")
            bottom_row.pack(fill="x")
            
            subtotal_label = ctk.CTkLabel(
                bottom_row,
                text=f"{config.CURRENCY_SYMBOL}{item['subtotal']:.2f}",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=("green", "lightgreen")
            )
            subtotal_label.pack(side="left")
            
            remove_btn = ctk.CTkButton(
                bottom_row,
                text="✕",
                command=lambda i=idx: self.remove_from_cart(i),
                height=24,
                width=24,
                fg_color="red",
                hover_color="darkred",
                font=ctk.CTkFont(size=12)
            )
            remove_btn.pack(side="right")
            
            subtotal += item['subtotal']
        
        # Calculate totals
        gst_amount = subtotal * config.GST_RATE if config.ENABLE_GST else 0
        total = subtotal + gst_amount
        
        # Update labels
        self.subtotal_label.configure(text=f"{config.CURRENCY_SYMBOL}{subtotal:,.2f}")
        if config.ENABLE_GST:
            self.gst_label.configure(text=f"{config.CURRENCY_SYMBOL}{gst_amount:,.2f}")
        self.total_label.configure(text=f"{config.CURRENCY_SYMBOL}{total:,.2f}")
    
    def remove_from_cart(self, index):
        """Remove item from cart"""
        if 0 <= index < len(self.cart_items):
            self.cart_items.pop(index)
            self.update_cart_display()
    
    def increase_quantity(self, index):
        """Increase quantity of cart item"""
        if 0 <= index < len(self.cart_items):
            item = self.cart_items[index]
            # Check stock availability
            product = next((p for p in self.all_products if p['id'] == item['pipe_id']), None)
            if product and item['quantity'] < product['stock_quantity']:
                item['quantity'] += 1
                item['subtotal'] = item['quantity'] * item['unit_price']
                self.update_cart_display()
            else:
                messagebox.showwarning("Stock Limit", "Cannot add more. Stock limit reached.")
    
    def decrease_quantity(self, index):
        """Decrease quantity of cart item"""
        if 0 <= index < len(self.cart_items):
            item = self.cart_items[index]
            if item['quantity'] > 1:
                item['quantity'] -= 1
                item['subtotal'] = item['quantity'] * item['unit_price']
                self.update_cart_display()
            else:
                # If quantity is 1, remove the item instead
                self.remove_from_cart(index)
    
    def clear_cart(self):
        """Clear all items from cart"""
        if self.cart_items:
            confirm = messagebox.askyesno("Confirm", "Clear all items from cart?")
            if confirm:
                self.cart_items = []
                self.update_cart_display()
    
    def on_customer_selected(self, choice):
        """Handle customer selection"""
        if choice == "Select customer...":
            self.selected_customer = None
            return
        
        # Extract customer from choice
        for customer in self.customers:
            if f"{customer['name']} - {customer['phone']}" == choice:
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
                    self.customer_combo.set(f"{new_customer['name']} - {new_customer['phone']}")
                    self.selected_customer = new_customer
    
    def generate_invoice(self):
        """Generate invoice with proper error handling"""
        # Validate
        if not self.selected_customer:
            messagebox.showerror("Error", "Please select a customer")
            return
        
        if not self.cart_items:
            messagebox.showerror("Error", "Cart is empty. Add items first.")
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
            
            if pdf_path and os.path.exists(pdf_path):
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
                self.customer_combo.set("Select customer...")
                self.selected_customer = None
                self.load_data()
            else:
                messagebox.showerror("Error", "Failed to generate PDF invoice.\nPlease check the console for details.")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate invoice:\n{str(e)}")
            print(f"Invoice generation error: {e}")
            import traceback
            traceback.print_exc()
    
    def refresh(self):
        """Refresh view"""
        self.load_data()
