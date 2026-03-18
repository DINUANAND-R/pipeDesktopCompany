"""
Alert System for Inventory Management

Manages low stock alerts, dead stock warnings, and other notifications.
"""
from datetime import datetime
from typing import List, Dict
from enum import Enum


class AlertLevel(Enum):
    """Alert severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class AlertType(Enum):
    """Types of alerts"""
    LOW_STOCK = "low_stock"
    OUT_OF_STOCK = "out_of_stock"
    DEAD_STOCK = "dead_stock"
    OVERSTOCK = "overstock"
    REORDER_NEEDED = "reorder_needed"
    SEASONAL_PEAK = "seasonal_peak"


class Alert:
    """Represents a single alert"""
    
    def __init__(self, alert_type: AlertType, level: AlertLevel, 
                 title: str, message: str, product_id: int = None,
                 action: str = None, data: Dict = None):
        self.alert_type = alert_type
        self.level = level
        self.title = title
        self.message = message
        self.product_id = product_id
        self.action = action
        self.data = data or {}
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert alert to dictionary"""
        return {
            'type': self.alert_type.value,
            'level': self.level.value,
            'title': self.title,
            'message': self.message,
            'product_id': self.product_id,
            'action': self.action,
            'data': self.data,
            'timestamp': self.timestamp.isoformat()
        }


