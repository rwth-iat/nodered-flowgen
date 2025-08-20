#!/usr/bin/env python3
"""
Integration tests that test the full workflow and examples from the original code
"""
import unittest
import json
import sys
import os

# Add the parent directory to sys.path to import nodered_flowgen
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from nodered_flowgen import *


class TestBasicFlowExample(unittest.TestCase):
    """Test the basic flow example from the original code"""
    
    def test_basic_flow_creation(self):
        """Test creating the basic example flow"""
        # Create a new flow with default grid settings.
        flow = Flow("Flow 1", columns=[210, 850], x_offset=0, y_offset=140, vertical_spacing=80)

        # Add MQTT broker configuration nodes
        mqtt_broker_1 = MQTTBroker(name="MQTT_Server_1", broker="mqtt-broker", port=1883)
        flow.add_node(mqtt_broker_1)
        mqtt_broker_2 = MQTTBroker(name="", broker="localhost", port=1883)
        flow.add_node(mqtt_broker_2)

        # Add nodes with automatic grid positioning
        mqtt_in_1 = MQTTIn(topic="test1", qos="2", broker=mqtt_broker_1.id)
        flow.add_node(mqtt_in_1, column=0)
        http_req_1 = HTTPRequest(method="GET", url="")
        flow.add_node(http_req_1, column=1)
        flow.connect_nodes(mqtt_in_1, http_req_1)

        mqtt_in_2 = MQTTIn(topic="test2", qos="2", broker=mqtt_broker_1.id)
        flow.add_node(mqtt_in_2, column=0)
        http_req_2 = HTTPRequest(method="GET", url="")
        flow.add_node(http_req_2, column=1)
        flow.connect_nodes(mqtt_in_2, http_req_2)

        mqtt_in_3 = MQTTIn(topic="test3", qos="2", broker=mqtt_broker_1.id)
        flow.add_node(mqtt_in_3, column=0)
        http_req_3 = HTTPRequest(method="GET", url="")
        flow.add_node(http_req_3, column=1)
        flow.connect_nodes(mqtt_in_3, http_req_3)

        # Add an MQTT input node for topic 'test440' using the second MQTT broker
        mqtt_in_4 = MQTTIn(topic="test440", qos="2", broker=mqtt_broker_2.id)
        flow.add_node(mqtt_in_4, column=0)

        # Verify the flow structure
        self.assertEqual(flow.base_data["label"], "Flow 1")
        self.assertEqual(len(flow.nodes), 10)  # 1 tab + 2 brokers + 4 mqtt_in + 3 http_req
        
        # Check positioning
        self.assertEqual(mqtt_in_1.properties["x"], 210)
        self.assertEqual(mqtt_in_1.properties["y"], 140)
        self.assertEqual(mqtt_in_2.properties["y"], 220)  # 140 + 80
        self.assertEqual(mqtt_in_3.properties["y"], 300)  # 140 + 80*2
        self.assertEqual(mqtt_in_4.properties["y"], 380)  # 140 + 80*3
        
        self.assertEqual(http_req_1.properties["x"], 850)
        self.assertEqual(http_req_1.properties["y"], 140)
        
        # Check connections
        self.assertEqual(mqtt_in_1.wires, [[http_req_1.id]])
        self.assertEqual(mqtt_in_2.wires, [[http_req_2.id]])
        self.assertEqual(mqtt_in_3.wires, [[http_req_3.id]])
        
        # Verify JSON generation works
        json_str = flow.generate_json()
        parsed = json.loads(json_str)
        self.assertEqual(len(parsed), 10)


