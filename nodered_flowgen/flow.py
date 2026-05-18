#!/usr/bin/env python3
"""
Flow and Subflow management for NodeRED Flow Generator Library.

This module contains the main Flow class and Subflow class for building
Node-RED flows with automatic grid layout and node management.
"""

import json
import uuid
from typing import Any, Dict, List, Optional, Union

from .base import Node, NodeBase
from .exceptions import ValidationError, ConnectionError, LayoutError
from .validation import validate_node_instance, validate_column_index


class Flow:
    """
    Main class for building a Node-RED flow.
    It automatically creates a 'tab' node and lets you add other nodes and define
    connections between them.

    In addition, it maintains a grid layout:
    - The x positions for each column are provided as a list when the flow is created.
    - Offsets (for x and y) and vertical spacing are configurable.
    - When adding a node, an optional 'column' index can be provided; if so, the node's
      "x" and "y" properties are set automatically to the next free position in that column.
    """

    default_name: str = "Flow"
    instance_counter: int = 0

    def __init__(
        self,
        name: Optional[str] = None,
        count_number: Optional[int] = None,
        columns: Optional[List[int]] = None,
        x_offset: int = 0,
        y_offset: int = 140,
        vertical_spacing: int = 80
    ) -> None:
        """Initialize a new Flow.
        
        Args:
            name: Human-readable name for the flow
            count_number: Override automatic instance numbering
            columns: List of x-coordinates for grid columns
            x_offset: Horizontal offset for all nodes
            y_offset: Vertical offset for first row
            vertical_spacing: Space between rows in pixels
        """
        # Create the tab node that represents the flow
        cls = type(self)

        # Count the number of instances of this class
        # ensure the class has its own counter attribute
        if not hasattr(cls, 'instance_counter'):
            cls.instance_counter = 0

        if count_number is not None:
            # user-supplied override
            self.instance_number = count_number
            # bump the class counter if needed
            if count_number >= cls.instance_counter:
                cls.instance_counter = count_number + 1
        else:
            # auto-assign the next number
            cls.instance_counter += 1
            self.instance_number = cls.instance_counter

        instance_name = f"{cls.default_name} {self.instance_number}"
        if name is None:
            name = instance_name
        elif name == "":
            name = instance_name

        self.base_data: Dict[str, Any] = {"id": str(uuid.uuid4().hex[:16])}

        if type(self) is Flow:
                self.base_data_update = {
                    "type": "tab",
                    "label": name,
                    "disabled": False,
                    "info": "",
                    "env": []
                }
        elif type(self) is Subflow:
            self.base_data_update["name"] = name

        self.base_data.update(self.base_data_update)
        self.nodes: List[Dict[str, Any]] = [self.base_data]
        self.node_lookup: Dict[str, NodeBase] = {}

        # Grid layout settings:
        # A list of x positions for each column.
        self.columns = columns if columns is not None else [210, 850]
        self.x_offset = x_offset
        self.y_offset = y_offset
        self.vertical_spacing = vertical_spacing
        # Dictionary to keep track of the last y position in each column.
        # Keys are column indices, values are the last used y coordinate.
        self.last_positions: Dict[int, int] = {}

    def add_node(self, node: NodeBase, column: Optional[int] = None) -> str:
        """
        Add a node (instance of Node or its subclass) to the flow.
        If 'column' is provided, the node's "x" and "y" properties are set to the next free
        position in that column based on the grid settings.
        Also, if the node does not have a 'z' property, it is automatically assigned the flow's tab id.
        
        Args:
            node: Node instance to add to the flow
            column: Grid column index for positioning (optional)
            
        Returns:
            The unique ID of the added node
            
        Raises:
            ValidationError: If node is not a Node instance
            LayoutError: If column index is out of range
        """
        validate_node_instance(node, "node")

        # Assign the flow id if not already set
        if "z" not in node.properties and node.type not in ["mqtt-broker", "OpcUa-Endpoint"]:
            node.properties["z"] = self.base_data["id"]

        # If a column is specified, compute and set the x and y coordinates
        if column is not None:
            validate_column_index(column, len(self.columns))
            
            # Set x position from the column vector plus offset
            node.properties["x"] = self.columns[column] + self.x_offset
            # Determine y position: if no node exists yet in this column, start with y_offset
            if column in self.last_positions:
                y = self.last_positions[column] + self.vertical_spacing
            else:
                y = self.y_offset
            node.properties["y"] = y
            # Update the last y position for this column
            self.last_positions[column] = y

        node_dict = node.to_dict()
        self.nodes.append(node_dict)
        self.node_lookup[node.id] = node
        return node.id

    def add_ghost_node(self, column: int) -> None:
        """Add a ghost node for layout spacing (placeholder method)."""
        pass

    def add_subflow(self, subflow: 'Subflow') -> str:
        """
        Add a subflow to the flow. This is a special case where the subflow
        is added as a node in the flow.
        
        Args:
            subflow: Subflow instance to add
            
        Returns:
            The unique ID of the added subflow
            
        Raises:
            ValidationError: If provided object is not a Subflow instance
        """
        if not isinstance(subflow, Subflow):
            raise ValueError("Only Subflow instances can be added.")
        self.nodes.extend(subflow.nodes)
        return str(subflow.base_data["id"])

    def get_node(self, node_id: str) -> NodeBase:
        """
        Retrieve a node by its ID.
        
        Args:
            node_id: Unique identifier of the node
            
        Returns:
            The node instance
            
        Raises:
            ValidationError: If node with given ID is not found
        """
        if node_id in self.node_lookup:
            return self.node_lookup[node_id]
        else:
            raise ValueError(f"Node with ID {node_id} not found.")

    def connect_nodes(self, source_node: Node, target_node: Node, output_index: int = 0) -> None:
        """
        Connect the source node to the target node.
        This updates the source node's wires both in its object and in the flow list.
        
        Args:
            source_node: Source node to connect from
            target_node: Target node to connect to
            output_index: Output index on the source node
            
        Raises:
            ConnectionError: If either node is not found in the flow
        """
        if source_node.id not in self.node_lookup or target_node.id not in self.node_lookup:
            raise ValueError("Both nodes must be added to the flow before connecting.")
            
        source_node.add_wire(target_node, output_index)
        # Update the corresponding node dictionary in the nodes list
        for node in self.nodes:
            if node["id"] == source_node.id:
                node["wires"] = source_node.wires
                break

    def remove_node(self, node_id: str) -> None:
        """
        Remove a node from the flow by its ID.
        
        Args:
            node_id: Unique identifier of the node to remove
            
        Raises:
            ValidationError: If node with given ID is not found
        """
        if node_id in self.node_lookup:
            # Remove the node from the nodes list
            self.nodes = [n for n in self.nodes if n["id"] != node_id]
            # Remove the node from the lookup dictionary
            del self.node_lookup[node_id]
            # Also remove any wires connected to this node
            for n in self.nodes:
                if "wires" in n and isinstance(n["wires"], list):
                    n["wires"] = [w for w in n["wires"] if w != node_id]
        else:
            raise ValueError(f"Node with ID {node_id} not found.")

    def generate_json(self) -> str:
        """
        Generate and return the JSON representation of the flow.
        
        Returns:
            JSON string representation of the flow
        """
        return json.dumps(self.nodes, indent=4)


