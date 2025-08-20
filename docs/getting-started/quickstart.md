# Quick Start

Get up and running with the NodeRED Flow Generator SDK in just 5 minutes! This guide will walk you through creating your first flow and importing it into Node-RED.

## What We'll Build

A simple IoT data pipeline that:

1. **Receives** MQTT sensor data
2. **Processes** the data with JavaScript  
3. **Sends** results to an HTTP endpoint

```mermaid
graph LR
    A[MQTT Sensor] --> B[Data Processing] --> C[HTTP API]
    style A fill:#e3f2fd
    style B fill:#f3e5f5  
    style C fill:#e8f5e8
```

## Step 1: Import the SDK

```python
from nodered_flowgen import Flow, MQTTBroker, MQTTIn, Function, HTTPRequest
```

## Step 2: Create the Flow

```python
# Create a flow with automatic grid layout
flow = Flow(
    name="IoT Sensor Pipeline",
    columns=[100, 350, 600],  # 3 columns for clean positioning
    vertical_spacing=80       # Space between rows
)
```

## Step 3: Add MQTT Configuration

```python
# Configure MQTT broker
mqtt_broker = MQTTBroker(
    name="IoT Broker",
    broker="mqtt.example.com",  # Replace with your broker
    port=1883,
    clientid="sensor_pipeline"
)
flow.add_node(mqtt_broker)
```

## Step 4: Add Sensor Input

```python
# Add MQTT input for temperature sensor
temperature_sensor = MQTTIn(
    topic="sensors/temperature",
    qos="1",                     # Quality of Service
    broker=mqtt_broker.id,       # Link to our broker
    name="Temperature Sensor"
)
flow.add_node(temperature_sensor, column=0)  # Position in first column
```

## Step 5: Add Data Processing

```python
# Add function node for data processing
data_processor = Function(
    name="Process Temperature",
    func="""
    // Parse incoming temperature
    const temp = parseFloat(msg.payload);
    
    // Create enriched payload
    msg.payload = {
        temperature: temp,
        timestamp: new Date().toISOString(),
        unit: "celsius",
        alert: temp > 30 ? "HIGH" : temp < 10 ? "LOW" : "NORMAL"
    };
    
    // Set topic for routing
    msg.topic = "processed/temperature";
    
    return msg;
    """
)
flow.add_node(data_processor, column=1)  # Position in second column
```

## Step 6: Add Output Endpoint

```python
# Add HTTP request to send data to API
api_endpoint = HTTPRequest(
    name="Send to API",
    method="POST",
    url="https://api.example.com/sensor-data",  # Replace with your API
    ret="obj"  # Return response as object
)
flow.add_node(api_endpoint, column=2)  # Position in third column
```

## Step 7: Connect the Flow

```python
# Connect the nodes to create the pipeline
flow.connect_nodes(temperature_sensor, data_processor)
flow.connect_nodes(data_processor, api_endpoint)
```

## Step 8: Generate JSON Output

```python
# Generate Node-RED compatible JSON
json_output = flow.generate_json()

# Save to file for import
with open("iot_pipeline.json", "w") as f:
    f.write(json_output)

print("✅ Flow generated successfully!")
print(f"📁 Saved to: iot_pipeline.json")
print(f"📊 Total nodes: {len(flow.nodes)}")
```

## Complete Code

Here's the complete script:

