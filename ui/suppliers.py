"""
Supplier Management View for Ajantha plast & Sri Ambal Pipes
Manages raw material suppliers with professional UI
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
import config

class SuppliersView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1) # The list (now row 2) should expand, not search (row 1)
        
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        """Create supplier management widgets"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="ew")
        header_frame.grid_columnconfigure(1, weight=1)
        
        title = ctk.CTkLabel(
            header_frame,
            text="🏗️ Supplier Management",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w")
        
        # Action buttons
        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")
        
        add_btn = ctk.CTkButton(
            btn_frame,
            text="+ Add Supplier",
            command=self.add_supplier_dialog,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        add_btn.pack(side="left", padx=5)
        
        refresh_btn = ctk.CTkButton(
            btn_frame,
            text="🔄 Refresh",
            command=self.load_data,
            height=40,
            width=100,
            fg_color="transparent",
            border_width=2
        )
        refresh_btn.pack(side="left", padx=5)
        
        # Search and filter
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.grid(row=1, column=0, padx=20, pady=(0, 0), sticky="ew")
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search suppliers by name, material type, or code...",
            height=38,
            font=ctk.CTkFont(size=13)
        )
        self.search_entry.pack(fill="x")
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_suppliers())
        
        # Suppliers table
        self.create_suppliers_table()
    
    def create_suppliers_table(self):
        """Create suppliers container instead of a table"""
        self.container_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.container_frame.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="nsew")
        self.container_frame.grid_columnconfigure(0, weight=1)
        self.container_frame.grid_rowconfigure(0, weight=1)
        
        # Scrollable area for cards
        self.suppliers_scroll = ctk.CTkScrollableFrame(
            self.container_frame, 
            fg_color="transparent",
            label_text=""
        )
        self.suppliers_scroll.grid(row=0, column=0, sticky="nsew")
        
        # Grid inside scrollable frame to accommodate cards
        # We will use 2 or 3 columns depending on resizing, but for now let's fix to a responsive grid
        self.suppliers_scroll.bind("<Configure>", self._on_resize)
        
    def _on_resize(self, event):
        """Handle responsive grid resizing"""
        width = event.width
        # Determine number of columns based on width
        if width > 1200:
            self.cols = 3
        elif width > 800:
            self.cols = 2
        else:
            self.cols = 1
            
        # We don't want to re-render everything on every pixel change, 
        # but displaying is handled in display_suppliers.
        # This is just for planning the layout.
        pass

    def load_data(self):
        """Load all suppliers"""
        try:
            with DatabaseManager() as db:
                self.all_suppliers = db.get_all_suppliers()
                self.display_suppliers(self.all_suppliers)
        except Exception as e:
            print(f"Error loading suppliers: {e}")

    def search_suppliers(self):
        """Search and filter suppliers"""
        search_term = self.search_entry.get().strip()
        
        if not search_term:
            self.display_suppliers(self.all_suppliers)
            return
        
        try:
            with DatabaseManager() as db:
                filtered = db.search_suppliers(search_term)
                self.display_suppliers(filtered)
        except Exception as e:
            print(f"Error searching suppliers: {e}")

    def display_suppliers(self, suppliers):
        """Display suppliers as modern cards"""
        # Clear existing
        for widget in self.suppliers_scroll.winfo_children():
            widget.destroy()
        
        if not suppliers:
            no_data = ctk.CTkLabel(
                self.suppliers_scroll,
                text="No suppliers found. Click '+ Add Supplier' to begin.",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            )
            no_data.pack(expand=True, pady=100)
            return

        # Container for the grid
        grid_container = ctk.CTkFrame(self.suppliers_scroll, fg_color="transparent")
        grid_container.pack(fill="x", expand=True)
        
        # Simple dynamic column count (can be improved with resize event)
        cols = 3 # Fixed for now to show design, can be made dynamic
        for i in range(cols):
            grid_container.grid_columnconfigure(i, weight=1, pad=10)

        for idx, supplier in enumerate(suppliers):
            r, c = divmod(idx, cols)
            
            # Card Frame
            card = ctk.CTkFrame(grid_container, corner_radius=12)
            card.grid(row=r, column=c, padx=10, pady=10, sticky="nsew")
            
            # Header with Name and Material Tag
            header = ctk.CTkFrame(card, fg_color="transparent")
            header.pack(fill="x", padx=15, pady=(15, 10))
            
            ctk.CTkLabel(
                header,
                text=supplier['name'][:25] + "..." if len(supplier['name']) > 25 else supplier['name'],
                font=ctk.CTkFont(size=16, weight="bold"),
                anchor="w"
            ).pack(side="left")
            
            # Material Tag
            tag_color = "#1f538d" # Default blue
            if "PVC" in supplier['material_type']: tag_color = "#2b5a9e"
            elif "HDPE" in supplier['material_type']: tag_color = "#1e7e34"
            elif "Additives" in supplier['material_type']: tag_color = "#d39e00"
            
            material_tag = ctk.CTkFrame(card, fg_color=tag_color, corner_radius=6, height=22)
            material_tag.place(relx=0.95, rely=0.05, anchor="ne")
            ctk.CTkLabel(
                material_tag, 
                text=supplier['material_type'], 
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="white"
            ).pack(padx=8)

            # Divider
            ctk.CTkFrame(card, height=1, fg_color=("gray85", "gray25")).pack(fill="x", padx=15)
            
            # Details Body
            details = ctk.CTkFrame(card, fg_color="transparent")
            details.pack(fill="x", padx=15, pady=10)
            
            # Use Grid for structured alignment inside card
            details.columnconfigure(0, weight=0)
            details.columnconfigure(1, weight=1)
            
            # Code
            self._add_detail_row(details, 0, "🏷️ Code:", supplier['supplier_code'])
            
            # Phone
            self._add_detail_row(details, 1, "📞 Phone:", supplier['phone'])
            
            # Rate
            self._add_detail_row(details, 2, "💰 Rate:", f"{config.CURRENCY_SYMBOL}{supplier['rate_per_kg']:.2f}/kg")
            
            # Pending Payment (highlighted)
            pending = supplier['pending_payment'] or 0
            pending_text = f"{config.CURRENCY_SYMBOL}{pending:,.2f}"
            pending_color = "#E74C3C" if pending > 0 else "#2ECC71"
            
            self._add_detail_row(details, 3, "💳 Pending:", pending_text, text_color=pending_color)
            
            # Action Buttons bar at bottom
            action_bar = ctk.CTkFrame(card, fg_color=("gray95", "gray25"), height=45, corner_radius=0)
            action_bar.pack(fill="x", side="bottom")
            
            edit_btn = ctk.CTkButton(
                action_bar,
                text="Edit",
                command=lambda s=supplier: self.edit_supplier_dialog(s),
                width=80,
                height=30,
                fg_color="transparent",
                border_width=1,
                font=ctk.CTkFont(size=12)
            )
            edit_btn.pack(side="left", padx=10, pady=7)
            
            delete_btn = ctk.CTkButton(
                action_bar,
                text="Delete",
                command=lambda s=supplier: self.delete_supplier(s),
                width=80,
                height=30,
                fg_color="transparent",
                border_color="#E74C3C",
                text_color="#E74C3C",
                hover_color="#FADBD8",
                border_width=1,
                font=ctk.CTkFont(size=12)
            )
            delete_btn.pack(side="right", padx=10, pady=7)

    def _add_detail_row(self, parent, row, label, value, text_color=None):
        """Helper to add aligned detail row to card"""
        ctk.CTkLabel(
            parent,
            text=label,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="gray",
            anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=2)
        
        ctk.CTkLabel(
            parent,
            text=value,
            font=ctk.CTkFont(size=12),
            text_color=text_color,
            anchor="w"
        ).grid(row=row, column=1, sticky="w", padx=(10, 0), pady=2)
    
    def add_supplier_dialog(self):
        """Show dialog to add new supplier"""
        dialog = SupplierDialog(self, title="Add New Supplier")
        self.wait_window(dialog)
        
        if dialog.result:
            with DatabaseManager() as db:
                db.add_supplier(**dialog.result)
                messagebox.showinfo("Success", "Supplier added successfully!")
                self.load_data()
    
    def edit_supplier_dialog(self, supplier):
        """Show dialog to edit supplier"""
        dialog = SupplierDialog(self, title="Edit Supplier", supplier=supplier)
        self.wait_window(dialog)
        
        if dialog.result:
            with DatabaseManager() as db:
                db.update_supplier(supplier['id'], **dialog.result)
                messagebox.showinfo("Success", "Supplier updated successfully!")
                self.load_data()
    
    def delete_supplier(self, supplier):
        """Delete a supplier"""
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete supplier '{supplier['name']}'?"
        )
        
        if confirm:
            with DatabaseManager() as db:
                db.delete_supplier(supplier['id'])
                messagebox.showinfo("Success", "Supplier deleted successfully!")
                self.load_data()
    
    def refresh(self):
        """Refresh view"""
        self.load_data()


