# Flow Management

Learn to create, organize, and manage Node-RED flows with the grid layout system.

## Creating Flows

### Basic Flow Creation

```python
from nodered_flowgen import Flow

# Simple flow with default settings
flow = Flow("My First Flow")

# Flow with custom layout
advanced_flow = Flow(
    name="Advanced Pipeline",
    columns=[80, 280, 480, 680],  # 4 columns with custom spacing
    x_offset=50,                  # Left margin
    y_offset=120,                 # Top margin
    vertical_spacing=100          # Space between rows
)
```

### Flow Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str` | Required | Flow display name |
| `columns` | `List[int]` | `[170, 400, 770]` | X positions for columns |
| `x_offset` | `int` | `40` | Left margin offset |
| `y_offset` | `int` | `40` | Top margin offset |
| `vertical_spacing` | `int` | `120` | Vertical space between nodes |

## Grid Layout System

### Understanding the Grid

The grid system provides automatic node positioning:

```python
# Define a 5-column layout
flow = Flow(
    "Production Pipeline",
    columns=[100, 250, 400, 550, 700]
)

# Visual representation:
# Column:  0     1     2     3     4
# X-pos:  100   250   400   550   700
#         |     |     |     |     |
# Row 0:  [N]   [N]   [N]   [N]   [N]  <- y = y_offset
# Row 1:  [N]   [N]   [N]   [N]   [N]  <- y = y_offset + vertical_spacing
# Row 2:  [N]   [N]   [N]   [N]   [N]  <- y = y_offset + (2 * vertical_spacing)
```

### Column Assignment Strategies

#### Data Flow Direction

```python
# Left-to-right data flow
flow = Flow("ETL Pipeline", columns=[100, 300, 500, 700])

# Column 0: Data Sources
sensor_data = MQTTIn("sensors/+")
api_data = HTTPIn(method="POST", url="/data")
flow.add_node(sensor_data, column=0)
flow.add_node(api_data, column=0)

# Column 1: Data Validation
validator = Function(func="/* validation logic */")
flow.add_node(validator, column=1)

# Column 2: Data Processing 
processor = Function(func="/* processing logic */")
flow.add_node(processor, column=2)

# Column 3: Data Outputs
api_output = HTTPRequest("POST", "https://api.example.com")
database_output = HTTPRequest("POST", "https://db.example.com")
flow.add_node(api_output, column=3)
flow.add_node(database_output, column=3)
```

#### Functional Grouping

```python
# Group by function rather than flow
flow = Flow("Multi-System Integration", columns=[80, 200, 320, 440, 560])

# Column 0: External Inputs
mqtt_in = MQTTIn("external/data")
http_in = HTTPIn("/webhook")
flow.add_node(mqtt_in, column=0)
flow.add_node(http_in, column=0)

# Column 1: Authentication/Security
auth_check = Function(func="/* auth logic */")
rate_limiter = Function(func="/* rate limiting */")
flow.add_node(auth_check, column=1)
flow.add_node(rate_limiter, column=1)

# Column 2: Business Logic
business_processor = Function(func="/* business rules */")
data_enricher = Function(func="/* data enrichment */")
flow.add_node(business_processor, column=2)
flow.add_node(data_enricher, column=2)

# Column 3: External Services
payment_api = HTTPRequest("POST", "https://payments.com")
notification_api = HTTPRequest("POST", "https://notify.com")
flow.add_node(payment_api, column=3)
flow.add_node(notification_api, column=3)

# Column 4: Storage/Logging
database_write = HTTPRequest("POST", "https://db.com")
audit_log = HTTPRequest("POST", "https://audit.com")
flow.add_node(database_write, column=4)
flow.add_node(audit_log, column=4)
```

## Node Management

### Adding Nodes

```python
from nodered_flowgen import Function, MQTTIn, HTTPRequest

flow = Flow("Node Management Example")

# Add node to specific column
input_node = MQTTIn("data/input")
node_id = flow.add_node(input_node, column=0)
print(f"Added node with ID: {node_id}")

# Add multiple nodes to same column (stacked vertically)
processor1 = Function(func="/* processor 1 */")
processor2 = Function(func="/* processor 2 */")
processor3 = Function(func="/* processor 3 */")

flow.add_node(processor1, column=1)  # Row 0 in column 1
flow.add_node(processor2, column=1)  # Row 1 in column 1
flow.add_node(processor3, column=1)  # Row 2 in column 1

# Add output node
output_node = HTTPRequest("POST", "https://output.com")
flow.add_node(output_node, column=2)
```

