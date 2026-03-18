"""
Dashboard View for Ajantha plast & Sri Ambal Pipes - Professional Design
"""
import customtkinter as ctk
from database.db_manager import DatabaseManager
import config
from datetime import datetime, timedelta
import calendar
from utils.animations import AnimationHelper
from utils.analytics_engine import AnalyticsEngine
from utils.alert_system import AlertSystem, AlertLevel


class DashboardView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        # Configure grid - ensure all rows are visible
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Header - fixed height
        self.grid_rowconfigure(1, weight=0)  # Alert banner - fixed height  
        self.grid_rowconfigure(2, weight=0)  # KPI cards - fixed height
        self.grid_rowconfigure(3, weight=0)  # Spacer - fixed height
        self.grid_rowconfigure(4, weight=1)  # Content area - expandable
        
        # Initialize analytics
        self.analytics = None
        self.alert_system = None
        
        self.create_widgets()
        self.refresh()
    
    def create_widgets(self):
        """Create professional dashboard widgets"""
        # Main Scrollable Container (in case of smaller screens)
        self.main_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.main_scroll.grid(row=0, column=0, rowspan=5, sticky="nsew")
        self.main_scroll.grid_columnconfigure(0, weight=1)

        # Header Section
        header_frame = ctk.CTkFrame(self.main_scroll, fg_color="transparent", height=100)
        header_frame.pack(fill="x", padx=30, pady=(25, 20))
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Title with Icon & Status
        title_container = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_container.grid(row=0, column=0, sticky="w")
        
        title = ctk.CTkLabel(
            title_container,
            text="🏠 Dashboard",
            font=ctk.CTkFont(size=32, weight="bold"),
            anchor="w"
        )
        title.pack(side="top", anchor="w")
        
        status_row = ctk.CTkFrame(title_container, fg_color="transparent")
        status_row.pack(side="top", anchor="w", pady=(5, 0))
        
        # Live Indicator
        self.live_indicator = ctk.CTkFrame(status_row, width=10, height=10, corner_radius=5, fg_color="#10b981")
        self.live_indicator.pack(side="left", padx=(0, 8))
        
        subtitle = ctk.CTkLabel(
            status_row,
            text=f"System Live • {datetime.now().strftime('%B %d, %Y')}",
            font=ctk.CTkFont(size=14),
            text_color="gray",
            anchor="w"
        )
        subtitle.pack(side="left")
        
        # Alert banner (placed between header and KPIs)
        self.alert_banner_frame = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        self.alert_banner_frame.pack(fill="x", padx=30, pady=(0, 15))
        self.alert_banner_frame.grid_columnconfigure(0, weight=1)
        actions_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        actions_frame.grid(row=0, column=1, sticky="e")
        
        refresh_btn = ctk.CTkButton(
            actions_frame,
            text="🔄 Refresh Data",
            command=self.refresh,
            height=40,
            width=140,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="transparent",
            border_width=2,
            border_color=("gray80", "gray30"),
            text_color=("gray20", "gray80")
        )
        refresh_btn.pack(side="right")
        
        # Global KPI Ribbon - Top level metrics
        kpi_ribbon = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        kpi_ribbon.pack(fill="x", padx=30, pady=(0, 30))
        kpi_ribbon.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.stat_cards = []
        # Essential Operational KPIs
        self.total_sales_card = self.create_modern_kpi_card(
            kpi_ribbon, "📈", "Revenue (This Month)", "₹0.00",
            0, 0, "success"
        )
        self.pending_orders_card = self.create_modern_kpi_card(
            kpi_ribbon, "🧾", "Unpaid Invoices", "₹0.00",
            0, 1, "danger"
        )
        self.inventory_value_card = self.create_modern_kpi_card(
            kpi_ribbon, "💰", "Inventory Value", "₹0.00", 
            0, 2, "info"
        )
        self.low_stock_card = self.create_modern_kpi_card(
            kpi_ribbon, "⚠️", "Critical Alerts", "0",
            0, 3, "warning"
        )
        
        # Animate cards on load
        self.after(200, self.animate_kpi_cards)
        
        # Operational Section - Two Column Layout
        content_container = ctk.CTkFrame(self.main_scroll, fg_color="transparent")
        content_container.pack(fill="both", expand=True, padx=30, pady=(0, 30))
        content_container.grid_columnconfigure(0, weight=6) # 60% left
        content_container.grid_columnconfigure(1, weight=4) # 40% right
        
        # Left Panel - Inventory Health & Insights
        self.create_inventory_insights_panel(content_container)
        
        # Right Panel - Recent Transactions Feed
        self.create_recent_activity_panel(content_container)
    
    def create_modern_kpi_card(self, parent, icon, title, value, row, col, card_type="default"):
        """Create a modern KPI card with icon and styling"""
        # Color schemes for different card types
        color_schemes = {
            "primary": {"accent": "#3b82f6", "bg": ("#e0f2fe", "#1e3a5f")},
            "success": {"accent": "#10b981", "bg": ("#d1fae5", "#064e3b")},
            "warning": {"accent": "#f59e0b", "bg": ("#fef3c7", "#78350f")},
            "danger": {"accent": "#ef4444", "bg": ("#fee2e2", "#7f1d1d")},
            "info": {"accent": "#6366f1", "bg": ("#e0e7ff", "#312e81")},
            "health": {"accent": "#10b981", "bg": ("#d1fae5", "#064e3b")}
        }
        
        scheme = color_schemes.get(card_type, {"accent": "#6b7280", "bg": ("#f3f4f6", "#374151")})
        
        # Main card frame with glassmorphism-like background
        card = ctk.CTkFrame(
            parent,
            corner_radius=16,
            border_width=1,
            border_color=("gray85", "gray25")
        )
        card.grid(row=row, column=col, padx=8, pady=8, sticky="ew")
        
        # Accent bar at the top
        accent_bar = ctk.CTkFrame(
            card,
            height=4,
            width=100,
            corner_radius=2,
            fg_color=scheme["accent"]
        )
        accent_bar.pack(side="top", fill="x", padx=20, pady=(0, 0))
        
        # Inner container
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=(15, 20))
        
        # Top row: Icon and title
        top_row = ctk.CTkFrame(inner, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 12))
        
        # Icon with background
        icon_bg = ctk.CTkFrame(
            top_row,
            width=45,
            height=45,
            corner_radius=10,
            fg_color=scheme["bg"]
        )
        icon_bg.pack(side="left")
        icon_bg.pack_propagate(False)
        
        icon_label = ctk.CTkLabel(
            icon_bg,
            text=icon,
            font=ctk.CTkFont(size=22)
        )
        icon_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        title_label = ctk.CTkLabel(
            top_row,
            text=title,
            font=ctk.CTkFont(size=12, weight="normal"),
            text_color="gray",
            anchor="w"
        )
        title_label.pack(side="left", padx=(12, 0))
        
        # Value
        value_label = ctk.CTkLabel(
            inner,
            text=value,
            font=ctk.CTkFont(size=28, weight="bold"),
            anchor="w"
        )
        value_label.pack(fill="x")
        
        # Hover effect
        self.add_modern_hover_effect(card)
        
        # Store card for animation
        self.stat_cards.append(card)
        
        return value_label
    
    def add_modern_hover_effect(self, card):
        """Add modern hover effect with smooth transitions"""
        def on_enter(e):
            if ctk.get_appearance_mode() == "Dark":
                card.configure(fg_color=("gray20", "gray15"), border_width=1, border_color="gray30")
            else:
                card.configure(fg_color=("white", "gray20"), border_width=1, border_color="gray85")
        
        def on_leave(e):
            card.configure(border_width=0)
            if ctk.get_appearance_mode() == "Dark":
                card.configure(fg_color=("gray17", "gray17"))
            else:
                card.configure(fg_color=("gray95", "gray17"))
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
    
    def animate_kpi_cards(self):
        """Animate KPI cards with stagger effect"""
        for i, card in enumerate(self.stat_cards):
            AnimationHelper.fade_in(card, duration=400, delay=i * 60)
    
    def create_inventory_insights_panel(self, parent):
        """Create left panel for inventory insights"""
        panel = ctk.CTkFrame(parent, corner_radius=12)
        panel.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        
        # Panel header
        header = ctk.CTkFrame(panel, fg_color="transparent", height=60)
        header.pack(fill="x", padx=20, pady=(20, 10))
        header.pack_propagate(False)
        
        header_title = ctk.CTkLabel(
            header,
            text="Inventory Insights",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w"
        )
        header_title.pack(side="left", fill="x", expand=True)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            header,
            text="🔄",
            width=35,
            height=35,
            corner_radius=8,
            font=ctk.CTkFont(size=16),
            fg_color="transparent",
            hover_color=("gray80", "gray25"),
            command=self.refresh
        )
        refresh_btn.pack(side="right")
        
        # Scrollable content
        self.insights_scroll = ctk.CTkScrollableFrame(
            panel,
            fg_color="transparent"
        )
        self.insights_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.insights_scroll.grid_columnconfigure(0, weight=1)
    
    def create_recent_activity_panel(self, parent):
        """Create right panel for recent activity"""
        panel = ctk.CTkFrame(parent, corner_radius=12)
        panel.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        
        # Panel header
        header = ctk.CTkFrame(panel, fg_color="transparent", height=60)
        header.pack(fill="x", padx=20, pady=(20, 10))
        header.pack_propagate(False)
        
        header_title = ctk.CTkLabel(
            header,
            text="Recent Transactions",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w"
        )
        header_title.pack(side="left", fill="x", expand=True)
        
        # View all button
        view_all_btn = ctk.CTkButton(
            header,
            text="View All →",
            width=90,
            height=32,
            corner_radius=8,
            font=ctk.CTkFont(size=12),
            fg_color="transparent",
            hover_color=("gray80", "gray25")
        )
        view_all_btn.pack(side="right")
        
        # Scrollable content
        self.activity_scroll = ctk.CTkScrollableFrame(
            panel,
            fg_color="transparent"
        )
        self.activity_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.activity_scroll.grid_columnconfigure(0, weight=1)
    
    def refresh(self):
        """Refresh dashboard data with analytics"""
        with DatabaseManager() as db:
            # Initialize analytics within the database context
            analytics = AnalyticsEngine(db)
            alert_system = AlertSystem(db, analytics)
            
            # Update inventory value
            total_value = db.get_total_inventory_value()
            self.inventory_value_card.configure(text=f"{config.CURRENCY_SYMBOL}{total_value:,.2f}")
            
            # Update total items (no longer used in primary KPI but kept for logic)
            all_pipes = db.get_all_pipes()
            total_items = sum(pipe['stock_quantity'] for pipe in all_pipes)
            
            # Update total sales for current month
            now = datetime.now()
            start_date = now.replace(day=1).strftime("%Y-%m-%d")
            _, last_day = calendar.monthrange(now.year, now.month)
            end_date = now.replace(day=last_day).strftime("%Y-%m-%d")
            
            sales_summary = db.get_sales_summary(start_date, end_date)
            total_sales = sales_summary.get('total_sales', 0) or 0
            self.total_sales_card.configure(text=f"{config.CURRENCY_SYMBOL}{total_sales:,.2f}")
            
            # Update low stock count
            low_stock_pipes = db.get_low_stock_pipes()
            self.low_stock_card.configure(text=str(len(low_stock_pipes)))
            
            # Update pending invoices value
            outstanding = db.get_outstanding_balance_total()
            self.pending_orders_card.configure(text=f"{config.CURRENCY_SYMBOL}{outstanding:,.2f}")
            
            # Generate and display alerts
            alerts = alert_system.generate_all_alerts()
            self.display_modern_alerts(alerts)
            
            # Update inventory insights
            self.analytics = analytics
            health_metrics = analytics.get_inventory_health()
            self.update_inventory_insights(low_stock_pipes, health_metrics)
            self.analytics = None
            
            # Update recent activity
            recent_invoices = db.get_recent_invoices(limit=10)
            self.update_recent_activity(recent_invoices)
    
    def display_modern_alerts(self, alerts):
        """Display critical alerts in modern banner"""
        # Clear existing alerts
        for widget in self.alert_banner_frame.winfo_children():
            widget.destroy()
        
        # Get critical and high priority alerts
        critical_alerts = [a for a in alerts if a.level in [AlertLevel.CRITICAL, AlertLevel.HIGH]]
        
        if not critical_alerts:
            return
        
        # Create modern alert banner
        alert_banner = ctk.CTkFrame(
            self.alert_banner_frame,
            fg_color=("#fee2e2", "#7f1d1d"),
            corner_radius=12,
            border_width=1,
            border_color=("#fca5a5", "#991b1b")
        )
        alert_banner.pack(fill="x", pady=5)
        
        # Add pulse animation
        AnimationHelper.pulse(alert_banner, duration=2000, repeat=True)
        
        content = ctk.CTkFrame(alert_banner, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=12, pady=8)
        
        # Alert header
        header_frame = ctk.CTkFrame(content, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 6))
        
        icon_label = ctk.CTkLabel(
            header_frame,
            text="🚨",
            font=ctk.CTkFont(size=20)
        )
        icon_label.pack(side="left", padx=(0, 8))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text=f"CRITICAL ALERTS ({len(critical_alerts)})",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#dc2626", "#fca5a5")
        )
        title_label.pack(side="left")
        
        # Alert items in horizontal layout
        alerts_container = ctk.CTkFrame(content, fg_color="transparent")
        alerts_container.pack(fill="x")
        
        for i, alert in enumerate(critical_alerts[:3]):
            if i > 0:
                # Separator
                sep = ctk.CTkFrame(alerts_container, width=1, fg_color=("gray70", "gray40"))
                sep.pack(side="left", fill="y", padx=10, pady=5)
            
            alert_item = ctk.CTkFrame(alerts_container, fg_color="transparent")
            alert_item.pack(side="left", fill="both", expand=True)
            
            alert_title = ctk.CTkLabel(
                alert_item,
                text=alert.title,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
                text_color=("#991b1b", "#fca5a5")
            )
            alert_title.pack(fill="x")
            
            alert_msg = ctk.CTkLabel(
                alert_item,
                text=alert.message,
                font=ctk.CTkFont(size=11),
                anchor="w",
                text_color=("gray30", "gray60")
            )
            alert_msg.pack(fill="x", pady=(2, 0))
    
    def update_inventory_insights(self, low_stock_pipes, health_metrics):
        """Update inventory insights panel"""
        # Clear existing
        for widget in self.insights_scroll.winfo_children():
            widget.destroy()
        
        # Show empty state if no data
        if not health_metrics.get('insights') and not low_stock_pipes:
            empty_state = ctk.CTkFrame(self.insights_scroll, fg_color="transparent")
            empty_state.pack(fill="both", expand=True, pady=50)
            
            empty_icon = ctk.CTkLabel(
                empty_state,
                text="✅",
                font=ctk.CTkFont(size=48)
            )
            empty_icon.pack(pady=(0, 10))
            
            empty_text = ctk.CTkLabel(
                empty_state,
                text="All Good!\nYour inventory is healthy",
                font=ctk.CTkFont(size=14),
                text_color="gray",
                justify="center"
            )
            empty_text.pack()
            return
        
        # Health insights section
        if health_metrics.get('insights'):
            insights_header = ctk.CTkLabel(
                self.insights_scroll,
                text="📊 Health Metrics",
                font=ctk.CTkFont(size=15, weight="bold"),
                anchor="w"
            )
            insights_header.pack(fill="x", pady=(0, 12))
            
            for insight in health_metrics.get('insights', []):
                insight_card = ctk.CTkFrame(
                    self.insights_scroll,
                    corner_radius=8,
                    fg_color=("gray95", "gray17")
                )
                insight_card.pack(fill="x", pady=5)
                
                insight_label = ctk.CTkLabel(
                    insight_card,
                    text=insight,
                    font=ctk.CTkFont(size=12),
                    anchor="w",
                    wraplength=380,
                    justify="left"
                )
                insight_label.pack(padx=16, pady=14, fill="x")
        
        # Low stock items section
        if low_stock_pipes:
            stock_header = ctk.CTkLabel(
                self.insights_scroll,
                text=f"⚠️ Low Stock Items ({len(low_stock_pipes)})",
                font=ctk.CTkFont(size=15, weight="bold"),
                anchor="w"
            )
            stock_header.pack(fill="x", pady=(24, 12))
            
            # Show message if too many items
            if len(low_stock_pipes) > 5:
                info_label = ctk.CTkLabel(
                    self.insights_scroll,
                    text=f"Showing top 5 of {len(low_stock_pipes)} items",
                    font=ctk.CTkFont(size=11),
                    text_color="gray",
                    anchor="w"
                )
                info_label.pack(fill="x", pady=(0, 8))
            
            for i, pipe in enumerate(low_stock_pipes[:5]):
                self.create_stock_item_card(pipe, i)
    
    def create_stock_item_card(self, pipe, index=0):
        """Create a modern stock item card"""
        card = ctk.CTkFrame(
            self.insights_scroll,
            corner_radius=8,
            fg_color=("white", "gray20"),
            border_width=1,
            border_color=("gray85", "gray30")
        )
        card.pack(fill="x", pady=5)
        
        # Add hover effect
        self.add_modern_hover_effect(card)
        
        # Animate card
        AnimationHelper.fade_in(card, duration=300, delay=index * 50)
        
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=14)
        
        # Top row: Product name and urgency badge
        top_row = ctk.CTkFrame(inner, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 8))
        
        name_label = ctk.CTkLabel(
            top_row,
            text=pipe['name'],
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        name_label.pack(side="left", fill="x", expand=True)
        
        # Urgency indicator
        if pipe['stock_quantity'] == 0:
            urgency_text = "CRITICAL"
            urgency_color = ("red", "#ff4444")
        elif pipe['stock_quantity'] <= pipe['reorder_level'] * 0.5:
            urgency_text = "HIGH"
            urgency_color = ("orange", "#ff9800")
        else:
            urgency_text = "LOW"
            urgency_color = ("gray", "gray")
        
        urgency_badge = ctk.CTkLabel(
            top_row,
            text=urgency_text,
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=urgency_color,
            anchor="e"
        )
        urgency_badge.pack(side="right", padx=(10, 0))
        
        # Product details
        details_parts = []
        if pipe.get('type'):
            details_parts.append(pipe['type'])
        if pipe.get('material'):
            details_parts.append(pipe['material'])
        if pipe.get('diameter') and pipe.get('length'):
            details_parts.append(f"Ø{pipe['diameter']} x {pipe['length']}")
        
        if details_parts:
            details_label = ctk.CTkLabel(
                inner,
                text=" • ".join(details_parts),
                font=ctk.CTkFont(size=11),
                text_color="gray",
                anchor="w"
            )
            details_label.pack(fill="x", pady=(0, 8))
        
        # Stock metrics row
        metrics_frame = ctk.CTkFrame(inner, fg_color="transparent")
        metrics_frame.pack(fill="x")
        
        # Current stock
        stock_metric = ctk.CTkFrame(metrics_frame, fg_color="transparent")
        stock_metric.pack(side="left", padx=(0, 15))
        
        stock_label = ctk.CTkLabel(
            stock_metric,
            text="Current",
            font=ctk.CTkFont(size=9),
            text_color="gray"
        )
        stock_label.pack()
        
        stock_value = ctk.CTkLabel(
            stock_metric,
            text=str(pipe['stock_quantity']),
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("orange", "orange")
        )
        stock_value.pack()
        
        # Reorder level
        reorder_metric = ctk.CTkFrame(metrics_frame, fg_color="transparent")
        reorder_metric.pack(side="left", padx=(0, 15))
        
        reorder_label = ctk.CTkLabel(
            reorder_metric,
            text="Reorder",
            font=ctk.CTkFont(size=9),
            text_color="gray"
        )
        reorder_label.pack()
        
        reorder_value = ctk.CTkLabel(
            reorder_metric,
            text=str(pipe['reorder_level']),
            font=ctk.CTkFont(size=14, weight="bold")
        )
        reorder_value.pack()
        
        # Recommended order quantity
        if self.analytics:
            try:
                reorder_info = self.analytics.calculate_reorder_quantity(pipe['id'])
                recommended_qty = reorder_info['recommended_quantity']
                
                recommended_metric = ctk.CTkFrame(metrics_frame, fg_color="transparent")
                recommended_metric.pack(side="left")
                
                rec_label = ctk.CTkLabel(
                    recommended_metric,
                    text="Recommended",
                    font=ctk.CTkFont(size=9),
                    text_color="gray"
                )
                rec_label.pack()
                
                rec_value = ctk.CTkLabel(
                    recommended_metric,
                    text=str(recommended_qty),
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color=("green", "lightgreen")
                )
                rec_value.pack()
            except:
                pass
    
    def update_recent_activity(self, invoices):
        """Update recent activity panel"""
        # Clear existing
        for widget in self.activity_scroll.winfo_children():
            widget.destroy()
        
        if not invoices:
            # Empty state
            empty_state = ctk.CTkFrame(self.activity_scroll, fg_color="transparent")
            empty_state.pack(fill="both", expand=True, pady=50)
            
            empty_icon = ctk.CTkLabel(
                empty_state,
                text="📋",
                font=ctk.CTkFont(size=48)
            )
            empty_icon.pack(pady=(0, 10))
            
            empty_text = ctk.CTkLabel(
                empty_state,
                text="No Recent Transactions\nCreate your first invoice to get started",
                font=ctk.CTkFont(size=14),
                text_color="gray",
                justify="center"
            )
            empty_text.pack()
            return
        
        # Add invoice cards with animation
        for i, invoice in enumerate(invoices):
            self.create_invoice_card(invoice, i)
    
    def create_invoice_card(self, invoice, index=0):
        """Create a modern invoice card"""
        card = ctk.CTkFrame(
            self.activity_scroll,
            corner_radius=8,
            fg_color=("white", "gray20"),
            border_width=1,
            border_color=("gray85", "gray30")
        )
        card.pack(fill="x", pady=5)
        
        # Add hover effect
        self.add_modern_hover_effect(card)
        
        # Animate card
        AnimationHelper.fade_in(card, duration=300, delay=index * 40)
        
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=14)
        
        # Top row: Invoice number and status badge
        top_row = ctk.CTkFrame(inner, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 6))
        
        invoice_num = ctk.CTkLabel(
            top_row,
            text=invoice['invoice_number'],
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        invoice_num.pack(side="left")
        
        # Status badge with background
        status = invoice['payment_status']
        if status == 'Paid':
            status_bg = ("#d1fae5", "#064e3b")
            status_text_color = ("#10b981", "#6ee7b7")
        else:
            status_bg = ("#fef3c7", "#78350f")
            status_text_color = ("#f59e0b", "#fbbf24")
        
        status_frame = ctk.CTkFrame(
            top_row,
            fg_color=status_bg,
            corner_radius=6
        )
        status_frame.pack(side="right")
        
        status_label = ctk.CTkLabel(
            status_frame,
            text=status,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=status_text_color
        )
        status_label.pack(padx=10, pady=4)
        
        # Customer name with icon
        customer_row = ctk.CTkFrame(inner, fg_color="transparent")
        customer_row.pack(fill="x", pady=(0, 8))
        
        customer_icon = ctk.CTkLabel(
            customer_row,
            text="👤",
            font=ctk.CTkFont(size=12)
        )
        customer_icon.pack(side="left", padx=(0, 6))
        
        customer_label = ctk.CTkLabel(
            customer_row,
            text=invoice['customer_name'],
            font=ctk.CTkFont(size=12),
            text_color="gray",
            anchor="w"
        )
        customer_label.pack(side="left", fill="x", expand=True)
        
        # Separator line
        separator = ctk.CTkFrame(
            inner,
            height=1,
            fg_color=("gray85", "gray30")
        )
        separator.pack(fill="x", pady=(0, 8))
        
        # Bottom row: Amount and date
        bottom_row = ctk.CTkFrame(inner, fg_color="transparent")
        bottom_row.pack(fill="x")
        
        # Amount with icon
        amount_container = ctk.CTkFrame(bottom_row, fg_color="transparent")
        amount_container.pack(side="left")
        
        amount_icon = ctk.CTkLabel(
            amount_container,
            text="💰",
            font=ctk.CTkFont(size=14)
        )
        amount_icon.pack(side="left", padx=(0, 6))
        
        amount_label = ctk.CTkLabel(
            amount_container,
            text=f"{config.CURRENCY_SYMBOL}{invoice['total_amount']:,.2f}",
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w"
        )
        amount_label.pack(side="left")
        
        # Date with icon
        try:
            date_obj = datetime.fromisoformat(invoice['date'].replace('Z', '+00:00'))
            date_text = date_obj.strftime("%b %d, %Y")
            time_text = date_obj.strftime("%I:%M %p")
        except:
            date_text = "Recent"
            time_text = ""
        
        date_container = ctk.CTkFrame(bottom_row, fg_color="transparent")
        date_container.pack(side="right")
        
        date_icon = ctk.CTkLabel(
            date_container,
            text="📅",
            font=ctk.CTkFont(size=11)
        )
        date_icon.pack(side="left", padx=(0, 4))
        
        date_label = ctk.CTkLabel(
            date_container,
            text=f"{date_text}\n{time_text}" if time_text else date_text,
            font=ctk.CTkFont(size=10),
            text_color="gray",
            anchor="e",
            justify="right"
        )
        date_label.pack(side="left")