class AlertSystem:
    """Centralized alert management system"""
    
    def __init__(self, db_manager, analytics_engine):
        """
        Initialize alert system
        
        Args:
            db_manager: Database manager instance
            analytics_engine: Analytics engine instance
        """
        self.db = db_manager
        self.analytics = analytics_engine
        self.alerts = []
    
    def generate_all_alerts(self) -> List[Alert]:
        """
        Generate all current alerts
        
        Returns:
            List of Alert objects
        """
        self.alerts = []
        
        # Check for low stock
        self._check_low_stock()
        
        # Check for dead stock
        self._check_dead_stock()
        
        # Check for reorder needs
        self._check_reorder_needs()
        
        # Check for overstock
        self._check_overstock()
        
        # Sort by severity
        severity_order = {
            AlertLevel.CRITICAL: 0,
            AlertLevel.HIGH: 1,
            AlertLevel.MEDIUM: 2,
            AlertLevel.LOW: 3,
            AlertLevel.INFO: 4
        }
        
        self.alerts.sort(key=lambda a: severity_order[a.level])
        
        return self.alerts
    
    def _check_low_stock(self):
        """Check for low stock items"""
        low_stock_items = self.db.get_low_stock_pipes()
        
        for item in low_stock_items:
            stock = item['stock_quantity']
            reorder = item['reorder_level']
            
            if stock == 0:
                # Out of stock - critical
                self.alerts.append(Alert(
                    alert_type=AlertType.OUT_OF_STOCK,
                    level=AlertLevel.CRITICAL,
                    title=f"OUT OF STOCK: {item['name']}",
                    message=f"This product is completely out of stock. Immediate action required!",
                    product_id=item['id'],
                    action="reorder_now",
                    data={'current_stock': 0, 'reorder_level': reorder}
                ))
            elif stock <= reorder * 0.5:
                # Very low stock - high priority
                self.alerts.append(Alert(
                    alert_type=AlertType.LOW_STOCK,
                    level=AlertLevel.HIGH,
                    title=f"VERY LOW: {item['name']}",
                    message=f"Stock critically low ({stock} units). Reorder level: {reorder}",
                    product_id=item['id'],
                    action="reorder_soon",
                    data={'current_stock': stock, 'reorder_level': reorder}
                ))
            else:
                # Low stock - medium priority
                self.alerts.append(Alert(
                    alert_type=AlertType.LOW_STOCK,
                    level=AlertLevel.MEDIUM,
                    title=f"Low Stock: {item['name']}",
                    message=f"Stock below reorder level ({stock}/{reorder} units)",
                    product_id=item['id'],
                    action="reorder",
                    data={'current_stock': stock, 'reorder_level': reorder}
                ))
    
    def _check_dead_stock(self):
        """Check for dead stock items"""
        classification = self.analytics.classify_inventory()
        dead_stock = classification.get('dead_stock', [])
        
        for item in dead_stock:
            if item['stock_quantity'] > 0:
                value = item['stock_quantity'] * item['unit_price']
                
                self.alerts.append(Alert(
                    alert_type=AlertType.DEAD_STOCK,
                    level=AlertLevel.LOW,
                    title=f"Dead Stock: {item['name']}",
                    message=f"No sales in {item['days_since_last_sale']} days. ₹{value:,.2f} tied up.",
                    product_id=item['id'],
                    action="consider_discount",
                    data={
                        'stock': item['stock_quantity'],
                        'value': value,
                        'days_since_sale': item['days_since_last_sale']
                    }
                ))
    
    def _check_reorder_needs(self):
        """Check which items need reordering based on demand forecast"""
        products = self.db.get_all_pipes()
        
        for product in products:
            reorder_info = self.analytics.calculate_reorder_quantity(product['id'])
            
            if reorder_info.get('urgency') == 'critical':
                self.alerts.append(Alert(
                    alert_type=AlertType.REORDER_NEEDED,
                    level=AlertLevel.CRITICAL,
                    title=f"URGENT REORDER: {product['name']}",
                    message=f"Stock will run out soon. Order {reorder_info['recommended_quantity']} units.",
                    product_id=product['id'],
                    action="reorder_now",
                    data=reorder_info
                ))
            elif reorder_info.get('urgency') == 'high':
                self.alerts.append(Alert(
                    alert_type=AlertType.REORDER_NEEDED,
                    level=AlertLevel.HIGH,
                    title=f"Reorder Soon: {product['name']}",
                    message=f"Recommended order: {reorder_info['recommended_quantity']} units",
                    product_id=product['id'],
                    action="reorder_soon",
                    data=reorder_info
                ))
    
    def _check_overstock(self):
        """Check for overstocked items"""
        products = self.db.get_all_pipes()
        
        for product in products:
            stock = product['stock_quantity']
            reorder = product['reorder_level']
            
            # If stock is more than 5x reorder level
            if stock > reorder * 5 and reorder > 0:
                value = stock * product['unit_price']
                
                self.alerts.append(Alert(
                    alert_type=AlertType.OVERSTOCK,
                    level=AlertLevel.INFO,
                    title=f"Overstock: {product['name']}",
                    message=f"Stock ({stock}) is {stock//reorder}x reorder level. ₹{value:,.2f} tied up.",
                    product_id=product['id'],
                    action="review_stock",
                    data={'stock': stock, 'reorder_level': reorder, 'value': value}
                ))
    
    def get_critical_alerts(self) -> List[Alert]:
        """Get only critical alerts"""
        return [a for a in self.alerts if a.level == AlertLevel.CRITICAL]
    
    def get_alerts_by_type(self, alert_type: AlertType) -> List[Alert]:
        """Get alerts of a specific type"""
        return [a for a in self.alerts if a.alert_type == alert_type]
    
    def get_alert_summary(self) -> Dict:
        """Get summary of all alerts"""
        summary = {
            'total': len(self.alerts),
            'critical': len([a for a in self.alerts if a.level == AlertLevel.CRITICAL]),
            'high': len([a for a in self.alerts if a.level == AlertLevel.HIGH]),
            'medium': len([a for a in self.alerts if a.level == AlertLevel.MEDIUM]),
            'low': len([a for a in self.alerts if a.level == AlertLevel.LOW]),
            'by_type': {}
        }
        
        for alert_type in AlertType:
            count = len([a for a in self.alerts if a.alert_type == alert_type])
            if count > 0:
                summary['by_type'][alert_type.value] = count
        
        return summary
