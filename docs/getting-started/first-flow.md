# Your First Flow

This guide provides a detailed walkthrough of creating your first Node-RED flow using the library. We'll build an IoT temperature monitoring system step by step.

## What We're Building

A complete temperature monitoring system that:

1. **Collects** data from MQTT temperature sensors
2. **Validates** and processes the incoming data
3. **Generates alerts** for temperature anomalies
4. **Stores** data in a time-series database
5. **Sends notifications** for critical alerts

```mermaid
graph LR
    A[Temperature Sensors] --> B[Data Validator]
    B --> C[Alert Generator]
    B --> D[Database Storage]
    C --> E[Notification Service]
    
    style A fill:#e3f2fd
    style B fill:#f3e5f5
    style C fill:#fff3e0
    style D fill:#e8f5e8
    style E fill:#fce4ec
```

## Step-by-Step Implementation

### Step 1: Set Up the Foundation

```python
#!/usr/bin/env python3
"""
Temperature Monitoring Flow
A complete IoT monitoring system for temperature sensors.
"""

from nodered_flowgen import (
    Flow, MQTTBroker, MQTTIn, Function, Change, HTTPRequest, Group
)

def create_temperature_monitoring_flow():
    """Create a comprehensive temperature monitoring flow."""
    
    # Create the main flow with a 5-column layout
    flow = Flow(
        name="Temperature Monitoring System",
        columns=[100, 300, 500, 700, 900],  # 5 columns for complex flow
        vertical_spacing=100,                # More space for readability
        y_offset=80                         # Start a bit lower
    )
    
    return flow
```

### Step 2: Configure MQTT Infrastructure

```python
def add_mqtt_infrastructure(flow):
    """Add MQTT broker and sensor configurations."""
    
    # Configure MQTT broker for production environment
    mqtt_broker = MQTTBroker(
        name="Production IoT Broker",
        broker="mqtt.company.local",        # Your MQTT broker
        port=1883,                          # Standard MQTT port
        clientid="temp_monitoring_system",  # Unique client ID
        keepalive=60,                       # Keep connection alive
        cleansession=True                   # Clean session on connect
    )
    flow.add_node(mqtt_broker)
    
    # Add multiple temperature sensor inputs
    # Warehouse sensors
    warehouse_temp = MQTTIn(
        topic="warehouse/+/temperature",    # Wildcard for multiple sensors
        qos="1",                            # Ensure delivery
        broker=mqtt_broker.id,
        name="Warehouse Temperature"
    )
    flow.add_node(warehouse_temp, column=0)
    
    # Office sensors
    office_temp = MQTTIn(
        topic="office/+/temperature",
        qos="1", 
        broker=mqtt_broker.id,
        name="Office Temperature"
    )
    flow.add_node(office_temp, column=0)
    
    # Outdoor sensors
    outdoor_temp = MQTTIn(
        topic="outdoor/+/temperature",
        qos="1",
        broker=mqtt_broker.id, 
        name="Outdoor Temperature"
    )
    flow.add_node(outdoor_temp, column=0)
    
    return [warehouse_temp, office_temp, outdoor_temp]
```

### Step 3: Add Data Processing Logic

```python
def add_data_processing(flow):
    """Add data validation and processing nodes."""
    
    # Universal data validator and parser
    data_validator = Function(
        name="Validate Temperature Data",
        func="""
        // Extract sensor info from topic
        const topicParts = msg.topic.split('/');
        const location = topicParts[0];      // warehouse/office/outdoor
        const sensorId = topicParts[1];      // specific sensor ID
        
        // Parse temperature value
        let temperature;
        try {
            if (typeof msg.payload === 'string') {
                temperature = parseFloat(msg.payload);
            } else if (typeof msg.payload === 'object' && msg.payload.value) {
                temperature = parseFloat(msg.payload.value);
            } else {
                temperature = parseFloat(msg.payload);
            }
        } catch (error) {
            msg.error = `Invalid temperature format: ${error.message}`;
            return null;
        }
        
        // Validate temperature range (sanity check)
        if (isNaN(temperature) || temperature < -50 || temperature > 70) {
            msg.error = `Temperature out of valid range: ${temperature}°C`;
            return null;
        }
        
        // Create standardized payload
        msg.payload = {
            temperature: temperature,
            location: location,
            sensor_id: sensorId,
            timestamp: new Date().toISOString(),
            unit: "celsius"
        };
        
        // Set standardized topic
        msg.topic = `validated/${location}/${sensorId}`;
        
        return msg;
        """
    )
    flow.add_node(data_validator, column=1)
    
    return data_validator
```