### Retrieving Nodes

```python
# Get node by ID
node = flow.get_node(node_id)
if node:
    print(f"Found node: {node.properties.get('name', 'unnamed')}")
else:
    print("Node not found")

# Access all nodes
for node_id, node in flow.node_lookup.items():
    print(f"Node {node_id}: {node.type}")

# Get nodes by type
mqtt_nodes = [
    node for node in flow.node_lookup.values() 
    if node.type == "mqtt in"
]
```

### Removing Nodes

```python
# Remove node by ID (also removes all connections)
removed = flow.remove_node(node_id)
if removed:
    print("Node removed successfully")
else:
    print("Node not found")

# Remove all nodes of a specific type
to_remove = [
    node_id for node_id, node in flow.node_lookup.items()
    if node.type == "debug"
]

for node_id in to_remove:
    flow.remove_node(node_id)
```

## Node Connections

### Basic Connections

```python
# Simple connection between two nodes
source = Function(func="return msg;")
target = HTTPRequest("POST", "https://api.com")

flow.add_node(source, column=0)
flow.add_node(target, column=1)

# Connect nodes
flow.connect_nodes(source, target)
```

### Multiple Output Connections

```python
# Node with multiple outputs
router = Function(
    func="""
    if (msg.payload.type === 'error') {
        return [null, msg, null];  // Send to output 1 (error handler)
    } else if (msg.payload.urgent) {
        return [msg, null, null];  // Send to output 0 (urgent handler)
    } else {
        return [null, null, msg];  // Send to output 2 (normal handler)
    }
    """,
    outputs=3
)

urgent_handler = HTTPRequest("POST", "https://urgent.com")
error_handler = HTTPRequest("POST", "https://errors.com")
normal_handler = HTTPRequest("POST", "https://normal.com")

flow.add_node(router, column=0)
flow.add_node(urgent_handler, column=1)
flow.add_node(error_handler, column=1)
flow.add_node(normal_handler, column=1)

# Connect to specific outputs
flow.connect_nodes(router, urgent_handler, output_index=0)
flow.connect_nodes(router, error_handler, output_index=1)
flow.connect_nodes(router, normal_handler, output_index=2)
```

### Fan-out and Fan-in Patterns

```python
# Fan-out: One source to multiple targets
source = MQTTIn("sensors/data")
processor1 = Function(func="/* processing 1 */")
processor2 = Function(func="/* processing 2 */")
processor3 = Function(func="/* processing 3 */")

flow.add_node(source, column=0)
flow.add_node(processor1, column=1)
flow.add_node(processor2, column=1)
flow.add_node(processor3, column=1)

# One-to-many connections
flow.connect_nodes(source, processor1)
flow.connect_nodes(source, processor2)
flow.connect_nodes(source, processor3)

# Fan-in: Multiple sources to one target
aggregator = Function(func="/* aggregation logic */")
output = HTTPRequest("POST", "https://output.com")

flow.add_node(aggregator, column=2)
flow.add_node(output, column=3)

# Many-to-one connections
flow.connect_nodes(processor1, aggregator)
flow.connect_nodes(processor2, aggregator)
flow.connect_nodes(processor3, aggregator)
flow.connect_nodes(aggregator, output)
```

## Complex Flow Patterns

### Event-Driven Architecture

