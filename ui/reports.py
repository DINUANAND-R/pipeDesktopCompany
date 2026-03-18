"""
Reports View for Ajantha plast & Sri Ambal Pipes
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
from tkcalendar import DateEntry
from ui.payment_dialog import PendingInvoicesDialog
import config
from datetime import datetime, timedelta


class ReportsView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.create_widgets()
        self.refresh()
    
    def create_widgets(self):
        """Create reports widgets"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        title = ctk.CTkLabel(
            header_frame,
            text="📈 Reports & Analytics",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(anchor="w")
        
        # Tab view for different reports
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Add tabs
        self.tabview.add("Sales Report")
        self.tabview.add("Inventory Report")
        self.tabview.add("Invoice History")
        
        # Configure tabs
        self.create_sales_report_tab()
        self.create_inventory_report_tab()
        self.create_invoice_history_tab()
    
    def create_sales_report_tab(self):
        """Create sales report tab"""
        tab = self.tabview.tab("Sales Report")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)
        
        # Date range selection
        date_frame = ctk.CTkFrame(tab)
        date_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        date_frame.grid_columnconfigure((1, 3), weight=1)
        
        ctk.CTkLabel(
            date_frame,
            text="From:",
            font=ctk.CTkFont(size=12)
        ).grid(row=0, column=0, padx=(10, 5), pady=10)
        
        # Calculate default date range (last 30 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        self.sales_start_date = DateEntry(
            date_frame,
            width=15,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            year=start_date.year,
            month=start_date.month,
            day=start_date.day
        )
        self.sales_start_date.grid(row=0, column=1, padx=5, pady=10, sticky="ew")
        
        ctk.CTkLabel(
            date_frame,
            text="To:",
            font=ctk.CTkFont(size=12)
        ).grid(row=0, column=2, padx=(20, 5), pady=10)
        
        self.sales_end_date = DateEntry(
            date_frame,
            width=15,
            background='darkblue',
            foreground='white',
            borderwidth=2,
            year=end_date.year,
            month=end_date.month,
            day=end_date.day
        )
        self.sales_end_date.grid(row=0, column=3, padx=5, pady=10, sticky="ew")
        
        generate_btn = ctk.CTkButton(
            date_frame,
            text="Generate Report",
            command=self.generate_sales_report,
            height=35,
            width=150
        )
        generate_btn.grid(row=0, column=4, padx=(20, 10), pady=10)
        
        # Summary cards
        summary_frame = ctk.CTkFrame(tab)
        summary_frame.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="ew")
        summary_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.total_invoices_label = self.create_summary_card(
            summary_frame, "Total Invoices", "0", 0
        )
        self.total_sales_label = self.create_summary_card(
            summary_frame, "Total Sales", f"{config.CURRENCY_SYMBOL}0.00", 1
        )
        self.paid_amount_label = self.create_summary_card(
            summary_frame, "Paid Amount", f"{config.CURRENCY_SYMBOL}0.00", 2, "green"
        )
        self.pending_amount_label = self.create_summary_card(
            summary_frame, "Pending Amount", f"{config.CURRENCY_SYMBOL}0.00", 3, "orange"
        )
        
        # Detailed report
        self.sales_scroll = ctk.CTkScrollableFrame(tab)
        self.sales_scroll.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.sales_scroll.grid_columnconfigure(0, weight=1)
    
    def create_inventory_report_tab(self):
        """Create inventory report tab"""
        tab = self.tabview.tab("Inventory Report")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Summary
        summary_frame = ctk.CTkFrame(tab)
        summary_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        summary_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        self.total_items_label = self.create_summary_card(
            summary_frame, "Total Items", "0", 0
        )
        self.inventory_value_label = self.create_summary_card(
            summary_frame, "Inventory Value", f"{config.CURRENCY_SYMBOL}0.00", 1
        )
        self.low_stock_count_label = self.create_summary_card(
            summary_frame, "Low Stock Items", "0", 2, "orange"
        )
        
        # Inventory list
        self.inventory_scroll = ctk.CTkScrollableFrame(tab)
        self.inventory_scroll.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.inventory_scroll.grid_columnconfigure(0, weight=1)
    
    def create_invoice_history_tab(self):
        """Create invoice history tab"""
        tab = self.tabview.tab("Invoice History")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Filter frame
        filter_frame = ctk.CTkFrame(tab)
        filter_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        filter_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            filter_frame,
            text="Filter by Status:",
            font=ctk.CTkFont(size=12)
        ).grid(row=0, column=0, padx=(10, 10), pady=10)
        
        self.status_filter = ctk.CTkComboBox(
            filter_frame,
            values=["All", "Paid", "Pending", "Partial"],
            command=lambda x: self.filter_invoices(),
            height=35,
            state="readonly"
        )
        self.status_filter.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        self.status_filter.set("All")
        
        # Pending Payments button
        pending_btn = ctk.CTkButton(
            filter_frame,
            text="💰 Pending Payments",
            command=self.show_pending_invoices,
            height=35,
            width=180,
            fg_color=("orange", "darkorange")
        )
        pending_btn.grid(row=0, column=2, padx=10, pady=10)
        
        # Invoice list
        self.invoice_scroll = ctk.CTkScrollableFrame(tab)
        self.invoice_scroll.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.invoice_scroll.grid_columnconfigure(0, weight=1)
    
    def create_summary_card(self, parent, title, value, column, text_color=None):
        """Create a summary card"""
        card = ctk.CTkFrame(parent)
        card.grid(row=0, column=column, padx=10, pady=10, sticky="ew")
        
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=11)
        )
        title_label.pack(padx=15, pady=(15, 5))
        
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=text_color
        )
        value_label.pack(padx=15, pady=(5, 15))
        
        return value_label
    
    def refresh(self):
        """Refresh all reports"""
        self.generate_sales_report()
        self.generate_inventory_report()
        self.load_invoice_history()
    
    def generate_sales_report(self):
        """Generate sales report"""
        start_date = self.sales_start_date.get_date().strftime(config.DATE_FORMAT)
        end_date = self.sales_end_date.get_date().strftime(config.DATE_FORMAT)
        
        with DatabaseManager() as db:
            # Get summary
            summary = db.get_sales_summary(start_date, end_date)
            
            # Update summary cards
            self.total_invoices_label.configure(
                text=str(summary.get('total_invoices', 0) or 0)
            )
            self.total_sales_label.configure(
                text=f"{config.CURRENCY_SYMBOL}{summary.get('total_sales', 0) or 0:,.2f}"
            )
            self.paid_amount_label.configure(
                text=f"{config.CURRENCY_SYMBOL}{summary.get('paid_amount', 0) or 0:,.2f}"
            )
            self.pending_amount_label.configure(
                text=f"{config.CURRENCY_SYMBOL}{summary.get('pending_amount', 0) or 0:,.2f}"
            )
            
            # Get top selling pipes
            top_pipes = db.get_top_selling_pipes(limit=10)
            
            # Display top selling pipes
            for widget in self.sales_scroll.winfo_children():
                widget.destroy()
            
            if top_pipes:
                header = ctk.CTkLabel(
                    self.sales_scroll,
                    text="Top Selling Pipes",
                    font=ctk.CTkFont(size=16, weight="bold")
                )
                header.pack(pady=(10, 15), anchor="w")
                
                for idx, pipe in enumerate(top_pipes, 1):
                    item_frame = ctk.CTkFrame(self.sales_scroll)
                    item_frame.pack(fill="x", padx=5, pady=5)
                    
                    info_text = f"{idx}. {pipe['name']} ({pipe['type']}, {pipe['material']})"
                    info_label = ctk.CTkLabel(
                        item_frame,
                        text=info_text,
                        font=ctk.CTkFont(size=12, weight="bold"),
                        anchor="w"
                    )
                    info_label.pack(padx=10, pady=(10, 2), anchor="w")
                    
                    stats_text = f"Sold: {pipe['total_sold']} units | Revenue: {config.CURRENCY_SYMBOL}{pipe['total_revenue']:,.2f}"
                    stats_label = ctk.CTkLabel(
                        item_frame,
                        text=stats_text,
                        font=ctk.CTkFont(size=11),
                        anchor="w"
                    )
                    stats_label.pack(padx=10, pady=(0, 10), anchor="w")
            else:
                no_data = ctk.CTkLabel(
                    self.sales_scroll,
                    text="No sales data available for the selected period",
                    font=ctk.CTkFont(size=13)
                )
                no_data.pack(pady=40)
    
    def generate_inventory_report(self):
        """Generate inventory report"""
        with DatabaseManager() as db:
            # Get summary
            all_pipes = db.get_all_pipes()
            total_items = sum(pipe['stock_quantity'] for pipe in all_pipes)
            inventory_value = db.get_total_inventory_value()
            low_stock_pipes = db.get_low_stock_pipes()
            
            # Update summary
            self.total_items_label.configure(text=f"{total_items:,}")
            self.inventory_value_label.configure(
                text=f"{config.CURRENCY_SYMBOL}{inventory_value:,.2f}"
            )
            self.low_stock_count_label.configure(text=str(len(low_stock_pipes)))
            
            # Display inventory
            for widget in self.inventory_scroll.winfo_children():
                widget.destroy()
            
            if all_pipes:
                # Sort by stock value
                sorted_pipes = sorted(
                    all_pipes,
                    key=lambda x: x['stock_quantity'] * x['unit_price'],
                    reverse=True
                )
                
                for pipe in sorted_pipes:
                    item_frame = ctk.CTkFrame(self.inventory_scroll)
                    item_frame.pack(fill="x", padx=5, pady=5)
                    item_frame.grid_columnconfigure(1, weight=1)
                    
                    # Name and details
                    name_label = ctk.CTkLabel(
                        item_frame,
                        text=pipe['name'],
                        font=ctk.CTkFont(size=12, weight="bold"),
                        anchor="w"
                    )
                    name_label.grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 2), sticky="w")
                    
                    details = f"{pipe['type']} | {pipe['material']} | Ø{pipe['diameter']} x {pipe['length']}"
                    details_label = ctk.CTkLabel(
                        item_frame,
                        text=details,
                        font=ctk.CTkFont(size=10),
                        anchor="w"
                    )
                    details_label.grid(row=1, column=0, columnspan=2, padx=10, pady=(0, 2), sticky="w")
                    
                    # Stock and value
                    stock_value = pipe['stock_quantity'] * pipe['unit_price']
                    stock_color = "red" if pipe['stock_quantity'] == 0 else ("orange" if pipe['stock_quantity'] <= pipe['reorder_level'] else None)
                    
                    stock_text = f"Stock: {pipe['stock_quantity']} | Unit Price: {config.CURRENCY_SYMBOL}{pipe['unit_price']:.2f} | Value: {config.CURRENCY_SYMBOL}{stock_value:,.2f}"
                    stock_label = ctk.CTkLabel(
                        item_frame,
                        text=stock_text,
                        font=ctk.CTkFont(size=10),
                        text_color=stock_color,
                        anchor="w"
                    )
                    stock_label.grid(row=2, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="w")
    
    def load_invoice_history(self):
        """Load invoice history"""
        with DatabaseManager() as db:
            invoices = db.get_all_invoices()
            self.all_invoices = invoices
            self.filter_invoices()
    
    def filter_invoices(self):
        """Filter invoices by status"""
        status_filter = self.status_filter.get()
        
        if status_filter == "All":
            filtered = self.all_invoices
        else:
            filtered = [inv for inv in self.all_invoices if inv['payment_status'] == status_filter]
        
        # Display invoices
        for widget in self.invoice_scroll.winfo_children():
            widget.destroy()
        
        if not filtered:
            no_data = ctk.CTkLabel(
                self.invoice_scroll,
                text="No invoices found",
                font=ctk.CTkFont(size=13)
            )
            no_data.pack(pady=40)
            return
        
        for invoice in filtered:
            item_frame = ctk.CTkFrame(self.invoice_scroll)
            item_frame.pack(fill="x", padx=5, pady=5)
            
            # Invoice number and customer
            header_text = f"{invoice['invoice_number']} - {invoice['customer_name']}"
            header_label = ctk.CTkLabel(
                item_frame,
                text=header_text,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w"
            )
            header_label.pack(padx=10, pady=(10, 2), anchor="w")
            
            # Date
            date_obj = datetime.fromisoformat(invoice['date'].replace('Z', '+00:00'))
            date_text = f"Date: {date_obj.strftime(config.DISPLAY_DATE_FORMAT)}"
            date_label = ctk.CTkLabel(
                item_frame,
                text=date_text,
                font=ctk.CTkFont(size=10),
                anchor="w"
            )
            date_label.pack(padx=10, pady=(0, 2), anchor="w")
            
            # Amount and status
            status_color = "green" if invoice['payment_status'] == 'Paid' else "orange"
            info_text = f"Amount: {config.CURRENCY_SYMBOL}{invoice['total_amount']:,.2f} | Status: {invoice['payment_status']}"
            if invoice['payment_method']:
                info_text += f" | Method: {invoice['payment_method']}"
            
            info_label = ctk.CTkLabel(
                item_frame,
                text=info_text,
                font=ctk.CTkFont(size=10),
                text_color=status_color,
                anchor="w"
            )
            info_label.pack(padx=10, pady=(0, 10), anchor="w")
    
    def show_pending_invoices(self):
        """Show pending invoices dialog"""
        dialog = PendingInvoicesDialog(self)
        self.wait_window(dialog)
        # Refresh the reports after dialog closes
        self.refresh()
