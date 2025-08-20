#!/usr/bin/env python3
"""
Test suite for specific node types: MQTTBroker, MQTTIn, HTTPRequest, Change, Function, Json, Group
"""
import unittest
import json
import sys
import os

# Add the parent directory to sys.path to import nodered_flowgen
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nodered_flowgen import MQTTBroker, MQTTIn, HTTPRequest, Change, Function, Json, Group, Node


class TestMQTTBroker(unittest.TestCase):
    """Test cases for MQTTBroker class"""
    
    def test_mqtt_broker_initialization(self):
        """Test MQTTBroker initialization with required parameters"""
        broker = MQTTBroker(name="Test Broker", broker="localhost", port=1883)
        self.assertEqual(broker.type, "mqtt-broker")
        self.assertEqual(broker.properties["name"], "Test Broker")
        self.assertEqual(broker.properties["broker"], "localhost")
        self.assertEqual(broker.properties["port"], 1883)
    
    def test_mqtt_broker_default_port(self):
        """Test MQTTBroker with default port"""
        broker = MQTTBroker(name="Test Broker", broker="localhost")
        self.assertEqual(broker.properties["port"], 1883)
    
    def test_mqtt_broker_custom_properties(self):
        """Test MQTTBroker with additional properties"""
        broker = MQTTBroker(
            name="Test Broker", 
            broker="localhost", 
            port=8883,
            keepalive=60,
            cleansession=True
        )
        self.assertEqual(broker.properties["keepalive"], 60)
        self.assertEqual(broker.properties["cleansession"], True)
    
    def test_mqtt_broker_loads_defaults(self):
        """Test that MQTTBroker loads default configuration"""
        broker = MQTTBroker(name="Test", broker="localhost")
        # Should have properties from the defaults file
        self.assertIn("name", broker.properties)
        self.assertIn("broker", broker.properties)
        self.assertIn("port", broker.properties)


class TestMQTTIn(unittest.TestCase):
    """Test cases for MQTTIn class"""
    
    def test_mqtt_in_initialization(self):
        """Test MQTTIn initialization"""
        mqtt_in = MQTTIn(topic="test/topic", qos="2", broker="broker-id")
        self.assertEqual(mqtt_in.type, "mqtt in")
        self.assertEqual(mqtt_in.properties["topic"], "test/topic")
        self.assertEqual(mqtt_in.properties["qos"], "2")
        self.assertEqual(mqtt_in.properties["broker"], "broker-id")
    
    def test_mqtt_in_default_qos(self):
        """Test MQTTIn with default QoS"""
        mqtt_in = MQTTIn(topic="test/topic")
        self.assertEqual(mqtt_in.properties["qos"], "2")
        self.assertEqual(mqtt_in.properties["broker"], "")
    
    def test_mqtt_in_custom_properties(self):
        """Test MQTTIn with additional properties"""
        mqtt_in = MQTTIn(
            topic="test/topic", 
            qos="1", 
            broker="broker-id",
            name="MQTT Input Node"
        )
        self.assertEqual(mqtt_in.properties["name"], "MQTT Input Node")


class TestHTTPRequest(unittest.TestCase):
    """Test cases for HTTPRequest class"""
    
    def test_http_request_initialization(self):
        """Test HTTPRequest initialization"""
        http_req = HTTPRequest(method="GET", url="http://example.com")
        self.assertEqual(http_req.type, "http request")
        self.assertEqual(http_req.properties["method"], "GET")
        self.assertEqual(http_req.properties["url"], "http://example.com")
    
    def test_http_request_default_values(self):
        """Test HTTPRequest with default values"""
        http_req = HTTPRequest()
        self.assertEqual(http_req.properties["method"], "GET")
        self.assertEqual(http_req.properties["url"], "")
    
    def test_http_request_post_method(self):
        """Test HTTPRequest with POST method"""
        http_req = HTTPRequest(method="POST", url="http://api.example.com/data")
        self.assertEqual(http_req.properties["method"], "POST")
        self.assertEqual(http_req.properties["url"], "http://api.example.com/data")
    
    def test_http_request_custom_properties(self):
        """Test HTTPRequest with additional properties"""
        http_req = HTTPRequest(
            method="PUT",
            url="http://api.example.com/update",
            name="Update Request",
            ret="txt",
            headers=[]
        )
        self.assertEqual(http_req.properties["name"], "Update Request")
        self.assertEqual(http_req.properties["ret"], "txt")
        self.assertEqual(http_req.properties["headers"], [])


