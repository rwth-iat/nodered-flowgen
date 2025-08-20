#!/usr/bin/env python3
"""
Input validation utilities for NodeRED Flow Generator SDK.

This module provides validation functions for various node parameters and user inputs
to ensure data integrity and prevent common errors.
"""

from typing import Any
from .exceptions import ValidationError
from .base import Node, NodeBase


def validate_node_instance(obj: Any, name: str = "object") -> None:
    """Validate that an object is a Node or ConfigNode instance.
    
    Args:
        obj: Object to validate
        name: Name of the object for error messages
        
    Raises:
        ValidationError: If object is not a Node or ConfigNode instance
    """
    if not isinstance(obj, NodeBase):
        raise ValidationError(f"{name} must be a Node or ConfigNode instance, got {type(obj)}")


def validate_non_negative_int(value: Any, name: str = "value") -> None:
    """Validate that a value is a non-negative integer.
    
    Args:
        value: Value to validate
        name: Name of the value for error messages
        
    Raises:
        ValidationError: If value is not a non-negative integer
    """
    if not isinstance(value, int) or value < 0:
        raise ValidationError(f"{name} must be a non-negative integer, got {value}")


def validate_column_index(column: int, max_columns: int) -> None:
    """Validate that a column index is within valid range.
    
    Args:
        column: Column index to validate
        max_columns: Maximum number of columns available
        
    Raises:
        ValueError: If column index is out of range (maintains backward compatibility)
    """
    if column < 0 or column >= max_columns:
        raise ValueError(f"Column index out of range. Available columns: 0 to {max_columns - 1}.")


def validate_json_action(action: str) -> None:
    """Validate JSON node action parameter.
    
    Args:
        action: Action string to validate
        
    Raises:
        ValueError: If action is not valid (maintains backward compatibility)
    """
    valid_actions = ["", "str", "obj"]
    if action not in valid_actions:
        raise ValueError(f"Invalid action for JSON node. Must be '', 'str', or 'obj'.")