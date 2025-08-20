# Flow Management

Classes for organizing and managing Node-RED flows and subflows.

## Flow

::: nodered_flowgen.flow.Flow
    options:
      show_root_heading: true
      show_source: true
      members_order: source

## Subflow

::: nodered_flowgen.flow.Subflow
    options:
      show_root_heading: true
      show_source: true
      members_order: source

## Usage Examples

### Basic Flow Creation

```python
from nodered_flowgen import Flow, MQTTIn, HTTPRequest

# Create flow with custom layout
flow = Flow(
    name="Production Pipeline",
    columns=[100, 350, 600, 850],  # 4 columns
    x_offset=50,                   # Offset from left edge
    y_offset=100,                  # Offset from top
    vertical_spacing=120           # Space between rows
)

# Add nodes with automatic positioning
mqtt_input = MQTTIn("sensors/data", qos="1")
flow.add_node(mqtt_input, column=0)

processor = HTTPRequest("POST", "https://api.processor.com/data")
flow.add_node(processor, column=1)

# Connect nodes
flow.connect_nodes(mqtt_input, processor)

# Generate JSON for Node-RED
json_output = flow.generate_json()
```

### Grid Layout System

The grid system provides automatic node positioning:

```python
# Configure grid layout
flow = Flow(
    "Sensor Network",
    columns=[80, 280, 480, 680, 880],  # 5 columns
    vertical_spacing=100               # Vertical spacing
)

# Nodes in same column are stacked vertically
temp_sensor = MQTTIn("temp/+", qos="1")
humidity_sensor = MQTTIn("humidity/+", qos="1")
pressure_sensor = MQTTIn("pressure/+", qos="1")

flow.add_node(temp_sensor, column=0)     # x=80, y=140
flow.add_node(humidity_sensor, column=0) # x=80, y=240
flow.add_node(pressure_sensor, column=0) # x=80, y=340

# Processing in middle column
processor = Function(func="return msg;")
flow.add_node(processor, column=2)       # x=480, y=140

# Outputs in last column
output1 = HTTPRequest("POST", "https://api1.com")
output2 = HTTPRequest("POST", "https://api2.com")

flow.add_node(output1, column=4)         # x=880, y=140
flow.add_node(output2, column=4)         # x=880, y=240
```

### Subflow Creation and Usage

```python
from nodered_flowgen import Subflow, Function, Change

# Create reusable data transformation subflow
data_transformer = Subflow(
    name="Data Transformer",
    columns=[50, 250, 450]
)

# Add internal processing nodes
validator = Function(
    name="Validate Data",
    func="""
    if (!msg.payload || typeof msg.payload !== 'object') {
        return null;
    }
    return msg;
    """
)
data_transformer.add_node(validator, column=0)

enricher = Change([
    {
        "t": "set",
        "p": "payload.timestamp",
        "pt": "msg",
        "to": "",
        "tot": "date"
    },
    {
        "t": "set", 
        "p": "payload.source",
        "pt": "msg",
        "to": "data-transformer",
        "tot": "str"
    }
])
data_transformer.add_node(enricher, column=1)

formatter = Function(
    name="Format Output",
    func="""
    msg.topic = 'processed/' + (msg.topic || 'data');
    return msg;
    """
)
data_transformer.add_node(formatter, column=2)

# Connect internal nodes
data_transformer.connect_nodes(validator, enricher)
data_transformer.connect_nodes(enricher, formatter)

# Define subflow interface
data_transformer.connect_to_input(validator)
data_transformer.connect_to_output(formatter)

# Use subflow in main flow
main_flow = Flow("Main Pipeline")
main_flow.add_subflow(data_transformer)

# Create instances of the subflow
transformer1 = data_transformer.get_instance()
transformer1.properties["name"] = "Sensor Data Transformer"

transformer2 = data_transformer.get_instance() 
transformer2.properties["name"] = "API Data Transformer"

main_flow.add_node(transformer1, column=1)
main_flow.add_node(transformer2, column=1)
```

