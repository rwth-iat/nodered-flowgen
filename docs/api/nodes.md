# Node Types

All available Node-RED node implementations provided by the library.

## MQTT Nodes

### MQTTBroker

::: nodered_flowgen.nodes.MQTTBroker
    options:
      show_root_heading: true
      show_source: true

### MQTTIn

::: nodered_flowgen.nodes.MQTTIn
    options:
      show_root_heading: true
      show_source: true

## Trigger Nodes

### Inject

::: nodered_flowgen.nodes.Inject
    options:
      show_root_heading: true
      show_source: true

## HTTP Nodes

### HTTPRequest

::: nodered_flowgen.nodes.HTTPRequest
    options:
      show_root_heading: true
      show_source: true

## Data Processing Nodes

### Function

::: nodered_flowgen.nodes.Function
    options:
      show_root_heading: true
      show_source: true

### Change

::: nodered_flowgen.nodes.Change
    options:
      show_root_heading: true
      show_source: true

### Json

::: nodered_flowgen.nodes.Json
    options:
      show_root_heading: true
      show_source: true

## OPC UA Nodes

### OpcUaEndpoint

::: nodered_flowgen.nodes.OpcUaEndpoint
    options:
      show_root_heading: true
      show_source: true

### OpcUaItem

::: nodered_flowgen.nodes.OpcUaItem
    options:
      show_root_heading: true
      show_source: true

### OpcUaClient

::: nodered_flowgen.nodes.OpcUaClient
    options:
      show_root_heading: true
      show_source: true

## Organization Nodes

### Group

::: nodered_flowgen.nodes.Group
    options:
      show_root_heading: true
      show_source: true

## Usage Examples

### MQTT Setup

```python
from nodered_flowgen import MQTTBroker, MQTTIn, Flow

# Create flow
flow = Flow("MQTT Example")

# Configure broker with TLS
broker = MQTTBroker(
    name="Secure MQTT",
    broker="mqtt.example.com",
    port=8883,
    usetls=True,
    clientid="my_client"
)
flow.add_node(broker)

# Multiple MQTT inputs
temp_sensor = MQTTIn("sensors/+/temperature", qos="1", broker=broker.id)
humidity_sensor = MQTTIn("sensors/+/humidity", qos="1", broker=broker.id)

flow.add_node(temp_sensor, column=0)
flow.add_node(humidity_sensor, column=0)
```

### HTTP Requests

```python
from nodered_flowgen import HTTPRequest

# GET request
get_api = HTTPRequest("GET", "https://api.weather.com/current")

# POST with custom headers
post_api = HTTPRequest(
    method="POST",
    url="https://webhook.site/unique-id",
    headers=[
        {"Authorization": "Bearer token123"},
        {"Content-Type": "application/json"}
    ],
    ret="obj"
)
```

### Data Processing Pipeline

```python
from nodered_flowgen import Function, Change, Json

# Parse JSON data
json_parser = Json(action="obj")

# Transform data structure
transformer = Change([
    {
        "t": "set",
        "p": "payload.timestamp", 
        "pt": "msg",
        "to": "",
        "tot": "date"
    },
    {
        "t": "set",
        "p": "topic",
        "pt": "msg", 
        "to": "processed/data",
        "tot": "str"
    }
])

# Custom processing function
processor = Function(
    name="Data Processor",
    func="""
    // Validate input
    if (!msg.payload || typeof msg.payload !== 'object') {
        return null;
    }
    
    // Enrich data
    msg.payload.processed_at = new Date().toISOString();
    msg.payload.source = "nodered-flowgen";
    
    // Add computed fields
    if (msg.payload.temperature) {
        msg.payload.temp_fahrenheit = (msg.payload.temperature * 9/5) + 32;
    }
    
    return msg;
    """
)
```

### OPC UA Polling

```python
from nodered_flowgen import Inject, OpcUaEndpoint, OpcUaItem, OpcUaClient, Flow

flow = Flow("OPC UA Example")

# Shared connection config (no 'z' property, like mqtt-broker)
endpoint = OpcUaEndpoint(endpoint="opc.tcp://localhost:4840", name="PLC")
flow.add_node(endpoint)

# Trigger a read every 5 seconds
poll_trigger = Inject(payload="", payload_type="date", repeat="5")
flow.add_node(poll_trigger, column=0)

# Item to read and the client that performs the read
item = OpcUaItem(item="ns=2;s=Device.Value", datatype="Double")
client = OpcUaClient(endpoint=endpoint.id, action="read")
flow.add_node(item, column=0)
flow.add_node(client, column=1)

poll_trigger.add_wire(client)
item.add_wire(client)
```

### Node Organization

```python
from nodered_flowgen import Group, Flow

# Create groups for organization
flow = Flow("Organized Flow")

# Input group
input_group = Group("Data Inputs")
input_group.add_nodes([mqtt_sensor1, mqtt_sensor2, http_input])
flow.add_node(input_group)

# Processing group  
processing_group = Group("Data Processing")
processing_group.add_nodes([json_parser, transformer, processor])
flow.add_node(processing_group)

# Output group
output_group = Group("Data Outputs")
output_group.add_nodes([database_output, api_output])
flow.add_node(output_group)
```

## Node Configuration Reference

### MQTT Quality of Service

| QoS | Description | Use Case |
|-----|-------------|----------|
| `"0"` | At most once | High-frequency, non-critical data |
| `"1"` | At least once | Important data, duplicates OK |
| `"2"` | Exactly once | Critical data, no duplicates |

### HTTP Methods

| Method | Purpose | Body | Idempotent |
|--------|---------|------|------------|
| `GET` | Retrieve data | No | Yes |
| `POST` | Create/submit | Yes | No |
| `PUT` | Update/replace | Yes | Yes |
| `DELETE` | Remove | No | Yes |
| `PATCH` | Partial update | Yes | No |

### Change Node Rules

Common change rule patterns:

```python
# Set a static value
{"t": "set", "p": "topic", "pt": "msg", "to": "output/topic", "tot": "str"}

# Set from another message property
{"t": "set", "p": "newProp", "pt": "msg", "to": "oldProp", "tot": "msg"}

# Set current timestamp
{"t": "set", "p": "timestamp", "pt": "msg", "to": "", "tot": "date"}

# Delete a property
{"t": "delete", "p": "unwanted", "pt": "msg"}

# Move a property
{"t": "move", "p": "newLocation", "pt": "msg", "to": "oldLocation", "tot": "msg"}
```

### Function Node Best Practices

```javascript
// Always validate input
if (!msg.payload) {
    return null; // Stop processing
}

// Handle errors gracefully
try {
    const data = JSON.parse(msg.payload);
    // Process data...
} catch (error) {
    msg.error = error.message;
    return msg;
}

// Multiple outputs
if (condition) {
    return [msg, null]; // First output
} else {
    return [null, msg]; // Second output
}

// Clone messages for multiple outputs
const output1 = {...msg, topic: "output1"};
const output2 = {...msg, topic: "output2"};
return [output1, output2];
```