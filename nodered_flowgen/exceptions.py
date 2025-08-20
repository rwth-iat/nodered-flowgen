#!/usr/bin/env python3
"""
Custom exceptions for NodeRED Flow Generator SDK.

This module defines the exception hierarchy for handling various error conditions
that can occur during flow generation and manipulation.
"""


class NodeRedFlowGenError(Exception):
    """Base exception for all nodered-flowgen errors."""
    pass


class ValidationError(NodeRedFlowGenError):
    """Raised when input validation fails."""
    pass


class ConnectionError(NodeRedFlowGenError):
    """Raised when node connection operations fail."""
    pass


class ConfigurationError(NodeRedFlowGenError):
    """Raised when configuration is invalid or missing."""
    pass


class LayoutError(NodeRedFlowGenError):
    """Raised when grid layout operations fail."""
    pass