```python
def create_event_processing_flow():
    flow = Flow(
        "Event Processing System",
        columns=[80, 220, 360, 500, 640, 780]
    )
    
    # Column 0: Event Sources
    user_events = MQTTIn("events/user", qos="1")
    system_events = MQTTIn("events/system", qos="1")
    api_events = HTTPIn(method="POST", url="/events")
    
    flow.add_node(user_events, column=0)
    flow.add_node(system_events, column=0)
    flow.add_node(api_events, column=0)
    
    # Column 1: Event Classification
    classifier = Function(
        name="Event Classifier",
        func="""
        const eventType = msg.payload.type || 'unknown';
        const priority = msg.payload.priority || 'normal';
        
        msg.topic = `classified/${eventType}/${priority}`;
        return msg;
        """
    )
    flow.add_node(classifier, column=1)
    
    # Column 2: Event Filtering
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
    
    flow.add_node(critical_filter, column=2)
    flow.add_node(normal_filter, column=2)
    
    # Column 3: Event Processing
    critical_processor = Function(
        name="Critical Event Processor",
        func="""
        msg.payload.processed_at = new Date().toISOString();
        msg.payload.escalated = true;
        return msg;
        """
    )
    
    batch_processor = Function(
        name="Batch Processor",
        func="""
        // Buffer events for batch processing
        context.set('events', context.get('events') || []);
        const events = context.get('events');
        events.push(msg.payload);
        
        if (events.length >= 10) {
            msg.payload = { batch: events };
            context.set('events', []);
            return msg;
        }
        return null;
        """
    )
    
    flow.add_node(critical_processor, column=3)
    flow.add_node(batch_processor, column=3)
    
    # Column 4: Event Handlers
    alert_sender = HTTPRequest(
        "POST", 
        "https://alerts.company.com/api/critical",
        headers={"Content-Type": "application/json"}
    )
    
    analytics_sender = HTTPRequest(
        "POST",
        "https://analytics.company.com/api/batch",
        headers={"Content-Type": "application/json"}
    )
    
    flow.add_node(alert_sender, column=4)
    flow.add_node(analytics_sender, column=4)
    
    # Column 5: Audit and Logging
    audit_logger = HTTPRequest(
        "POST",
        "https://audit.company.com/api/events",
        headers={"Content-Type": "application/json"}
    )
    
    flow.add_node(audit_logger, column=5)
    
    # Connect the flow
    # Sources -> Classifier
    flow.connect_nodes(user_events, classifier)
    flow.connect_nodes(system_events, classifier)
    flow.connect_nodes(api_events, classifier)
    
    # Classifier -> Filters
    flow.connect_nodes(classifier, critical_filter)
    flow.connect_nodes(classifier, normal_filter)
    
    # Filters -> Processors
    flow.connect_nodes(critical_filter, critical_processor)
    flow.connect_nodes(normal_filter, batch_processor)
    
    # Processors -> Handlers
    flow.connect_nodes(critical_processor, alert_sender)
    flow.connect_nodes(batch_processor, analytics_sender)
    
    # All events -> Audit
    flow.connect_nodes(critical_processor, audit_logger)
    flow.connect_nodes(batch_processor, audit_logger)
    
    return flow
```

### Data Pipeline with Error Handling

