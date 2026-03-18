"""
Quotation System for Ajantha plast & Sri Ambal Pipes
Create quotations for customers and convert them to invoices
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
import config
import os


class QuotationsView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.all_quotations = []  # initialize before widgets to prevent apply_filter crash
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(header, text="📄 Quotation Management",
                     font=ctk.CTkFont(size=28, weight="bold")).grid(row=0, column=0, sticky="w")

        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(btn_frame, text="+ New Quotation",
                      command=self.create_quotation_dialog,
                      height=40, font=ctk.CTkFont(size=14, weight="bold")
                      ).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🔄 Refresh",
                      command=self.load_data, height=40, width=100,
                      fg_color="transparent", border_width=2
                      ).pack(side="left", padx=5)

        # Filter tabs
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.grid(row=1, column=0, padx=20, pady=(0, 5), sticky="ew")
        self.filter_var = ctk.StringVar(value="All")
        for status in ["All", "Pending", "Converted", "Cancelled"]:
            ctk.CTkRadioButton(filter_frame, text=status,
                               variable=self.filter_var, value=status,
                               command=self.apply_filter
                               ).pack(side="left", padx=10, pady=5)

        # List
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, padx=20, pady=5, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.list_scroll = ctk.CTkScrollableFrame(content, fg_color="transparent")
        self.list_scroll.grid(row=0, column=0, sticky="nsew")
        self.list_scroll.grid_columnconfigure(0, weight=1)

    def load_data(self):
        try:
            with DatabaseManager() as db:
                self.all_quotations = db.get_all_quotations()
            self.apply_filter()
        except Exception as e:
            print(f"Error loading quotations: {e}")

    def apply_filter(self):
        f = self.filter_var.get()
        if f == "All":
            self.display_quotations(self.all_quotations)
        else:
            filtered = [q for q in self.all_quotations if q['status'] == f]
            self.display_quotations(filtered)

    def display_quotations(self, quotations):
        for w in self.list_scroll.winfo_children():
            w.destroy()

        if not quotations:
            ctk.CTkLabel(self.list_scroll,
                         text="No quotations found.\nClick '+ New Quotation' to create one.",
                         font=ctk.CTkFont(size=14), text_color="gray"
                         ).pack(expand=True, pady=60)
            return

        headers = ["Quotation #", "Customer", "Date", "Total Amount", "Status", "Actions"]
        header_row = ctk.CTkFrame(self.list_scroll, fg_color=("gray20", "gray20"), corner_radius=8)
        header_row.pack(fill="x", padx=5, pady=(0, 3))
        col_widths = [110, 180, 110, 140, 110, 230]
        for i, (h, w) in enumerate(zip(headers, col_widths)):
            ctk.CTkLabel(header_row, text=h, font=ctk.CTkFont(size=12, weight="bold"),
                         text_color="white", width=w, anchor="w"
                         ).grid(row=0, column=i, padx=8, pady=8, sticky="w")
            header_row.grid_columnconfigure(i, weight=1 if i == 1 else 0)

        for q in quotations:
            row_frame = ctk.CTkFrame(self.list_scroll, fg_color=("gray95", "gray17"), corner_radius=6)
            row_frame.pack(fill="x", padx=5, pady=2)

            try:
                date_str = q['date'][:10]
            except Exception:
                date_str = "N/A"

            status_colors = {
                "Pending": "#E67E22",
                "Converted": "#27AE60",
                "Cancelled": "#E74C3C"
            }
            sc = status_colors.get(q.get('status', 'Pending'), "#888")

            values = [q['quotation_number'], q['customer_name'], date_str,
                      f"{config.CURRENCY_SYMBOL}{q['total_amount']:,.2f}"]
            for i, (val, w) in enumerate(zip(values, col_widths)):
                ctk.CTkLabel(row_frame, text=val, font=ctk.CTkFont(size=12),
                             width=w, anchor="w"
                             ).grid(row=0, column=i, padx=8, pady=8, sticky="w")
                row_frame.grid_columnconfigure(i, weight=1 if i == 1 else 0)

            # Status badge
            ctk.CTkLabel(row_frame, text=q.get('status', 'Pending'),
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color=sc, width=110, anchor="w"
                         ).grid(row=0, column=4, padx=8, pady=8, sticky="w")

            # Action buttons
            act = ctk.CTkFrame(row_frame, fg_color="transparent")
            act.grid(row=0, column=5, padx=5, pady=4)

            ctk.CTkButton(act, text="View", command=lambda qid=q['id']: self.view_quotation(qid),
                          width=60, height=28, font=ctk.CTkFont(size=11),
                          fg_color="transparent", border_width=1
                          ).pack(side="left", padx=3)

            if q.get('status') == 'Pending':
                ctk.CTkButton(act, text="→ Invoice",
                              command=lambda qid=q['id']: self.convert_to_invoice(qid),
                              width=80, height=28, font=ctk.CTkFont(size=11),
                              fg_color="#27AE60", hover_color="#1C8139"
                              ).pack(side="left", padx=3)
                ctk.CTkButton(act, text="Cancel",
                              command=lambda qid=q['id']: self.cancel_quotation(qid),
                              width=60, height=28, font=ctk.CTkFont(size=11),
                              fg_color="#E74C3C", hover_color="#C0392B"
                              ).pack(side="left", padx=3)

            ctk.CTkButton(act, text="PDF",
                          command=lambda qid=q['id']: self.generate_pdf(qid),
                          width=55, height=28, font=ctk.CTkFont(size=11),
                          fg_color="transparent", border_width=1
                          ).pack(side="left", padx=3)

    def view_quotation(self, quotation_id):
        try:
            with DatabaseManager() as db:
                q = db.get_quotation_by_id(quotation_id)
            if q:
                QuotationDetailDialog(self, q)
        except Exception as e:
            messagebox.showerror("Error", f"Could not load quotation: {e}")

    def convert_to_invoice(self, quotation_id):
        confirm = messagebox.askyesno("Convert to Invoice",
                                       "Convert this quotation to an invoice?\nThis will reduce inventory stock.")
        if confirm:
            try:
                with DatabaseManager() as db:
                    result = db.convert_quotation_to_invoice(quotation_id)
                if result:
                    invoice_id, invoice_number = result
                    messagebox.showinfo("Success",
                                        f"Quotation converted to Invoice {invoice_number}!\nInventory updated.")
                    self.load_data()
                else:
                    messagebox.showerror("Error", "Could not convert quotation.")
            except Exception as e:
                messagebox.showerror("Error", f"Conversion failed: {e}")

    def cancel_quotation(self, quotation_id):
        confirm = messagebox.askyesno("Cancel Quotation", "Are you sure you want to cancel this quotation?")
        if confirm:
            try:
                with DatabaseManager() as db:
                    db.update_quotation_status(quotation_id, "Cancelled")
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", f"Could not cancel quotation: {e}")

    def generate_pdf(self, quotation_id):
        try:
            with DatabaseManager() as db:
                q = db.get_quotation_by_id(quotation_id)
            if not q:
                return
            from utils.pdf_generator import generate_quotation_pdf
            path = generate_quotation_pdf(q)
            if path and os.path.exists(path):
                os.startfile(path)
                messagebox.showinfo("PDF Generated", f"Quotation PDF saved:\n{path}")
            else:
                messagebox.showerror("Error", "Failed to generate PDF.")
        except Exception as e:
            messagebox.showerror("Error", f"PDF generation failed: {e}")

    def create_quotation_dialog(self):
        dlg = NewQuotationDialog(self)
        self.wait_window(dlg)
        if dlg.result:
            try:
                with DatabaseManager() as db:
                    qid, qnum = db.create_quotation(
                        dlg.result['customer_id'],
                        dlg.result['items'],
                        dlg.result.get('notes', '')
                    )
                messagebox.showinfo("Success", f"Quotation {qnum} created successfully!")
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", f"Could not create quotation: {e}")

    def refresh(self):
        self.load_data()


class NewQuotationDialog(ctk.CTkToplevel):
    """Dialog to create a new quotation"""
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Create New Quotation")
        self.geometry("780x620")
        self.resizable(True, True)
        self.transient(parent)
        self.grab_set()
        self.result = None
        self.cart_items = []
        self.all_products = []
        self.customers = []
        self.create_widgets()
        self.load_initial_data()

    def load_initial_data(self):
        try:
            with DatabaseManager() as db:
                self.customers = db.get_all_customers()
                self.all_products = db.get_all_pipes()
        except Exception as e:
            print(f"Error loading data: {e}")
        self.customer_combo.configure(values=[f"{c['name']} - {c['phone']}" for c in self.customers])
        self.product_combo.configure(values=[f"{p['name']} - {p['type']}" for p in self.all_products])

    def create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Customer
        cust_frame = ctk.CTkFrame(self)
        cust_frame.grid(row=0, column=0, padx=15, pady=10, sticky="ew")
        cust_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(cust_frame, text="Customer *", font=ctk.CTkFont(size=13, weight="bold")
                     ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.customer_combo = ctk.CTkComboBox(cust_frame, values=[], height=35, width=350)
        self.customer_combo.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        ctk.CTkLabel(cust_frame, text="Notes", font=ctk.CTkFont(size=13, weight="bold")
                     ).grid(row=0, column=2, padx=10, pady=10, sticky="w")
        self.notes_entry = ctk.CTkEntry(cust_frame, height=35, width=180)
        self.notes_entry.grid(row=0, column=3, padx=10, pady=10, sticky="ew")

        # Product add row
        prod_frame = ctk.CTkFrame(self)
        prod_frame.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        ctk.CTkLabel(prod_frame, text="Product *", font=ctk.CTkFont(size=13, weight="bold")
                     ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.product_combo = ctk.CTkComboBox(prod_frame, values=[], height=35, width=280)
        self.product_combo.grid(row=0, column=1, padx=5, pady=10, sticky="ew")
        prod_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(prod_frame, text="Qty", font=ctk.CTkFont(size=13, weight="bold")
                     ).grid(row=0, column=2, padx=5, pady=10, sticky="w")
        self.qty_entry = ctk.CTkEntry(prod_frame, height=35, width=70)
        self.qty_entry.grid(row=0, column=3, padx=5, pady=10)
        self.qty_entry.insert(0, "1")
        ctk.CTkLabel(prod_frame, text="Price", font=ctk.CTkFont(size=13, weight="bold")
                     ).grid(row=0, column=4, padx=5, pady=10, sticky="w")
        self.price_entry = ctk.CTkEntry(prod_frame, height=35, width=100)
        self.price_entry.grid(row=0, column=5, padx=5, pady=10)
        ctk.CTkButton(prod_frame, text="+ Add", command=self.add_to_cart,
                      height=35, width=80, font=ctk.CTkFont(size=13, weight="bold")
                      ).grid(row=0, column=6, padx=10, pady=10)

        # Cart
        cart_frame = ctk.CTkFrame(self)
        cart_frame.grid(row=2, column=0, padx=15, pady=5, sticky="nsew")
        cart_frame.grid_columnconfigure(0, weight=1)
        cart_frame.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(cart_frame, text="📋 Quotation Items",
                     font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.cart_scroll = ctk.CTkScrollableFrame(cart_frame, height=200, fg_color="transparent")
        self.cart_scroll.grid(row=1, column=0, sticky="nsew", padx=5, pady=(0, 5))
        self.cart_scroll.grid_columnconfigure(0, weight=1)

        # Bottom
        bottom = ctk.CTkFrame(self)
        bottom.grid(row=3, column=0, padx=15, pady=10, sticky="ew")
        bottom.grid_columnconfigure(0, weight=1)
        self.total_label = ctk.CTkLabel(bottom, text="Total: ₹0.00",
                                         font=ctk.CTkFont(size=18, weight="bold"), text_color="#1f4788")
        self.total_label.grid(row=0, column=0, padx=15, pady=10, sticky="w")
        ctk.CTkButton(bottom, text="❌ Cancel", command=self.destroy,
                      fg_color="transparent", border_width=2, height=40, width=120
                      ).grid(row=0, column=1, padx=5, pady=10)
        ctk.CTkButton(bottom, text="✅ Save Quotation", command=self.save,
                      height=40, width=180, font=ctk.CTkFont(size=14, weight="bold")
                      ).grid(row=0, column=2, padx=5, pady=10)

    def add_to_cart(self):
        product_text = self.product_combo.get()
        qty_text = self.qty_entry.get().strip()
        price_text = self.price_entry.get().strip()
        if not product_text or not price_text or not qty_text:
            messagebox.showerror("Error", "Please select product and enter quantity/price.")
            return
        try:
            qty = int(qty_text)
            price = float(price_text)
            if qty <= 0 or price <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "Quantity and price must be positive.")
            return
        product = None
        for p in self.all_products:
            if f"{p['name']} - {p['type']}" == product_text:
                product = p
                break
        if not product:
            messagebox.showerror("Error", "Please select a valid product.")
            return
        subtotal = qty * price
        self.cart_items.append({'pipe_id': product['id'], 'pipe_name': product['name'],
                                 'pipe_type': product['type'], 'quantity': qty,
                                 'price': price, 'subtotal': subtotal})
        self.refresh_cart()

    def refresh_cart(self):
        for w in self.cart_scroll.winfo_children():
            w.destroy()
        if not self.cart_items:
            ctk.CTkLabel(self.cart_scroll, text="No items added.", text_color="gray").pack(pady=20)
            return
        total = 0
        for idx, item in enumerate(self.cart_items):
            row = ctk.CTkFrame(self.cart_scroll, fg_color=("gray90", "gray20"), corner_radius=4)
            row.pack(fill="x", pady=2)
            vals = [item['pipe_name'], item['pipe_type'], str(item['quantity']),
                    f"{config.CURRENCY_SYMBOL}{item['price']:.2f}",
                    f"{config.CURRENCY_SYMBOL}{item['subtotal']:.2f}"]
            for i, v in enumerate(vals):
                ctk.CTkLabel(row, text=v, font=ctk.CTkFont(size=12), anchor="w"
                             ).grid(row=0, column=i, padx=8, pady=6, sticky="w")
                row.grid_columnconfigure(i, weight=1 if i == 0 else 0)
            ctk.CTkButton(row, text="✕", width=30, height=25, fg_color="#E74C3C",
                          command=lambda i=idx: self.remove_item(i)
                          ).grid(row=0, column=5, padx=5, pady=4)
            total += item['subtotal']
        self.total_label.configure(text=f"Total: {config.CURRENCY_SYMBOL}{total:,.2f}")

    def remove_item(self, idx):
        self.cart_items.pop(idx)
        self.refresh_cart()

    def save(self):
        if not self.customer_combo.get():
            messagebox.showerror("Error", "Please select a customer.")
            return
        if not self.cart_items:
            messagebox.showerror("Error", "Please add at least one item.")
            return
        customer_text = self.customer_combo.get()
        customer = None
        for c in self.customers:
            if f"{c['name']} - {c['phone']}" == customer_text:
                customer = c
                break
        if not customer:
            messagebox.showerror("Error", "Please select a valid customer.")
            return
        self.result = {'customer_id': customer['id'], 'items': self.cart_items,
                       'notes': self.notes_entry.get().strip()}
        self.destroy()


class QuotationDetailDialog(ctk.CTkToplevel):
    def __init__(self, parent, quotation):
        super().__init__(parent)
        self.title(f"Quotation - {quotation['quotation_number']}")
        self.geometry("650x500")
        self.transient(parent)
        self.quotation = quotation
        self.create_widgets()

    def create_widgets(self):
        main = ctk.CTkFrame(self)
        main.pack(fill="both", expand=True, padx=15, pady=15)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(main, text=f"Quotation: {self.quotation['quotation_number']}",
                     font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, sticky="w", pady=(0, 5))

        info = ctk.CTkFrame(main, fg_color="transparent")
        info.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(info, text=f"Customer: {self.quotation['customer_name']}",
                     font=ctk.CTkFont(size=13)).pack(side="left", padx=(0, 20))
        ctk.CTkLabel(info, text=f"Date: {self.quotation.get('date', 'N/A')[:10]}",
                     font=ctk.CTkFont(size=13)).pack(side="left", padx=(0, 20))
        ctk.CTkLabel(info, text=f"Total: {config.CURRENCY_SYMBOL}{self.quotation['total_amount']:,.2f}",
                     font=ctk.CTkFont(size=13, weight="bold"), text_color="#1f4788").pack(side="left")

        scroll = ctk.CTkScrollableFrame(main, fg_color="transparent")
        scroll.grid(row=2, column=0, sticky="nsew")

        for idx, item in enumerate(self.quotation.get('items', []), 1):
            row = ctk.CTkFrame(scroll, fg_color=("gray90", "gray17"), corner_radius=4)
            row.pack(fill="x", pady=2)
            vals = [str(idx), item['pipe_name'], item.get('pipe_type', ''), str(item['quantity']),
                    f"{config.CURRENCY_SYMBOL}{item['price']:.2f}",
                    f"{config.CURRENCY_SYMBOL}{item['subtotal']:.2f}"]
            for i, v in enumerate(vals):
                ctk.CTkLabel(row, text=v, font=ctk.CTkFont(size=12)
                             ).grid(row=0, column=i, padx=10, pady=8, sticky="w")

        ctk.CTkButton(main, text="Close", command=self.destroy, height=35
                      ).grid(row=3, column=0, pady=10)
