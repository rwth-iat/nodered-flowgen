#!/usr/bin/env python3
"""
Test suite for Subflow class
"""
import unittest
import json
import sys
import os

# Add the parent directory to sys.path to import nodered_flowgen
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nodered_flowgen import Subflow, Node, HTTPRequest, Function, Flow


class TestSubflow(unittest.TestCase):
    """Test cases for Subflow class"""
    
    def test_subflow_initialization_default(self):
        """Test Subflow initialization with default parameters"""
        Subflow.instance_counter = 0  # Reset counter for consistent test
        subflow = Subflow()
        self.assertEqual(subflow.base_data["type"], "subflow")
        self.assertEqual(subflow.base_data["name"], "Subflow 1")
        self.assertEqual(subflow.base_data["info"], "")
        self.assertEqual(subflow.base_data["category"], "")
        self.assertEqual(subflow.base_data["in"], [])
        self.assertEqual(subflow.base_data["out"], [])
        self.assertEqual(subflow.base_data["env"], [])
        self.assertEqual(subflow.base_data["meta"], {})
        self.assertEqual(subflow.base_data["color"], "#DDAA99")
        self.assertIsInstance(subflow.base_data["id"], str)
    
    def test_subflow_initialization_custom_name(self):
        """Test Subflow initialization with custom name"""
        subflow = Subflow(name="Custom Subflow")
        self.assertEqual(subflow.base_data["name"], "Custom Subflow")
    
    def test_subflow_instance_counter(self):
        """Test Subflow instance counter functionality"""
        Subflow.instance_counter = 0  # Reset counter
        subflow1 = Subflow()
        subflow2 = Subflow()
        
        self.assertEqual(subflow1.base_data["name"], "Subflow 1")
        self.assertEqual(subflow2.base_data["name"], "Subflow 2")
        self.assertEqual(subflow1.instance_number, 1)
        self.assertEqual(subflow2.instance_number, 2)
    
    def test_subflow_inherits_flow_functionality(self):
        """Test that Subflow inherits Flow grid functionality"""
        columns = [100, 300, 500]
        subflow = Subflow(
            name="Test Subflow",
            columns=columns,
            x_offset=50,
            y_offset=100,
            vertical_spacing=60
        )
        self.assertEqual(subflow.columns, columns)
        self.assertEqual(subflow.x_offset, 50)
        self.assertEqual(subflow.y_offset, 100)
        self.assertEqual(subflow.vertical_spacing, 60)


class TestSubflowNodeManagement(unittest.TestCase):
    """Test cases for Subflow node management"""
    
    def setUp(self):
        """Set up test subflow"""
        self.subflow = Subflow("Test Subflow", columns=[100, 300, 500])
    
    def test_add_node_assigns_subflow_z(self):
        """Test adding node to subflow assigns subflow ID as z property"""
        node = Node("test-node", name="Test Node")
        self.subflow.add_node(node)
        
        self.assertEqual(node.properties["z"], self.subflow.base_data["id"])
        self.assertIn(node.id, self.subflow.node_lookup)
    
    def test_add_node_respects_existing_z(self):
        """Test adding node with existing z property preserves it"""
        node = Node("test-node", z="existing-z-id")
        self.subflow.add_node(node)
        
        self.assertEqual(node.properties["z"], "existing-z-id")
    
    def test_add_node_with_column_positioning(self):
        """Test adding node with column positioning in subflow"""
        node = Node("test-node")
        self.subflow.add_node(node, column=1)
        
        self.assertEqual(node.properties["x"], 300)  # columns[1] + x_offset(0)
        self.assertEqual(node.properties["y"], 140)  # y_offset
        self.assertEqual(node.properties["z"], self.subflow.base_data["id"])