```python
def create_robust_data_pipeline():
    flow = Flow(
        "Robust Data Pipeline",
        columns=[70, 200, 330, 460, 590, 720]
    )
    
    # Column 0: Data Sources
    csv_input = HTTPIn(method="POST", url="/upload/csv")
    json_input = HTTPIn(method="POST", url="/upload/json")
    stream_input = MQTTIn("data/stream")
    
    flow.add_node(csv_input, column=0)
    flow.add_node(json_input, column=0)
    flow.add_node(stream_input, column=0)
    
    # Column 1: Input Validation
    validator = Function(
        name="Data Validator",
        func="""
        try {
            // Validate required fields
            if (!msg.payload || typeof msg.payload !== 'object') {
                throw new Error('Invalid payload format');
            }
            
            const required = ['id', 'timestamp', 'data'];
            for (const field of required) {
                if (!(field in msg.payload)) {
                    throw new Error(`Missing required field: ${field}`);
                }
            }
            
            msg.payload.validated = true;
            return [msg, null];  // Success output
            
        } catch (error) {
            msg.payload = {
                error: error.message,
                original: msg.payload,
                timestamp: new Date().toISOString()
            };
            return [null, msg];  // Error output
        }
        """,
        outputs=2
    )
    flow.add_node(validator, column=1)
    
    # Column 2: Data Processing (Success Path)
    processor = Function(
        name="Data Processor",
        func="""
        try {
            // Transform and enrich data
            msg.payload.processed_at = new Date().toISOString();
            msg.payload.checksum = calculateChecksum(msg.payload.data);
            msg.payload.processed = true;
            
            return [msg, null];  // Success
            
        } catch (error) {
            msg.payload = {
                error: `Processing failed: ${error.message}`,
                original: msg.payload,
                timestamp: new Date().toISOString()
            };
            return [null, msg];  // Error
        }
        
        function calculateChecksum(data) {
            // Simple checksum calculation
            return data.toString().length % 1000;
        }
        """,
        outputs=2
    )
    flow.add_node(processor, column=2)
    
    # Column 2: Error Handler
    error_handler = Function(
        name="Error Handler",
        func="""
        // Categorize and route errors
        const errorType = msg.payload.error.includes('Missing') ? 'validation' : 'processing';
        
        msg.payload.error_type = errorType;
        msg.payload.retry_count = (msg.payload.retry_count || 0) + 1;
        
        if (msg.payload.retry_count < 3) {
            msg.topic = 'retry';
            return [msg, null];  // Retry queue
        } else {
            msg.topic = 'failed';
            return [null, msg];  // Dead letter queue
        }
        """,
        outputs=2
    )
    flow.add_node(error_handler, column=2)
    
    # Column 3: Quality Assurance
    qa_check = Function(
        name="Quality Assurance",
        func="""
        // Final quality checks
        const qualityScore = calculateQualityScore(msg.payload);
        
        if (qualityScore >= 0.8) {
            msg.payload.quality = 'high';
            return [msg, null];  // High quality
        } else if (qualityScore >= 0.5) {
            msg.payload.quality = 'medium';
            return [null, msg];  // Medium quality
        } else {
            msg.payload.quality = 'low';
            msg.topic = 'low_quality';
            return [null, null, msg];  // Low quality
        }
        
        function calculateQualityScore(data) {
            let score = 0;
            if (data.id) score += 0.2;
            if (data.timestamp) score += 0.2;
            if (data.data) score += 0.3;
            if (data.checksum) score += 0.2;
            if (data.processed_at) score += 0.1;
            return score;
        }
        """,
        outputs=3
    )
    flow.add_node(qa_check, column=3)
    
    # Column 4: Output Routing
    high_quality_output = HTTPRequest(
        "POST",
        "https://production.api.com/data",
        headers={"Content-Type": "application/json"}
    )
    
    medium_quality_output = HTTPRequest(
        "POST",
        "https://staging.api.com/data",
        headers={"Content-Type": "application/json"}
    )
    
    retry_queue = MQTTOut("retry/queue", qos="2")
    
    flow.add_node(high_quality_output, column=4)
    flow.add_node(medium_quality_output, column=4)
    flow.add_node(retry_queue, column=4)
    
    # Column 5: Monitoring and Logging
    success_monitor = HTTPRequest(
        "POST",
        "https://monitoring.com/success",
        headers={"Content-Type": "application/json"}
    )
    
    error_logger = HTTPRequest(
        "POST",
        "https://logging.com/errors",
        headers={"Content-Type": "application/json"}
    )
    
    quality_metrics = HTTPRequest(
        "POST",
        "https://metrics.com/quality",
        headers={"Content-Type": "application/json"}
    )
    
    flow.add_node(success_monitor, column=5)
    flow.add_node(error_logger, column=5)
    flow.add_node(quality_metrics, column=5)
    
    # Connect the pipeline
    # Sources -> Validator
    flow.connect_nodes(csv_input, validator)
    flow.connect_nodes(json_input, validator)
    flow.connect_nodes(stream_input, validator)
    
    # Validator -> Success: Processor, Error: Error Handler
    flow.connect_nodes(validator, processor, output_index=0)
    flow.connect_nodes(validator, error_handler, output_index=1)
    
    # Processor -> Success: QA Check, Error: Error Handler
    flow.connect_nodes(processor, qa_check, output_index=0)
    flow.connect_nodes(processor, error_handler, output_index=1)
    
    # QA Check -> Quality-based routing
    flow.connect_nodes(qa_check, high_quality_output, output_index=0)
    flow.connect_nodes(qa_check, medium_quality_output, output_index=1)
    flow.connect_nodes(qa_check, error_logger, output_index=2)  # Low quality
    
    # Error Handler -> Retry or Dead Letter
    flow.connect_nodes(error_handler, retry_queue, output_index=0)
    flow.connect_nodes(error_handler, error_logger, output_index=1)
    
    # Monitoring connections
    flow.connect_nodes(high_quality_output, success_monitor)
    flow.connect_nodes(medium_quality_output, success_monitor)
    flow.connect_nodes(qa_check, quality_metrics)
    
    return flow
```