### Step 4: Implement Alert Generation

```python
def add_alert_system(flow):
    """Add temperature alert generation system."""
    
    alert_generator = Function(
        name="Temperature Alert Generator",
        func="""
        const temp = msg.payload.temperature;
        const location = msg.payload.location;
        const sensorId = msg.payload.sensor_id;
        
        // Define temperature thresholds by location
        const thresholds = {
            warehouse: { min: 15, max: 25, critical_min: 10, critical_max: 30 },
            office: { min: 20, max: 26, critical_min: 15, critical_max: 30 },
            outdoor: { min: -10, max: 40, critical_min: -20, critical_max: 50 }
        };
        
        const threshold = thresholds[location] || thresholds.office;
        let alertLevel = null;
        let message = null;
        
        // Check for critical alerts
        if (temp <= threshold.critical_min || temp >= threshold.critical_max) {
            alertLevel = "CRITICAL";
            message = `CRITICAL: ${location} sensor ${sensorId} reading ${temp}°C`;
        }
        // Check for warning alerts  
        else if (temp <= threshold.min || temp >= threshold.max) {
            alertLevel = "WARNING";
            message = `Warning: ${location} sensor ${sensorId} reading ${temp}°C`;
        }
        
        // If alert needed, create alert message
        if (alertLevel) {
            msg.alert = {
                level: alertLevel,
                message: message,
                temperature: temp,
                location: location,
                sensor_id: sensorId,
                timestamp: msg.payload.timestamp,
                thresholds: threshold
            };
            
            msg.topic = `alerts/${alertLevel.toLowerCase()}/${location}`;
        }
        
        // Always return the message (with or without alert)
        return msg;
        """,
        outputs=2  # Normal output + Alert output
    )
    flow.add_node(alert_generator, column=2)
    
    return alert_generator
```

### Step 5: Add Data Storage

```python
def add_data_storage(flow):
    """Add time-series database storage."""
    
    # Prepare data for InfluxDB
    influx_formatter = Change([
        {
            "t": "set",
            "p": "measurement",
            "pt": "msg",
            "to": "temperature",
            "tot": "str"
        },
        {
            "t": "set", 
            "p": "tags.location",
            "pt": "msg",
            "to": "payload.location",
            "tot": "msg"
        },
        {
            "t": "set",
            "p": "tags.sensor_id", 
            "pt": "msg",
            "to": "payload.sensor_id",
            "tot": "msg"
        },
        {
            "t": "set",
            "p": "fields.value",
            "pt": "msg", 
            "to": "payload.temperature",
            "tot": "msg"
        }
    ], name="Format for InfluxDB")
    flow.add_node(influx_formatter, column=3)
    
    # InfluxDB HTTP endpoint
    influxdb_storage = HTTPRequest(
        name="InfluxDB Storage",
        method="POST",
        url="http://influxdb.local:8086/write?db=temperature_monitoring",
        ret="txt"
    )
    flow.add_node(influxdb_storage, column=4)
    
    return influx_formatter, influxdb_storage
```

### Step 6: Add Notification System

```python
def add_notification_system(flow):
    """Add alert notification system."""
    
    # Format alerts for notification service
    notification_formatter = Function(
        name="Format Notifications",
        func="""
        // Only process messages with alerts
        if (!msg.alert) {
            return null;
        }
        
        const alert = msg.alert;
        
        // Create notification payload
        msg.payload = {
            title: `Temperature Alert: ${alert.level}`,
            message: alert.message,
            severity: alert.level,
            source: "Temperature Monitoring System",
            timestamp: alert.timestamp,
            details: {
                location: alert.location,
                sensor_id: alert.sensor_id,
                temperature: alert.temperature,
                thresholds: alert.thresholds
            }
        };
        
        // Set notification topic
        msg.topic = "notifications/temperature";
        
        return msg;
        """
    )
    flow.add_node(notification_formatter, column=3)
    
    # Notification service endpoint
    notification_service = HTTPRequest(
        name="Alert Notifications",
        method="POST",
        url="https://notifications.company.com/api/alerts",
        ret="obj"
    )
    flow.add_node(notification_service, column=4)
    
    return notification_formatter, notification_service
```

