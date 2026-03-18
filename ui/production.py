"""
Production Management View for Ajantha plast & Sri Ambal Pipes
Tracks manufacturing production with quality control integration
"""
import customtkinter as ctk
from tkinter import messagebox
from database.db_manager import DatabaseManager
from datetime import datetime
import config

class ProductionView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        """Create production management widgets"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="ew")
        
        title = ctk.CTkLabel(
            header_frame,
            text="🏭 Production Management",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")
        
        # Main content - two columns
        # Left: Production form
        self.create_production_form()
        
        # Right: Production history
        self.create_production_history()
    
    def create_production_form(self):
        """Create production entry form with fixed actions"""
        form_frame = ctk.CTkFrame(self)
        form_frame.grid(row=1, column=0, padx=(20, 10), pady=(0, 20), sticky="nsew")
        
        # Internal layout for form_frame
        form_frame.grid_rowconfigure(1, weight=1) # Fields expand
        form_frame.grid_columnconfigure(0, weight=1)
        
        # 1. Title (Fixed at top)
        ctk.CTkLabel(
            form_frame,
            text="📝 New Production Entry",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(25, 10), sticky="w")
        
        # 2. Form fields (Scrollable area)
        self.fields_scroll = ctk.CTkScrollableFrame(form_frame, fg_color="transparent")
        self.fields_scroll.grid(row=1, column=0, padx=10, pady=0, sticky="nsew")
        
        # Pipe selection
        ctk.CTkLabel(self.fields_scroll, text="Pipe Type *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(10, 5))
        self.pipe_combo = ctk.CTkComboBox(self.fields_scroll, values=["Select pipe..."], height=38, state="readonly")
        self.pipe_combo.pack(fill="x", padx=10, pady=(0, 15))
        
        # Raw material used
        ctk.CTkLabel(self.fields_scroll, text="Raw Material Used (kg) *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(0, 5))
        self.raw_material_entry = ctk.CTkEntry(self.fields_scroll, placeholder_text="e.g., 1000", height=38)
        self.raw_material_entry.pack(fill="x", padx=10, pady=(0, 15))
        
        # Output quantity
        ctk.CTkLabel(self.fields_scroll, text="Output Quantity (units) *", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(0, 5))
        self.output_entry = ctk.CTkEntry(self.fields_scroll, placeholder_text="e.g., 920", height=38)
        self.output_entry.pack(fill="x", padx=10, pady=(0, 15))
        
        # Wastage
        ctk.CTkLabel(self.fields_scroll, text="Wastage (kg)", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(0, 5))
        self.wastage_entry = ctk.CTkEntry(self.fields_scroll, placeholder_text="e.g., 80", height=38)
        self.wastage_entry.pack(fill="x", padx=10, pady=(0, 15))
        
        # Operator name
        ctk.CTkLabel(self.fields_scroll, text="Operator Name", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(0, 5))
        self.operator_entry = ctk.CTkEntry(self.fields_scroll, placeholder_text="e.g., Suresh Patel", height=38)
        self.operator_entry.pack(fill="x", padx=10, pady=(0, 15))
        
        # Shift
        ctk.CTkLabel(self.fields_scroll, text="Shift", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(0, 5))
        self.shift_combo = ctk.CTkComboBox(self.fields_scroll, values=["Morning", "Afternoon", "Night"], height=38)
        self.shift_combo.pack(fill="x", padx=10, pady=(0, 15))
        self.shift_combo.set("Morning")
        
        # Notes
        ctk.CTkLabel(self.fields_scroll, text="Notes", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", padx=10, pady=(0, 5))
        self.notes_entry = ctk.CTkEntry(self.fields_scroll, placeholder_text="Optional notes...", height=38)
        self.notes_entry.pack(fill="x", padx=10, pady=(0, 20))
        
        # 3. Actions (Fixed at bottom)
        btn_frame = ctk.CTkFrame(form_frame, fg_color=("gray95", "gray20"), corner_radius=0)
        btn_frame.grid(row=2, column=0, sticky="ew")
        
        # Inner padding for buttons
        inner_btn_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        inner_btn_frame.pack(fill="x", padx=20, pady=20)
        
        clear_btn = ctk.CTkButton(
            inner_btn_frame,
            text="Clear Form",
            command=self.clear_form,
            fg_color="transparent",
            border_width=2,
            height=50,
            text_color=("gray20", "gray80"),
            font=ctk.CTkFont(size=13)
        )
        clear_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        save_btn = ctk.CTkButton(
            inner_btn_frame,
            text="✓ Record Batch",
            command=self.record_production,
            height=50,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#1f538d",
            hover_color="#14375e"
        )
        save_btn.pack(side="left", fill="x", expand=True)
    
    def create_production_history(self):
        """Create production history table"""
        history_frame = ctk.CTkFrame(self)
        history_frame.grid(row=1, column=1, padx=(10, 20), pady=(0, 20), sticky="nsew")
        history_frame.grid_rowconfigure(1, weight=1)
        history_frame.grid_columnconfigure(0, weight=1)
        
        # Title
        header = ctk.CTkFrame(history_frame, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        ctk.CTkLabel(
            header,
            text="📊 Production History",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="left")
        
        refresh_btn = ctk.CTkButton(
            header,
            text="🔄",
            command=self.load_data,
            width=40,
            height=35
        )
        refresh_btn.pack(side="right")
        
        # Scrollable history
        self.history_scroll = ctk.CTkScrollableFrame(history_frame)
        self.history_scroll.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.history_scroll.grid_columnconfigure(0, weight=1)
    
    def load_data(self):
        """Load pipes and production history"""
        try:
            with DatabaseManager() as db:
                # Load pipes for combo box
                pipes = db.get_all_pipes()
                self.pipes_data = pipes
                
                if pipes:
                    pipe_names = [f"{p['name']} - {p['type']}" for p in pipes]
                    self.pipe_combo.configure(values=pipe_names)
                    self.pipe_combo.set(pipe_names[0])
                else:
                    self.pipe_combo.configure(values=["No pipes available"])
                    self.pipe_combo.set("No pipes available")
                
                # Load production history
                production_logs = db.get_all_production_logs()
                self.display_production_history(production_logs)
        except Exception as e:
            print(f"Error loading production data: {e}")
            import traceback
            traceback.print_exc()
    
    def display_production_history(self, logs):
        """Display production history"""
        # Clear existing
        for widget in self.history_scroll.winfo_children():
            widget.destroy()
        
        if not logs:
            no_data = ctk.CTkLabel(
                self.history_scroll,
                text="No production records yet",
                font=ctk.CTkFont(size=13),
                text_color="gray"
            )
            no_data.pack(pady=40)
            return
        
        # Display each production log
        for log in logs[:20]:  # Show last 20
            card = ctk.CTkFrame(self.history_scroll, fg_color=("white", "gray20"))
            card.pack(fill="x", pady=5, padx=2)
            
            content = ctk.CTkFrame(card, fg_color="transparent")
            content.pack(fill="both", expand=True, padx=12, pady=10)
            
            # Production code
            ctk.CTkLabel(
                content,
                text=log['production_code'],
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=("blue", "lightblue")
            ).pack(anchor="w")
            
            # Pipe name
            ctk.CTkLabel(
                content,
                text=log['pipe_name'],
                font=ctk.CTkFont(size=11)
            ).pack(anchor="w", pady=(2, 0))
            
            # Details
            details = f"Output: {log['output_quantity']} units | Material: {log['raw_material_used']}kg"
            if log['wastage']:
                details += f" | Waste: {log['wastage']}kg"
            
            ctk.CTkLabel(
                content,
                text=details,
                font=ctk.CTkFont(size=10),
                text_color="gray"
            ).pack(anchor="w", pady=(2, 0))
            
            # Date
            date_str = log['date'][:16] if log['date'] else ""
            ctk.CTkLabel(
                content,
                text=f"📅 {date_str}",
                font=ctk.CTkFont(size=9),
                text_color="gray"
            ).pack(anchor="w", pady=(4, 0))
            
            # QC button
            qc_btn = ctk.CTkButton(
                content,
                text="Add Quality Check",
                command=lambda l=log: self.add_quality_check(l),
                height=32,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color="#28a745",
                hover_color="#218838"
            )
            qc_btn.pack(anchor="e", pady=(8, 0))
    
    def record_production(self):
        """Record new production"""
        # Check if pipes are available
        if not hasattr(self, 'pipes_data') or not self.pipes_data:
            messagebox.showerror("Error", "No pipes available. Please add pipes to inventory first.")
            return
        
        # Validate
        if self.pipe_combo.get() in ["Select pipe...", "No pipes available"]:
            messagebox.showerror("Error", "Please select a pipe type")
            return
        
        try:
            raw_material = float(self.raw_material_entry.get())
            output_qty = int(self.output_entry.get())
            wastage = float(self.wastage_entry.get() or 0)
            
            if raw_material <= 0 or output_qty <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for material and output")
            return
        
        # Get selected pipe ID
        selected_index = self.pipe_combo.cget("values").index(self.pipe_combo.get())
        pipe_id = self.pipes_data[selected_index]['id']
        
        # Record production
        with DatabaseManager() as db:
            production_id = db.add_production_log(
                pipe_id=pipe_id,
                raw_material_used=raw_material,
                output_quantity=output_qty,
                wastage=wastage,
                operator_name=self.operator_entry.get().strip(),
                shift=self.shift_combo.get(),
                notes=self.notes_entry.get().strip()
            )
            
            # Record scrap if wastage exists
            if wastage > 0:
                db.add_scrap_record(
                    scrap_generated=wastage,
                    scrap_source=f"Production {production_id}",
                    notes=f"Wastage from production batch"
                )
            
            messagebox.showinfo("Success", f"Production recorded successfully!\n\nProduction Batch: {production_id}\nInventory will be updated after Quality Check approval.")
            self.clear_form()
            self.load_data()
    
    def clear_form(self):
        """Clear all form fields"""
        self.raw_material_entry.delete(0, 'end')
        self.output_entry.delete(0, 'end')
        self.wastage_entry.delete(0, 'end')
        self.operator_entry.delete(0, 'end')
        self.notes_entry.delete(0, 'end')
        self.shift_combo.set("Morning")
    
    def add_quality_check(self, production_log):
        """Show quality check dialog"""
        dialog = QualityCheckDialog(self, production_log)
        self.wait_window(dialog)
        
        if dialog.result:
            with DatabaseManager() as db:
                db.add_quality_check(
                    production_id=production_log['id'],
                    **dialog.result
                )
                
                status = dialog.result['qc_status']
                if status == "Approved":
                    messagebox.showinfo("Success", f"Product Approved! ✅\n\nRecord saved and items have been placed in the inventory.")
                else:
                    messagebox.showinfo("Success", f"QC Record Saved ({status})\n\nInventory was NOT updated.")
                    
                self.load_data()
    
    def refresh(self):
        """Refresh view"""
        self.load_data()


class QualityCheckDialog(ctk.CTkToplevel):
    """Dialog for quality check"""
    def __init__(self, parent, production_log):
        super().__init__(parent)
        
        self.title("Quality Check")
        self.geometry("450x550")
        self.resizable(False, False)
        
        self.production_log = production_log
        self.result = None
        
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create QC widgets"""
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Production info
        info_frame = ctk.CTkFrame(main_frame, fg_color=("gray90", "gray20"))
        info_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            info_frame,
            text=f"Production: {self.production_log['production_code']}",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(padx=15, pady=(10, 5), anchor="w")
        
        ctk.CTkLabel(
            info_frame,
            text=f"Pipe: {self.production_log['pipe_name']}",
            font=ctk.CTkFont(size=12)
        ).pack(padx=15, pady=(0, 10), anchor="w")
        
        # Quality checks
        ctk.CTkLabel(main_frame, text="Quality Tests", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", pady=(0, 10))
        
        # Pressure test
        self.pressure_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(main_frame, text="✓ Pressure Test Passed", variable=self.pressure_var, font=ctk.CTkFont(size=13)).pack(anchor="w", pady=5)
        
        # Leakage test
        self.leakage_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(main_frame, text="✓ Leakage Test Passed", variable=self.leakage_var, font=ctk.CTkFont(size=13)).pack(anchor="w", pady=5)
        
        # Thickness check
        self.thickness_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(main_frame, text="✓ Thickness Check Passed", variable=self.thickness_var, font=ctk.CTkFont(size=13)).pack(anchor="w", pady=5)
        
        # QC Status (Hidden or simplified)
        self.status_var = ctk.StringVar(value="Approved")
        
        # Inspector
        ctk.CTkLabel(main_frame, text="Inspector Name", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(15, 5))
        self.inspector_entry = ctk.CTkEntry(main_frame, placeholder_text="e.g., Amit Sharma", height=35)
        self.inspector_entry.pack(fill="x", pady=(0, 15))
        
        # Remarks
        ctk.CTkLabel(main_frame, text="Remarks", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.remarks_entry = ctk.CTkEntry(main_frame, placeholder_text="Optional remarks...", height=35)
        self.remarks_entry.pack(fill="x", pady=(0, 15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(20, 0))
        
        self.inventory_btn = ctk.CTkButton(
            btn_frame, 
            text="✅ Place in Inventory", 
            command=self.place_in_inventory, 
            height=50,
            fg_color="#28a745",
            hover_color="#218838",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.inventory_btn.pack(fill="x", pady=(0, 15))
        
        secondary_btn_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        secondary_btn_frame.pack(fill="x")
        
        fail_btn = ctk.CTkButton(
            secondary_btn_frame, 
            text="❌ Record Failure", 
            command=self.record_failure, 
            height=45,
            fg_color="#dc3545",
            hover_color="#c82333",
            font=ctk.CTkFont(size=13)
        )
        fail_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        cancel_btn = ctk.CTkButton(
            secondary_btn_frame, 
            text="Cancel", 
            command=self.destroy, 
            fg_color="transparent", 
            border_width=2, 
            height=45,
            font=ctk.CTkFont(size=13)
        )
        cancel_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))
    
    def place_in_inventory(self):
        """Approve and place in inventory"""
        if not self.pressure_var.get() or not self.leakage_var.get() or not self.thickness_var.get():
            confirm = messagebox.askyesno(
                "Warning", 
                "One or more quality checks have failed. Are you sure you want to approve and place this in inventory anyway?"
            )
            if not confirm:
                return
        
        self.status_var.set("Approved")
        self.finalize()

    def record_failure(self):
        """Record product failure"""
        # Ask if rejected or needs rework
        status_choice = messagebox.askquestion(
            "Record Failure", 
            "Is this product 'Rejected' (permanently) or for 'Rework'?",
            icon='warning'
        )
        
        if status_choice == 'yes': # This isn't great with askquestion, let's use a better way if needed, but for now:
            # We'll just default to 'Rejected' if they record failure, or ask specifically.
            self.status_var.set("Rejected")
        else:
            self.status_var.set("Rework")
            
        self.finalize()
    
    def finalize(self):
        """Finalize and return result"""
        self.result = {
            'pressure_test': self.pressure_var.get(),
            'leakage_test': self.leakage_var.get(),
            'thickness_check': self.thickness_var.get(),
            'qc_status': self.status_var.get(),
            'inspector_name': self.inspector_entry.get().strip(),
            'remarks': self.remarks_entry.get().strip()
        }
        self.destroy()
