#!/usr/bin/env python3
"""
Test suite for base classes: NodeBase, Node, ConfigNode
"""
import unittest
import json
import sys
import os

# Add the parent directory to sys.path to import nodered_flowgen
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nodered_flowgen import NodeBase, Node, ConfigNode


class TestNodeBase(unittest.TestCase):
    """Test cases for NodeBase abstract class"""
    
    def test_nodebase_initialization(self):
        """Test NodeBase initialization with default and custom parameters"""
        # Test with minimal parameters
        node = NodeBase("test-type")
        self.assertEqual(node.type, "test-type")
        self.assertIsInstance(node.id, str)
        self.assertEqual(len(node.id), 16)  # UUID hex should be 16 chars
        self.assertEqual(node.properties, {})
        self.assertEqual(node.internal_properties, {})
    
    def test_nodebase_custom_id(self):
        """Test NodeBase with custom ID"""
        custom_id = "custom-id-123"
        node = NodeBase("test-type", id=custom_id)
        self.assertEqual(node.id, custom_id)
        self.assertEqual(node.type, "test-type")
    
    def test_nodebase_additional_properties(self):
        """Test NodeBase with additional properties"""
        node = NodeBase("test-type", name="Test Node", value=42, enabled=True)
        self.assertEqual(node.properties["name"], "Test Node")
        self.assertEqual(node.properties["value"], 42)
        self.assertEqual(node.properties["enabled"], True)
    
    def test_nodebase_to_dict(self):
        """Test NodeBase to_dict method"""
        node = NodeBase("test-type", name="Test Node", value=42)
        result = node.to_dict()
        
        expected_keys = {"id", "type", "name", "value"}
        self.assertEqual(set(result.keys()), expected_keys)
        self.assertEqual(result["type"], "test-type")
        self.assertEqual(result["name"], "Test Node")
        self.assertEqual(result["value"], 42)
    
    def test_nodebase_to_dict_excludes_id_type_from_properties(self):
        """Test that to_dict doesn't duplicate id/type from properties"""
        node = NodeBase("test-type", id="custom-id", type="ignored-type", name="Test")
        result = node.to_dict()
        
        # Should use the instance id/type, not from properties
        self.assertEqual(result["id"], "custom-id")
        self.assertEqual(result["type"], "test-type")
        self.assertEqual(result["name"], "Test")


class TestNode(unittest.TestCase):
    """Test cases for Node class"""
    
    def test_node_initialization(self):
        """Test Node initialization"""
        node = Node("test-node")
        self.assertEqual(node.type, "test-node")
        self.assertIsInstance(node.id, str)
        self.assertEqual(node.wires, [])
    
    def test_node_add_wire_single_output(self):
        """Test adding wire to single output"""
        source = Node("source")
        target = Node("target")
        
        source.add_wire(target)
        self.assertEqual(len(source.wires), 1)
        self.assertEqual(source.wires[0], [target.id])
    
    def test_node_add_wire_multiple_outputs(self):
        """Test adding wires to multiple outputs"""
        source = Node("source")
        target1 = Node("target1")
        target2 = Node("target2")
        target3 = Node("target3")
        
        # Add to output 0
        source.add_wire(target1, 0)
        source.add_wire(target2, 0)
        # Add to output 1
        source.add_wire(target3, 1)
        
        self.assertEqual(len(source.wires), 2)
        self.assertEqual(set(source.wires[0]), {target1.id, target2.id})
        self.assertEqual(source.wires[1], [target3.id])
    
    def test_node_add_wire_creates_empty_outputs(self):
        """Test that add_wire creates empty output lists as needed"""
        source = Node("source")
        target = Node("target")
        
        # Add to output 3 (should create empty lists for 0, 1, 2)
        source.add_wire(target, 3)
        
        self.assertEqual(len(source.wires), 4)
        self.assertEqual(source.wires[0], [])
        self.assertEqual(source.wires[1], [])
        self.assertEqual(source.wires[2], [])
        self.assertEqual(source.wires[3], [target.id])
    
    def test_node_to_dict_with_wires(self):
        """Test Node to_dict includes wires"""
        source = Node("source", name="Source Node")
        target = Node("target")
        source.add_wire(target)
        
        result = source.to_dict()
        self.assertIn("wires", result)
        self.assertEqual(result["wires"], [[target.id]])
        self.assertEqual(result["type"], "source")
        self.assertEqual(result["name"], "Source Node")
    
    def test_node_to_dict_without_wires(self):
        """Test Node to_dict without wires"""
        node = Node("test-node", name="Test Node")
        result = node.to_dict()
        
        # Should not include wires if empty
        self.assertNotIn("wires", result)
        self.assertEqual(result["type"], "test-node")
        self.assertEqual(result["name"], "Test Node")


class TestConfigNode(unittest.TestCase):
    """Test cases for ConfigNode class"""
    
    def test_config_node_initialization(self):
        """Test ConfigNode initialization"""
        config = ConfigNode("config-type", name="Config Node", value=100)
        self.assertEqual(config.type, "config-type")
        self.assertEqual(config.properties["name"], "Config Node")
        self.assertEqual(config.properties["value"], 100)
        self.assertIsInstance(config.id, str)
    
    def test_config_node_inherits_from_nodebase(self):
        """Test that ConfigNode inherits NodeBase functionality"""
        config = ConfigNode("config-type", name="Test Config")
        result = config.to_dict()
        
        self.assertEqual(result["type"], "config-type")
        self.assertEqual(result["name"], "Test Config")
        self.assertIn("id", result)
    
    def test_config_node_no_wires(self):
        """Test that ConfigNode doesn't have wires attribute"""
        config = ConfigNode("config-type")
        self.assertFalse(hasattr(config, 'wires'))


if __name__ == '__main__':
    unittest.main()