class TestComplexSubflowExample(unittest.TestCase):
    """Test the complex subflow example from the original code"""
    
    def test_complex_subflow_creation(self):
        """Test creating the complex subflow example"""
        # Create main flow
        flow = Flow("Flow 1", columns=[170, 400, 770, 1090, 1270], x_offset=0, y_offset=140, vertical_spacing=80)
        
        # Create the subflow
        subflow = Subflow(name="Subflow 1", count_number=1, columns=[10, 390, 520], x_offset=100, y_offset=140, vertical_spacing=80)
        
        # Create the HTTP request node
        http_req = HTTPRequest(
            name="get", 
            method="GET", 
            ret="txt",
            paytoqs="ignore", 
            url="http://aas-env:8081/submodels/aHR0cHM6Ly9leGFtcGxlLmNvbS9pZHMvc20vT3BlcmF0aW9uYWxEYXRh/submodel-elements/MQTT_Data.voltage",
            persist=False,
            insecureHTTPParser=False,
            senderr=False,
            headers=[]
        )
        subflow.add_node(http_req, column=1)
        http_req.properties["y"] = 80  # Override y position
        
        # Create the join node (using generic Node)
        join_node = Node(
            "join",
            name="",
            mode="custom",
            build="object",
            property="payload",
            propertyType="msg",
            key="topic",
            joiner="\\n",
            joinerType="str",
            useparts=False,
            accumulate=False,
            timeout="",
            count="2",
            reduceRight=False,
            reduceExp="",
            reduceInit="",
            reduceInitType="",
            reduceFixup=""
        )
        subflow.add_node(join_node, column=1)
        
        # Create the function node
        function_node = Function(
            func="\nlet jsonData = JSON.parse(msg.payload.json);\nvar updateValue = msg.payload.update;\n\n// Update the desired field\njsonData.value = updateValue;\n\nmsg.payload = jsonData;\nreturn msg;\n",
            name="function 4",
            outputs=1,
            timeout=0,
            noerr=0,
            initialize="",
            finalize="",
            libs=[]
        )
        subflow.add_node(function_node, column=2)
        
        # Create the change node
        change_node = Change(
            rules=[
                {
                    "t": "set",
                    "p": "topic",
                    "pt": "msg",
                    "to": "json",
                    "tot": "str"
                }
            ],
            name="change",
            action="",
            property="",
            to="",
            reg=False
        )
        subflow.add_node(change_node, column=2)
        change_node.properties["y"] = 80  # Override y position
        
        # Connect the nodes within the subflow
        subflow.connect_nodes(http_req, change_node)
        subflow.connect_nodes(change_node, join_node)
        subflow.connect_nodes(join_node, function_node)
        
        # Connect the subflow input and output
        subflow.connect_to_input([http_req, join_node])
        subflow.connect_to_output(function_node)
        
        # Add the subflow to the main flow
        flow.add_subflow(subflow)
        
        # Get a subflow instance and add it to the main flow
        subflow_instance = subflow.get_instance()
        flow.add_node(subflow_instance, column=1)
        
        # Add an MQTT input to connect to the subflow
        mqtt_in = MQTTIn(topic="input/topic", qos="2")
        flow.add_node(mqtt_in, column=0)
        flow.connect_nodes(mqtt_in, subflow_instance)
        
        # Verify the structure
        self.assertEqual(subflow.base_data["name"], "Subflow 1")
        self.assertEqual(len(subflow.base_data["in"]), 1)
        self.assertEqual(len(subflow.base_data["out"]), 1)
        self.assertEqual(len(subflow.base_data["in"][0]["wires"]), 2)  # Connected to http_req and join_node
        
        # Check connections within subflow
        self.assertEqual(http_req.wires, [[change_node.id]])
        self.assertEqual(change_node.wires, [[join_node.id]])
        self.assertEqual(join_node.wires, [[function_node.id]])
        
        # Check main flow connections
        self.assertEqual(mqtt_in.wires, [[subflow_instance.id]])
        
        # Verify JSON generation
        json_str = flow.generate_json()
        parsed = json.loads(json_str)
        self.assertGreater(len(parsed), 5)  # Should have multiple nodes
        
        # Check that subflow instance has correct type
        instance_dict = next(n for n in parsed if n.get("type", "").startswith("subflow:"))
        self.assertTrue(instance_dict["type"].startswith("subflow:"))