class TestSubflowInstance(unittest.TestCase):
    """Test cases for Subflow instance creation"""
    
    def test_get_instance_creates_node(self):
        """Test get_instance creates a node with correct type"""
        subflow = Subflow("Test Subflow")
        instance = subflow.get_instance()
        
        self.assertIsInstance(instance, Node)
        self.assertEqual(instance.type, f"subflow:{subflow.base_data['id']}")
        self.assertIsInstance(instance.id, str)
    
    def test_get_instance_multiple_calls(self):
        """Test multiple calls to get_instance create different instances"""
        subflow = Subflow("Test Subflow")
        instance1 = subflow.get_instance()
        instance2 = subflow.get_instance()
        
        self.assertNotEqual(instance1.id, instance2.id)
        self.assertEqual(instance1.type, instance2.type)


class TestSubflowInputOutput(unittest.TestCase):
    """Test cases for Subflow input/output connections"""
    
    def setUp(self):
        """Set up test subflow with nodes"""
        self.subflow = Subflow("Test Subflow", x_offset=100, y_offset=200, vertical_spacing=80)
        self.node1 = Node("node1")
        self.node2 = Node("node2")
        self.subflow.add_node(self.node1)
        self.subflow.add_node(self.node2)
    
    def test_connect_to_input_single_node(self):
        """Test connecting subflow input to single node"""
        self.subflow.connect_to_input(self.node1)
        
        self.assertEqual(len(self.subflow.base_data["in"]), 1)
        input_node = self.subflow.base_data["in"][0]
        self.assertEqual(input_node["x"], 100)  # x_offset
        self.assertEqual(input_node["y"], 200)  # y_offset
        self.assertEqual(input_node["wires"], [{"id": self.node1.id}])
    
    def test_connect_to_input_multiple_nodes(self):
        """Test connecting subflow input to multiple nodes"""
        self.subflow.connect_to_input([self.node1, self.node2])
        
        self.assertEqual(len(self.subflow.base_data["in"]), 1)
        input_node = self.subflow.base_data["in"][0]
        expected_wires = [{"id": self.node1.id}, {"id": self.node2.id}]
        self.assertEqual(input_node["wires"], expected_wires)
    
    def test_connect_to_input_only_creates_one_input(self):
        """Test that multiple calls to connect_to_input only create one input"""
        self.subflow.connect_to_input(self.node1)
        self.subflow.connect_to_input(self.node2)
        
        self.assertEqual(len(self.subflow.base_data["in"]), 1)
        input_node = self.subflow.base_data["in"][0]
        expected_wires = [{"id": self.node1.id}, {"id": self.node2.id}]
        self.assertEqual(input_node["wires"], expected_wires)
    
    def test_connect_to_input_node_not_in_subflow_raises_error(self):
        """Test connecting to input with node not in subflow raises error"""
        external_node = Node("external")
        
        with self.assertRaises(ValueError) as context:
            self.subflow.connect_to_input(external_node)
        self.assertIn("Target node must be added to the subflow before connecting", str(context.exception))
    
    def test_connect_to_output_single_node(self):
        """Test connecting node to subflow output"""
        self.subflow.connect_to_output(self.node1)
        
        self.assertEqual(len(self.subflow.base_data["out"]), 1)
        output_node = self.subflow.base_data["out"][0]
        self.assertEqual(output_node["x"], 1100)  # x_offset + 1000
        self.assertEqual(output_node["y"], 200)   # y_offset
        self.assertEqual(output_node["wires"], [{"id": self.node1.id, "port": 0}])
    
    def test_connect_to_output_specific_port(self):
        """Test connecting node to subflow output with specific port"""
        self.subflow.connect_to_output(self.node1, output_index=1)
        
        output_node = self.subflow.base_data["out"][0]
        self.assertEqual(output_node["wires"], [{"id": self.node1.id, "port": 1}])
    
    def test_connect_to_output_multiple_outputs(self):
        """Test connecting to multiple output interfaces"""
        self.subflow.connect_to_output(self.node1, output_interface_number=1)
        self.subflow.connect_to_output(self.node2, output_interface_number=2)
        
        self.assertEqual(len(self.subflow.base_data["out"]), 2)
        
        output1 = self.subflow.base_data["out"][0]
        output2 = self.subflow.base_data["out"][1]
        
        self.assertEqual(output1["y"], 200)      # y_offset
        self.assertEqual(output2["y"], 280)      # y_offset + vertical_spacing
        
        self.assertEqual(output1["wires"], [{"id": self.node1.id, "port": 0}])
        self.assertEqual(output2["wires"], [{"id": self.node2.id, "port": 0}])
    
    def test_connect_to_output_node_not_in_subflow_raises_error(self):
        """Test connecting to output with node not in subflow raises error"""
        external_node = Node("external")
        
        with self.assertRaises(ValueError) as context:
            self.subflow.connect_to_output(external_node)
        self.assertIn("Source node must be added to the subflow before connecting", str(context.exception))
    
    def test_input_output_updates_nodes_list(self):
        """Test that input/output connections update the nodes list"""
        self.subflow.connect_to_input(self.node1)
        self.subflow.connect_to_output(self.node2)
        
        # Find the subflow base_data in nodes list
        subflow_node = next(n for n in self.subflow.nodes if n["id"] == self.subflow.base_data["id"])
        
        self.assertEqual(len(subflow_node["in"]), 1)
        self.assertEqual(len(subflow_node["out"]), 1)
        self.assertEqual(subflow_node["in"][0]["wires"], [{"id": self.node1.id}])
        self.assertEqual(subflow_node["out"][0]["wires"], [{"id": self.node2.id, "port": 0}])


