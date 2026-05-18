"""
NodeRED Flow Generator Library

A Python library for programmatically generating Node-RED flows with clean object-oriented
abstractions and automatic grid layout management.

Usage:
    >>> from nodered_flowgen import Flow, MQTTBroker, MQTTIn
    >>> flow = Flow("My Flow")
    >>> broker = MQTTBroker("Test Broker", "localhost")
    >>> mqtt_in = MQTTIn("sensor/data", broker=broker.id)
    >>> flow.add_node(broker)
    >>> flow.add_node(mqtt_in)
    >>> flow_json = flow.generate_json()
"""

from .base import NodeBase, Node, ConfigNode
from .nodes import MQTTBroker, MQTTIn, HTTPRequest, Change, Function, Json, Group, Inject, OpcUaEndpoint, OpcUaItem, OpcUaClient
from .flow import Flow, Subflow
from .exceptions import (
    NodeRedFlowGenError,
    ValidationError,
    ConnectionError,
    ConfigurationError,
    LayoutError
)

__version__ = "1.0.0"
__all__ = [
    # Base classes
    'NodeBase',
    'Node', 
    'ConfigNode',
    
    # Node types
    'MQTTBroker',
    'MQTTIn',
    'HTTPRequest',
    'Change',
    'Function',
    'Json',
    'Group',
    'Inject',
    'OpcUaEndpoint',
    'OpcUaItem',
    'OpcUaClient',
    
    # Flow management
    'Flow',
    'Subflow',
    
    # Exceptions
    'NodeRedFlowGenError',
    'ValidationError',
    'ConnectionError',
    'ConfigurationError',
    'LayoutError'
]