### Step 7: Connect Everything Together

```python
def connect_flow_components(flow, sensors, validator, alert_gen, storage, notifications):
    """Connect all flow components."""
    
    # Connect all sensors to the validator
    for sensor in sensors:
        flow.connect_nodes(sensor, validator)
    
    # Validator to alert generator
    flow.connect_nodes(validator, alert_gen)
    
    # Alert generator normal output to storage formatter
    influx_formatter, influx_storage = storage
    flow.connect_nodes(alert_gen, influx_formatter, output_index=0)
    flow.connect_nodes(influx_formatter, influx_storage)
    
    # Alert generator alert output to notification formatter  
    notif_formatter, notif_service = notifications
    flow.connect_nodes(alert_gen, notif_formatter, output_index=1)
    flow.connect_nodes(notif_formatter, notif_service)
```

### Step 8: Add Organization with Groups

```python
def organize_with_groups(flow, sensors, processing_nodes, output_nodes):
    """Organize nodes into logical groups."""
    
    # Input group
    input_group = Group("Temperature Sensors")
    input_group.add_nodes(sensors)
    flow.add_node(input_group)
    
    # Processing group
    processing_group = Group("Data Processing")
    processing_group.add_nodes(processing_nodes)
    flow.add_node(processing_group)
    
    # Output group
    output_group = Group("Data Storage & Alerts")
    output_group.add_nodes(output_nodes)
    flow.add_node(output_group)
```

## Complete Implementation

Here's the complete flow creation function:

??? example "Complete temperature_monitoring.py"
    ```python
    #!/usr/bin/env python3
    """
    Complete Temperature Monitoring Flow
    A production-ready IoT monitoring system.
    """
    
    from nodered_flowgen import (
        Flow, MQTTBroker, MQTTIn, Function, Change, HTTPRequest, Group
    )
    
    def create_temperature_monitoring_flow():
        """Create a complete temperature monitoring system."""
        
        # Step 1: Create the main flow
        flow = Flow(
            name="Temperature Monitoring System",
            columns=[100, 300, 500, 700, 900],
            vertical_spacing=100,
            y_offset=80
        )
        
        # Step 2: Add MQTT infrastructure
        mqtt_broker = MQTTBroker(
            name="Production IoT Broker",
            broker="mqtt.company.local",
            port=1883,
            clientid="temp_monitoring_system",
            keepalive=60,
            cleansession=True
        )
        flow.add_node(mqtt_broker)
        
        # Temperature sensors
        warehouse_temp = MQTTIn("warehouse/+/temperature", qos="1", 
                               broker=mqtt_broker.id, name="Warehouse Temperature")
        office_temp = MQTTIn("office/+/temperature", qos="1",
                            broker=mqtt_broker.id, name="Office Temperature") 
        outdoor_temp = MQTTIn("outdoor/+/temperature", qos="1",
                             broker=mqtt_broker.id, name="Outdoor Temperature")
        
        sensors = [warehouse_temp, office_temp, outdoor_temp]
        for sensor in sensors:
            flow.add_node(sensor, column=0)
        
        # Step 3: Data processing
        data_validator = Function(
            name="Validate Temperature Data",
            func="""
            // [Previous validation function code here]
            """
        )
        flow.add_node(data_validator, column=1)
        
        # Step 4: Alert generation
        alert_generator = Function(
            name="Temperature Alert Generator", 
            func="""
            // [Previous alert generation code here]
            """,
            outputs=2
        )
        flow.add_node(alert_generator, column=2)
        
        # Step 5: Data storage
        influx_formatter = Change([
            {"t": "set", "p": "measurement", "pt": "msg", "to": "temperature", "tot": "str"},
            {"t": "set", "p": "tags.location", "pt": "msg", "to": "payload.location", "tot": "msg"},
            {"t": "set", "p": "tags.sensor_id", "pt": "msg", "to": "payload.sensor_id", "tot": "msg"},
            {"t": "set", "p": "fields.value", "pt": "msg", "to": "payload.temperature", "tot": "msg"}
        ], name="Format for InfluxDB")
        flow.add_node(influx_formatter, column=3)
        
        influxdb_storage = HTTPRequest(
            name="InfluxDB Storage",
            method="POST", 
            url="http://influxdb.local:8086/write?db=temperature_monitoring",
            ret="txt"
        )
        flow.add_node(influxdb_storage, column=4)
        
        # Step 6: Notification system
        notification_formatter = Function(
            name="Format Notifications",
            func="""
            // [Previous notification formatting code here]
            """
        )
        flow.add_node(notification_formatter, column=3)
        
        notification_service = HTTPRequest(
            name="Alert Notifications",
            method="POST",
            url="https://notifications.company.com/api/alerts", 
            ret="obj"
        )
        flow.add_node(notification_service, column=4)
        
        # Step 7: Connect everything
        for sensor in sensors:
            flow.connect_nodes(sensor, data_validator)
        
        flow.connect_nodes(data_validator, alert_generator)
        flow.connect_nodes(alert_generator, influx_formatter, output_index=0)
        flow.connect_nodes(influx_formatter, influxdb_storage)
        flow.connect_nodes(alert_generator, notification_formatter, output_index=1)
        flow.connect_nodes(notification_formatter, notification_service)
        
        # Step 8: Organize with groups
        input_group = Group("Temperature Sensors")
        input_group.add_nodes(sensors)
        flow.add_node(input_group)
        
        processing_group = Group("Data Processing")
        processing_group.add_nodes([data_validator, alert_generator])
        flow.add_node(processing_group)
        
        output_group = Group("Data Storage & Alerts")
        output_group.add_nodes([influx_formatter, influxdb_storage, 
                               notification_formatter, notification_service])
        flow.add_node(output_group)
        
        return flow
    
    if __name__ == "__main__":
        # Generate the flow
        flow = create_temperature_monitoring_flow()
        
        # Save to file
        json_output = flow.generate_json()
        with open("temperature_monitoring_system.json", "w") as f:
            f.write(json_output)
        
        print("✅ Temperature Monitoring System generated!")
        print(f"📁 Saved to: temperature_monitoring_system.json")
        print(f"📊 Total nodes: {len(flow.nodes)}")
        print("🚀 Ready to import into Node-RED!")
    ```

