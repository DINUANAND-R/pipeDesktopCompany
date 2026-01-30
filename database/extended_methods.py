"""
Extended database methods for product categories and brands
Add these methods to DatabaseManager class in db_manager.py
"""

def get_pipes_by_category(self, category: str):
    """Get all products by category"""
    self.cursor.execute("""
        SELECT * FROM pipes 
        WHERE category = ?
        ORDER BY name
    """, (category,))
    return [dict(row) for row in self.cursor.fetchall()]

def get_pipes_by_brand(self, brand: str):
    """Get all products by brand"""
    self.cursor.execute("""
        SELECT * FROM pipes 
        WHERE brand = ?
        ORDER BY name
    """, (brand,))
    return [dict(row) for row in self.cursor.fetchall()]

def get_all_categories(self):
    """Get list of all categories in use"""
    self.cursor.execute("""
        SELECT DISTINCT category FROM pipes 
        WHERE category IS NOT NULL AND category != ''
        ORDER BY category
    """)
    return [row['category'] for row in self.cursor.fetchall()]

def get_all_brands_in_use(self):
    """Get list of all brands currently in inventory"""
    self.cursor.execute("""
        SELECT DISTINCT brand FROM pipes 
        WHERE brand IS NOT NULL AND brand != ''
        ORDER BY brand
    """)
    return [row['brand'] for row in self.cursor.fetchall()]

def search_pipes_advanced(self, search_term: str = "", category: str = "", brand: str = ""):
    """Advanced search with category and brand filters"""
    query = "SELECT * FROM pipes WHERE 1=1"
    params = []
    
    if search_term:
        query += " AND (name LIKE ? OR type LIKE ? OR material LIKE ? OR description LIKE ?)"
        search_pattern = f"%{search_term}%"
        params.extend([search_pattern, search_pattern, search_pattern, search_pattern])
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    if brand:
        query += " AND brand = ?"
        params.append(brand)
    
    query += " ORDER BY name"
    
    self.cursor.execute(query, params)
    return [dict(row) for row in self.cursor.fetchall()]