class TestNodeWiringAndConnections(unittest.TestCase):
    """Test various node wiring scenarios"""
    
    def test_multiple_output_connections(self):
        """Test nodes with multiple outputs"""
        flow = Flow("Test Flow")
        
        source = Function("return [msg, msg, msg];", outputs=3)  # 3 outputs
        target1 = HTTPRequest(method="GET")
        target2 = HTTPRequest(method="POST")
        target3 = HTTPRequest(method="PUT")
        
        flow.add_node(source)
        flow.add_node(target1)
        flow.add_node(target2)
        flow.add_node(target3)
        
        # Connect different outputs to different targets
        flow.connect_nodes(source, target1, output_index=0)
        flow.connect_nodes(source, target2, output_index=1)
        flow.connect_nodes(source, target3, output_index=2)
        
        # Verify connections
        self.assertEqual(len(source.wires), 3)
        self.assertEqual(source.wires[0], [target1.id])
        self.assertEqual(source.wires[1], [target2.id])
        self.assertEqual(source.wires[2], [target3.id])
    
    def test_fan_out_connections(self):
        """Test one output connected to multiple inputs"""
        flow = Flow("Test Flow")
        
        source = MQTTIn(topic="sensor/data")
        target1 = HTTPRequest(method="GET", url="http://api1.com")
        target2 = HTTPRequest(method="GET", url="http://api2.com")
        target3 = Function("return msg;")
        
        flow.add_node(source)
        flow.add_node(target1)
        flow.add_node(target2)
        flow.add_node(target3)
        
        # Connect one output to multiple targets
        flow.connect_nodes(source, target1)
        flow.connect_nodes(source, target2)
        flow.connect_nodes(source, target3)
        
        # Verify fan-out connection
        self.assertEqual(len(source.wires), 1)
        self.assertEqual(set(source.wires[0]), {target1.id, target2.id, target3.id})


class TestGroupingFunctionality(unittest.TestCase):
    """Test node grouping functionality"""
    
    def test_group_creation_and_node_assignment(self):
        """Test creating groups and adding nodes"""
        flow = Flow("Test Flow")
        
        # Create a group
        group = Group(name="Processing Group")
        flow.add_node(group)
        
        # Create nodes
        mqtt_in = MQTTIn(topic="input")
        transform = Function("return msg;")
        http_out = HTTPRequest(method="POST")
        
        flow.add_node(mqtt_in)
        flow.add_node(transform)
        flow.add_node(http_out)
        
        # Add nodes to group
        group.add_nodes([mqtt_in, transform, http_out])
        
        # Verify group assignment
        self.assertIn(mqtt_in.id, group.properties["nodes"])
        self.assertIn(transform.id, group.properties["nodes"])
        self.assertIn(http_out.id, group.properties["nodes"])
        
        # Verify nodes have group reference
        self.assertEqual(mqtt_in.properties["g"], group.id)
        self.assertEqual(transform.properties["g"], group.id)
        self.assertEqual(http_out.properties["g"], group.id)


class TestDataTransformationNodes(unittest.TestCase):
    """Test data transformation node types"""
    
    def test_change_node_transformations(self):
        """Test various Change node rule types"""
        flow = Flow("Test Flow")
        
        # Test different rule types
        set_rule = {"t": "set", "p": "payload", "pt": "msg", "to": "Hello World", "tot": "str"}
        move_rule = {"t": "move", "p": "oldProp", "pt": "msg", "to": "newProp", "tot": "msg"}
        delete_rule = {"t": "delete", "p": "tempProp", "pt": "msg"}
        
        change_node = Change([set_rule, move_rule, delete_rule], name="Multi Transform")
        flow.add_node(change_node)
        
        self.assertEqual(len(change_node.properties["rules"]), 3)
        self.assertEqual(change_node.properties["rules"][0]["t"], "set")
        self.assertEqual(change_node.properties["rules"][1]["t"], "move")
        self.assertEqual(change_node.properties["rules"][2]["t"], "delete")
    
    def test_json_node_actions(self):
        """Test JSON node with different actions"""
        flow = Flow("Test Flow")
        
        # Test JSON to string conversion
        json_to_str = Json(action="str", name="JSON to String")
        flow.add_node(json_to_str)
        
        # Test string to JSON conversion
        str_to_json = Json(action="obj", name="String to JSON")
        flow.add_node(str_to_json)
        
        # Test auto-detect
        auto_json = Json(action="", name="Auto JSON")
        flow.add_node(auto_json)
        
        self.assertEqual(json_to_str.properties["action"], "str")
        self.assertEqual(str_to_json.properties["action"], "obj")
        self.assertEqual(auto_json.properties["action"], "")
    
    def test_function_node_complex_logic(self):
        """Test Function node with complex JavaScript"""
        complex_func = '''
        // Process sensor data
        if (msg.payload && msg.payload.temperature) {
            msg.payload.temperature_f = (msg.payload.temperature * 9/5) + 32;
            msg.payload.status = msg.payload.temperature > 25 ? "hot" : "normal";
        }
        
        msg.timestamp = new Date().toISOString();
        msg.processed = true;
        
        return msg;
        '''
        
        function_node = Function(
            func=complex_func,
            name="Sensor Processor",
            outputs=1,
            timeout=30
        )
        
        self.assertEqual(function_node.properties["func"], complex_func)
        self.assertEqual(function_node.properties["name"], "Sensor Processor")
        self.assertEqual(function_node.properties["outputs"], 1)
        self.assertEqual(function_node.properties["timeout"], 30)