class TestChange(unittest.TestCase):
    """Test cases for Change class"""
    
    def test_change_single_rule(self):
        """Test Change node with single rule"""
        rule = {"t": "set", "p": "payload", "pt": "msg", "to": "Hello", "tot": "str"}
        change = Change(rule)
        self.assertEqual(change.type, "change")
        self.assertEqual(change.properties["rules"], [rule])
    
    def test_change_multiple_rules(self):
        """Test Change node with multiple rules"""
        rules = [
            {"t": "set", "p": "payload", "pt": "msg", "to": "Hello", "tot": "str"},
            {"t": "move", "p": "old", "pt": "msg", "to": "new", "tot": "msg"}
        ]
        change = Change(rules)
        self.assertEqual(change.properties["rules"], rules)
    
    def test_change_converts_single_rule_to_list(self):
        """Test that Change converts single rule dict to list"""
        rule = {"t": "set", "p": "payload", "pt": "msg", "to": "Hello", "tot": "str"}
        change = Change(rule)
        self.assertIsInstance(change.properties["rules"], list)
        self.assertEqual(len(change.properties["rules"]), 1)
    
    def test_change_custom_properties(self):
        """Test Change node with additional properties"""
        rule = {"t": "set", "p": "payload", "pt": "msg", "to": "Hello", "tot": "str"}
        change = Change(rule, name="Transform Node")
        self.assertEqual(change.properties["name"], "Transform Node")


class TestFunction(unittest.TestCase):
    """Test cases for Function class"""
    
    def test_function_initialization(self):
        """Test Function node initialization"""
        func_code = "return msg;"
        function = Function(func_code)
        self.assertEqual(function.type, "function")
        self.assertEqual(function.properties["func"], func_code)
    
    def test_function_complex_code(self):
        """Test Function node with complex JavaScript code"""
        func_code = """
        msg.payload = msg.payload.toUpperCase();
        msg.timestamp = new Date().toISOString();
        return msg;
        """
        function = Function(func_code, name="Transform Function")
        self.assertEqual(function.properties["func"], func_code)
        self.assertEqual(function.properties["name"], "Transform Function")
    
    def test_function_custom_properties(self):
        """Test Function node with additional properties"""
        function = Function(
            "return msg;",
            name="Custom Function",
            outputs=2,
            timeout=30
        )
        self.assertEqual(function.properties["name"], "Custom Function")
        self.assertEqual(function.properties["outputs"], 2)
        self.assertEqual(function.properties["timeout"], 30)


class TestJson(unittest.TestCase):
    """Test cases for Json class"""
    
    def test_json_default_action(self):
        """Test Json node with default action"""
        json_node = Json()
        self.assertEqual(json_node.type, "json")
        self.assertEqual(json_node.properties["action"], "")
    
    def test_json_string_action(self):
        """Test Json node with string action"""
        json_node = Json(action="str")
        self.assertEqual(json_node.properties["action"], "str")
    
    def test_json_object_action(self):
        """Test Json node with object action"""
        json_node = Json(action="obj")
        self.assertEqual(json_node.properties["action"], "obj")
    
    def test_json_invalid_action_raises_error(self):
        """Test Json node with invalid action raises ValueError"""
        with self.assertRaises(ValueError) as context:
            Json(action="invalid")
        self.assertIn("Invalid action for JSON node", str(context.exception))
        self.assertIn("Must be '', 'str', or 'obj'", str(context.exception))
    
    def test_json_custom_properties(self):
        """Test Json node with additional properties"""
        json_node = Json(action="str", name="JSON Parser")
        self.assertEqual(json_node.properties["name"], "JSON Parser")


class TestGroup(unittest.TestCase):
    """Test cases for Group class"""
    
    def test_group_initialization_with_name(self):
        """Test Group initialization with name"""
        group = Group(name="Test Group")
        self.assertEqual(group.type, "group")
        self.assertEqual(group.properties["name"], "Test Group")
        self.assertEqual(group.properties["style"]["label"], True)
        self.assertEqual(group.properties["nodes"], [])
    
    def test_group_initialization_without_name(self):
        """Test Group initialization without name"""
        group = Group()
        self.assertEqual(group.type, "group")
        self.assertEqual(group.properties["nodes"], [])
        self.assertNotIn("name", group.properties)
        self.assertNotIn("style", group.properties)
    
    def test_group_add_single_node(self):
        """Test adding single node to group"""
        group = Group(name="Test Group")
        node = Node("test-node")
        
        group.add_nodes(node)
        self.assertIn(node.id, group.properties["nodes"])
        self.assertEqual(node.properties["g"], group.id)
    
    def test_group_add_multiple_nodes(self):
        """Test adding multiple nodes to group"""
        group = Group(name="Test Group")
        node1 = Node("node1")
        node2 = Node("node2")
        
        group.add_nodes([node1, node2])
        self.assertIn(node1.id, group.properties["nodes"])
        self.assertIn(node2.id, group.properties["nodes"])
        self.assertEqual(node1.properties["g"], group.id)
        self.assertEqual(node2.properties["g"], group.id)
    
    def test_group_add_nodes_does_not_overwrite_existing_g(self):
        """Test that add_nodes doesn't overwrite existing 'g' property"""
        group = Group(name="Test Group")
        node = Node("test-node", g="existing-group-id")
        
        group.add_nodes(node)
        self.assertIn(node.id, group.properties["nodes"])
        self.assertEqual(node.properties["g"], "existing-group-id")  # Should not change
    
    def test_group_add_invalid_object_raises_error(self):
        """Test adding non-Node object raises ValueError"""
        group = Group(name="Test Group")
        
        with self.assertRaises(ValueError) as context:
            group.add_nodes("not-a-node")
        self.assertIn("Only Node instances can be added to a group", str(context.exception))


if __name__ == '__main__':
    unittest.main()