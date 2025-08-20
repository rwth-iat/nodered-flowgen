#!/usr/bin/env python3
"""
Subflow Example

This example demonstrates creating reusable subflows:
1. Creates a data transformation subflow
2. Uses the subflow multiple times in the main flow
3. Shows how subflows promote reusability and organization

Demonstrates: Subflow creation, subflow instances, input/output connections
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from nodered_flowgen import Flow, Subflow, MQTTBroker, MQTTIn, Function, HTTPRequest, Change, Json

def create_data_transformer_subflow():
    """Create a reusable data transformation subflow."""
    
    # Create subflow for data transformation
    subflow = Subflow(
        name="Data Transformer",
        columns=[50, 250, 450],
        vertical_spacing=80
    )
    
    # Input validation
    input_validator = Function(
        name="Validate Input", 
        func="""
// Validate input data structure
if (!msg.payload || typeof msg.payload !== 'object') {
    msg.error = "Invalid payload format";
    return null;
}

// Ensure required fields exist
if (!msg.payload.value || !msg.payload.timestamp) {
    msg.error = "Missing required fields: value, timestamp";
    return null;
}

return msg;
        """.strip()
    )
    subflow.add_node(input_validator, column=0)
    
    # Data transformation
    transformer = Function(
        name="Transform Data",
        func="""
const input = msg.payload;

// Transform the data structure
msg.payload = {
    sensor_id: input.device_id || "unknown",
    measurement: parseFloat(input.value),
    recorded_at: input.timestamp,
    processed_at: new Date().toISOString(),
    metadata: {
        source_topic: msg.topic,
        processing_version: "1.0"
    }
};

// Add derived fields
if (typeof input.value === 'number') {
    msg.payload.value_squared = Math.pow(input.value, 2);
    msg.payload.value_category = input.value > 50 ? "HIGH" : "NORMAL";
}

return msg;
        """.strip()
    )
    subflow.add_node(transformer, column=1)
    
    # Output formatter
    output_formatter = Change([
        {
            "t": "set",
            "p": "topic",
            "pt": "msg", 
            "to": "transformed/data",
            "tot": "str"
        },
        {
            "t": "set",
            "p": "headers.Content-Type",
            "pt": "msg",
            "to": "application/json",
            "tot": "str"
        }
    ], name="Format Output")
    subflow.add_node(output_formatter, column=2)
    
    # Connect subflow internal nodes
    subflow.connect_nodes(input_validator, transformer)
    subflow.connect_nodes(transformer, output_formatter)
    
    # Define subflow interface
    subflow.connect_to_input(input_validator)
    subflow.connect_to_output(output_formatter)
    
    return subflow

def create_main_flow_with_subflows():
    """Create main flow that uses the subflow multiple times."""
    
    # Create main flow
    flow = Flow(
        name="Multi-Sensor Processing with Subflows",
        columns=[100, 350, 600, 850],
        vertical_spacing=120,
        y_offset=80
    )
    
    # Add the subflow to the flow
    data_transformer_subflow = create_data_transformer_subflow()
    flow.add_subflow(data_transformer_subflow)
    
    # MQTT broker
    mqtt_broker = MQTTBroker(
        name="Sensor Network Broker",
        broker="sensors.example.com",
        port=1883,
        clientid="subflow_demo"
    )
    flow.add_node(mqtt_broker)
    
    # Multiple MQTT inputs for different sensor types
    pressure_sensor = MQTTIn(
        topic="factory/pressure/+",
        qos="1", 
        broker=mqtt_broker.id,
        name="Pressure Sensors"
    )
    flow.add_node(pressure_sensor, column=0)
    
    vibration_sensor = MQTTIn(
        topic="factory/vibration/+",
        qos="1",
        broker=mqtt_broker.id, 
        name="Vibration Sensors"
    )
    flow.add_node(vibration_sensor, column=0)
    
    flow_sensor = MQTTIn(
        topic="factory/flow/+",
        qos="1",
        broker=mqtt_broker.id,
        name="Flow Rate Sensors"
    )
    flow.add_node(flow_sensor, column=0)
    
    # Create multiple instances of the data transformer subflow
    pressure_transformer = data_transformer_subflow.get_instance()
    pressure_transformer.properties["name"] = "Pressure Data Transformer"
    flow.add_node(pressure_transformer, column=1)
    
    vibration_transformer = data_transformer_subflow.get_instance()
    vibration_transformer.properties["name"] = "Vibration Data Transformer"  
    flow.add_node(vibration_transformer, column=1)
    
    flow_transformer = data_transformer_subflow.get_instance()
    flow_transformer.properties["name"] = "Flow Rate Data Transformer"
    flow.add_node(flow_transformer, column=1)
    
    # Add processing nodes after transformation
    pressure_analyzer = Function(
        name="Pressure Analysis",
        func="""
