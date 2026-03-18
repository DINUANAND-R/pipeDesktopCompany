"""
Customer Management View for Ajantha plast & Sri Ambal Pipes
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
from utils.validators import validate_customer_data
import config


class CustomersView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)  # Changed from row 1 to row 2
        
        self.create_widgets()
        self.refresh()
    
    def create_widgets(self):
        """Create customer management widgets"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        header_frame.grid_columnconfigure(1, weight=1)
        
        title = ctk.CTkLabel(
            header_frame,
            text="👥 Customer Management",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w")
        
        # Buttons
        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=2, sticky="e")
        
        add_btn = ctk.CTkButton(
            btn_frame,
            text="➕ Add Customer",
            command=self.show_add_dialog,
            font=ctk.CTkFont(size=14),
            height=35,
            width=140
        )
        add_btn.pack(side="left", padx=5)
        
        refresh_btn = ctk.CTkButton(
            btn_frame,
            text="🔄 Refresh",
            command=self.refresh,
            font=ctk.CTkFont(size=14),
            height=35,
            width=100,
            fg_color="transparent",
            border_width=2
        )
        refresh_btn.pack(side="left", padx=5)
        
        # Search - moved to row 1
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search by name or phone...",
            font=ctk.CTkFont(size=13),
            height=35
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_customers())
        
        search_btn = ctk.CTkButton(
            search_frame,
            text="Search",
            command=self.search_customers,
            width=100,
            height=35
        )
        search_btn.pack(side="left")
        
        # Scrollable frame - moved to row 2
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.scroll_frame.grid_columnconfigure(0, weight=1)
    
    def refresh(self):
        """Refresh customer list"""
        self.search_entry.delete(0, 'end')
        with DatabaseManager() as db:
            customers = db.get_all_customers()
            self.display_customers(customers)
    
    def search_customers(self):
        """Search customers"""
        search_term = self.search_entry.get().strip()
        
        with DatabaseManager() as db:
            if search_term:
                customers = db.search_customers(search_term)
            else:
                customers = db.get_all_customers()
            self.display_customers(customers)
    
    def display_customers(self, customers):
        """Display customers in the list"""
        # Clear existing
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        if not customers:
            no_items = ctk.CTkLabel(
                self.scroll_frame,
                text="No customers found. Click 'Add Customer' to add new customers.",
                font=ctk.CTkFont(size=14)
            )
            no_items.pack(pady=40)
            return
        
        # Header with fixed column widths
        header_frame = ctk.CTkFrame(self.scroll_frame, fg_color=("gray85", "gray20"), corner_radius=8)
        header_frame.pack(fill="x", padx=5, pady=(5, 10))
        
        # Define column widths for consistent alignment
        column_widths = [250, 180, 250, 220]
        headers = ["Name", "Phone", "Email", "Actions"]
        
        for idx, (header, width) in enumerate(zip(headers, column_widths)):
            label = ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=width,
                anchor="w"
            )
            label.grid(row=0, column=idx, padx=12, pady=12, sticky="w")
        
        # Customer items
        for customer in customers:
            self.create_customer_item(customer)
    
    def create_customer_item(self, customer):
        """Create a customer item row"""
        # Define column widths (same as header)
        column_widths = [250, 180, 250, 220]
        
        item_frame = ctk.CTkFrame(self.scroll_frame, corner_radius=6)
        item_frame.pack(fill="x", padx=5, pady=4)
        
        # Name
        name_label = ctk.CTkLabel(
            item_frame,
            text=customer['name'],
            font=ctk.CTkFont(size=13, weight="bold"),
            width=column_widths[0],
            anchor="w"
        )
        name_label.grid(row=0, column=0, padx=12, pady=12, sticky="w")
        
        # Phone
        phone_label = ctk.CTkLabel(
            item_frame,
            text=customer['phone'],
            font=ctk.CTkFont(size=12),
            width=column_widths[1],
            anchor="w"
        )
        phone_label.grid(row=0, column=1, padx=12, pady=12, sticky="w")
        
        # Email
        email_text = customer['email'] if customer['email'] else "N/A"
        email_label = ctk.CTkLabel(
            item_frame,
            text=email_text,
            font=ctk.CTkFont(size=12),
            width=column_widths[2],
            anchor="w"
        )
        email_label.grid(row=0, column=2, padx=12, pady=12, sticky="w")
        
        # Actions
        actions_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        actions_frame.grid(row=0, column=3, padx=12, pady=8)
        
        view_btn = ctk.CTkButton(
            actions_frame,
            text="👁️ View",
            command=lambda c=customer: self.show_view_dialog(c),
            width=70,
            height=28,
            font=ctk.CTkFont(size=11)
        )
        view_btn.pack(side="left", padx=2)
        
        edit_btn = ctk.CTkButton(
            actions_frame,
            text="✏️ Edit",
            command=lambda c=customer: self.show_edit_dialog(c),
            width=70,
            height=28,
            font=ctk.CTkFont(size=11)
        )
        edit_btn.pack(side="left", padx=2)
        
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            command=lambda c=customer: self.delete_customer(c),
            width=40,
            height=28,
            font=ctk.CTkFont(size=11),
            fg_color="red",
            hover_color="darkred"
        )
        delete_btn.pack(side="left", padx=2)
    
    def show_add_dialog(self):
        """Show dialog to add new customer"""
        dialog = CustomerDialog(self, title="Add New Customer")
        self.wait_window(dialog)
        
        if dialog.result:
            with DatabaseManager() as db:
                db.add_customer(**dialog.result)
            messagebox.showinfo("Success", "Customer added successfully!")
            self.refresh()
    
    def show_edit_dialog(self, customer):
        """Show dialog to edit customer"""
        dialog = CustomerDialog(self, title="Edit Customer", customer_data=customer)
        self.wait_window(dialog)
        
        if dialog.result:
            with DatabaseManager() as db:
                db.update_customer(customer['id'], **dialog.result)
            messagebox.showinfo("Success", "Customer updated successfully!")
            self.refresh()
    
    def show_view_dialog(self, customer):
        """Show customer details"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Customer Details")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        
        # Center window
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        main_frame = ctk.CTkFrame(dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            main_frame,
            text="Customer Information",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=(10, 20))
        
        # Details
        details = [
            ("Name:", customer['name']),
            ("Phone:", customer['phone']),
            ("Email:", customer['email'] or "N/A"),
            ("Address:", customer['address'] or "N/A"),
        ]
        
        for label, value in details:
            frame = ctk.CTkFrame(main_frame, fg_color="transparent")
            frame.pack(fill="x", pady=5)
            
            ctk.CTkLabel(
                frame,
                text=label,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w"
            ).pack(anchor="w")
            
            ctk.CTkLabel(
                frame,
                text=value,
                font=ctk.CTkFont(size=12),
                anchor="w"
            ).pack(anchor="w", padx=10)
        
        # Close button
        close_btn = ctk.CTkButton(
            main_frame,
            text="Close",
            command=dialog.destroy,
            height=40
        )
        close_btn.pack(pady=(20, 10))
    
    def delete_customer(self, customer):
        """Delete a customer"""
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{customer['name']}'?\nThis action cannot be undone."
        )
        
        if confirm:
            with DatabaseManager() as db:
                db.delete_customer(customer['id'])
            messagebox.showinfo("Success", "Customer deleted successfully!")
            self.refresh()


class CustomerDialog(ctk.CTkToplevel):
    """Dialog for adding/editing customers"""
    
    def __init__(self, parent, title="Customer Details", customer_data=None):
        super().__init__(parent)
        
        self.title(title)
        self.geometry("450x450")
        self.resizable(False, False)
        
        self.transient(parent)
        self.grab_set()
        
        self.result = None
        self.customer_data = customer_data
        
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
        
        # Name
        ctk.CTkLabel(main_frame, text="Customer Name *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(10, 2))
        self.name_entry = ctk.CTkEntry(main_frame, height=35)
        self.name_entry.pack(fill="x", pady=(0, 10))
        
        # Phone
        ctk.CTkLabel(main_frame, text="Phone Number *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.phone_entry = ctk.CTkEntry(main_frame, height=35, placeholder_text="e.g., +91 9876543210")
        self.phone_entry.pack(fill="x", pady=(0, 10))
        
        # Email
        ctk.CTkLabel(main_frame, text="Email (Optional)", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.email_entry = ctk.CTkEntry(main_frame, height=35, placeholder_text="e.g., customer@example.com")
        self.email_entry.pack(fill="x", pady=(0, 10))
        
        # Address
        ctk.CTkLabel(main_frame, text="Address (Optional)", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.address_text = ctk.CTkTextbox(main_frame, height=100)
        self.address_text.pack(fill="x", pady=(0, 10))
        
        # Fill existing data if editing
        if self.customer_data:
            self.name_entry.insert(0, self.customer_data['name'])
            self.phone_entry.insert(0, self.customer_data['phone'])
            if self.customer_data['email']:
                self.email_entry.insert(0, self.customer_data['email'])
            if self.customer_data['address']:
                self.address_text.insert("1.0", self.customer_data['address'])
        
        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 0))
        
        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self.destroy,
            fg_color="transparent",
            border_width=2,
            height=40
        )
        cancel_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        save_btn = ctk.CTkButton(
            btn_frame,
            text="Save",
            command=self.save,
            height=40
        )
        save_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))
    
    def save(self):
        """Validate and save customer data"""
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_text.get("1.0", "end").strip()
        
        # Validate
        is_valid, error, validated_data = validate_customer_data(name, phone, email, address)
        
        if not is_valid:
            messagebox.showerror("Validation Error", error)
            return
        
        self.result = validated_data
        self.destroy()
