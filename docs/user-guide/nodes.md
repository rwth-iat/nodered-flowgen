# Node Types

Complete guide to all available Node-RED node types and their usage patterns.

## Node Categories

### Input Nodes
Nodes that receive data from external sources.

### Processing Nodes  
Nodes that transform, validate, or route data.

### Output Nodes
Nodes that send data to external destinations.

### Configuration Nodes
Nodes that provide configuration for other nodes.

---

## Input Nodes

### MQTT Input

Subscribe to MQTT topics for IoT and messaging applications.

```python
from nodered_flowgen import MQTTIn, MQTTBroker

# Create MQTT broker configuration
broker = MQTTBroker(
    name="Local Broker",
    broker="localhost",
    port=1883,
    username="user",
    password="pass"
)

# Single topic subscription
temp_sensor = MQTTIn(
    topic="sensors/temperature",
    qos="1",
    broker=broker.id,
    name="Temperature Sensor"
)

# Wildcard topic subscription
all_sensors = MQTTIn(
    topic="sensors/+",  # Single level wildcard
    qos="2",
    broker=broker.id,
    name="All Sensors"
)

# Multi-level wildcard
all_building_data = MQTTIn(
    topic="building/#",  # Multi-level wildcard
    qos="0",
    broker=broker.id,
    name="All Building Data"
)
```

**Common Use Cases:**
- IoT sensor data collection
- Inter-service messaging
- Real-time event streams
- Device status monitoring

**QoS Levels:**
- `"0"`: At most once (fire and forget)
- `"1"`: At least once (acknowledged delivery)
- `"2"`: Exactly once (assured delivery)

### HTTP Input

Create HTTP endpoints for REST APIs and webhooks.

```python
from nodered_flowgen import HTTPIn

# Simple GET endpoint
api_get = HTTPIn(
    method="GET",
    url="/api/status",
    name="Status API"
)

# POST endpoint for data submission
api_post = HTTPIn(
    method="POST",
    url="/api/data",
    name="Data Submission API"
)

# Webhook endpoint
webhook = HTTPIn(
    method="POST",
    url="/webhook/github",
    name="GitHub Webhook"
)

# Parameterized endpoint
user_api = HTTPIn(
    method="GET",
    url="/api/users/:id",
    name="User API"
)
```

**Common Use Cases:**
- REST API endpoints
- Webhook receivers
- Form submissions
- File uploads
- Authentication endpoints

### Inject

Manually or periodically trigger a flow, optionally with a fixed payload.

```python
from nodered_flowgen import Inject

# Fire once shortly after deploy
startup_trigger = Inject(once=True, once_delay=0.5)

# Repeat every 5 seconds with a timestamp payload
poll_trigger = Inject(
    payload="",
    payload_type="date",
    repeat="5"
)

# Inject a fixed string payload on manual click
manual_trigger = Inject(payload="run", payload_type="str")
```

**Common Use Cases:**
- Triggering periodic polling (e.g. OPC UA reads)
- Manual flow testing
- Sending a fixed value or timestamp on deploy

---

## Processing Nodes

### Function Node

Execute custom JavaScript code for data processing.

