"""
Analytics Engine for Intelligent Inventory Management

Provides demand forecasting, stock analysis, and predictive insights.
"""
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
import statistics


class AnalyticsEngine:
    """Core analytics engine for inventory intelligence"""
    
    def __init__(self, db_manager):
        """
        Initialize analytics engine
        
        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager
    
    # ==================== DEMAND FORECASTING ====================
    
    def forecast_demand(self, product_id: int, forecast_days: int = 30) -> Dict:
        """
        Forecast demand for a product using moving average
        
        Args:
            product_id: Product ID
            forecast_days: Number of days to forecast (default 30)
            
        Returns:
            Dictionary with forecast data
        """
        # Get historical sales data (last 90 days)
        history_days = 90
        sales_data = self._get_product_sales_history(product_id, history_days)
        
        if not sales_data:
            return {
                'forecast_quantity': 0,
                'avg_daily_sales': 0,
                'confidence': 'low',
                'trend': 'insufficient_data',
                'recommended_stock': 0,
                'data_points': 0
            }
        
        # Calculate moving averages
        daily_sales = self._calculate_daily_sales(sales_data)
        
        if len(daily_sales) < 7:
            avg_daily = statistics.mean(daily_sales) if daily_sales else 0
            trend = 'stable'
        else:
            # 7-day and 30-day moving averages
            recent_avg = statistics.mean(daily_sales[-7:])
            overall_avg = statistics.mean(daily_sales)
            
            avg_daily = recent_avg
            
            # Determine trend
            if recent_avg > overall_avg * 1.2:
                trend = 'increasing'
            elif recent_avg < overall_avg * 0.8:
                trend = 'decreasing'
            else:
                trend = 'stable'
        
        # Forecast
        forecast_quantity = int(avg_daily * forecast_days)
        
        # Add safety stock (20% buffer)
        recommended_stock = int(forecast_quantity * 1.2)
        
        # Confidence based on data availability
        if len(daily_sales) >= 30:
            confidence = 'high'
        elif len(daily_sales) >= 14:
            confidence = 'medium'
        else:
            confidence = 'low'
        
        return {
            'forecast_quantity': forecast_quantity,
            'avg_daily_sales': round(avg_daily, 2),
            'confidence': confidence,
            'trend': trend,
            'recommended_stock': recommended_stock,
            'data_points': len(daily_sales)
        }
    
    def _get_product_sales_history(self, product_id: int, days: int) -> List[Dict]:
        """Get sales history for a product"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Query invoice items for this product
        query = """
            SELECT ii.quantity, i.date
            FROM invoice_items ii
            JOIN invoices i ON ii.invoice_id = i.id
            WHERE ii.pipe_id = ? AND i.date >= ?
            ORDER BY i.date
        """
        
        cursor = self.db.connection.execute(query, (product_id, cutoff_date.isoformat()))
        rows = cursor.fetchall()
        
        return [{'quantity': row[0], 'date': row[1]} for row in rows]
    
    def _calculate_daily_sales(self, sales_data: List[Dict]) -> List[float]:
        """Calculate daily sales from transaction data"""
        if not sales_data:
            return []
        
        # Group by date
        daily_totals = defaultdict(float)
        for sale in sales_data:
            date_str = sale['date'].split('T')[0]  # Get date part only
            daily_totals[date_str] += sale['quantity']
        
        return list(daily_totals.values())
    
    # ==================== STOCK CLASSIFICATION ====================
    
    def classify_inventory(self) -> Dict[str, List[Dict]]:
        """
        Classify all products as fast-moving, slow-moving, or dead stock
        
        Returns:
            Dictionary with classifications
        """
        products = self.db.get_all_pipes()
        
        fast_moving = []
        slow_moving = []
        dead_stock = []
        
        for product in products:
            classification = self._classify_product(product['id'])
            
            product_info = {
                **product,
                'velocity': classification['velocity'],
                'days_since_last_sale': classification['days_since_last_sale']
            }
            
            if classification['category'] == 'fast_moving':
                fast_moving.append(product_info)
            elif classification['category'] == 'slow_moving':
                slow_moving.append(product_info)
            else:
                dead_stock.append(product_info)
        
        return {
            'fast_moving': fast_moving,
            'slow_moving': slow_moving,
            'dead_stock': dead_stock
        }
    
    def _classify_product(self, product_id: int) -> Dict:
        """Classify a single product"""
        # Get sales in last 90 days
        sales_data = self._get_product_sales_history(product_id, 90)
        
        if not sales_data:
            return {
                'category': 'dead_stock',
                'velocity': 0,
                'days_since_last_sale': 90
            }
        
        # Calculate velocity (units per day)
        total_quantity = sum(sale['quantity'] for sale in sales_data)
        velocity = total_quantity / 90
        
        # Days since last sale
        last_sale_date = datetime.fromisoformat(sales_data[-1]['date'].replace('Z', '+00:00'))
        days_since_last_sale = (datetime.now() - last_sale_date.replace(tzinfo=None)).days
        
        # Classification thresholds
        if velocity >= 1.0 and days_since_last_sale <= 7:
            category = 'fast_moving'
        elif velocity >= 0.1 and days_since_last_sale <= 30:
            category = 'slow_moving'
        else:
            category = 'dead_stock'
        
        return {
            'category': category,
            'velocity': round(velocity, 2),
            'days_since_last_sale': days_since_last_sale
        }
    
    # ==================== AUTO REORDER CALCULATION ====================
    
    def calculate_reorder_quantity(self, product_id: int) -> Dict:
        """
        Calculate optimal reorder quantity using EOQ and demand forecast
        
        Args:
            product_id: Product ID
            
        Returns:
            Dictionary with reorder recommendations
        """
        product = self.db.get_pipe_by_id(product_id)
        if not product:
            return {'error': 'Product not found'}
        
        # Get demand forecast
        forecast = self.forecast_demand(product_id, 30)
        
        current_stock = product['stock_quantity']
        reorder_level = product['reorder_level']
        monthly_demand = forecast['forecast_quantity']
        
        # Calculate lead time demand (assume 7 days lead time)
        lead_time_demand = int(forecast['avg_daily_sales'] * 7)
        
        # Safety stock (2 weeks of average demand)
        safety_stock = int(forecast['avg_daily_sales'] * 14)
        
        # Optimal order quantity (simple EOQ approximation)
        # Order enough for 1-2 months based on velocity
        if forecast['trend'] == 'increasing':
            order_quantity = int(monthly_demand * 2)  # 2 months
        elif forecast['trend'] == 'decreasing':
            order_quantity = int(monthly_demand * 1)  # 1 month
        else:
            order_quantity = int(monthly_demand * 1.5)  # 1.5 months
        
        # Ensure minimum order quantity
        order_quantity = max(order_quantity, reorder_level)
        
        # Determine urgency
        if current_stock <= reorder_level:
            urgency = 'critical'
        elif current_stock <= lead_time_demand + safety_stock:
            urgency = 'high'
        elif current_stock <= monthly_demand:
            urgency = 'medium'
        else:
            urgency = 'low'
        
        return {
            'current_stock': current_stock,
            'reorder_level': reorder_level,
            'recommended_quantity': order_quantity,
            'safety_stock': safety_stock,
            'lead_time_demand': lead_time_demand,
            'monthly_demand': monthly_demand,
            'urgency': urgency,
            'trend': forecast['trend']
        }
    
    # ==================== SEASONAL ANALYSIS ====================
    
    def analyze_seasonal_patterns(self, product_id: int) -> Dict:
        """
        Analyze seasonal patterns in product sales
        
        Args:
            product_id: Product ID
            
        Returns:
            Dictionary with seasonal insights
        """
        # Get 12 months of data
        sales_data = self._get_product_sales_history(product_id, 365)
        
        if len(sales_data) < 30:
            return {
                'has_pattern': False,
                'message': 'Insufficient data for seasonal analysis',
                'peak_months': [],
                'low_months': []
            }
        
        # Group by month
        monthly_sales = defaultdict(float)
        for sale in sales_data:
            date_obj = datetime.fromisoformat(sale['date'].replace('Z', '+00:00'))
            month = date_obj.month
            monthly_sales[month] += sale['quantity']
        
        if len(monthly_sales) < 3:
            return {
                'has_pattern': False,
                'message': 'Need data from multiple months',
                'peak_months': [],
                'low_months': []
            }
        
        # Calculate average
        avg_monthly = statistics.mean(monthly_sales.values())
        
        # Identify peaks and lows
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        peak_months = []
        low_months = []
        
        for month, sales in monthly_sales.items():
            if sales > avg_monthly * 1.3:
                peak_months.append(month_names[month - 1])
            elif sales < avg_monthly * 0.7:
                low_months.append(month_names[month - 1])
        
        # Determine if there's a seasonal pattern
        has_pattern = len(peak_months) > 0 or len(low_months) > 0
        
        # Seasonal recommendation
        current_month = datetime.now().month
        current_month_name = month_names[current_month - 1]
        
        if current_month_name in peak_months:
            recommendation = "Peak season - consider increasing stock"
        elif current_month_name in low_months:
            recommendation = "Low season - maintain minimal stock"
        else:
            recommendation = "Normal season - maintain regular stock levels"
        
        return {
            'has_pattern': has_pattern,
            'peak_months': peak_months,
            'low_months': low_months,
            'current_month': current_month_name,
            'recommendation': recommendation,
            'monthly_data': dict(monthly_sales)
        }
    
    # ==================== INVENTORY HEALTH ====================
    
    def get_inventory_health_score(self) -> Dict:
        """
        Calculate overall inventory health metrics
        
        Returns:
            Dictionary with health scores and insights
        """
        products = self.db.get_all_pipes()
        
        if not products:
            return {
                'overall_score': 0,
                'total_products': 0,
                'insights': []
            }
        
        total_products = len(products)
        low_stock_count = 0
        dead_stock_count = 0
        overstock_count = 0
        healthy_count = 0
        
        total_value = 0
        dead_stock_value = 0
        
        for product in products:
            stock = product['stock_quantity']
            reorder = product['reorder_level']
            value = stock * product['unit_price']
            total_value += value
            
            # Get classification
            classification = self._classify_product(product['id'])
            
            if stock <= reorder:
                low_stock_count += 1
            elif classification['category'] == 'dead_stock':
                dead_stock_count += 1
                dead_stock_value += value
            elif stock > reorder * 5:  # More than 5x reorder level
                overstock_count += 1
            else:
                healthy_count += 1
        
        # Calculate score (0-100)
        score = (healthy_count / total_products) * 100
        
        # Penalties
        score -= (low_stock_count / total_products) * 20
        score -= (dead_stock_count / total_products) * 30
        score -= (overstock_count / total_products) * 10
        
        score = max(0, min(100, score))  # Clamp between 0-100
        
        # Generate insights
        insights = []
        
        if low_stock_count > 0:
            insights.append(f"⚠️ {low_stock_count} products need reordering")
        
        if dead_stock_count > 0:
            insights.append(f"💀 {dead_stock_count} products are dead stock (₹{dead_stock_value:,.2f} tied up)")
        
        if overstock_count > 0:
            insights.append(f"📦 {overstock_count} products may be overstocked")
        
        if healthy_count > total_products * 0.7:
            insights.append(f"✅ {healthy_count} products have healthy stock levels")
        
        return {
            'overall_score': round(score, 1),
            'total_products': total_products,
            'low_stock': low_stock_count,
            'dead_stock': dead_stock_count,
            'overstock': overstock_count,
            'healthy': healthy_count,
            'total_value': total_value,
            'dead_stock_value': dead_stock_value,
            'insights': insights
        }
    
    def get_inventory_health(self) -> Dict:
        """Alias for get_inventory_health_score for UI convenience"""
        return self.get_inventory_health_score()
    
    # ==================== SALES ANALYTICS ====================
    
    def get_sales_trends(self, days: int = 30) -> Dict:
        """
        Get sales trends for the specified period
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with trend data
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        
        query = """
            SELECT 
                DATE(date) as sale_date,
                SUM(total_amount) as revenue,
                SUM(gst_amount) as gst,
                COUNT(*) as invoice_count
            FROM invoices
            WHERE date >= ?
            GROUP BY DATE(date)
            ORDER BY sale_date
        """
        
        cursor = self.db.connection.execute(query, (cutoff_date.isoformat(),))
        rows = cursor.fetchall()
        
        dates = []
        revenues = []
        gst_amounts = []
        invoice_counts = []
        
        for row in rows:
            dates.append(row[0])
            revenues.append(row[1])
            gst_amounts.append(row[2])
            invoice_counts.append(row[3])
        
        total_revenue = sum(revenues)
        total_gst = sum(gst_amounts)
        total_invoices = sum(invoice_counts)
        avg_daily_revenue = total_revenue / days if days > 0 else 0
        
        return {
            'dates': dates,
            'revenues': revenues,
            'gst_amounts': gst_amounts,
            'invoice_counts': invoice_counts,
            'total_revenue': total_revenue,
            'total_gst': total_gst,
            'total_invoices': total_invoices,
            'avg_daily_revenue': avg_daily_revenue
        }
    
    def get_top_products(self, limit: int = 10, days: int = 30) -> List[Dict]:
        """
        Get top selling products
        
        Args:
            limit: Number of products to return
            days: Period to analyze
            
        Returns:
            List of top products with sales data
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        
        query = """
            SELECT 
                p.id,
                p.name,
                p.category,
                p.brand,
                SUM(ii.quantity) as total_quantity,
                SUM(ii.quantity * ii.unit_price) as total_revenue,
                COUNT(DISTINCT ii.invoice_id) as order_count
            FROM invoice_items ii
            JOIN pipes p ON ii.pipe_id = p.id
            JOIN invoices i ON ii.invoice_id = i.id
            WHERE i.date >= ?
            GROUP BY p.id
            ORDER BY total_revenue DESC
            LIMIT ?
        """
        
        cursor = self.db.connection.execute(query, (cutoff_date.isoformat(), limit))
        rows = cursor.fetchall()
        
        top_products = []
        for row in rows:
            top_products.append({
                'id': row[0],
                'name': row[1],
                'category': row[2] or 'Pipes',
                'brand': row[3] or 'N/A',
                'quantity_sold': row[4],
                'revenue': row[5],
                'order_count': row[6]
            })
        
        return top_products
    
    def get_category_performance(self) -> List[Dict]:
        """Get sales performance by category"""
        query = """
            SELECT 
                COALESCE(p.category, 'Pipes') as category,
                COUNT(DISTINCT p.id) as product_count,
                SUM(ii.quantity) as total_quantity,
                SUM(ii.quantity * ii.unit_price) as total_revenue
            FROM invoice_items ii
            JOIN pipes p ON ii.pipe_id = p.id
            GROUP BY category
            ORDER BY total_revenue DESC
        """
        
        cursor = self.db.connection.execute(query)
        rows = cursor.fetchall()
        
        categories = []
        for row in rows:
            categories.append({
                'category': row[0],
                'product_count': row[1],
                'quantity_sold': row[2],
                'revenue': row[3]
            })
        
        return categories
    
    def get_brand_performance(self) -> List[Dict]:
        """Get sales performance by brand"""
        query = """
            SELECT 
                COALESCE(p.brand, 'Unknown') as brand,
                COUNT(DISTINCT p.id) as product_count,
                SUM(ii.quantity) as total_quantity,
                SUM(ii.quantity * ii.unit_price) as total_revenue
            FROM invoice_items ii
            JOIN pipes p ON ii.pipe_id = p.id
            GROUP BY brand
            ORDER BY total_revenue DESC
        """
        
        cursor = self.db.connection.execute(query)
        rows = cursor.fetchall()
        
        brands = []
        for row in rows:
            brands.append({
                'brand': row[0],
                'product_count': row[1],
                'quantity_sold': row[2],
                'revenue': row[3]
            })
        
        return brands