class Subflow(Flow):
    """
    Represents a Node-RED subflow that can be added to flows or other subflows.
    It behaves similar to a Flow but creates a subflow node that can be referenced
    by other flows using the get_instance() method.
    """

    default_name: str = "Subflow"
    instance_counter: int = 0

    def __init__(
        self,
        name: Optional[str] = None,
        count_number: Optional[int] = None,
        columns: Optional[List[int]] = None,
        x_offset: int = 0,
        y_offset: int = 140,
        vertical_spacing: int = 80
    ) -> None:
        """Initialize a new Subflow.
        
        Args:
            name: Human-readable name for the subflow
            count_number: Override automatic instance numbering
            columns: List of x-coordinates for grid columns
            x_offset: Horizontal offset for all nodes
            y_offset: Vertical offset for first row
            vertical_spacing: Space between rows in pixels
        """
        # Create the subflow node instead of a tab node
        # Set this BEFORE calling super() so the parent constructor can use it
        self.base_data_update = {
            "type": "subflow",
            "info": "",
            "category": "",
            "in": [],
            "out": [],
            "env": [],
            "meta": {},
            "color": "#DDAA99"
        }
        super().__init__(name=name, count_number=count_number, columns=columns,
                         x_offset=x_offset, y_offset=y_offset, vertical_spacing=vertical_spacing)

    def add_node(self, node: NodeBase, column: Optional[int] = None) -> str:
        """
        Add a node to the subflow. In subflows, nodes must have a "z" property
        that references the subflow ID rather than a tab ID.
        
        Args:
            node: Node instance to add to the subflow
            column: Grid column index for positioning (optional)
            
        Returns:
            The unique ID of the added node
        """
        # Assign the subflow id if not already set
        if "z" not in node.properties:
            node.properties["z"] = self.base_data["id"]

        # Continue with the standard node addition logic
        return super().add_node(node, column)

    def get_instance(self) -> Node:
        """
        Returns a SubflowInstance node that can be added to flows or other subflows.
        This is the node that references this subflow and can be used in a flow.
        
        Returns:
            Node instance representing this subflow
        """
        instance = Node("subflow:" + self.base_data["id"])
        return instance

    def connect_to_input(self, target_nodes: Union[Node, List[Node]]) -> None:
        """
        Connect the subflow input node to one or more target nodes.
        This is useful for defining the starting point of the subflow's internal logic.

        Args:
            target_nodes: A Node instance or a list of Node instances
            
        Raises:
            ValidationError: If target node is not found in the subflow
        """
        # Convert single node to a list for consistent handling
        if not isinstance(target_nodes, list):
            target_nodes = [target_nodes]

        for target_node in target_nodes:
            if target_node.id not in self.node_lookup:
                raise ValueError("Target node must be added to the subflow before connecting.")
            # Create the input node if it doesn't exist, only one can be created
            if len(self.base_data["in"]) == 0:
                # Create input node
                self.base_data["in"].append({"x": self.x_offset, "y": self.y_offset, "wires": []})
            # Connect subflow input to the target node
            self.base_data["in"][0]["wires"].append({"id": target_node.id})

        # Update the tab node in the nodes list
        for idx, node in enumerate(self.nodes):
            if node["id"] == self.base_data["id"]:
                self.nodes[idx] = self.base_data
                break

    def connect_to_output(self, source_node: Node, output_index: int = 0, output_interface_number: int = 1) -> None:
        """
        Connect the source node to the subflow output node.
        This is useful for defining the end point of the subflow's internal logic.

        Args:
            source_node: A Node instance
            output_index: The index of the output wire to connect to
            output_interface_number: The interface number for the output
            
        Raises:
            ValidationError: If source node is not found in the subflow
        """
        if source_node.id not in self.node_lookup:
            raise ValueError("Source node must be added to the subflow before connecting.")
        # Create the output node if it doesn't exist, create so many as needed
        while len(self.base_data["out"]) < output_interface_number:
            # TODO: solve default x position
            self.base_data["out"].append({
                "x": self.x_offset + 1000,
                "y": self.y_offset + (len(self.base_data["out"]) * self.vertical_spacing),
                "wires": []
            })
        # Connect the source node to the subflow output
        self.base_data["out"][output_interface_number-1]["wires"].append({
            "id": source_node.id,
            "port": output_index
        })

        # Update the tab node in the nodes list
        for idx, node in enumerate(self.nodes):
            if node["id"] == self.base_data["id"]:
                self.nodes[idx] = self.base_data
                break