### Flow Management Operations

```python
# Node retrieval
node = flow.get_node("node-id-here")

# Node removal (also removes connections)
flow.remove_node("node-id-here")

# Multiple connections from one node
source_node = Function(func="return [msg, msg];", outputs=2)
flow.add_node(source_node, column=0)

target1 = HTTPRequest("POST", "https://api1.com")
target2 = HTTPRequest("POST", "https://api2.com")

flow.add_node(target1, column=1)
flow.add_node(target2, column=1)

# Connect to different outputs
flow.connect_nodes(source_node, target1, output_index=0)
flow.connect_nodes(source_node, target2, output_index=1)
```

### Complex Subflow with Multiple Inputs/Outputs

```python
# Create advanced subflow with multiple interfaces
api_gateway = Subflow("API Gateway", columns=[100, 300, 500])

# Input validation
input_validator = Function(
    func="""
    if (!msg.headers || !msg.headers.authorization) {
        msg.statusCode = 401;
        msg.payload = {error: "Unauthorized"};
        return [null, msg]; // Send to error output
    }
    return [msg, null]; // Send to success output
    """,
    outputs=2
)
api_gateway.add_node(input_validator, column=0)

# Request processor
request_processor = Function(
    func="""
    // Process the authorized request
    msg.payload.processed_at = new Date().toISOString();
    return msg;
    """
)
api_gateway.add_node(request_processor, column=1)

# Response formatter
response_formatter = Change([
    {
        "t": "set",
        "p": "headers.content-type",
        "pt": "msg",
        "to": "application/json",
        "tot": "str"
    }
])
api_gateway.add_node(response_formatter, column=2)

# Error handler
error_handler = Function(
    func="""
    msg.payload = {
        error: msg.payload.error || "Internal Server Error",
        timestamp: new Date().toISOString()
    };
    return msg;
    """
)
api_gateway.add_node(error_handler, column=2)

# Connect internal nodes
api_gateway.connect_nodes(input_validator, request_processor, output_index=0)
api_gateway.connect_nodes(input_validator, error_handler, output_index=1)
api_gateway.connect_nodes(request_processor, response_formatter)

# Define multiple input/output interfaces
api_gateway.connect_to_input(input_validator)
api_gateway.connect_to_output(response_formatter, output_interface_number=1)
api_gateway.connect_to_output(error_handler, output_interface_number=2)
```

## Best Practices

### Flow Organization

```python
# Use meaningful names
flow = Flow("IoT Sensor Data Processing Pipeline")

# Group related functionality
input_flow = Flow("Data Ingestion", columns=[100, 300])
processing_flow = Flow("Data Processing", columns=[100, 250, 400, 550])  
output_flow = Flow("Data Storage", columns=[100, 300])
```

### Grid Layout Design

```python
# Plan your layout based on data flow
flow = Flow(
    "Data Pipeline",
    columns=[
        100,  # Inputs
        300,  # Validation/Parsing
        500,  # Processing/Transformation
        700,  # Routing/Filtering
        900   # Outputs
    ],
    vertical_spacing=120  # Enough space for node labels
)
```

### Subflow Design Principles

```python
# Keep subflows focused on single responsibility
validation_subflow = Subflow("Data Validation")
transformation_subflow = Subflow("Data Transformation") 
routing_subflow = Subflow("Message Routing")

# Use clear input/output interfaces
subflow.connect_to_input(first_node)
subflow.connect_to_output(last_node)

# Multiple outputs for different conditions
subflow.connect_to_output(success_node, output_interface_number=1)
subflow.connect_to_output(error_node, output_interface_number=2)
```

### Error Handling

```python
from nodered_flowgen.exceptions import ValidationError, ConnectionError

try:
    flow.connect_nodes(source, target)
except ConnectionError as e:
    print(f"Connection failed: {e}")
    # Handle the error appropriately
    
try:
    flow.add_node(node, column=999)  # Invalid column
except ValidationError as e:
    print(f"Invalid column: {e}")
```