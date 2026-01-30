"""
Payment Update Dialog
Add this to your project and import it in the invoices view
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
import config


class PaymentUpdateDialog(ctk.CTkToplevel):
    """Dialog for updating payment status of invoices"""
    
    def __init__(self, parent, invoice_data):
        super().__init__(parent)
        
        self.title("Update Payment Status")
        self.geometry("500x400")
        self.resizable(False, False)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self.invoice_data = invoice_data
        self.result = False
        
        self.create_widgets()
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create dialog widgets"""
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header = ctk.CTkLabel(
            main_frame,
            text="💳 Update Payment Status",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        header.pack(pady=(0, 20))
        
        # Invoice details card
        details_frame = ctk.CTkFrame(main_frame)
        details_frame.pack(fill="x", pady=(0, 20))
        
        details_content = ctk.CTkFrame(details_frame, fg_color="transparent")
        details_content.pack(fill="both", padx=15, pady=15)
        
        # Invoice number
        inv_num = ctk.CTkLabel(
            details_content,
            text=f"Invoice: {self.invoice_data['invoice_number']}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        inv_num.pack(anchor="w", pady=(0, 5))
        
        # Customer
        customer = ctk.CTkLabel(
            details_content,
            text=f"Customer: {self.invoice_data.get('customer_name', 'N/A')}",
            font=ctk.CTkFont(size=13)
        )
        customer.pack(anchor="w", pady=(0, 5))
        
        # Amount
        amount = ctk.CTkLabel(
            details_content,
            text=f"Amount: {config.CURRENCY_SYMBOL}{self.invoice_data['total_amount']:,.2f}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("green", "lightgreen")
        )
        amount.pack(anchor="w", pady=(0, 5))
        
        # Current status
        current_status = ctk.CTkLabel(
            details_content,
            text=f"Current Status: {self.invoice_data.get('payment_status', 'Unknown')}",
            font=ctk.CTkFont(size=13)
        )
        current_status.pack(anchor="w")
        
        # Update section
        update_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        update_frame.pack(fill="x", pady=(0, 20))
        
        # New payment status
        ctk.CTkLabel(
            update_frame,
            text="New Payment Status:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.status_var = ctk.StringVar(value=self.invoice_data.get('payment_status', 'Pending'))
        status_menu = ctk.CTkOptionMenu(
            update_frame,
            variable=self.status_var,
            values=["Paid", "Pending", "Partial"],
            height=38
        )
        status_menu.pack(fill="x", pady=(0, 15))
        
        # Payment method
        ctk.CTkLabel(
            update_frame,
            text="Payment Method:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.method_var = ctk.StringVar(value=self.invoice_data.get('payment_method', 'Cash'))
        method_menu = ctk.CTkOptionMenu(
            update_frame,
            variable=self.method_var,
            values=["Cash", "Card", "UPI", "Bank Transfer", "Cheque"],
            height=38
        )
        method_menu.pack(fill="x")
        
        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self.destroy,
            fg_color="transparent",
            border_width=2,
            height=42
        )
        cancel_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        update_btn = ctk.CTkButton(
            btn_frame,
            text="✓ Update Payment",
            command=self.update_payment,
            height=42,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        update_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))
    
    def update_payment(self):
        """Update payment status in database"""
        new_status = self.status_var.get()
        new_method = self.method_var.get()
        
        try:
            with DatabaseManager() as db:
                success = db.update_invoice_payment_status(
                    self.invoice_data['id'],
                    new_status,
                    new_method
                )
            
            if success:
                messagebox.showinfo(
                    "Success",
                    f"Payment status updated to '{new_status}'"
                )
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Error", "Failed to update payment status")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update payment:\n{str(e)}")


class PendingInvoicesDialog(ctk.CTkToplevel):
    """Dialog to view and update pending invoices"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("Pending Invoices")
        self.geometry("800x600")
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        self.load_pending_invoices()
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create dialog widgets"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header_frame,
            text="💰 Pending Payments",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(side="left")
        
        refresh_btn = ctk.CTkButton(
            header_frame,
            text="🔄 Refresh",
            command=self.load_pending_invoices,
            width=100
        )
        refresh_btn.pack(side="right")
        
        # Invoices list
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.scroll_frame.grid_columnconfigure(0, weight=1)
    
    def load_pending_invoices(self):
        """Load and display pending invoices"""
        # Clear existing
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        try:
            with DatabaseManager() as db:
                pending = db.get_pending_invoices()
            
            if not pending:
                no_data = ctk.CTkLabel(
                    self.scroll_frame,
                    text="No pending invoices",
                    font=ctk.CTkFont(size=14),
                    text_color="gray"
                )
                no_data.pack(pady=40)
                return
            
            # Display each pending invoice
            for invoice in pending:
                self.create_invoice_card(invoice)
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load pending invoices:\n{str(e)}")
    
    def create_invoice_card(self, invoice):
        """Create a card for each pending invoice"""
        card = ctk.CTkFrame(self.scroll_frame)
        card.pack(fill="x", pady=8)
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", padx=15, pady=12)
        
        # Top row: Invoice number and amount
        top_row = ctk.CTkFrame(content, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 8))
        
        inv_label = ctk.CTkLabel(
            top_row,
            text=f"📄 {invoice['invoice_number']}",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        inv_label.pack(side="left")
        
        amount_label = ctk.CTkLabel(
            top_row,
            text=f"{config.CURRENCY_SYMBOL}{invoice['total_amount']:,.2f}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("orange", "yellow")
        )
        amount_label.pack(side="right")
        
        # Customer and date
        details = f"Customer: {invoice.get('customer_name', 'N/A')} | Date: {invoice.get('date', 'N/A')[:10]}"
        details_label = ctk.CTkLabel(
            content,
            text=details,
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        details_label.pack(anchor="w", pady=(0, 10))
        
        # Update button
        update_btn = ctk.CTkButton(
            content,
            text="💳 Update Payment",
            command=lambda inv=invoice: self.show_payment_dialog(inv),
            height=35,
            fg_color=("green", "darkgreen")
        )
        update_btn.pack(anchor="e")
    
    def show_payment_dialog(self, invoice):
        """Show payment update dialog"""
        dialog = PaymentUpdateDialog(self, invoice)
        self.wait_window(dialog)
        
        if dialog.result:
            self.load_pending_invoices()  # Refresh list