## Testing Your Flow

### 1. Generate and Inspect

```bash
python temperature_monitoring.py
```

### 2. Import into Node-RED

1. Open Node-RED (`http://localhost:1880`)
2. Menu → Import → Select file
3. Choose `temperature_monitoring_system.json`
4. Click Import and Deploy

### 3. Test with Debug Nodes

Add debug nodes in Node-RED to monitor:
- Raw sensor data after MQTT inputs
- Validated data after the validator
- Alerts from the alert generator
- Formatted data before storage

### 4. Simulate Sensor Data

Use MQTT clients to send test data:

```bash
# Normal temperature
mosquitto_pub -h mqtt.company.local -t "warehouse/sensor01/temperature" -m "22.5"

# High temperature (should trigger warning)
mosquitto_pub -h mqtt.company.local -t "warehouse/sensor01/temperature" -m "28.0"

# Critical temperature (should trigger critical alert)
mosquitto_pub -h mqtt.company.local -t "warehouse/sensor01/temperature" -m "35.0"
```

## What You've Learned

By building this complete temperature monitoring system, you've learned:

- ✅ **Flow Structure** - How to organize complex flows with multiple columns
- ✅ **MQTT Configuration** - Setting up brokers and multiple sensor inputs
- ✅ **Data Processing** - Validating and transforming sensor data
- ✅ **Alert Logic** - Implementing threshold-based alerting
- ✅ **Multiple Outputs** - Using function nodes with multiple outputs
- ✅ **Data Storage** - Formatting data for time-series databases
- ✅ **Notifications** - Sending alerts to external services
- ✅ **Organization** - Using groups to organize complex flows
- ✅ **Real-world Patterns** - Building production-ready IoT systems

## Next Steps

Now that you've built your first complete flow:

1. **Explore [Node Types](../user-guide/nodes.md)** - Learn about all available nodes
2. **Study [Subflows](../user-guide/subflows.md)** - Create reusable components  
3. **Review [Examples](../examples/index.md)** - See more patterns and use cases
4. **Practice** - Build your own flows for different scenarios

🎉 **Congratulations!** You've successfully created a sophisticated Node-RED flow using the library. You're now ready to build complex IoT and automation systems with confidence!