class SupplierDialog(ctk.CTkToplevel):
    """Dialog for adding/editing suppliers"""
    def __init__(self, parent, title="Supplier", supplier=None):
        super().__init__(parent)
        
        self.title(title)
        self.geometry("500x600")
        self.resizable(False, False)
        
        self.supplier = supplier
        self.result = None
        
        # Center the dialog
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        
        if supplier:
            self.populate_fields()
    
    def create_widgets(self):
        """Create dialog widgets"""
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Name
        ctk.CTkLabel(main_frame, text="Supplier Name *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.name_entry = ctk.CTkEntry(main_frame, height=35)
        self.name_entry.pack(fill="x", pady=(0, 15))
        
        # Contact Person
        ctk.CTkLabel(main_frame, text="Contact Person", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.contact_entry = ctk.CTkEntry(main_frame, height=35)
        self.contact_entry.pack(fill="x", pady=(0, 15))
        
        # Phone
        ctk.CTkLabel(main_frame, text="Phone Number *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.phone_entry = ctk.CTkEntry(main_frame, height=35)
        self.phone_entry.pack(fill="x", pady=(0, 15))
        
        # Email
        ctk.CTkLabel(main_frame, text="Email", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.email_entry = ctk.CTkEntry(main_frame, height=35)
        self.email_entry.pack(fill="x", pady=(0, 15))
        
        # Material Type
        ctk.CTkLabel(main_frame, text="Material Type *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.material_combo = ctk.CTkComboBox(
            main_frame,
            values=["PVC Granules", "HDPE Granules", "CPVC Granules", "Additives", "Colorants", "Other"],
            height=35
        )
        self.material_combo.pack(fill="x", pady=(0, 15))
        
        # Rate per kg
        ctk.CTkLabel(main_frame, text="Rate per kg *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.rate_entry = ctk.CTkEntry(main_frame, height=35)
        self.rate_entry.pack(fill="x", pady=(0, 15))
        
        # Address
        ctk.CTkLabel(main_frame, text="Address", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.address_entry = ctk.CTkEntry(main_frame, height=35)
        self.address_entry.pack(fill="x", pady=(0, 15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self.destroy,
            fg_color="transparent",
            border_width=2,
            height=40
        )
        cancel_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        save_btn = ctk.CTkButton(
            btn_frame,
            text="Save",
            command=self.save,
            height=40
        )
        save_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))
    
    def populate_fields(self):
        """Populate fields with supplier data"""
        self.name_entry.insert(0, self.supplier['name'])
        self.contact_entry.insert(0, self.supplier.get('contact_person', ''))
        self.phone_entry.insert(0, self.supplier['phone'])
        self.email_entry.insert(0, self.supplier.get('email', ''))
        self.material_combo.set(self.supplier['material_type'])
        self.rate_entry.insert(0, str(self.supplier['rate_per_kg']))
        self.address_entry.insert(0, self.supplier.get('address', ''))
    
    def save(self):
        """Save supplier data"""
        # Validate
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        material_type = self.material_combo.get()
        rate = self.rate_entry.get().strip()
        
        if not name or not phone or not material_type or not rate:
            messagebox.showerror("Error", "Please fill all required fields (*)")
            return
        
        try:
            rate_per_kg = float(rate)
            if rate_per_kg <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "Rate per kg must be a positive number")
            return
        
        self.result = {
            'name': name,
            'phone': phone,
            'material_type': material_type,
            'rate_per_kg': rate_per_kg,
            'contact_person': self.contact_entry.get().strip(),
            'email': self.email_entry.get().strip(),
            'address': self.address_entry.get().strip()
        }
        
        self.destroy()