class TestSubflowIntegration(unittest.TestCase):
    """Test cases for Subflow integration with Flow"""
    
    def test_subflow_in_flow(self):
        """Test adding subflow to a flow"""
        flow = Flow("Main Flow")
        subflow = Subflow("Test Subflow")
        
        # Add a node to the subflow
        http_req = HTTPRequest(method="GET", url="http://example.com")
        subflow.add_node(http_req)
        subflow.connect_to_input(http_req)
        
        # Add subflow to flow
        subflow_id = flow.add_subflow(subflow)
        self.assertEqual(subflow_id, subflow.base_data["id"])
        
        # Check that subflow nodes are added to flow
        self.assertGreater(len(flow.nodes), 1)  # More than just the tab
        
        # Get subflow instance and add to flow
        instance = subflow.get_instance()
        flow.add_node(instance, column=0)
        
        # Verify the instance has correct properties
        self.assertEqual(instance.type, f"subflow:{subflow.base_data['id']}")
        self.assertEqual(instance.properties["z"], flow.base_data["id"])
    
    def test_complex_subflow_example(self):
        """Test complex subflow similar to the example in original code"""
        subflow = Subflow("Complex Subflow", columns=[10, 390, 520], x_offset=100, y_offset=140)
        
        # Create HTTP request node
        http_req = HTTPRequest(
            name="get",
            method="GET",
            url="http://example.com/api"
        )
        subflow.add_node(http_req, column=1)
        
        # Create function node
        function_node = Function(
            func="msg.payload = msg.payload.toUpperCase(); return msg;",
            name="Transform"
        )
        subflow.add_node(function_node, column=2)
        
        # Connect nodes
        subflow.connect_nodes(http_req, function_node)
        
        # Set up input/output
        subflow.connect_to_input(http_req)
        subflow.connect_to_output(function_node)
        
        # Verify structure
        self.assertEqual(len(subflow.base_data["in"]), 1)
        self.assertEqual(len(subflow.base_data["out"]), 1)
        self.assertEqual(http_req.wires, [[function_node.id]])
        
        # Test JSON generation
        json_str = subflow.generate_json()
        parsed = json.loads(json_str)
        self.assertGreater(len(parsed), 2)  # subflow base + nodes


if __name__ == '__main__':
    unittest.main()