"""
Dashboard View for Pipe Inventory & Billing System
"""
import customtkinter as ctk
from database.db_manager import DatabaseManager
import config
from datetime import datetime, timedelta


class DashboardView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self.create_widgets()
        self.refresh()
    
    def create_widgets(self):
        """Create dashboard widgets"""
        # Title
        title = ctk.CTkLabel(
            self,
            text="📊 Dashboard",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.grid(row=0, column=0, columnspan=3, padx=20, pady=(20, 10), sticky="w")
        
        # Stats cards row
        self.stats_frame = ctk.CTkFrame(self)
        self.stats_frame.grid(row=1, column=0, columnspan=3, padx=20, pady=10, sticky="ew")
        self.stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Create stat cards
        self.inventory_value_card = self.create_stat_card(
            self.stats_frame, "Total Inventory Value", "₹0.00", 0
        )
        self.total_items_card = self.create_stat_card(
            self.stats_frame, "Total Items", "0", 1
        )
        self.low_stock_card = self.create_stat_card(
            self.stats_frame, "Low Stock Items", "0", 2, text_color="orange"
        )
        self.total_sales_card = self.create_stat_card(
            self.stats_frame, "Total Sales", "₹0.00", 3
        )
        
        # Content area with two columns
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.grid(row=2, column=0, columnspan=3, padx=20, pady=10, sticky="nsew")
        content_frame.grid_columnconfigure((0, 1), weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Left column - Low Stock Alerts
        self.create_low_stock_section(content_frame)
        
        # Right column - Recent Invoices
        self.create_recent_invoices_section(content_frame)
    
    def create_stat_card(self, parent, title, value, column, text_color=None):
        """Create a statistics card"""
        card = ctk.CTkFrame(parent)
        card.grid(row=0, column=column, padx=10, pady=10, sticky="ew")
        
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=12)
        )
        title_label.pack(padx=15, pady=(15, 5))
        
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=text_color
        )
        value_label.pack(padx=15, pady=(5, 15))
        
        return value_label
    
    def create_low_stock_section(self, parent):
        """Create low stock alerts section"""
        section = ctk.CTkFrame(parent)
        section.grid(row=0, column=0, padx=(0, 10), pady=0, sticky="nsew")
        section.grid_rowconfigure(1, weight=1)
        section.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkLabel(
            section,
            text="⚠️ Low Stock Alerts",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Scrollable frame for items
        self.low_stock_scroll = ctk.CTkScrollableFrame(section)
        self.low_stock_scroll.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.low_stock_scroll.grid_columnconfigure(0, weight=1)
    
    def create_recent_invoices_section(self, parent):
        """Create recent invoices section"""
        section = ctk.CTkFrame(parent)
        section.grid(row=0, column=1, padx=(10, 0), pady=0, sticky="nsew")
        section.grid_rowconfigure(1, weight=1)
        section.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkLabel(
            section,
            text="📄 Recent Invoices",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Scrollable frame for invoices
        self.invoices_scroll = ctk.CTkScrollableFrame(section)
        self.invoices_scroll.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.invoices_scroll.grid_columnconfigure(0, weight=1)
    
    def refresh(self):
        """Refresh dashboard data"""
        with DatabaseManager() as db:
            # Update inventory value
            total_value = db.get_total_inventory_value()
            self.inventory_value_card.configure(text=f"{config.CURRENCY_SYMBOL}{total_value:,.2f}")
            
            # Update total items
            all_pipes = db.get_all_pipes()
            total_items = sum(pipe['stock_quantity'] for pipe in all_pipes)
            self.total_items_card.configure(text=f"{total_items:,}")
            
            # Update low stock count
            low_stock_pipes = db.get_low_stock_pipes()
            self.low_stock_card.configure(text=str(len(low_stock_pipes)))
            
            # Update total sales
            sales_summary = db.get_sales_summary()
            total_sales = sales_summary.get('total_sales', 0) or 0
            self.total_sales_card.configure(text=f"{config.CURRENCY_SYMBOL}{total_sales:,.2f}")
            
            # Update low stock list
            self.update_low_stock_list(low_stock_pipes)
            
            # Update recent invoices
            recent_invoices = db.get_recent_invoices(limit=10)
            self.update_recent_invoices(recent_invoices)
    
    def update_low_stock_list(self, low_stock_pipes):
        """Update low stock items list"""
        # Clear existing items
        for widget in self.low_stock_scroll.winfo_children():
            widget.destroy()
        
        if not low_stock_pipes:
            no_items = ctk.CTkLabel(
                self.low_stock_scroll,
                text="✅ All items are well stocked!",
                font=ctk.CTkFont(size=13),
                text_color="green"
            )
            no_items.pack(pady=20)
            return
        
        # Add low stock items
        for pipe in low_stock_pipes:
            item_frame = ctk.CTkFrame(self.low_stock_scroll)
            item_frame.pack(fill="x", padx=5, pady=5)
            item_frame.grid_columnconfigure(1, weight=1)
            
            # Pipe name
            name_label = ctk.CTkLabel(
                item_frame,
                text=pipe['name'],
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w"
            )
            name_label.grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 2), sticky="w")
            
            # Details
            details = f"{pipe['type']} | {pipe['material']} | Ø{pipe['diameter']} x {pipe['length']}"
            details_label = ctk.CTkLabel(
                item_frame,
                text=details,
                font=ctk.CTkFont(size=11),
                anchor="w"
            )
            details_label.grid(row=1, column=0, columnspan=2, padx=10, pady=(0, 2), sticky="w")
            
            # Stock info
            stock_text = f"Stock: {pipe['stock_quantity']} | Reorder: {pipe['reorder_level']}"
            stock_label = ctk.CTkLabel(
                item_frame,
                text=stock_text,
                font=ctk.CTkFont(size=11),
                text_color="orange",
                anchor="w"
            )
            stock_label.grid(row=2, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="w")
    
    def update_recent_invoices(self, invoices):
        """Update recent invoices list"""
        # Clear existing items
        for widget in self.invoices_scroll.winfo_children():
            widget.destroy()
        
        if not invoices:
            no_items = ctk.CTkLabel(
                self.invoices_scroll,
                text="No invoices yet",
                font=ctk.CTkFont(size=13)
            )
            no_items.pack(pady=20)
            return
        
        # Add invoices
        for invoice in invoices:
            item_frame = ctk.CTkFrame(self.invoices_scroll)
            item_frame.pack(fill="x", padx=5, pady=5)
            
            # Invoice number and date
            header_text = f"{invoice['invoice_number']} - {invoice['customer_name']}"
            header_label = ctk.CTkLabel(
                item_frame,
                text=header_text,
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w"
            )
            header_label.pack(padx=10, pady=(10, 2), anchor="w")
            
            # Date
            date_obj = datetime.fromisoformat(invoice['date'].replace('Z', '+00:00'))
            date_text = date_obj.strftime(config.DISPLAY_DATE_FORMAT)
            date_label = ctk.CTkLabel(
                item_frame,
                text=f"Date: {date_text}",
                font=ctk.CTkFont(size=11),
                anchor="w"
            )
            date_label.pack(padx=10, pady=(0, 2), anchor="w")
            
            # Amount and status
            amount_text = f"Amount: {config.CURRENCY_SYMBOL}{invoice['total_amount']:,.2f}"
            status_color = "green" if invoice['payment_status'] == 'Paid' else "orange"
            info_text = f"{amount_text} | Status: {invoice['payment_status']}"
            
            info_label = ctk.CTkLabel(
                item_frame,
                text=info_text,
                font=ctk.CTkFont(size=11),
                text_color=status_color,
                anchor="w"
            )
            info_label.pack(padx=10, pady=(0, 10), anchor="w")
