#!/usr/bin/env python3
"""
Base classes for NodeRED Flow Generator Library.

This module contains the foundational classes that all Node-RED objects inherit from:
- NodeBase: Abstract base class for all objects
- Node: Base class for all flow nodes with wire management
- ConfigNode: Base class for configuration nodes
"""

import uuid
from abc import ABC
from typing import Any, Dict, List, Optional


class NodeBase(ABC):
    """
    Base class for all objects.
    Each object has a unique id and a type.
    """

    def __init__(self, node_type: str, **kwargs: Any) -> None:
        """Initialize a NodeBase with type and properties.
        
        Args:
            node_type: The type identifier for this node
            **kwargs: Additional properties for the node
        """
        self.id: str = kwargs.get("id", str(uuid.uuid4().hex[:16]))
        self.type: str = node_type
        self.properties: Dict[str, Any] = kwargs
        self.internal_properties: Dict[str, Any] = {}

    def to_dict(self) -> Dict[str, Any]:
        """
        Return a dictionary representation of the node,
        including its id, type, properties, and wires (if any).
        
        Returns:
            Dictionary representation of the node
        """
        node_dict = {"id": self.id, "type": self.type}
        # Include all other properties except id and type
        for key, value in self.properties.items():
            if key not in ["id", "type"]:
                node_dict[key] = value
        return node_dict


class Node(NodeBase):
    """
    Base class for all nodes.
    Each node has a unique id, a type, properties (as a dict) and wires.
    Wires are represented as a list of lists, where each sublist represents one output.
    """

    def __init__(self, node_type: str, **kwargs: Any) -> None:
        """Initialize a Node with type, properties, and empty wires.
        
        Args:
            node_type: The type identifier for this node
            **kwargs: Additional properties for the node
        """
        super().__init__(node_type, **kwargs)
        self.wires: List[List[str]] = []

    def add_wire(self, target_node: 'Node', output_index: int = 0) -> None:
        """
        Connect this node to a target node on a given output.
        The wires property is a list of lists (to support multiple outputs).
        
        Args:
            target_node: The target node to connect to
            output_index: Which output of this node to connect from (default: 0)
        """
        while len(self.wires) <= output_index:
            self.wires.append([])
        self.wires[output_index].append(target_node.id)

    def to_dict(self) -> Dict[str, Any]:
        """
        Return a dictionary representation of the node,
        including its id, type, properties, and wires (if any).
        
        Returns:
            Dictionary representation of the node with wires
        """
        node_dict = super().to_dict()
        if self.wires:
            node_dict["wires"] = self.wires
        return node_dict


class ConfigNode(NodeBase):
    """
    A node used for configuration (e.g. servers, brokers).
    Inherits from NodeBase (not Node) as config nodes don't have wires.
    """

    def __init__(self, node_type: str, **kwargs: Any) -> None:
        """Initialize a ConfigNode with type and properties.
        
        Args:
            node_type: The type identifier for this configuration node
            **kwargs: Additional properties for the node
        """
        super().__init__(node_type, **kwargs)