```python
from nodered_flowgen import Function

# Simple data transformation
data_transformer = Function(
    name="Data Transformer",
    func="""
    // Transform temperature from Celsius to Fahrenheit
    if (msg.payload.temperature !== undefined) {
        msg.payload.temperature_f = (msg.payload.temperature * 9/5) + 32;
    }
    
    // Add timestamp
    msg.payload.processed_at = new Date().toISOString();
    
    return msg;
    """
)

# Conditional processing with multiple outputs
conditional_router = Function(
    name="Conditional Router",
    func="""
    const temp = msg.payload.temperature;
    
    if (temp > 30) {
        msg.payload.alert = "High temperature detected";
        return [msg, null, null];  // Output 0: High temp
    } else if (temp < 10) {
        msg.payload.alert = "Low temperature detected";
        return [null, msg, null];  // Output 1: Low temp
    } else {
        return [null, null, msg];  // Output 2: Normal temp
    }
    """,
    outputs=3
)

# Data validation
validator = Function(
    name="Data Validator",
    func="""
    const errors = [];
    
    // Check required fields
    if (!msg.payload.id) errors.push("Missing ID");
    if (!msg.payload.timestamp) errors.push("Missing timestamp");
    if (typeof msg.payload.value !== 'number') errors.push("Invalid value type");
    
    if (errors.length > 0) {
        msg.payload = {
            error: "Validation failed",
            details: errors,
            original: msg.payload
        };
        return [null, msg];  // Error output
    }
    
    msg.payload.validated = true;
    return [msg, null];  // Success output
    """,
    outputs=2
)

# Aggregation logic
aggregator = Function(
    name="Data Aggregator",
    func="""
    // Use flow context to store data
    let buffer = flow.get('aggregation_buffer') || [];
    
    // Add current message to buffer
    buffer.push({
        value: msg.payload.value,
        timestamp: msg.payload.timestamp || new Date().toISOString()
    });
    
    // Check if we have enough data points
    if (buffer.length >= 10) {
        // Calculate statistics
        const values = buffer.map(item => item.value);
        const average = values.reduce((a, b) => a + b, 0) / values.length;
        const min = Math.min(...values);
        const max = Math.max(...values);
        
        msg.payload = {
            type: 'aggregated',
            count: buffer.length,
            average: average,
            min: min,
            max: max,
            period_start: buffer[0].timestamp,
            period_end: buffer[buffer.length - 1].timestamp
        };
        
        // Clear buffer
        flow.set('aggregation_buffer', []);
        return msg;
    }
    
    // Store updated buffer
    flow.set('aggregation_buffer', buffer);
    return null;  // Don't output until we have enough data
    """
)
```

**JavaScript Context Variables:**
- `msg`: Current message object
- `node`: Current node object
- `context`: Node-specific storage
- `flow`: Flow-specific storage
- `global`: Global storage

### Change Node

Modify message properties without custom JavaScript.

```python
from nodered_flowgen import Change

# Simple property setting
property_setter = Change([
    {
        "t": "set",
        "p": "payload.source",
        "pt": "msg",
        "to": "sensor-network",
        "tot": "str"
    },
    {
        "t": "set",
        "p": "payload.timestamp",
        "pt": "msg",
        "to": "",
        "tot": "date"
    }
])

# Property manipulation
data_enricher = Change([
    # Copy value to new property
    {
        "t": "set",
        "p": "payload.original_value",
        "pt": "msg",
        "to": "payload.value",
        "tot": "msg"
    },
    # Set from environment variable
    {
        "t": "set",
        "p": "payload.environment",
        "pt": "msg",
        "to": "NODE_ENV",
        "tot": "env"
    },
    # Delete sensitive property
    {
        "t": "delete",
        "p": "payload.password",
        "pt": "msg"
    },
    # Move property
    {
        "t": "move",
        "p": "payload.temp",
        "pt": "msg",
        "to": "payload.temperature",
        "tot": "msg"
    }
])

# String manipulation
string_processor = Change([
    # Convert to uppercase
    {
        "t": "set",
        "p": "payload.status",
        "pt": "msg",
        "to": "$uppercase(payload.status)",
        "tot": "jsonata"
    },
    # Format string
    {
        "t": "set",
        "p": "topic",
        "pt": "msg",
        "to": "processed/" & payload.device_id,
        "tot": "jsonata"
    }
])
```

**Operation Types:**
- `"set"`: Set property value
- `"change"`: Search and replace in string
- `"delete"`: Remove property
- `"move"`: Move property to new location

**Value Types:**
- `"str"`: String literal
- `"num"`: Number literal
- `"bool"`: Boolean literal
- `"date"`: Current timestamp
- `"msg"`: Value from message property
- `"flow"`: Value from flow context
- `"global"`: Value from global context
- `"env"`: Environment variable
- `"jsonata"`: JSONata expression

### JSON Node

Convert between JSON strings and JavaScript objects.

```python
from nodered_flowgen import Json

# Convert JSON string to object
json_parser = Json(
    action="obj",  # String to Object
    name="Parse JSON"
)

# Convert object to JSON string
json_stringifier = Json(
    action="str",  # Object to String
    name="Stringify JSON"
)

# Auto-detect conversion (default)
auto_converter = Json(
    action="",  # Auto-detect
    name="Auto JSON Converter"
)
```

**Actions:**
- `"obj"`: Always convert to JavaScript object
- `"str"`: Always convert to JSON string
- `""`: Auto-detect (string→object, object→string)

---

## Output Nodes

