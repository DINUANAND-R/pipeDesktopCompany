"""
Enhanced Product Dialog for All Product Categories
Replace the PipeDialog class in ui/inventory.py with this version
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
from utils.validators import validate_required_text, validate_positive_number, validate_integer
import config
import json

class ProductDialog(ctk.CTkToplevel):
    """Enhanced dialog for adding/editing all product types"""
    
    def __init__(self, parent, title="Product Details", product_data=None):
        super().__init__(parent)
        
        self.title(title)
        self.geometry("600x800")
        self.resizable(False, True)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self.result = None
        self.product_data = product_data
        
        self.create_widgets()
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create dialog widgets"""
        # Main frame with scrolling
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # --- Basic Information ---
        self.add_section_header("Basic Information")
        
        # Product Name
        ctk.CTkLabel(self.scroll_frame, text="Product Name *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(5, 2))
        self.name_entry = ctk.CTkEntry(self.scroll_frame, height=35, placeholder_text="e.g., PVC Elbow 90°")
        self.name_entry.pack(fill="x", pady=(0, 10))
        
        # Category
        ctk.CTkLabel(self.scroll_frame, text="Category *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 2))
        self.category_var = ctk.StringVar(value="Pipes")
        self.category_menu = ctk.CTkOptionMenu(
            self.scroll_frame,
            variable=self.category_var,
            values=list(config.PRODUCT_CATEGORIES.keys()),
            command=self.on_category_change,
            height=35
        )
        self.category_menu.pack(fill="x", pady=(0, 10))
        
        # Subcategory (Type)
        ctk.CTkLabel(self.scroll_frame, text="Type/Subcategory *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 2))
        self.type_var = ctk.StringVar(value="")
        self.type_menu = ctk.CTkOptionMenu(
            self.scroll_frame,
            variable=self.type_var,
            values=config.PRODUCT_CATEGORIES.get("Pipes", []),
            height=35
        )
        self.type_menu.pack(fill="x", pady=(0, 10))
        
        # Brand
        ctk.CTkLabel(self.scroll_frame, text="Brand", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.brand_var = ctk.StringVar(value="")
        brand_menu = ctk.CTkOptionMenu(
            self.scroll_frame,
            variable=self.brand_var,
            values=[""] + config.BRANDS,
            height=35
        )
        brand_menu.pack(fill="x", pady=(0, 10))
        
        # --- Specifications ---
        self.add_section_header("Specifications")
        
        # Material
        self.material_label = ctk.CTkLabel(self.scroll_frame, text="Material", font=ctk.CTkFont(size=12))
        self.material_label.pack(anchor="w", pady=(0, 2))
        self.material_entry = ctk.CTkEntry(self.scroll_frame, height=35, placeholder_text="e.g., Galvanized Steel")
        self.material_entry.pack(fill="x", pady=(0, 10))
        
        # Dynamic Fields Container (Diameter, Length, Capacity, etc.)
        self.dynamic_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        self.dynamic_frame.pack(fill="x", pady=(0, 10))
        
        # Initialize dynamic fields (hidden by default, shown based on category)
        self.create_dynamic_fields()
        
        # --- Pricing & Inventory ---
        self.add_section_header("Pricing & Inventory")
        
        # Price Row
        row_frame2 = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        row_frame2.pack(fill="x", pady=(0, 10))
        row_frame2.grid_columnconfigure((0, 1), weight=1)
        
        # Unit Price
        left_frame2 = ctk.CTkFrame(row_frame2, fg_color="transparent")
        left_frame2.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ctk.CTkLabel(left_frame2, text="Selling Price *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 2))
        self.price_entry = ctk.CTkEntry(left_frame2, height=35, placeholder_text="0.00")
        self.price_entry.pack(fill="x")
        
        # Cost Price
        right_frame2 = ctk.CTkFrame(row_frame2, fg_color="transparent")
        right_frame2.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        ctk.CTkLabel(right_frame2, text="Cost Price", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.cost_entry = ctk.CTkEntry(right_frame2, height=35, placeholder_text="0.00")
        self.cost_entry.pack(fill="x")
        
        # Stock Row
        row_frame3 = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        row_frame3.pack(fill="x", pady=(0, 10))
        row_frame3.grid_columnconfigure((0, 1), weight=1)
        
        # Stock Quantity
        left_frame3 = ctk.CTkFrame(row_frame3, fg_color="transparent")
        left_frame3.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ctk.CTkLabel(left_frame3, text="Stock Quantity *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 2))
        self.stock_entry = ctk.CTkEntry(left_frame3, height=35, placeholder_text="0")
        self.stock_entry.pack(fill="x")
        
        # Reorder Level
        right_frame3 = ctk.CTkFrame(row_frame3, fg_color="transparent")
        right_frame3.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        ctk.CTkLabel(right_frame3, text="Reorder Level *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 2))
        self.reorder_entry = ctk.CTkEntry(right_frame3, height=35, placeholder_text="10")
        self.reorder_entry.pack(fill="x")
        
        # Description
        ctk.CTkLabel(self.scroll_frame, text="Description / Details", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.description_text = ctk.CTkTextbox(self.scroll_frame, height=80)
        self.description_text.pack(fill="x", pady=(0, 10))
        
        # Buttons
        btn_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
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
            text="Save Product",
            command=self.save,
            height=40
        )
        save_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))
        
        # Initialize with data if editing
        if self.product_data:
            self.load_data()
        else:
            # Trigger initial category setup
            self.on_category_change("Pipes")
            
    def add_section_header(self, text):
        header_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 5))
        ctk.CTkLabel(
            header_frame, 
            text=text, 
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("gray20", "gray80")
        ).pack(anchor="w")
        ctk.CTkFrame(header_frame, height=2, fg_color=("gray70", "gray30")).pack(fill="x")

    def create_dynamic_fields(self):
        """Create frames for dynamic fields to be toggled"""
        self.dynamic_widgets = {}
        
        # 1. Diameter/Size Frame
        self.diameter_frame = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
        self.diameter_label = ctk.CTkLabel(self.diameter_frame, text="Diameter (mm)", font=ctk.CTkFont(size=12))
        self.diameter_label.pack(anchor="w", pady=(0, 2))
        self.diameter_entry = ctk.CTkEntry(self.diameter_frame, height=35)
        self.diameter_entry.pack(fill="x")
        self.dynamic_widgets['diameter'] = self.diameter_frame
        
        # 2. Length Frame
        self.length_frame = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
        self.length_label = ctk.CTkLabel(self.length_frame, text="Length (m)", font=ctk.CTkFont(size=12))
        self.length_label.pack(anchor="w", pady=(0, 2))
        self.length_entry = ctk.CTkEntry(self.length_frame, height=35)
        self.length_entry.pack(fill="x")
        self.dynamic_widgets['length'] = self.length_frame
        
        # 3. Capacity/Volume Frame (New)
        self.capacity_frame = ctk.CTkFrame(self.dynamic_frame, fg_color="transparent")
        self.capacity_label = ctk.CTkLabel(self.capacity_frame, text="Capacity", font=ctk.CTkFont(size=12))
        self.capacity_label.pack(anchor="w", pady=(0, 2))
        self.capacity_entry = ctk.CTkEntry(self.capacity_frame, height=35)
        self.capacity_entry.pack(fill="x")
        self.dynamic_widgets['capacity'] = self.capacity_frame
        
    def  on_category_change(self, category):
        """Update fields based on category"""
        # Update subcategories
        subcategories = config.PRODUCT_CATEGORIES.get(category, [])
        self.type_menu.configure(values=subcategories)
        if subcategories:
             if not self.product_data or self.product_data.get('category') != category:
                self.type_var.set(subcategories[0])
        else:
            self.type_var.set("Standard")
            
        # Configure Dynamic Fields
        self.configure_fields_for_category(category)
        
    def configure_fields_for_category(self, category):
        """Show/Hide fields based on category"""
        # Reset all
        for widget in self.dynamic_widgets.values():
            widget.pack_forget()
            
        # Config logic
        if category == "Pipes":
            self.diameter_label.configure(text="Diameter (mm)")
            self.diameter_frame.pack(fill="x", pady=(0, 10))
            self.length_label.configure(text="Length (m)")
            self.length_frame.pack(fill="x", pady=(0, 10))
            
        elif category in ["Fittings", "Valves", "Sanitary"]:
            self.diameter_label.configure(text="Size (mm/inch)")
            self.diameter_frame.pack(fill="x", pady=(0, 10))
            # Hide length
            
        elif category in ["Tanks"]:
            self.capacity_label.configure(text="Capacity (Liters)")
            self.capacity_frame.pack(fill="x", pady=(0, 10))
            self.diameter_label.configure(text="Diameter/Width (mm, Optional)")
            self.diameter_frame.pack(fill="x", pady=(0, 10))
            
        elif category in ["Adhesives"]:
            self.capacity_label.configure(text="Volume/Weight (ml/g)")
            self.capacity_frame.pack(fill="x", pady=(0, 10))
            
        elif category in ["Tools", "Accessories", "Other"]:
            # Maybe show size for accessories
             pass
             
    def load_data(self):
        """Load existing data"""
        self.name_entry.insert(0, self.product_data['name'])
        
        category = self.product_data.get('category', 'Pipes')
        self.category_var.set(category)
        self.on_category_change(category)
        
        self.type_var.set(self.product_data.get('type', ''))
        
        if self.product_data.get('brand'):
            self.brand_var.set(self.product_data['brand'])
            
        self.material_entry.insert(0, self.product_data.get('material', ''))
        
        # Load conditional fields
        if self.product_data.get('diameter') and self.product_data['diameter'] > 0:
            self.diameter_entry.insert(0, str(self.product_data['diameter']))
            
        if self.product_data.get('length') and self.product_data['length'] > 0:
            self.length_entry.insert(0, str(self.product_data['length']))
            
        if self.product_data.get('unit_price'):
            self.price_entry.insert(0, str(self.product_data['unit_price']))
            
        if self.product_data.get('cost_price'):
            self.cost_entry.insert(0, str(self.product_data['cost_price']))
            
        if self.product_data.get('stock_quantity') is not None:
             self.stock_entry.insert(0, str(self.product_data['stock_quantity']))
             
        if self.product_data.get('reorder_level') is not None:
             self.reorder_entry.insert(0, str(self.product_data['reorder_level']))
             
        # Parse specifications
        specs = self.product_data.get('specifications', '')
        if specs and ':' in specs:
             # Try to extract capacity
             try:
                 # Simple parsing for now "Capacity: 100 Liters"
                 if "Capacity" in specs:
                     val = specs.split("Capacity:")[1].split()[0].strip()
                     self.capacity_entry.insert(0, val)
             except:
                 pass
                 
        if specs:
             self.description_text.insert("1.0", specs) # Put specs in description for editing visibility
        elif self.product_data.get('description'):
             self.description_text.insert("1.0", self.product_data['description'])

    def save(self):
        """Validate and save"""
        # Get basics
        name = self.name_entry.get().strip()
        category = self.category_var.get()
        type_ = self.type_var.get().strip()
        brand = self.brand_var.get()
        material = self.material_entry.get().strip()
        
        if not name:
             messagebox.showerror("Error", "Name is required")
             return
        if not type_:
             messagebox.showerror("Error", "Type is required")
             return
             
        # Get optional nums
        diameter = 0.0
        if self.diameter_frame.winfo_ismapped() and self.diameter_entry.get().strip():
             try:
                 diameter = float(self.diameter_entry.get().strip())
             except ValueError:
                 pass # Ignore valid error for optional
                 
        length = 0.0
        if self.length_frame.winfo_ismapped() and self.length_entry.get().strip():
             try:
                 length = float(self.length_entry.get().strip())
             except ValueError:
                 pass

        # Pricing
        try:
             price = float(self.price_entry.get().strip())
        except ValueError:
             messagebox.showerror("Error", "Invalid Price")
             return
             
        cost = 0.0
        if self.cost_entry.get().strip():
             try: cost = float(self.cost_entry.get().strip())
             except: pass
             
        stock = 0
        if self.stock_entry.get().strip():
             try: stock = int(self.stock_entry.get().strip())
             except: pass

        reorder = 10
        if self.reorder_entry.get().strip():
             try: reorder = int(self.reorder_entry.get().strip())
             except: pass
             
        # Specifications construction
        specs_list = []
        
        # Capacity
        if self.capacity_frame.winfo_ismapped() and self.capacity_entry.get().strip():
             cap = self.capacity_entry.get().strip()
             unit = "Liters" if category == "Tanks" else "ml/g"
             specs_list.append(f"Capacity: {cap} {unit}")
        
        # Description
        desc = self.description_text.get("1.0", "end").strip()
        if desc:
             specs_list.append(desc)
             
        specifications = "\n".join(specs_list)
        
        self.result = {
            'name': name,
            'category': category,
            'type_': type_,  # Note: argument name in add_pipe is type_
            'brand': brand,
            'material': material or type_,
            'diameter': diameter,
            'length': length,
            'unit_price': price,
            'cost_price': cost,
            'stock_quantity': stock,
            'reorder_level': reorder,
            'specifications': specifications
        }
        
        self.destroy()
