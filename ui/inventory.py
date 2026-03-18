"""
Inventory Management View for Ajantha plast & Sri Ambal Pipes
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
from utils.validators import validate_pipe_data
from ui.enhanced_product_dialog import ProductDialog as PipeDialog
import config
from utils.animations import AnimationHelper


class InventoryView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)  # Scrollable frame row
        
        self.selected_pipe_id = None
        
        self.create_widgets()
        self.refresh()
    
    def create_widgets(self):
        """Create inventory management widgets"""
        # Header with title and buttons
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        header_frame.grid_columnconfigure(1, weight=1)
        
        title = ctk.CTkLabel(
            header_frame,
            text="📦 Product Inventory",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, sticky="w")
        
        # Button frame
        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.grid(row=0, column=2, sticky="e")
        
        self.add_btn = ctk.CTkButton(
            btn_frame,
            text="➕ Add Product",
            command=self.show_add_dialog,
            font=ctk.CTkFont(size=14),
            height=35,
            width=140
        )
        self.add_btn.pack(side="left", padx=5)
        
        self.refresh_btn = ctk.CTkButton(
            btn_frame,
            text="🔄 Refresh",
            command=self.refresh,
            font=ctk.CTkFont(size=14),
            height=35,
            width=100,
            fg_color="transparent",
            border_width=2
        )
        self.refresh_btn.pack(side="left", padx=5)
        
        # Add hover effects to buttons
        self.add_button_hover(self.add_btn)
        self.add_button_hover(self.refresh_btn)
        
        # Filter frame - new row for category and brand filters
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
        filter_frame.grid_columnconfigure(2, weight=1)
        
        # Category filter
        ctk.CTkLabel(
            filter_frame,
            text="Category:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=0, padx=(0, 5), sticky="w")
        
        self.category_filter_var = ctk.StringVar(value="All")
        self.category_filter = ctk.CTkOptionMenu(
            filter_frame,
            variable=self.category_filter_var,
            values=["All"] + list(config.PRODUCT_CATEGORIES.keys()),
            command=lambda x: self.apply_filters(),
            height=35,
            width=150
        )
        self.category_filter.grid(row=0, column=1, padx=(0, 15), sticky="w")
        
        # Brand filter
        ctk.CTkLabel(
            filter_frame,
            text="Brand:",
            font=ctk.CTkFont(size=13, weight="bold")
        ).grid(row=0, column=2, padx=(0, 5), sticky="w")
        
        self.brand_filter_var = ctk.StringVar(value="All")
        self.brand_filter = ctk.CTkOptionMenu(
            filter_frame,
            variable=self.brand_filter_var,
            values=["All"] + config.BRANDS,
            command=lambda x: self.apply_filters(),
            height=35,
            width=150
        )
        self.brand_filter.grid(row=0, column=3, padx=(0, 10), sticky="w")
        
        # Clear filters button
        clear_btn = ctk.CTkButton(
            filter_frame,
            text="Clear Filters",
            command=self.clear_filters,
            height=35,
            width=100,
            fg_color="transparent",
            border_width=1
        )
        clear_btn.grid(row=0, column=4, sticky="w")
        
        # Search frame - moved to row 2
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search by name, type, material, or description...",
            font=ctk.CTkFont(size=13),
            height=35
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.apply_filters())
        
        search_btn = ctk.CTkButton(
            search_frame,
            text="Search",
            command=self.apply_filters,
            width=100,
            height=35
        )
        
        # Scrollable frame for pipe items - moved to row 3
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.scroll_frame.grid_columnconfigure(0, weight=1)

    
    def refresh(self):
        """Refresh inventory list"""
        self.search_entry.delete(0, 'end')
        with DatabaseManager() as db:
            pipes = db.get_all_pipes()
            self.display_pipes(pipes)
    
    def apply_filters(self):
        """Apply category, brand, and search filters"""
        search_term = self.search_entry.get().strip()
        category = self.category_filter_var.get()
        brand = self.brand_filter_var.get()
        
        with DatabaseManager() as db:
            # Use advanced search if available, otherwise fall back to basic search
            if hasattr(db, 'search_pipes_advanced'):
                pipes = db.search_pipes_advanced(
                    search_term=search_term,
                    category=category if category != "All" else "",
                    brand=brand if brand != "All" else ""
                )
            else:
                # Fallback to basic search and manual filtering
                if search_term:
                    pipes = db.search_pipes(search_term)
                else:
                    pipes = db.get_all_pipes()
                
                # Manual filtering by category
                if category != "All":
                    pipes = [p for p in pipes if p.get('category') == category]
                
                # Manual filtering by brand
                if brand != "All":
                    pipes = [p for p in pipes if p.get('brand') == brand]
            
            self.display_pipes(pipes)
    
    def clear_filters(self):
        """Clear all filters and show all products"""
        self.search_entry.delete(0, 'end')
        self.category_filter_var.set("All")
        self.brand_filter_var.set("All")
        self.refresh()
    
    def display_pipes(self, pipes):
        """Display pipes in the list"""
        # Clear existing items
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        if not pipes:
            no_items = ctk.CTkLabel(
                self.scroll_frame,
                text="No products found. Click 'Add Product' to add items to inventory.",
                font=ctk.CTkFont(size=14)
            )
            no_items.pack(pady=40)
            return
        
        # Create header row with fixed widths
        header_frame = ctk.CTkFrame(self.scroll_frame, fg_color=("gray85", "gray20"), corner_radius=8)
        header_frame.pack(fill="x", padx=5, pady=(5, 10))
        
        # Define column widths for consistent alignment
        column_widths = [250, 120, 150, 180, 100, 100, 160]
        headers = ["Name", "Category", "Type/Brand", "Specifications", "Price", "Stock", "Actions"]
        
        # Configure columns for header frame
        for idx, width in enumerate(column_widths):
            header_frame.grid_columnconfigure(idx, weight=0, minsize=width)
        
        for idx, (header, width) in enumerate(zip(headers, column_widths)):
            label = ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=width,
                anchor="w"
            )
            label.grid(row=0, column=idx, padx=12, pady=12, sticky="w")
        
        # Add pipe items with animation
        for idx, pipe in enumerate(pipes):
            self.create_pipe_item(pipe, idx)

    
    def create_pipe_item(self, pipe, index=0):
        """Create a pipe item row with hover effect and fixed column widths"""
        # Determine stock status color
        stock_qty = pipe['stock_quantity']
        reorder_level = pipe['reorder_level']
        
        if stock_qty == 0:
            stock_color = "red"
        elif stock_qty <= reorder_level:
            stock_color = "orange"
        else:
            stock_color = "green"
        
        # Define column widths (same as header)
        column_widths = [250, 120, 150, 180, 100, 100, 160]
        
        item_frame = ctk.CTkFrame(self.scroll_frame, corner_radius=6)
        item_frame.pack(fill="x", padx=5, pady=4)
        
        # Configure columns for item frame
        for idx, width in enumerate(column_widths):
            item_frame.grid_columnconfigure(idx, weight=0, minsize=width)
            
        # Add hover effect
        self.add_row_hover_effect(item_frame)
        
        # Animate row appearance
        AnimationHelper.fade_in(item_frame, duration=250, delay=index * 30)
        
        # Name
        name_label = ctk.CTkLabel(
            item_frame,
            text=pipe['name'],
            font=ctk.CTkFont(size=13, weight="bold"),
            width=column_widths[0],
            wraplength=230,
            anchor="w",
            justify="left"
        )
        name_label.grid(row=0, column=0, padx=12, pady=12, sticky="w")
        
        # Category
        category = pipe.get('category', 'Pipes')
        category_label = ctk.CTkLabel(
            item_frame,
            text=category,
            font=ctk.CTkFont(size=11),
            width=column_widths[1],
            anchor="w"
        )
        category_label.grid(row=0, column=1, padx=12, pady=12, sticky="w")
        
        # Type and Brand
        type_brand = pipe['type']
        if pipe.get('brand'):
            type_brand += f" • {pipe['brand']}"
        type_label = ctk.CTkLabel(
            item_frame,
            text=type_brand,
            font=ctk.CTkFont(size=11),
            width=column_widths[2],
            anchor="w"
        )
        type_label.grid(row=0, column=2, padx=12, pady=12, sticky="w")
        
        # Specifications - flexible based on product type
        specs_parts = []
        if pipe.get('diameter') and pipe['diameter'] > 0:
            specs_parts.append(f"Ø{pipe['diameter']}mm")
        if pipe.get('length') and pipe['length'] > 0:
            specs_parts.append(f"L:{pipe['length']}m")
        if pipe.get('material'):
            specs_parts.append(pipe['material'])
        
        # Add custom specifications if valid
        if pipe.get('specifications'):
            spec_text = pipe['specifications']
            if "Capacity:" in spec_text:
                specs_parts.append(spec_text.split('\n')[0])
        
        specs = " • ".join(specs_parts) if specs_parts else "-"
        specs_label = ctk.CTkLabel(
            item_frame,
            text=specs,
            font=ctk.CTkFont(size=11),
            width=column_widths[3],
            wraplength=160,
            anchor="w",
            justify="left"
        )
        specs_label.grid(row=0, column=3, padx=12, pady=12, sticky="w")
        
        # Price
        price_label = ctk.CTkLabel(
            item_frame,
            text=f"{config.CURRENCY_SYMBOL}{pipe['unit_price']:,.2f}",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=column_widths[4],
            anchor="w"
        )
        price_label.grid(row=0, column=4, padx=12, pady=12, sticky="w")
        
        # Stock with better formatting
        stock_text = f"{stock_qty} units"
        stock_label = ctk.CTkLabel(
            item_frame,
            text=stock_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=stock_color,
            width=column_widths[5],
            anchor="w"
        )
        stock_label.grid(row=0, column=5, padx=12, pady=12, sticky="w")
        
        # Actions
        actions_frame = ctk.CTkFrame(item_frame, fg_color="transparent", width=column_widths[6])
        actions_frame.grid(row=0, column=6, padx=12, pady=8, sticky="w")
        actions_frame.pack_propagate(False) # Keep fixed width
        
        edit_btn = ctk.CTkButton(
            actions_frame,
            text="✏️",
            command=lambda p=pipe: self.show_edit_dialog(p),
            width=32,
            height=32,
            font=ctk.CTkFont(size=14),
            corner_radius=6
        )
        edit_btn.pack(side="left", padx=3)
        
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            command=lambda p=pipe: self.delete_pipe(p),
            width=32,
            height=32,
            font=ctk.CTkFont(size=14),
            fg_color="#dc2626",
            hover_color="#991b1b",
            corner_radius=6
        )
        delete_btn.pack(side="left", padx=3)
    
    def add_row_hover_effect(self, row):
        """Add hover effect to inventory row"""
        original_fg = row.cget("fg_color")
        
        def on_enter(e):
            if ctk.get_appearance_mode() == "Dark":
                row.configure(fg_color=("gray92", "gray18"))
            else:
                row.configure(fg_color=("gray95", "gray22"))
        
        def on_leave(e):
            row.configure(fg_color=original_fg)
        
        row.bind("<Enter>", on_enter)
        row.bind("<Leave>", on_leave)
    
    def add_button_hover(self, button):
        """Add hover effect to button"""
        def on_enter(e):
            button.configure(cursor="hand2")
        
        def on_leave(e):
            button.configure(cursor="")
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    
    def show_add_dialog(self):
        """Show dialog to add new product"""
        dialog = PipeDialog(self, title="Add New Product")
        self.wait_window(dialog)
        
        if dialog.result:
            with DatabaseManager() as db:
                db.add_pipe(**dialog.result)
            messagebox.showinfo("Success", "Product added successfully!")
            self.refresh()
    
    def show_edit_dialog(self, pipe):
        """Show dialog to edit product"""
        dialog = PipeDialog(self, title="Edit Product", pipe_data=pipe)
        self.wait_window(dialog)
        
        if dialog.result:
            # Handle type_ vs type mismatch for update
            update_data = dialog.result.copy()
            if 'type_' in update_data:
                update_data['type'] = update_data.pop('type_')
                
            with DatabaseManager() as db:
                db.update_pipe(pipe['id'], **update_data)
            messagebox.showinfo("Success", "Product updated successfully!")
            self.refresh()
    
    def delete_pipe(self, pipe):
        """Delete a product"""
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{pipe['name']}'?\nThis action cannot be undone."
        )
        
        if confirm:
            with DatabaseManager() as db:
                db.delete_pipe(pipe['id'])
            messagebox.showinfo("Success", "Product deleted successfully!")
            self.refresh()


class PipeDialog(ctk.CTkToplevel):
    """Dialog for adding/editing pipes"""
    
    def __init__(self, parent, title="Pipe Details", pipe_data=None):
        super().__init__(parent)
        
        self.title(title)
        self.geometry("500x600")
        self.resizable(False, False)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self.result = None
        self.pipe_data = pipe_data
        
        self.create_widgets()
        
        # Center window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """Create dialog widgets"""
        # Main frame
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Name
        ctk.CTkLabel(main_frame, text="Pipe Name *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(10, 2))
        self.name_entry = ctk.CTkEntry(main_frame, height=35)
        self.name_entry.pack(fill="x", pady=(0, 10))
        
        # Type
        ctk.CTkLabel(main_frame, text="Type *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.type_entry = ctk.CTkEntry(main_frame, height=35, placeholder_text="e.g., PVC, Steel, Copper")
        self.type_entry.pack(fill="x", pady=(0, 10))
        
        # Material
        ctk.CTkLabel(main_frame, text="Material *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.material_entry = ctk.CTkEntry(main_frame, height=35, placeholder_text="e.g., Galvanized Steel")
        self.material_entry.pack(fill="x", pady=(0, 10))
        
        # Diameter and Length in one row
        row_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        row_frame.pack(fill="x", pady=(0, 10))
        row_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Diameter
        left_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ctk.CTkLabel(left_frame, text="Diameter (mm) *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.diameter_entry = ctk.CTkEntry(left_frame, height=35, placeholder_text="e.g., 25.4")
        self.diameter_entry.pack(fill="x")
        
        # Length
        right_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        right_frame.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        ctk.CTkLabel(right_frame, text="Length (m) *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.length_entry = ctk.CTkEntry(right_frame, height=35, placeholder_text="e.g., 6.0")
        self.length_entry.pack(fill="x")
        
        # Unit Price
        ctk.CTkLabel(main_frame, text="Unit Price *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.price_entry = ctk.CTkEntry(main_frame, height=35, placeholder_text="e.g., 150.00")
        self.price_entry.pack(fill="x", pady=(0, 10))
        
        # Stock and Reorder in one row
        row_frame2 = ctk.CTkFrame(main_frame, fg_color="transparent")
        row_frame2.pack(fill="x", pady=(0, 10))
        row_frame2.grid_columnconfigure((0, 1), weight=1)
        
        # Stock Quantity
        left_frame2 = ctk.CTkFrame(row_frame2, fg_color="transparent")
        left_frame2.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ctk.CTkLabel(left_frame2, text="Stock Quantity *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.stock_entry = ctk.CTkEntry(left_frame2, height=35, placeholder_text="e.g., 100")
        self.stock_entry.pack(fill="x")
        
        # Reorder Level
        right_frame2 = ctk.CTkFrame(row_frame2, fg_color="transparent")
        right_frame2.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        ctk.CTkLabel(right_frame2, text="Reorder Level *", font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 2))
        self.reorder_entry = ctk.CTkEntry(right_frame2, height=35, placeholder_text="e.g., 20")
        self.reorder_entry.pack(fill="x")
        
        # Fill in existing data if editing
        if self.pipe_data:
            self.name_entry.insert(0, self.pipe_data['name'])
            self.type_entry.insert(0, self.pipe_data['type'])
            self.material_entry.insert(0, self.pipe_data['material'])
            self.diameter_entry.insert(0, str(self.pipe_data['diameter']))
            self.length_entry.insert(0, str(self.pipe_data['length']))
            self.price_entry.insert(0, str(self.pipe_data['unit_price']))
            self.stock_entry.insert(0, str(self.pipe_data['stock_quantity']))
            self.reorder_entry.insert(0, str(self.pipe_data['reorder_level']))
        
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
        """Validate and save pipe data"""
        # Get values
        name = self.name_entry.get().strip()
        type_ = self.type_entry.get().strip()
        material = self.material_entry.get().strip()
        diameter = self.diameter_entry.get().strip()
        length = self.length_entry.get().strip()
        unit_price = self.price_entry.get().strip()
        stock_quantity = self.stock_entry.get().strip()
        reorder_level = self.reorder_entry.get().strip()
        
        # Validate
        is_valid, error, validated_data = validate_pipe_data(
            name, type_, diameter, length, material, unit_price, stock_quantity, reorder_level
        )
        
        if not is_valid:
            messagebox.showerror("Validation Error", error)
            return
        
        self.result = validated_data
        self.destroy()
