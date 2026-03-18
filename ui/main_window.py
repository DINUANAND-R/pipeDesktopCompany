"""
Main Application Window for Ajantha plast & Sri Ambal Pipes
"""
import customtkinter as ctk
from typing import Optional
import config
from utils.animations import AnimationHelper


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
        self.sidebar.grid_rowconfigure(13, weight=1)
        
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
        
        # Navigation buttons with enhanced styling
        self.nav_buttons = []
        
        self.dashboard_btn = self.create_nav_button(
            "📊 Dashboard",
            lambda: self.show_view("dashboard"),
            2
        )
        
        self.inventory_btn = self.create_nav_button(
            "📦 Inventory",
            lambda: self.show_view("inventory"),
            3
        )
        
        self.billing_btn = self.create_nav_button(
            "🧾 Billing",
            lambda: self.show_view("billing"),
            4
        )
        
        self.customers_btn = self.create_nav_button(
            "👥 Customers",
            lambda: self.show_view("customers"),
            5
        )
        
        self.reports_btn = self.create_nav_button(
            "📈 Reports",
            lambda: self.show_view("reports"),
            6
        )
        
        self.suppliers_btn = self.create_nav_button(
            "🏗️ Suppliers",
            lambda: self.show_view("suppliers"),
            7
        )
        
        self.production_btn = self.create_nav_button(
            "🏭 Production",
            lambda: self.show_view("production"),
            8
        )
        
        self.quotations_btn = self.create_nav_button(
            "📄 Quotations",
            lambda: self.show_view("quotations"),
            10
        )
        
        self.expenses_btn = self.create_nav_button(
            "💸 Expenses",
            lambda: self.show_view("expenses"),
            12
        )
        
        # Animate navigation buttons on startup
        self.after(100, lambda: self.animate_nav_buttons())
        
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
        self.theme_btn.grid(row=14, column=0, padx=20, pady=(10, 20), sticky="ew")
        
    def create_nav_button(self, text, command, row):
        """Create a navigation button with hover effects"""
        btn = ctk.CTkButton(
            self.sidebar,
            text=text,
            command=command,
            font=ctk.CTkFont(size=14),
            height=40,
            anchor="w",
            corner_radius=8
        )
        btn.grid(row=row, column=0, padx=20, pady=10, sticky="ew")
        
        # Add hover effect
        self.add_button_hover_effect(btn)
        self.nav_buttons.append(btn)
        
        return btn
    
    def add_button_hover_effect(self, button):
        """Add smooth hover effect to a button"""
        original_fg = button.cget("fg_color")
        
        def on_enter(e):
            button.configure(cursor="hand2")
            # Slightly lighter/darker on hover
            if ctk.get_appearance_mode() == "Dark":
                button.configure(fg_color=("gray30", "gray25"))
            else:
                button.configure(fg_color=("gray75", "gray30"))
        
        def on_leave(e):
            button.configure(cursor="")
            button.configure(fg_color=original_fg)
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
    
    def animate_nav_buttons(self):
        """Animate navigation buttons with staggered fade-in"""
        for i, btn in enumerate(self.nav_buttons):
            delay = i * 50  # 50ms between each button
            AnimationHelper.fade_in(btn, duration=300, delay=delay)
    
    def toggle_theme(self):
        """Toggle between light and dark theme with smooth transition"""
        current_mode = ctk.get_appearance_mode()
        new_mode = "Light" if current_mode == "Dark" else "Dark"
        
        # Flash effect during transition
        self.theme_btn.configure(text="🌓 Switching...")
        
        def complete_toggle():
            ctk.set_appearance_mode(new_mode)
            self.theme_btn.configure(text="🌓 Toggle Theme")
        
        self.after(150, complete_toggle)
        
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
            elif view_name == "suppliers":
                from ui.suppliers import SuppliersView
                self.views[view_name] = SuppliersView(self.main_frame)
            elif view_name == "production":
                from ui.production import ProductionView
                self.views[view_name] = ProductionView(self.main_frame)
            elif view_name == "quotations":
                from ui.quotations import QuotationsView
                self.views[view_name] = QuotationsView(self.main_frame)
            elif view_name == "expenses":
                from ui.expenses import ExpensesView
                self.views[view_name] = ExpensesView(self.main_frame)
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
