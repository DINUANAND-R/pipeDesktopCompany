"""
Main Application Window for Pipe Inventory & Billing System
"""
import customtkinter as ctk
from typing import Optional
import config


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title(config.APP_NAME)
        self.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.minsize(config.MIN_WINDOW_WIDTH, config.MIN_WINDOW_HEIGHT)
        
        # Set theme
        ctk.set_appearance_mode(config.THEME_MODE)
        ctk.set_default_color_theme(config.COLOR_THEME)
        
        # Initialize variables
        self.current_view = None
        self.views = {}
        
        # Create UI
        self.create_layout()
        
    def create_layout(self):
        """Create main window layout"""
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
    def create_sidebar(self):
        """Create navigation sidebar"""
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(7, weight=1)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text=config.APP_NAME,
            font=ctk.CTkFont(size=18, weight="bold"),
            wraplength=180
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        # Version
        self.version_label = ctk.CTkLabel(
            self.sidebar,
            text=f"v{config.APP_VERSION}",
            font=ctk.CTkFont(size=10)
        )
        self.version_label.grid(row=1, column=0, padx=20, pady=(0, 20))
        
        # Navigation buttons
        self.dashboard_btn = ctk.CTkButton(
            self.sidebar,
            text="📊 Dashboard",
            command=lambda: self.show_view("dashboard"),
            font=ctk.CTkFont(size=14),
            height=40,
            anchor="w"
        )
        self.dashboard_btn.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        self.inventory_btn = ctk.CTkButton(
            self.sidebar,
            text="📦 Inventory",
            command=lambda: self.show_view("inventory"),
            font=ctk.CTkFont(size=14),
            height=40,
            anchor="w"
        )
        self.inventory_btn.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        self.billing_btn = ctk.CTkButton(
            self.sidebar,
            text="🧾 Billing",
            command=lambda: self.show_view("billing"),
            font=ctk.CTkFont(size=14),
            height=40,
            anchor="w"
        )
        self.billing_btn.grid(row=4, column=0, padx=20, pady=10, sticky="ew")
        
        self.customers_btn = ctk.CTkButton(
            self.sidebar,
            text="👥 Customers",
            command=lambda: self.show_view("customers"),
            font=ctk.CTkFont(size=14),
            height=40,
            anchor="w"
        )
        self.customers_btn.grid(row=5, column=0, padx=20, pady=10, sticky="ew")
        
        self.reports_btn = ctk.CTkButton(
            self.sidebar,
            text="📈 Reports",
            command=lambda: self.show_view("reports"),
            font=ctk.CTkFont(size=14),
            height=40,
            anchor="w"
        )
        self.reports_btn.grid(row=6, column=0, padx=20, pady=10, sticky="ew")
        
        # Theme toggle button at bottom
        self.theme_btn = ctk.CTkButton(
            self.sidebar,
            text="🌓 Toggle Theme",
            command=self.toggle_theme,
            font=ctk.CTkFont(size=12),
            height=35,
            fg_color="transparent",
            border_width=2
        )
        self.theme_btn.grid(row=8, column=0, padx=20, pady=(10, 20), sticky="ew")
        
    def toggle_theme(self):
        """Toggle between light and dark theme"""
        current_mode = ctk.get_appearance_mode()
        new_mode = "Light" if current_mode == "Dark" else "Dark"
        ctk.set_appearance_mode(new_mode)
        
    def show_view(self, view_name: str):
        """Switch to a different view"""
        # Hide current view
        if self.current_view:
            self.current_view.grid_forget()
        
        # Show requested view
        if view_name not in self.views:
            # Lazy load views
            self.load_view(view_name)
        
        if view_name in self.views:
            self.current_view = self.views[view_name]
            self.current_view.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
            
            # Refresh view if it has a refresh method
            if hasattr(self.current_view, 'refresh'):
                self.current_view.refresh()
    
    def load_view(self, view_name: str):
        """Lazy load a view"""
        try:
            if view_name == "dashboard":
                from ui.dashboard import DashboardView
                self.views[view_name] = DashboardView(self.main_frame)
            elif view_name == "inventory":
                from ui.inventory import InventoryView
                self.views[view_name] = InventoryView(self.main_frame)
            elif view_name == "billing":
                from ui.billing import BillingView
                self.views[view_name] = BillingView(self.main_frame)
            elif view_name == "customers":
                from ui.customers import CustomersView
                self.views[view_name] = CustomersView(self.main_frame)
            elif view_name == "reports":
                from ui.reports import ReportsView
                self.views[view_name] = ReportsView(self.main_frame)
        except Exception as e:
            print(f"Error loading view {view_name}: {e}")
            # Show error message
            error_label = ctk.CTkLabel(
                self.main_frame,
                text=f"Error loading {view_name} view:\n{str(e)}",
                font=ctk.CTkFont(size=14)
            )
            self.views[view_name] = error_label
    
    def run(self):
        """Start the application"""
        # Show dashboard by default
        self.show_view("dashboard")
        self.mainloop()
