"""
Expense Management Module for Ajantha plast & Sri Ambal Pipes
Track company operational expenses with category-wise reporting
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
import config
from datetime import datetime, date


EXPENSE_CATEGORIES = [
    "Transport", "Salary", "Electricity", "Rent", "Maintenance",
    "Office Supplies", "Packaging", "Marketing", "Miscellaneous"
]


class ExpensesView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.current_year = datetime.now().year
        self.current_month = datetime.now().month
        self.all_expenses = []
        self.cat_summary = []
        self.monthly_totals = []
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(header, text="💸 Expense Management",
                     font=ctk.CTkFont(size=28, weight="bold")).grid(row=0, column=0, sticky="w")

        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(btn_frame, text="+ Add Expense",
                      command=self.add_expense_dialog,
                      height=40, font=ctk.CTkFont(size=14, weight="bold")
                      ).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🔄 Refresh",
                      command=self.load_data, height=40, width=100,
                      fg_color="transparent", border_width=2
                      ).pack(side="left", padx=5)

        # Main content
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=1, column=0, padx=20, pady=5, sticky="nsew")
        content.grid_columnconfigure(0, weight=2)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        # Left: expense list
        list_frame = ctk.CTkFrame(content)
        list_frame.grid(row=0, column=0, padx=(0, 5), sticky="nsew")
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(1, weight=1)

        # Filter row
        filter_row = ctk.CTkFrame(list_frame, fg_color="transparent")
        filter_row.grid(row=0, column=0, padx=10, pady=8, sticky="ew")
        filter_row.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(filter_row, text="Month Filter:",
                     font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, padx=(0, 8))

        months = ["All", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        self.month_combo = ctk.CTkComboBox(filter_row, values=months, width=100, height=32,
                                            command=self.on_filter_change)
        self.month_combo.grid(row=0, column=1, padx=5)
        self.month_combo.set(months[self.current_month])

        ctk.CTkLabel(filter_row, text="Category:",
                     font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=2, padx=(15, 8))
        self.cat_combo = ctk.CTkComboBox(filter_row, values=["All"] + EXPENSE_CATEGORIES,
                                          width=140, height=32, command=self.on_filter_change)
        self.cat_combo.grid(row=0, column=3, padx=5, sticky="w")
        self.cat_combo.set("All")

        # List
        self.list_scroll = ctk.CTkScrollableFrame(list_frame, fg_color="transparent")
        self.list_scroll.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        self.list_scroll.grid_columnconfigure(0, weight=1)

        # Right: summary panel
        summary_frame = ctk.CTkFrame(content)
        summary_frame.grid(row=0, column=1, padx=(5, 0), sticky="nsew")
        summary_frame.grid_columnconfigure(0, weight=1)
        self.create_summary_panel(summary_frame)

    def create_summary_panel(self, parent):
        ctk.CTkLabel(parent, text="📊 Expense Summary",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(padx=15, pady=10, anchor="w")

        # Total card
        total_card = ctk.CTkFrame(parent, fg_color=("#1f4788", "#1f4788"), corner_radius=10)
        total_card.pack(fill="x", padx=15, pady=(0, 10))
        ctk.CTkLabel(total_card, text="This Month Total",
                     font=ctk.CTkFont(size=13), text_color="white").pack(pady=(10, 2))
        self.total_label = ctk.CTkLabel(total_card, text="₹0.00",
                                         font=ctk.CTkFont(size=22, weight="bold"), text_color="#F1C40F")
        self.total_label.pack(pady=(0, 10))

        # Category breakdown
        ctk.CTkLabel(parent, text="By Category",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(padx=15, pady=(5, 5), anchor="w")

        self.cat_scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent", height=300)
        self.cat_scroll.pack(fill="x", padx=10, pady=(0, 10))
        self.cat_scroll.grid_columnconfigure(0, weight=1)

        # Monthly trend
        ctk.CTkLabel(parent, text="Monthly Trend",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(padx=15, pady=(5, 5), anchor="w")

        self.trend_scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent", height=200)
        self.trend_scroll.pack(fill="x", padx=10, pady=(0, 10))
        self.trend_scroll.grid_columnconfigure(0, weight=1)

    def load_data(self):
        try:
            with DatabaseManager() as db:
                self.all_expenses = db.get_all_expenses()
                month_total = db.get_total_expenses(self.current_year, self.current_month)
                self.cat_summary = db.get_expense_summary_by_category(self.current_year, self.current_month)
                self.monthly_totals = db.get_monthly_expense_totals(self.current_year)

            self.total_label.configure(text=f"{config.CURRENCY_SYMBOL}{month_total:,.2f}")
            self.on_filter_change(None)
            self.update_category_summary()
            self.update_monthly_trend()
        except Exception as e:
            print(f"Error loading expenses: {e}")

    def on_filter_change(self, value):
        months_map = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
                      "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
        month_text = self.month_combo.get()
        cat = self.cat_combo.get()

        filtered = self.all_expenses

        if month_text != "All" and month_text in months_map:
            m = months_map[month_text]
            month_str = f"{self.current_year}-{m:02d}"
            filtered = [e for e in filtered
                        if e.get('expense_date', '')[:7] == month_str]

        if cat != "All":
            filtered = [e for e in filtered if e.get('category') == cat]

        self.display_expenses(filtered)

    def display_expenses(self, expenses):
        for w in self.list_scroll.winfo_children():
            w.destroy()

        if not expenses:
            ctk.CTkLabel(self.list_scroll,
                         text="No expenses found.\nClick '+ Add Expense' to record one.",
                         font=ctk.CTkFont(size=14), text_color="gray"
                         ).pack(pady=60)
            return

        headers = ["Date", "Category", "Description", "Amount", "Actions"]
        col_widths = [100, 130, 200, 110, 100]
        header_row = ctk.CTkFrame(self.list_scroll, fg_color=("gray20", "gray20"), corner_radius=6)
        header_row.pack(fill="x", pady=(0, 3))
        for i, (h, w) in enumerate(zip(headers, col_widths)):
            ctk.CTkLabel(header_row, text=h, font=ctk.CTkFont(size=11, weight="bold"),
                         text_color="white", width=w, anchor="w"
                         ).grid(row=0, column=i, padx=8, pady=8, sticky="w")
            header_row.grid_columnconfigure(i, weight=1 if i == 2 else 0)

        cat_colors = {
            "Transport": "#3498DB", "Salary": "#9B59B6", "Electricity": "#F39C12",
            "Rent": "#E74C3C", "Maintenance": "#E67E22", "Office Supplies": "#27AE60",
            "Packaging": "#1ABC9C", "Marketing": "#2ECC71", "Miscellaneous": "#95A5A6"
        }

        total = 0
        for exp in expenses:
            row = ctk.CTkFrame(self.list_scroll, fg_color=("gray95", "gray17"), corner_radius=4)
            row.pack(fill="x", pady=2)

            date_str = exp.get('expense_date', 'N/A')
            cat = exp.get('category', '')
            cat_color = cat_colors.get(cat, "#888")

            vals = [date_str, "", exp.get('description', ''), f"{config.CURRENCY_SYMBOL}{exp['amount']:,.2f}"]
            for col_i, (val, w) in enumerate(zip(vals, col_widths)):
                if col_i == 1:  # category with color
                    ctk.CTkLabel(row, text=cat, font=ctk.CTkFont(size=11, weight="bold"),
                                 text_color=cat_color, width=w, anchor="w"
                                 ).grid(row=0, column=1, padx=8, pady=6, sticky="w")
                else:
                    ctk.CTkLabel(row, text=val, font=ctk.CTkFont(size=11),
                                 width=w, anchor="w"
                                 ).grid(row=0, column=col_i, padx=8, pady=6, sticky="w")
                row.grid_columnconfigure(col_i, weight=1 if col_i == 2 else 0)

            act = ctk.CTkFrame(row, fg_color="transparent")
            act.grid(row=0, column=4, padx=5, pady=4)
            ctk.CTkButton(act, text="Edit", width=45, height=26, font=ctk.CTkFont(size=11),
                          fg_color="transparent", border_width=1,
                          command=lambda e=exp: self.edit_expense(e)
                          ).pack(side="left", padx=2)
            ctk.CTkButton(act, text="Del", width=40, height=26, font=ctk.CTkFont(size=11),
                          fg_color="#E74C3C", hover_color="#C0392B",
                          command=lambda e=exp: self.delete_expense(e)
                          ).pack(side="left", padx=2)
            total += exp['amount']

        # Total footer
        footer = ctk.CTkFrame(self.list_scroll, fg_color=("gray88", "gray22"), corner_radius=6)
        footer.pack(fill="x", pady=(5, 0))
        ctk.CTkLabel(footer, text=f"Showing total: {config.CURRENCY_SYMBOL}{total:,.2f}",
                     font=ctk.CTkFont(size=13, weight="bold")).pack(side="right", padx=15, pady=8)

    def update_category_summary(self):
        for w in self.cat_scroll.winfo_children():
            w.destroy()

        cat_colors = {
            "Transport": "#3498DB", "Salary": "#9B59B6", "Electricity": "#F39C12",
            "Rent": "#E74C3C", "Maintenance": "#E67E22", "Office Supplies": "#27AE60",
            "Packaging": "#1ABC9C", "Marketing": "#2ECC71", "Miscellaneous": "#95A5A6"
        }

        for cat in self.cat_summary:
            row = ctk.CTkFrame(self.cat_scroll, fg_color=("gray90", "gray17"), corner_radius=4)
            row.pack(fill="x", pady=2)
            row.grid_columnconfigure(0, weight=1)
            color = cat_colors.get(cat['category'], "#888")
            ctk.CTkLabel(row, text=f"● {cat['category']}",
                         font=ctk.CTkFont(size=12), text_color=color, anchor="w"
                         ).grid(row=0, column=0, padx=8, pady=6, sticky="w")
            ctk.CTkLabel(row, text=f"{config.CURRENCY_SYMBOL}{cat['total_amount']:,.2f}",
                         font=ctk.CTkFont(size=12, weight="bold"), anchor="e"
                         ).grid(row=0, column=1, padx=8, pady=6, sticky="e")
            ctk.CTkLabel(row, text=f"({cat['count']} entries)",
                         font=ctk.CTkFont(size=10), text_color="gray", anchor="e"
                         ).grid(row=0, column=2, padx=5, pady=6, sticky="e")

    def update_monthly_trend(self):
        for w in self.trend_scroll.winfo_children():
            w.destroy()

        month_names = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
                       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        for m in self.monthly_totals:
            month_num = int(m['month'])
            row = ctk.CTkFrame(self.trend_scroll, fg_color=("gray90", "gray17"), corner_radius=4)
            row.pack(fill="x", pady=2)
            row.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(row, text=month_names[month_num],
                         font=ctk.CTkFont(size=12, weight="bold"), anchor="w"
                         ).grid(row=0, column=0, padx=8, pady=6, sticky="w")
            ctk.CTkLabel(row, text=f"{config.CURRENCY_SYMBOL}{m['total_amount']:,.2f}",
                         font=ctk.CTkFont(size=12), anchor="e"
                         ).grid(row=0, column=1, padx=8, pady=6, sticky="e")

    def add_expense_dialog(self):
        dlg = ExpenseDialog(self, title="Add Expense")
        self.wait_window(dlg)
        if dlg.result:
            try:
                with DatabaseManager() as db:
                    db.add_expense(**dlg.result)
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", f"Could not add expense: {e}")

    def edit_expense(self, expense):
        dlg = ExpenseDialog(self, title="Edit Expense", expense=expense)
        self.wait_window(dlg)
        if dlg.result:
            try:
                with DatabaseManager() as db:
                    db.update_expense(expense['id'], **dlg.result)
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", f"Could not update expense: {e}")

    def delete_expense(self, expense):
        confirm = messagebox.askyesno("Delete Expense",
                                       f"Delete expense: {expense.get('description', 'this expense')}?")
        if confirm:
            try:
                with DatabaseManager() as db:
                    db.delete_expense(expense['id'])
                self.load_data()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def refresh(self):
        self.load_data()


class ExpenseDialog(ctk.CTkToplevel):
    def __init__(self, parent, title="Expense", expense=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("420x380")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.result = None
        self.expense = expense
        self.create_widgets()
        if expense:
            self.populate_fields()

    def create_widgets(self):
        main = ctk.CTkFrame(self)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main, text="Category *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 4))
        self.cat_combo = ctk.CTkComboBox(main, values=EXPENSE_CATEGORIES, height=35)
        self.cat_combo.pack(fill="x", pady=(0, 12))
        self.cat_combo.set(EXPENSE_CATEGORIES[0])

        ctk.CTkLabel(main, text="Description", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 4))
        self.desc_entry = ctk.CTkEntry(main, height=35)
        self.desc_entry.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(main, text="Amount (₹) *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 4))
        self.amount_entry = ctk.CTkEntry(main, height=35, placeholder_text="Enter amount")
        self.amount_entry.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(main, text="Date *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 4))
        self.date_entry = ctk.CTkEntry(main, height=35, placeholder_text="YYYY-MM-DD")
        self.date_entry.pack(fill="x", pady=(0, 20))
        self.date_entry.insert(0, date.today().isoformat())

        btn_frame = ctk.CTkFrame(main, fg_color="transparent")
        btn_frame.pack(fill="x")
        ctk.CTkButton(btn_frame, text="Cancel", command=self.destroy,
                      fg_color="transparent", border_width=2, height=38
                      ).pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkButton(btn_frame, text="✅ Save", command=self.save,
                      height=38, font=ctk.CTkFont(size=13, weight="bold")
                      ).pack(side="right", fill="x", expand=True, padx=(5, 0))

    def populate_fields(self):
        self.cat_combo.set(self.expense.get('category', EXPENSE_CATEGORIES[0]))
        self.desc_entry.insert(0, self.expense.get('description', ''))
        self.amount_entry.insert(0, str(self.expense.get('amount', '')))
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, self.expense.get('expense_date', date.today().isoformat()))

    def save(self):
        category = self.cat_combo.get()
        amount_text = self.amount_entry.get().strip()
        expense_date = self.date_entry.get().strip()

        if not category or not amount_text:
            messagebox.showerror("Error", "Please fill all required fields.")
            return
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "Amount must be a positive number.")
            return

        self.result = {
            'category': category,
            'description': self.desc_entry.get().strip(),
            'amount': amount,
            'expense_date': expense_date if expense_date else date.today().isoformat()
        }
        self.destroy()
