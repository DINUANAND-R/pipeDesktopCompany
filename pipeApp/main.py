"""
Main Entry Point for Pipe Inventory & Billing System
"""
import customtkinter as ctk
from database.db_manager import DatabaseManager
from ui.main_window import MainWindow
import config


def initialize_application():
    """Initialize the application"""
    print("Initializing Pipe Inventory & Billing System...")
    
    # Initialize database
    print("Setting up database...")
    db = DatabaseManager()
    db.initialize_database()
    print("Database initialized successfully!")
    
    # Set appearance mode and theme
    ctk.set_appearance_mode(config.THEME_MODE)
    ctk.set_default_color_theme(config.COLOR_THEME)
    
    print(f"Starting {config.APP_NAME} v{config.APP_VERSION}...")
    
    # Create and run main window
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    try:
        initialize_application()
    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
