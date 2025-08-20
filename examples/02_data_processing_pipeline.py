#!/usr/bin/env python3
"""
Data Processing Pipeline Example

This example creates a more complex flow that:
1. Receives data from multiple MQTT topics
2. Validates and transforms the data
3. Routes data based on conditions
4. Stores to different outputs (HTTP endpoints)

Demonstrates: Function nodes, Change nodes, multiple connections
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from nodered_flowgen import Flow, MQTTBroker, MQTTIn, Function, Change, HTTPRequest, Json

def create_processing_pipeline():
    """Create a comprehensive data processing pipeline."""
    
    # Create the main flow with more columns for complex routing
    flow = Flow(
        name="IoT Data Processing Pipeline", 
        columns=[80, 280, 480, 680, 880],  # 5 columns
        vertical_spacing=100,
        y_offset=100
    )
    
    # MQTT Broker
    mqtt_broker = MQTTBroker(
        name="IoT MQTT Broker",
        broker="mqtt.iot-platform.com",
        port=8883,
        usetls=True,
        clientid="data_processor"
    )
    flow.add_node(mqtt_broker)
    
    # Multiple MQTT inputs for different sensor types
    temp_sensor = MQTTIn(
        topic="sensors/+/temperature",
        qos="2",
        broker=mqtt_broker.id,
        name="Temperature Sensors"
    )
    flow.add_node(temp_sensor, column=0)
    
    humidity_sensor = MQTTIn(
        topic="sensors/+/humidity", 
        qos="2",
        broker=mqtt_broker.id,
        name="Humidity Sensors"
    )
    flow.add_node(humidity_sensor, column=0)
    
    # Data validation and parsing function
    data_validator = Function(
        name="Validate & Parse Data",
        func="""
// Parse JSON payload
try {
    if (typeof msg.payload === 'string') {
        msg.payload = JSON.parse(msg.payload);
    }
} catch (e) {
    // Invalid JSON, create error message
    msg.error = "Invalid JSON format";
    msg.payload = null;
    return msg;
}

// Extract device ID from topic
const topicParts = msg.topic.split('/');
msg.deviceId = topicParts[1];
msg.sensorType = topicParts[2];

// Add processing timestamp
msg.processed_at = new Date().toISOString();

// Validate required fields
if (!msg.payload || typeof msg.payload.value === 'undefined') {
    msg.error = "Missing sensor value";
    return msg;
}

// Normalize sensor value
msg.payload.value = parseFloat(msg.payload.value);
msg.payload.device_id = msg.deviceId;
msg.payload.sensor_type = msg.sensorType;

return msg;
        """.strip()
    )
    flow.add_node(data_validator, column=1)
    
    # Route data based on sensor type and conditions
    data_router = Function(
        name="Data Router",
        func="""
// Check for errors first
if (msg.error) {
    return [null, null, msg]; // Send to error output (3rd output)
}

const value = msg.payload.value;
const sensorType = msg.payload.sensor_type;

// Route based on sensor type and alert conditions
if (sensorType === 'temperature') {
    if (value > 35 || value < 5) {
        // Critical temperature alert
        msg.alert_level = "CRITICAL";
        msg.topic = "alerts/temperature/critical";
        return [msg, null, null]; // Alert output (1st output)
    } else {
        // Normal temperature data
        msg.topic = "data/temperature/normal";
        return [null, msg, null]; // Normal data output (2nd output)
    }
} else if (sensorType === 'humidity') {
    if (value > 90 || value < 20) {
        // High/low humidity alert
        msg.alert_level = "WARNING";
        msg.topic = "alerts/humidity/warning";
        return [msg, null, null]; // Alert output (1st output)
    } else {
        // Normal humidity data
        msg.topic = "data/humidity/normal";
        return [null, msg, null]; // Normal data output (2nd output)
    }
}