### HTTP Request

Make HTTP requests to external APIs and services.

```python
from nodered_flowgen import HTTPRequest

# Simple GET request
api_get = HTTPRequest(
    method="GET",
    url="https://api.example.com/status",
    name="Check API Status"
)

# POST with JSON data
api_post = HTTPRequest(
    method="POST",
    url="https://api.example.com/data",
    headers={
        "Content-Type": "application/json",
        "Authorization": "Bearer {token}"
    },
    name="Submit Data"
)

# PUT request with custom headers
api_put = HTTPRequest(
    method="PUT",
    url="https://api.example.com/users/123",
    headers={
        "Content-Type": "application/json",
        "X-API-Key": "your-api-key",
        "User-Agent": "NodeRED-FlowGen/1.0"
    },
    name="Update User"
)

# DELETE request
api_delete = HTTPRequest(
    method="DELETE",
    url="https://api.example.com/items/456",
    headers={
        "Authorization": "Bearer {token}"
    },
    name="Delete Item"
)

# Request with dynamic URL (uses msg.url)
dynamic_request = HTTPRequest(
    method="POST",
    url="",  # Empty URL means use msg.url
    headers={"Content-Type": "application/json"},
    name="Dynamic API Call"
)
```

**Common Patterns:**

```python
# Webhook notification
slack_webhook = HTTPRequest(
    method="POST",
    url="https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
    headers={"Content-Type": "application/json"},
    name="Slack Notification"
)

# Database API call
database_insert = HTTPRequest(
    method="POST",
    url="https://database.example.com/api/records",
    headers={
        "Content-Type": "application/json",
        "X-Database-Key": "your-db-key"
    },
    name="Insert Database Record"
)

# File upload
file_upload = HTTPRequest(
    method="POST",
    url="https://storage.example.com/upload",
    headers={
        "Authorization": "Bearer {token}"
    },
    name="Upload File"
)
```

### MQTT Output

Publish messages to MQTT topics.

```python
from nodered_flowgen import MQTTOut

# Simple MQTT publish
sensor_publisher = MQTTOut(
    topic="sensors/processed",
    qos="1",
    broker=broker.id,
    name="Publish Sensor Data"
)

# Dynamic topic (uses msg.topic)
dynamic_publisher = MQTTOut(
    topic="",  # Empty topic means use msg.topic
    qos="2",
    broker=broker.id,
    name="Dynamic Topic Publisher"
)

# Status publisher
status_publisher = MQTTOut(
    topic="system/status",
    qos="0",
    broker=broker.id,
    retain=True,  # Retain last message
    name="System Status"
)
```

**Publishing Patterns:**

```python
# Device status updates
device_status = MQTTOut(
    topic="devices/{device_id}/status",
    qos="1",
    broker=broker.id,
    retain=True,
    name="Device Status Updates"
)

# Event notifications
event_notifier = MQTTOut(
    topic="events/notifications",
    qos="0",
    broker=broker.id,
    name="Event Notifications"
)

# Command responses
command_response = MQTTOut(
    topic="commands/responses",
    qos="2",
    broker=broker.id,
    name="Command Responses"
)
```

---

## Configuration Nodes

### MQTT Broker

Provides MQTT connection configuration for MQTT nodes.

```python
from nodered_flowgen import MQTTBroker

# Local broker
local_broker = MQTTBroker(
    name="Local MQTT",
    broker="localhost",
    port=1883
)

# Remote broker with authentication
cloud_broker = MQTTBroker(
    name="Cloud MQTT",
    broker="mqtt.cloud-provider.com",
    port=8883,
    username="your-username",
    password="your-password",
    use_tls=True
)

# IoT platform broker
iot_broker = MQTTBroker(
    name="IoT Platform",
    broker="iot-platform.company.com",
    port=1883,
    username="device-id",
    password="device-token",
    client_id="nodered-flow-generator"
)
```

**Configuration Options:**
- `name`: Display name for the broker
- `broker`: Hostname or IP address
- `port`: Port number (1883 for plain, 8883 for TLS)
- `username`: Authentication username
- `password`: Authentication password
- `use_tls`: Enable TLS encryption
- `client_id`: MQTT client identifier

### OPC UA Endpoint, Item and Client

