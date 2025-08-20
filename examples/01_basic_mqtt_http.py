#!/usr/bin/env python3
"""
Basic MQTT to HTTP Example

This example creates a simple flow that:
1. Receives MQTT messages from a sensor topic
2. Processes the data with a function node
3. Sends the processed data to an HTTP webhook

Generated JSON can be imported directly into Node-RED.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from nodered_flowgen import Flow, MQTTBroker, MQTTIn, Function, HTTPRequest

def create_basic_flow():
    """Create a basic MQTT to HTTP flow."""
    
    # Create the main flow
    flow = Flow(
        name="MQTT to HTTP Bridge", 
        columns=[100, 350, 600],  # 3 columns for clean layout
        vertical_spacing=80
    )
    
    # Add MQTT broker configuration
    mqtt_broker = MQTTBroker(
        name="Local MQTT Broker",
        broker="localhost",
        port=1883,
        clientid="nodered_bridge",
        keepalive=60,
        cleansession=True
    )
    flow.add_node(mqtt_broker)
    
    # Add MQTT input node
    mqtt_input = MQTTIn(
        topic="sensor/temperature",
        qos="1",
        broker=mqtt_broker.id,
        name="Temperature Sensor"
    )
    flow.add_node(mqtt_input, column=0)
    
    # Add function node for data processing
    function_node = Function(
        name="Process Temperature Data",
        func="""
// Parse the incoming temperature data
let temperature = parseFloat(msg.payload);

// Add timestamp and validation
msg.payload = {
    temperature: temperature,
    timestamp: new Date().toISOString(),
    unit: "celsius",
    alert: temperature > 30 ? "HIGH" : "NORMAL"
};

// Set appropriate topic
msg.topic = "processed/temperature";

return msg;
        """.strip()
    )
    flow.add_node(function_node, column=1)
    
    # Add HTTP request node
    http_request = HTTPRequest(
        name="Send to Webhook",
        method="POST",
        url="https://webhook.site/your-webhook-url",
        headers=[],
        ret="txt"
    )
    flow.add_node(http_request, column=2)
    
    # Connect the nodes
    flow.connect_nodes(mqtt_input, function_node)
    flow.connect_nodes(function_node, http_request)
    
    return flow

if __name__ == "__main__":
    # Generate the flow
    flow = create_basic_flow()
    
    # Save to file
    json_output = flow.generate_json()
    
    output_file = "01_basic_mqtt_http_flow.json"
    with open(output_file, "w") as f:
        f.write(json_output)
    
    print(f"✅ Basic MQTT to HTTP flow generated!")
    print(f"📁 Saved to: {output_file}")
    print(f"📊 Nodes: {len(flow.nodes)} total")
    print("🚀 Ready to import into Node-RED!")
    
    # Also print to console for immediate viewing
    print("\n" + "="*50)
    print("JSON Output (copy to Node-RED):")
    print("="*50)
    print(json_output)