??? example "Complete quickstart.py"
    ```python
    #!/usr/bin/env python3
    """
    Quick Start Example - IoT Sensor Pipeline
    
    Creates a simple flow that processes MQTT sensor data
    and sends it to an HTTP API endpoint.
    """
    
    from nodered_flowgen import Flow, MQTTBroker, MQTTIn, Function, HTTPRequest
    
    def main():
        # Create flow with grid layout
        flow = Flow(
            name="IoT Sensor Pipeline",
            columns=[100, 350, 600],
            vertical_spacing=80
        )
        
        # Add MQTT broker
        mqtt_broker = MQTTBroker(
            name="IoT Broker",
            broker="mqtt.example.com",
            port=1883,
            clientid="sensor_pipeline"
        )
        flow.add_node(mqtt_broker)
        
        # Add temperature sensor input
        temperature_sensor = MQTTIn(
            topic="sensors/temperature",
            qos="1",
            broker=mqtt_broker.id,
            name="Temperature Sensor"
        )
        flow.add_node(temperature_sensor, column=0)
        
        # Add data processing function
        data_processor = Function(
            name="Process Temperature",
            func="""
            // Parse incoming temperature
            const temp = parseFloat(msg.payload);
            
            // Create enriched payload
            msg.payload = {
                temperature: temp,
                timestamp: new Date().toISOString(),
                unit: "celsius",
                alert: temp > 30 ? "HIGH" : temp < 10 ? "LOW" : "NORMAL"
            };
            
            // Set topic for routing
            msg.topic = "processed/temperature";
            
            return msg;
            """
        )
        flow.add_node(data_processor, column=1)
        
        # Add API endpoint
        api_endpoint = HTTPRequest(
            name="Send to API",
            method="POST",
            url="https://api.example.com/sensor-data",
            ret="obj"
        )
        flow.add_node(api_endpoint, column=2)
        
        # Connect the pipeline
        flow.connect_nodes(temperature_sensor, data_processor)
        flow.connect_nodes(data_processor, api_endpoint)
        
        # Generate and save JSON
        json_output = flow.generate_json()
        
        with open("iot_pipeline.json", "w") as f:
            f.write(json_output)
        
        print("✅ Flow generated successfully!")
        print(f"📁 Saved to: iot_pipeline.json")
        print(f"📊 Total nodes: {len(flow.nodes)}")
        
        return flow
    
    if __name__ == "__main__":
        main()
    ```

## Step 9: Import into Node-RED

1. **Open Node-RED** in your browser (typically `http://localhost:1880`)

2. **Access the Import Menu**:
   - Click the hamburger menu (☰) in the top right
   - Select "Import"

3. **Import Your Flow**:
   - Click "select a file to import"
   - Choose the `iot_pipeline.json` file you just created
   - Click "Import"

4. **Deploy the Flow**:
   - Click the red "Deploy" button
   - Your flow is now active!

## Customize Your Flow

### Change MQTT Settings
```python
# Use your own MQTT broker
mqtt_broker = MQTTBroker(
    name="My Broker",
    broker="your-broker.com",    # Your broker address
    port=8883,                   # Use 8883 for TLS
    usetls=True,                 # Enable secure connection
    username="your_username",    # Add authentication
    password="your_password"
)
```

### Modify the Processing Logic
```python
# Add custom processing logic
processor = Function(
    name="Custom Processing",
    func="""
    // Your custom JavaScript code here
    const data = JSON.parse(msg.payload);
    
    // Apply your business logic
    msg.payload = {
        ...data,
        processed_by: "my_system",
        processing_time: Date.now()
    };
    
    return msg;
    """
)
```

### Add Different Output Types
```python
# HTTP endpoint with custom headers
api_call = HTTPRequest(
    method="PUT",
    url="https://your-api.com/endpoint",
    headers=[
        {"Authorization": "Bearer your-token"},
        {"Content-Type": "application/json"}
    ]
)
```

## What's Generated

The SDK creates a JSON structure that Node-RED can import directly:

```json
[
  {
    "id": "abc123...",
    "type": "tab",
    "label": "IoT Sensor Pipeline",
    "disabled": false,
    "info": "",
    "env": []
  },
  {
    "id": "def456...",
    "type": "mqtt-broker",
    "name": "IoT Broker",
    "broker": "mqtt.example.com",
    "port": 1883,
    // ... more broker config
  },
  // ... more nodes with connections
]
```

## Next Steps

🎉 **Congratulations!** You've created your first Node-RED flow with the SDK.

Now explore:

- **[Your First Flow](first-flow.md)** - Detailed explanation of what you just built
- **[Core Concepts](../user-guide/concepts.md)** - Understand the fundamentals
- **[Examples](../examples/index.md)** - See more complex patterns
- **[Node Types](../user-guide/nodes.md)** - Learn about all available nodes

!!! tip "Pro Tips"
    - Use meaningful names for your nodes and flows
    - Organize complex flows with the grid system
    - Test your flows with debug nodes in Node-RED
    - Version control your Python flow definitions