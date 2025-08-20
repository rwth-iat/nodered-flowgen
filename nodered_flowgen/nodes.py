#!/usr/bin/env python3
"""
Node-RED node implementations for the Flow Generator SDK.

This module contains implementations of various Node-RED node types including:
- Communication nodes (MQTT, HTTP)
- Data manipulation nodes (Change, Function, JSON)
- Configuration nodes (MQTTBroker)
- Organization nodes (Group)
"""

import os
import json
from typing import Any, Dict, List, Union, Optional

from .base import Node, ConfigNode, NodeBase
from .exceptions import ValidationError, ConfigurationError
from .validation import validate_json_action


class MQTTBroker(ConfigNode):
    """
    Represents a MQTT broker configuration node.
    Loads default configuration from a JSON file and
    allows overwriting some of its elements via the constructor.
    """

    def __init__(self, name: str, broker: str, port: int = 1883, **kwargs: Any) -> None:
        """Initialize MQTT broker configuration.
        
        Args:
            name: Display name for the broker
            broker: Broker hostname or IP address
            port: Broker port number (default: 1883)
            **kwargs: Additional broker configuration options
        """
        # Load default configuration from the JSON file
        template_path = os.path.join(
            os.path.dirname(__file__), 'templates', 'mqtt_broker_defaults.json'
        )
        
        try:
            with open(template_path, "r") as f:
                defaults = json.load(f)
        except FileNotFoundError:
            raise ConfigurationError(f"MQTT broker template file not found: {template_path}")
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"Invalid JSON in MQTT broker template: {e}")

        # Overwrite the defaults with the user-supplied parameters
        defaults["name"] = name
        defaults["broker"] = broker
        defaults["port"] = port
        defaults.update(kwargs)

        # Initialize the configuration node with type "mqtt-broker" using merged properties
        super().__init__("mqtt-broker", **defaults)


class Group(NodeBase):
    """
    Represents a Node-RED group node.
    """

    def __init__(self, name: Optional[str] = None, **kwargs: Any) -> None:
        """Initialize a group node.
        
        Args:
            name: Display name for the group
            **kwargs: Additional group properties
        """
        init_params = {}
        if name is not None:
            init_params.update({"name": name, "style": {"label": True}})
        super().__init__("group", **init_params, nodes=[], **kwargs)

    def add_nodes(self, nodes: Union[Node, List[Node]]) -> None:
        """
        Add nodes to the group.
        
        Args:
            nodes: Node instance or list of Node instances to add
            
        Raises:
            ValidationError: If provided object is not a Node instance
        """
        if not isinstance(nodes, list):
            nodes = [nodes]
            
        for node in nodes:
            if isinstance(node, Node):
                self.properties["nodes"].append(node.id)
                # Update the node's properties to include the group ID
                # Assign the group id if not already set
                if "g" not in node.properties and isinstance(node, NodeBase) and not isinstance(node, ConfigNode):
                    node.properties["g"] = self.id
            else:
                raise ValueError("Only Node instances can be added to a group.")


class MQTTIn(Node):
    """
    Represents a Node-RED MQTT input node.
    """

    def __init__(self, topic: str, qos: str = "2", broker: str = "", **kwargs: Any) -> None:
        """Initialize MQTT input node.
        
        Args:
            topic: MQTT topic to subscribe to
            qos: Quality of Service level ("0", "1", or "2")
            broker: Broker configuration node ID
            **kwargs: Additional node properties
        """
        super().__init__("mqtt in", topic=topic, qos=qos, broker=broker, **kwargs)


class HTTPRequest(Node):
    """
    Represents an HTTP request node.
    """

    def __init__(self, method: str = "GET", url: str = "", **kwargs: Any) -> None:
        """Initialize HTTP request node.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            url: Target URL for the request
            **kwargs: Additional node properties
        """
        super().__init__("http request", method=method, url=url, **kwargs)


class Change(Node):
    """
    Represents a Node-RED change node.
    """

    def __init__(self, rules: Union[Dict[str, Any], List[Dict[str, Any]]], **kwargs: Any) -> None:
        """Initialize change node.
        
        Args:
            rules: Change rule or list of change rules
            **kwargs: Additional node properties
        """
        # rules is a list of dictionaries defining the change rules, check if it is, if not, make it a list
        if not isinstance(rules, list):
            rules = [rules]
        super().__init__("change", rules=rules, **kwargs)


class Function(Node):
    """
    Represents a Node-RED function node.
    """

    def __init__(self, func: str, **kwargs: Any) -> None:
        """Initialize function node.
        
        Args:
            func: JavaScript function code
            **kwargs: Additional node properties
        """
        super().__init__("function", func=func, **kwargs)


class Json(Node):
    """
    Represents a Node-RED JSON node.
    """

    def __init__(self, action: str = "", **kwargs: Any) -> None:
        """Initialize JSON node.
        
        Args:
            action: JSON processing action ("", "str", or "obj")
            **kwargs: Additional node properties
            
        Raises:
            ValidationError: If action is not valid
        """
        validate_json_action(action)
        super().__init__("json", action=action, **kwargs)