return [null, null, msg]; // Unknown sensor type - error output
        """.strip(),
        outputs=3  # 3 outputs: alerts, normal data, errors
    )
    flow.add_node(data_router, column=2)
    
    # Alert handler
    alert_handler = Change([
        {
            "t": "set",
            "p": "headers",
            "pt": "msg",
            "to": '{"Content-Type": "application/json", "X-Alert-Level": "HIGH"}',
            "tot": "json"
        },
        {
            "t": "set", 
            "p": "priority",
            "pt": "msg",
            "to": "high",
            "tot": "str"
        }
    ], name="Alert Headers")
    flow.add_node(alert_handler, column=3)
    
    # Normal data processor
    data_processor = Change([
        {
            "t": "set",
            "p": "headers", 
            "pt": "msg",
            "to": '{"Content-Type": "application/json"}',
            "tot": "json"
        },
        {
            "t": "delete",
            "p": "error",
            "pt": "msg"
        }
    ], name="Normal Data Headers")
    flow.add_node(data_processor, column=3)
    
    # Error logger
    error_logger = Function(
        name="Log Errors",
        func="""
// Log error details
console.log("Data processing error:", {
    timestamp: new Date().toISOString(),
    topic: msg.topic,
    deviceId: msg.deviceId,
    error: msg.error,
    original_payload: msg.payload
});

// Prepare error notification
msg.payload = {
    error: msg.error,
    device_id: msg.deviceId,
    topic: msg.topic,
    timestamp: new Date().toISOString()
};

msg.topic = "system/errors";
return msg;
        """.strip()
    )
    flow.add_node(error_logger, column=3)
    
    # Output endpoints
    alert_endpoint = HTTPRequest(
        name="Alert Webhook",
        method="POST",
        url="https://alerts.example.com/api/sensor-alerts",
        ret="obj"
    )
    flow.add_node(alert_endpoint, column=4)
    
    data_endpoint = HTTPRequest(
        name="Data Storage API",
        method="POST", 
        url="https://data.example.com/api/sensor-data",
        ret="obj"
    )
    flow.add_node(data_endpoint, column=4)
    
    error_endpoint = HTTPRequest(
        name="Error Logging API",
        method="POST",
        url="https://logs.example.com/api/errors",
        ret="txt"
    )
    flow.add_node(error_endpoint, column=4)
    
    # Connect all the nodes
    # Inputs to validator
    flow.connect_nodes(temp_sensor, data_validator)
    flow.connect_nodes(humidity_sensor, data_validator)
    
    # Validator to router
    flow.connect_nodes(data_validator, data_router)
    
    # Router outputs to processors (using output indices)
    flow.connect_nodes(data_router, alert_handler, output_index=0)  # Alerts
    flow.connect_nodes(data_router, data_processor, output_index=1)  # Normal data
    flow.connect_nodes(data_router, error_logger, output_index=2)    # Errors
    
    # Processors to endpoints
    flow.connect_nodes(alert_handler, alert_endpoint)
    flow.connect_nodes(data_processor, data_endpoint)
    flow.connect_nodes(error_logger, error_endpoint)
    
    return flow

if __name__ == "__main__":
    # Generate the flow
    flow = create_processing_pipeline()
    
    # Save to file
    json_output = flow.generate_json()
    
    output_file = "02_data_processing_pipeline.json"
    with open(output_file, "w") as f:
        f.write(json_output)
    
    print(f"✅ Data Processing Pipeline generated!")
    print(f"📁 Saved to: {output_file}")
    print(f"📊 Nodes: {len(flow.nodes)} total")
    print("🔀 Features: Multiple inputs, data validation, conditional routing, error handling")
    print("🚀 Ready to import into Node-RED!")
    
    print(f"\n📋 Flow Summary:")
    print(f"   • 2 MQTT input topics (temperature, humidity)")
    print(f"   • Data validation and parsing")
    print(f"   • Conditional routing (alerts vs normal data)")
    print(f"   • 3 output endpoints (alerts, data, errors)")
    print(f"   • Error handling and logging")