const pressure = msg.payload.measurement;

// Pressure-specific analysis
msg.payload.analysis = {
    status: pressure > 100 ? "OVERPRESSURE" : pressure < 10 ? "LOW_PRESSURE" : "NORMAL",
    risk_level: pressure > 150 ? "HIGH" : pressure > 100 ? "MEDIUM" : "LOW",
    recommended_action: pressure > 150 ? "IMMEDIATE_SHUTDOWN" : "MONITOR"
};

msg.topic = "analysis/pressure";
return msg;
        """.strip()
    )
    flow.add_node(pressure_analyzer, column=2)
    
    vibration_analyzer = Function(
        name="Vibration Analysis",
        func="""
const vibration = msg.payload.measurement;

// Vibration-specific analysis  
msg.payload.analysis = {
    frequency_band: vibration > 50 ? "HIGH_FREQ" : vibration > 20 ? "MID_FREQ" : "LOW_FREQ",
    bearing_condition: vibration > 40 ? "POOR" : vibration > 25 ? "FAIR" : "GOOD",
    maintenance_due: vibration > 35
};

msg.topic = "analysis/vibration";
return msg;
        """.strip()
    )
    flow.add_node(vibration_analyzer, column=2)
    
    # Combined output endpoint
    analytics_api = HTTPRequest(
        name="Analytics API",
        method="POST",
        url="https://analytics.factory.com/api/sensor-analysis",
        ret="obj"
    )
    flow.add_node(analytics_api, column=3)
    
    # Connect sensors to their respective transformers
    flow.connect_nodes(pressure_sensor, pressure_transformer)
    flow.connect_nodes(vibration_sensor, vibration_transformer) 
    flow.connect_nodes(flow_sensor, flow_transformer)
    
    # Connect transformers to analyzers
    flow.connect_nodes(pressure_transformer, pressure_analyzer)
    flow.connect_nodes(vibration_transformer, vibration_analyzer)
    
    # Connect analyzers to API (flow sensor goes directly to API)
    flow.connect_nodes(pressure_analyzer, analytics_api)
    flow.connect_nodes(vibration_analyzer, analytics_api)
    flow.connect_nodes(flow_transformer, analytics_api)  # Direct connection
    
    return flow

if __name__ == "__main__":
    # Generate the flow
    flow = create_main_flow_with_subflows()
    
    # Save to file
    json_output = flow.generate_json()
    
    output_file = "03_subflow_example.json"
    with open(output_file, "w") as f:
        f.write(json_output)
    
    print(f"✅ Subflow Example generated!")
    print(f"📁 Saved to: {output_file}")
    print(f"📊 Total nodes: {len(flow.nodes)}")
    print("🔄 Features: Reusable subflows, multiple instances, modular design")
    print("🚀 Ready to import into Node-RED!")
    
    print(f"\n📋 Architecture Summary:")
    print(f"   • 1 reusable 'Data Transformer' subflow")
    print(f"   • 3 sensor inputs (pressure, vibration, flow rate)")
    print(f"   • 3 subflow instances for data transformation")
    print(f"   • Specialized analysis for pressure & vibration")
    print(f"   • Combined output to analytics API")
    print(f"\n💡 Benefits of subflows:")
    print(f"   • Code reuse and consistency")
    print(f"   • Easier maintenance and updates")
    print(f"   • Modular, organized flow design")
    print(f"   • Encapsulated functionality")