Read or subscribe to tags on an OPC UA server, using
[`node-red-contrib-opcua`](https://flows.nodered.org/node/node-red-contrib-opcua).

- `OpcUaEndpoint` is a **configuration node** (like `MQTTBroker`) describing
  the server connection. It is shared across nodes and is not pinned to a
  single flow tab.
- `OpcUaItem` defines a single NodeId to read.
- `OpcUaClient` performs the read/subscribe/monitor action against the
  endpoint, using one or more `OpcUaItem` nodes as input.

```python
from nodered_flowgen import OpcUaEndpoint, OpcUaItem, OpcUaClient, Inject, Flow

flow = Flow("OPC UA Example")

# Shared connection configuration
endpoint = OpcUaEndpoint(
    endpoint="opc.tcp://localhost:4840",
    name="PLC"
)
flow.add_node(endpoint)

# Periodically trigger a read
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

**Configuration Options:**
- `OpcUaEndpoint(endpoint, name)`: server URL (e.g. `opc.tcp://host:4840`) and display name
- `OpcUaItem(item, datatype)`: OPC UA NodeId (e.g. `ns=2;s=0:Device/Value`) and data type (`Double`, `Float`, `Int32`, `String`, ...)
- `OpcUaClient(endpoint, action)`: id of the `OpcUaEndpoint` config node and action (`read`, `subscribe`, `monitor`)

---

## Organizational Nodes

### Group Node

Visually group related nodes in the flow editor.

```python
from nodered_flowgen import Group

# Create nodes first
input_node = MQTTIn("sensors/temp")
processor = Function(func="return msg;")
output_node = HTTPRequest("POST", "https://api.com")

# Create group
sensor_group = Group(
    name="Temperature Processing",
    style={
        "color": "#a4a4a4",
        "stroke": "#999999",
        "fill": "#ffffff",
        "fill-opacity": "0.5"
    }
)

# Add nodes to group
sensor_group.add_nodes([input_node, processor, output_node])

# Add to flow
flow.add_node(sensor_group)
flow.add_node(input_node, column=0)
flow.add_node(processor, column=1)
flow.add_node(output_node, column=2)
```

**Styling Options:**
- `color`: Text color
- `stroke`: Border color
- `fill`: Background color
- `fill-opacity`: Background transparency
- `stroke-width`: Border width
- `stroke-dasharray`: Border dash pattern

---

## Advanced Node Patterns

### Multi-Stage Processing Pipeline

```python
def create_processing_pipeline():
    flow = Flow("Data Processing Pipeline", columns=[80, 220, 360, 500, 640])
    
    # Stage 1: Input validation
    input_validator = Function(
        name="Input Validator",
        func="""
        const required = ['id', 'timestamp', 'value'];
        const missing = required.filter(field => !(field in msg.payload));
        
        if (missing.length > 0) {
            msg.payload = {
                error: 'Validation failed',
                missing_fields: missing,
                original: msg.payload
            };
            return [null, msg];  // Error output
        }
        
        return [msg, null];  // Success output
        """,
        outputs=2
    )
    
    # Stage 2: Data enrichment
    data_enricher = Function(
        name="Data Enricher",
        func="""
        // Add computed properties
        msg.payload.received_at = new Date().toISOString();
        msg.payload.source = 'pipeline';
        
        // Convert timestamp if needed
        if (typeof msg.payload.timestamp === 'string') {
            msg.payload.timestamp = new Date(msg.payload.timestamp).toISOString();
        }
        
        return msg;
        """
    )
    
    # Stage 3: Business logic
    business_processor = Function(
        name="Business Logic",
        func="""
        const value = parseFloat(msg.payload.value);
        
        // Calculate derived values
        msg.payload.category = value > 100 ? 'high' : value > 50 ? 'medium' : 'low';
        msg.payload.normalized = Math.max(0, Math.min(100, value));
        
        // Add metadata
        msg.payload.processing_version = '1.0';
        
        return msg;
        """
    )
    
    # Stage 4: Output routing
    output_router = Function(
        name="Output Router",
        func="""
        const category = msg.payload.category;
        
        switch(category) {
            case 'high':
                return [msg, null, null];  // Priority processing
            case 'medium':
                return [null, msg, null];  // Standard processing
            default:
                return [null, null, msg];  // Batch processing
        }
        """,
        outputs=3
    )
    
    # Output endpoints
    priority_output = HTTPRequest(
        "POST", "https://priority.api.com",
        name="Priority API"
    )
    
    standard_output = HTTPRequest(
        "POST", "https://standard.api.com",
        name="Standard API"
    )
    
    batch_output = MQTTOut(
        "batch/processing",
        qos="1",
        name="Batch Queue"
    )
    
    # Error handler
    error_logger = HTTPRequest(
        "POST", "https://errors.api.com",
        name="Error Logger"
    )
    
    # Add nodes to flow
    flow.add_node(input_validator, column=0)
    flow.add_node(data_enricher, column=1)
    flow.add_node(business_processor, column=2)
    flow.add_node(output_router, column=3)
    
    flow.add_node(priority_output, column=4)
    flow.add_node(standard_output, column=4)
    flow.add_node(batch_output, column=4)
    flow.add_node(error_logger, column=4)
    
    # Connect the pipeline
    flow.connect_nodes(input_validator, data_enricher, output_index=0)
    flow.connect_nodes(input_validator, error_logger, output_index=1)
    
    flow.connect_nodes(data_enricher, business_processor)
    flow.connect_nodes(business_processor, output_router)
    
    flow.connect_nodes(output_router, priority_output, output_index=0)
    flow.connect_nodes(output_router, standard_output, output_index=1)
    flow.connect_nodes(output_router, batch_output, output_index=2)
    
    return flow
```

### Event-Driven Message Processing

```python
def create_event_processor():
    flow = Flow("Event Processor", columns=[70, 200, 330, 460, 590])
    
    # Event classifier
    event_classifier = Function(
        name="Event Classifier",
        func="""
        const eventType = msg.payload.type || 'unknown';
        const priority = msg.payload.priority || 'normal';
        
        // Set routing topic
        msg.topic = `events/${eventType}/${priority}`;
        
        // Add classification metadata
        msg.payload.classified_at = new Date().toISOString();
        msg.payload.event_id = msg.payload.id || require('crypto').randomUUID();
        
        return msg;
        """
    )
    
    # Event filters
    critical_filter = Function(
        name="Critical Filter",
        func="""
        if (msg.payload.priority === 'critical') {
            return msg;
        }
        return null;
        """
    )
    
    normal_filter = Function(
        name="Normal Filter",
        func="""
        if (msg.payload.priority !== 'critical') {
            return msg;
        }
        return null;
        """
    )
    
    # Event processors
    critical_processor = Function(
        name="Critical Processor",
        func="""
        // Immediate processing for critical events
        msg.payload.escalated = true;
        msg.payload.sla = '5_minutes';
        msg.payload.processed_at = new Date().toISOString();
        
        return msg;
        """
    )
    
    batch_processor = Function(
        name="Batch Processor",
        func="""
        // Batch processing for normal events
        const batchKey = `batch_${new Date().getHours()}`;
        let batch = flow.get(batchKey) || [];
        
        batch.push(msg.payload);
        flow.set(batchKey, batch);
        
        if (batch.length >= 10) {
            msg.payload = {
                type: 'batch',
                events: batch,
                count: batch.length,
                batch_id: require('crypto').randomUUID()
            };
            
            flow.set(batchKey, []);
            return msg;
        }
        
        return null;
        """
    )
    
    # Event handlers
    alert_handler = HTTPRequest(
        "POST", "https://alerts.company.com/api/critical",
        headers={"Content-Type": "application/json"},
        name="Alert Handler"
    )
    
    analytics_handler = HTTPRequest(
        "POST", "https://analytics.company.com/api/batch",
        headers={"Content-Type": "application/json"},
        name="Analytics Handler"
    )
    
    # Add nodes
    flow.add_node(event_classifier, column=0)
    flow.add_node(critical_filter, column=1)
    flow.add_node(normal_filter, column=1)
    flow.add_node(critical_processor, column=2)
    flow.add_node(batch_processor, column=2)
    flow.add_node(alert_handler, column=3)
    flow.add_node(analytics_handler, column=3)
    
    # Connect nodes
    flow.connect_nodes(event_classifier, critical_filter)
    flow.connect_nodes(event_classifier, normal_filter)
    flow.connect_nodes(critical_filter, critical_processor)
    flow.connect_nodes(normal_filter, batch_processor)
    flow.connect_nodes(critical_processor, alert_handler)
    flow.connect_nodes(batch_processor, analytics_handler)
    
    return flow
```

## Node Selection Guidelines

### Input Node Selection

| Use Case | Recommended Node | Why |
|----------|------------------|-----|
| IoT sensors | MQTT Input | Lightweight, real-time messaging |
| REST APIs | HTTP Input | Standard web interface |
| File uploads | HTTP Input | Built-in multipart support |
| Real-time events | MQTT Input | Low latency, persistent connections |
| Webhooks | HTTP Input | Standard webhook format |

### Processing Node Selection

| Use Case | Recommended Node | Why |
|----------|------------------|-----|
| Simple transformations | Change Node | No custom code needed |
| Complex logic | Function Node | Full JavaScript capabilities |
| JSON parsing | JSON Node | Optimized for JSON operations |
| Data validation | Function Node | Custom validation logic |
| Routing/filtering | Function Node | Conditional logic support |

### Output Node Selection

| Use Case | Recommended Node | Why |
|----------|------------------|-----|
| API calls | HTTP Request | Full HTTP feature support |
| IoT commands | MQTT Output | Device-friendly protocol |
| Database operations | HTTP Request | REST API to database |
| File storage | HTTP Request | Upload to cloud storage |
| Notifications | HTTP Request | Webhook-based services |

## Performance Considerations

### Function Node Optimization

```python
# Good: Efficient function
efficient_processor = Function(
    func="""
    // Pre-compiled regex
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    
    // Direct property access
    const { email, name } = msg.payload;
    
    if (emailRegex.test(email)) {
        msg.payload.valid = true;
    }
    
    return msg;
    """
)

# Avoid: Inefficient function
inefficient_processor = Function(
    func="""
    // Compiling regex every time
    const emailRegex = new RegExp('^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$');
    
    // Unnecessary JSON operations
    const data = JSON.parse(JSON.stringify(msg.payload));
    
    // Memory leak potential
    global.set('temp_data_' + Date.now(), data);
    
    return msg;
    """
)
```

### Memory Management

```python
# Good: Bounded context usage
memory_safe = Function(
    func="""
    const MAX_BUFFER_SIZE = 100;
    let buffer = context.get('buffer') || [];
    
    buffer.push(msg.payload);
    
    // Prevent memory growth
    if (buffer.length > MAX_BUFFER_SIZE) {
        buffer = buffer.slice(-MAX_BUFFER_SIZE);
    }
    
    context.set('buffer', buffer);
    return msg;
    """
)
```

## Best Practices

### 1. Node Naming

```python
# Good: Descriptive names
temp_sensor = MQTTIn("sensors/temperature", name="Temperature Sensor Input")
temp_validator = Function(func="/* validation */", name="Temperature Data Validator")
temp_alerter = HTTPRequest("POST", "https://alerts.com", name="Temperature Alert Sender")

# Avoid: Generic names
node1 = MQTTIn("topic1")
node2 = Function(func="code")
node3 = HTTPRequest("POST", "url")
```

### 2. Error Handling

```python
# Include error handling in Function nodes
robust_processor = Function(
    func="""
    try {
        // Main processing logic
        const result = processData(msg.payload);
        msg.payload = result;
        return [msg, null];  // Success output
        
    } catch (error) {
        msg.payload = {
            error: error.message,
            original: msg.payload,
            timestamp: new Date().toISOString()
        };
        return [null, msg];  // Error output
    }
    
    function processData(data) {
        // Processing implementation
        return data;
    }
    """,
    outputs=2
)
```

### 3. Configuration Management

```python
# Use configuration objects
CONFIG = {
    'mqtt_broker': {
        'host': 'localhost',
        'port': 1883,
        'username': 'user',
        'password': 'pass'
    },
    'api_endpoints': {
        'production': 'https://api.prod.com',
        'staging': 'https://api.staging.com'
    }
}

# Create nodes with configuration
broker = MQTTBroker(
    name="Production MQTT",
    **CONFIG['mqtt_broker']
)

api_call = HTTPRequest(
    "POST",
    CONFIG['api_endpoints']['production'],
    name="Production API"
)
```

## Next Steps

- **[Subflows](subflows.md)** - Create reusable node combinations
- **[Grid Layout](layout.md)** - Master advanced positioning
- **[Error Handling](error-handling.md)** - Implement robust error handling
- **[Examples](../examples/index.md)** - See complete implementation examples