## Flow Export and Import

### JSON Generation

```python
# Generate Node-RED compatible JSON
flow_json = flow.generate_json()

# Save to file
import json
with open('my_flow.json', 'w') as f:
    json.dump(json.loads(flow_json), f, indent=2)

# Pretty print for debugging
print(json.dumps(json.loads(flow_json), indent=2))
```

### Flow Validation Before Export

```python
def validate_flow_completeness(flow):
    """Validate flow before export."""
    errors = []
    
    # Check for isolated nodes
    for node_id, node in flow.node_lookup.items():
        if hasattr(node, 'wires'):
            has_outputs = bool(node.wires)
            has_inputs = any(
                node_id in wire_list
                for other_node in flow.node_lookup.values()
                if hasattr(other_node, 'wires')
                for wire_list in other_node.wires
            )
            
            if not has_outputs and not has_inputs:
                errors.append(f"Isolated node: {node_id}")
    
    # Check for missing required properties
    for node_id, node in flow.node_lookup.items():
        if node.type == "mqtt in" and not node.properties.get('broker'):
            errors.append(f"MQTT node {node_id} missing broker configuration")
    
    if errors:
        raise ValidationError(f"Flow validation failed: {', '.join(errors)}")
    
    return True

# Use validation
try:
    validate_flow_completeness(flow)
    flow_json = flow.generate_json()
    print("✅ Flow exported successfully")
except ValidationError as e:
    print(f"❌ Flow validation failed: {e}")
```

## Performance Considerations

### Large Flow Optimization

```python
# For large flows, batch node additions
def create_large_flow_efficiently():
    flow = Flow("Large Flow", columns=[i * 150 for i in range(10)])
    
    # Batch create nodes
    nodes = []
    for i in range(100):
        node = Function(func=f"// Processing {i}")
        nodes.append(node)
    
    # Add nodes efficiently
    for i, node in enumerate(nodes):
        column = i % 10  # Distribute across columns
        flow.add_node(node, column=column)
    
    # Batch connect nodes
    for i in range(len(nodes) - 1):
        if (i + 1) % 10 != 0:  # Don't connect across columns
            flow.connect_nodes(nodes[i], nodes[i + 1])
    
    return flow
```

### Memory Management

```python
# Clear large flows when done
def process_and_cleanup_flow(flow):
    try:
        json_output = flow.generate_json()
        # Process the JSON...
        return json_output
    finally:
        # Clear references for garbage collection
        flow.nodes.clear()
        flow.node_lookup.clear()
```

## Best Practices

### 1. Flow Design Patterns

```python
# Use consistent naming
INPUT_COLUMN = 0
VALIDATION_COLUMN = 1
PROCESSING_COLUMN = 2
OUTPUT_COLUMN = 3

flow = Flow("Standard Pattern", columns=[100, 300, 500, 700])
```

### 2. Error Handling

```python
from nodered_flowgen.exceptions import ValidationError, ConnectionError

try:
    flow.connect_nodes(source, target)
except ConnectionError as e:
    print(f"Connection failed: {e}")
    # Implement fallback connection logic
```

### 3. Documentation

```python
# Document complex flows
flow = Flow("IoT Data Processing Pipeline")
# Column 0: IoT sensors and external data sources
# Column 1: Data validation and security checks  
# Column 2: Business logic and data transformation
# Column 3: External API calls and integrations
# Column 4: Data storage and audit logging
```

### 4. Testing

```python
def test_flow_creation():
    flow = Flow("Test Flow")
    
    # Test node addition
    node = Function(func="return msg;")
    node_id = flow.add_node(node, column=0)
    assert node_id in flow.node_lookup
    
    # Test JSON generation
    json_output = flow.generate_json()
    assert json_output is not None
    assert len(json_output) > 0
```

## Next Steps

- **[Node Types](nodes.md)** - Learn about all available node types
- **[Grid Layout](layout.md)** - Master advanced positioning
- **[Subflows](subflows.md)** - Create reusable components
- **[Error Handling](error-handling.md)** - Handle errors gracefully