class TestJSONGenerationAndParsing(unittest.TestCase):
    """Test JSON generation and parsing functionality"""
    
    def test_generated_json_structure(self):
        """Test that generated JSON has correct Node-RED structure"""
        flow = Flow("Test Flow")
        
        mqtt_broker = MQTTBroker(name="Test Broker", broker="localhost")
        mqtt_in = MQTTIn(topic="test", broker=mqtt_broker.id)
        http_req = HTTPRequest(method="GET", url="http://example.com")
        
        flow.add_node(mqtt_broker)
        flow.add_node(mqtt_in, column=0)
        flow.add_node(http_req, column=1)
        flow.connect_nodes(mqtt_in, http_req)
        
        json_str = flow.generate_json()
        parsed = json.loads(json_str)
        
        # Check overall structure
        self.assertIsInstance(parsed, list)
        
        # Find different node types
        tab_node = next(n for n in parsed if n["type"] == "tab")
        broker_node = next(n for n in parsed if n["type"] == "mqtt-broker")
        mqtt_node = next(n for n in parsed if n["type"] == "mqtt in")
        http_node = next(n for n in parsed if n["type"] == "http request")
        
        # Verify tab node
        self.assertEqual(tab_node["label"], "Test Flow")
        self.assertIn("id", tab_node)
        self.assertEqual(tab_node["disabled"], False)
        
        # Verify broker node (config node)
        self.assertEqual(broker_node["name"], "Test Broker")
        self.assertEqual(broker_node["broker"], "localhost")
        self.assertNotIn("z", broker_node)  # Config nodes don't have z property
        
        # Verify mqtt input node
        self.assertEqual(mqtt_node["topic"], "test")
        self.assertEqual(mqtt_node["broker"], mqtt_broker.id)
        self.assertEqual(mqtt_node["z"], tab_node["id"])  # Should reference tab
        self.assertIn("x", mqtt_node)  # Should have positioning
        self.assertIn("y", mqtt_node)
        
        # Verify connection
        self.assertEqual(mqtt_node["wires"], [[http_req.id]])
    
    def test_json_is_importable_to_nodered(self):
        """Test that generated JSON structure matches Node-RED import format"""
        flow = Flow("Import Test", columns=[100, 300, 500, 700])  # Add enough columns
        
        # Create a realistic flow
        mqtt_in = MQTTIn(topic="sensor/temperature", qos="1")
        change_node = Change({"t": "set", "p": "topic", "pt": "msg", "to": "processed", "tot": "str"})
        function_node = Function("msg.payload = parseFloat(msg.payload); return msg;")
        http_out = HTTPRequest(method="POST", url="http://api.example.com/data")
        
        flow.add_node(mqtt_in, column=0)
        flow.add_node(change_node, column=1)
        flow.add_node(function_node, column=2)
        flow.add_node(http_out, column=3)
        
        flow.connect_nodes(mqtt_in, change_node)
        flow.connect_nodes(change_node, function_node)
        flow.connect_nodes(function_node, http_out)
        
        json_str = flow.generate_json()
        parsed = json.loads(json_str)
        
        # Verify all nodes have required properties
        for node in parsed:
            self.assertIn("id", node)
            self.assertIn("type", node)
            
            if node["type"] != "tab":
                self.assertIn("z", node)  # All non-tab nodes should have z reference
                if "wires" in node:
                    self.assertIsInstance(node["wires"], list)
                    for wire_group in node["wires"]:
                        self.assertIsInstance(wire_group, list)


if __name__ == '__main__':
    unittest.main()