"""
Input validation utilities for Pipe Inventory & Billing System
"""
import re
from typing import Tuple


def validate_phone(phone: str) -> Tuple[bool, str]:
    """
    Validate phone number
    Returns: (is_valid, error_message)
    """
    if not phone:
        return False, "Phone number is required"
    
    # Remove spaces and dashes
    cleaned = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    
    # Check if it contains only digits and +
    if not re.match(r'^[\d+]+$', cleaned):
        return False, "Phone number can only contain digits, +, -, ( )"
    
    # Check length (10-15 digits)
    digits_only = cleaned.replace("+", "")
    if len(digits_only) < 10 or len(digits_only) > 15:
        return False, "Phone number must be 10-15 digits"
    
    return True, ""


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email address
    Returns: (is_valid, error_message)
    """
    if not email:
        return True, ""  # Email is optional
    
    # Basic email regex
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Invalid email format"
    
    return True, ""


def validate_positive_number(value: str, field_name: str = "Value") -> Tuple[bool, str, float]:
    """
    Validate positive number (for prices, quantities, etc.)
    Returns: (is_valid, error_message, parsed_value)
    """
    if not value:
        return False, f"{field_name} is required", 0.0
    
    try:
        num = float(value)
        if num <= 0:
            return False, f"{field_name} must be greater than 0", 0.0
        return True, "", num
    except ValueError:
        return False, f"{field_name} must be a valid number", 0.0


def validate_non_negative_number(value: str, field_name: str = "Value") -> Tuple[bool, str, float]:
    """
    Validate non-negative number (for stock quantities, etc.)
    Returns: (is_valid, error_message, parsed_value)
    """
    if not value:
        return False, f"{field_name} is required", 0.0
    
    try:
        num = float(value)
        if num < 0:
            return False, f"{field_name} cannot be negative", 0.0
        return True, "", num
    except ValueError:
        return False, f"{field_name} must be a valid number", 0.0


def validate_integer(value: str, field_name: str = "Value") -> Tuple[bool, str, int]:
    """
    Validate integer value
    Returns: (is_valid, error_message, parsed_value)
    """
    if not value:
        return False, f"{field_name} is required", 0
    
    try:
        num = int(value)
        if num < 0:
            return False, f"{field_name} cannot be negative", 0
        return True, "", num
    except ValueError:
        return False, f"{field_name} must be a valid integer", 0


def validate_required_text(text: str, field_name: str = "Field") -> Tuple[bool, str]:
    """
    Validate required text field
    Returns: (is_valid, error_message)
    """
    if not text or not text.strip():
        return False, f"{field_name} is required"
    
    if len(text.strip()) < 2:
        return False, f"{field_name} must be at least 2 characters"
    
    return True, ""


def validate_pipe_data(name: str, type_: str, diameter: str, length: str, 
                       material: str, unit_price: str, stock_quantity: str, 
                       reorder_level: str) -> Tuple[bool, str, dict]:
    """
    Validate all pipe data fields
    Returns: (is_valid, error_message, validated_data_dict)
    """
    validated_data = {}
    
    # Validate name
    is_valid, error = validate_required_text(name, "Pipe name")
    if not is_valid:
        return False, error, {}
    validated_data['name'] = name.strip()
    
    # Validate type
    is_valid, error = validate_required_text(type_, "Pipe type")
    if not is_valid:
        return False, error, {}
    validated_data['type_'] = type_.strip()
    
    # Validate material
    is_valid, error = validate_required_text(material, "Material")
    if not is_valid:
        return False, error, {}
    validated_data['material'] = material.strip()
    
    # Validate diameter
    is_valid, error, value = validate_positive_number(diameter, "Diameter")
    if not is_valid:
        return False, error, {}
    validated_data['diameter'] = value
    
    # Validate length
    is_valid, error, value = validate_positive_number(length, "Length")
    if not is_valid:
        return False, error, {}
    validated_data['length'] = value
    
    # Validate unit price
    is_valid, error, value = validate_positive_number(unit_price, "Unit price")
    if not is_valid:
        return False, error, {}
    validated_data['unit_price'] = value
    
    # Validate stock quantity
    is_valid, error, value = validate_integer(stock_quantity, "Stock quantity")
    if not is_valid:
        return False, error, {}
    validated_data['stock_quantity'] = value
    
    # Validate reorder level
    is_valid, error, value = validate_integer(reorder_level, "Reorder level")
    if not is_valid:
        return False, error, {}
    validated_data['reorder_level'] = value
    
    return True, "", validated_data


def validate_customer_data(name: str, phone: str, email: str = "", 
                          address: str = "") -> Tuple[bool, str, dict]:
    """
    Validate customer data
    Returns: (is_valid, error_message, validated_data_dict)
    """
    validated_data = {}
    
    # Validate name
    is_valid, error = validate_required_text(name, "Customer name")
    if not is_valid:
        return False, error, {}
    validated_data['name'] = name.strip()
    
    # Validate phone
    is_valid, error = validate_phone(phone)
    if not is_valid:
        return False, error, {}
    validated_data['phone'] = phone.strip()
    
    # Validate email (optional)
    is_valid, error = validate_email(email)
    if not is_valid:
        return False, error, {}
    validated_data['email'] = email.strip() if email else ""
    
    # Address is optional
    validated_data['address'] = address.strip() if address else ""
    
    return True, "", validated_data
