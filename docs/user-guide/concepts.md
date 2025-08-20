# Core Concepts

Understand the fundamental building blocks of the NodeRED Flow Generator Library.

## Architecture Overview

The library follows an object-oriented design with clear separation of concerns:

```mermaid
classDiagram
    class NodeBase {
        <<abstract>>
        +id: str
        +type: str
        +properties: dict
        +to_dict()* dict
    }
    
    class Node {
        +x: int
        +y: int
        +z: str
        +wires: list
        +outputs: int
        +add_wire(target_id)
        +to_dict() dict
    }
    
    class ConfigNode {
        +to_dict() dict
    }
    
    class Flow {
        +name: str
        +nodes: list
        +columns: list
        +node_lookup: dict
        +add_node(node, column)
        +connect_nodes(source, target)
        +generate_json() str
    }
    
    class Subflow {
        +base_data: dict
        +connect_to_input(node)
        +connect_to_output(node)
        +get_instance() Node
    }
    
    NodeBase <|-- Node
    NodeBase <|-- ConfigNode
    Flow <|-- Subflow
```

## Core Classes

### NodeBase (Abstract)

The foundation class for all Node-RED components:

```python
from abc import ABC, abstractmethod

class NodeBase(ABC):
    def __init__(self, node_type: str, **kwargs):
        self.id = kwargs.get("id", generate_unique_id())
        self.type = node_type
        self.properties = kwargs
    
    @abstractmethod
    def to_dict(self) -> dict:
        """Convert to Node-RED JSON format"""
        pass
```

**Key Features:**
- Unique ID generation
- Type identification
- Property storage
- Abstract JSON serialization

### Node (Visual Nodes)

Represents nodes that appear in the flow with visual position and wiring:

```python
class Node(NodeBase):
    def __init__(self, node_type: str, **kwargs):
        super().__init__(node_type, **kwargs)
        self.x = 0  # X position
        self.y = 0  # Y position
        self.z = ""  # Flow/tab ID
        self.wires = []  # Output connections
        self.outputs = kwargs.get("outputs", 1)
```

**Key Features:**
- Visual positioning (x, y coordinates)
- Flow association (z property)
- Output wiring management
- Multiple output support

### ConfigNode (Configuration Nodes)

Represents configuration nodes that don't appear visually but provide settings:

```python
class ConfigNode(NodeBase):
    def __init__(self, node_type: str, **kwargs):
        super().__init__(node_type, **kwargs)
        # No visual properties (x, y, z, wires)
```

**Examples:**
- MQTT Broker connections
- Database configurations
- API credentials
- Serial port settings

## Node Types

### Input Nodes

**MQTT Input**
```python
from nodered_flowgen import MQTTIn

# Subscribe to MQTT topic
mqtt_input = MQTTIn(
    topic="sensors/temperature",
    qos="1",
    broker="mqtt-broker-id"
)
```

**HTTP Input**
```python
from nodered_flowgen import HTTPIn

# HTTP endpoint listener
http_input = HTTPIn(
    method="POST",
    url="/api/data"
)
```

### Processing Nodes

**Function Node**
```python
from nodered_flowgen import Function

# Custom JavaScript processing
processor = Function(
    name="Data Validator",
    func="""
    if (msg.payload && msg.payload.temperature) {
        msg.payload.valid = msg.payload.temperature > 0;
        return msg;
    }
    return null;
    """
)
```

**Change Node**
```python
from nodered_flowgen import Change

# Data transformation
transformer = Change([
    {
        "t": "set",
        "p": "payload.timestamp",
        "pt": "msg",
        "to": "",
        "tot": "date"
    },
    {
        "t": "delete",
        "p": "payload.temp_internal",
        "pt": "msg"
    }
])
```

### Output Nodes

**HTTP Request**
```python
from nodered_flowgen import HTTPRequest

# Make HTTP API calls
api_call = HTTPRequest(
    method="POST",
    url="https://api.example.com/data",
    headers={"Content-Type": "application/json"}
)
```

**MQTT Output**
```python
from nodered_flowgen import MQTTOut

# Publish to MQTT
mqtt_output = MQTTOut(
    topic="processed/data",
    qos="1",
    broker="mqtt-broker-id"
)
```

## Flow Management

### Flow Class

Organizes nodes with automatic positioning:

```python
from nodered_flowgen import Flow

# Create flow with grid layout
flow = Flow(
    name="Sensor Processing",
    columns=[100, 300, 500, 700],  # 4 columns
    x_offset=50,                   # Left margin
    y_offset=100,                  # Top margin
    vertical_spacing=120           # Row spacing
)
```

**Grid System Benefits:**
- **Automatic positioning**: No manual coordinate calculation
- **Consistent layout**: Professional appearance
- **Flexible spacing**: Configurable column positions
- **Scalable design**: Easy to add more columns

### Subflow Class

Creates reusable components:

```python
from nodered_flowgen import Subflow

# Create reusable data validation subflow
validator = Subflow(
    name="Data Validator",
    columns=[50, 200, 350]
)

# Add internal nodes
input_check = Function(func="/* validation logic */")
validator.add_node(input_check, column=0)

# Define interface
validator.connect_to_input(input_check)
validator.connect_to_output(output_node)
```

## Grid Layout System

### How It Works

1. **Define Columns**: Specify X coordinates for each column
2. **Add Nodes**: Place nodes in columns (automatic Y positioning)
3. **Automatic Spacing**: Vertical positioning calculated automatically

```python
# Grid definition
flow = Flow("Example", columns=[100, 300, 500])

# Node placement
node1 = Function(func="return msg;")
node2 = Function(func="return msg;")
node3 = Function(func="return msg;")

# Column 0: x=100
flow.add_node(node1, column=0)  # Position: (100, 140)
flow.add_node(node2, column=0)  # Position: (100, 260)

# Column 1: x=300
flow.add_node(node3, column=1)  # Position: (300, 140)
```

### Layout Configuration

```python
flow = Flow(
    name="Custom Layout",
    columns=[80, 240, 400, 560, 720],  # 5 columns
    x_offset=30,                       # Left margin
    y_offset=80,                       # Top margin  
    vertical_spacing=100               # Row height
)
```

**Positioning Formula:**
- **X Position**: `columns[column_index]`
- **Y Position**: `y_offset + (row_in_column * vertical_spacing)`

## Data Flow Patterns

### Linear Pipeline

```python
# Input -> Process -> Output
input_node = MQTTIn("raw/data")
process_node = Function(func="/* processing */")
output_node = HTTPRequest("POST", "https://api.com")

flow.add_node(input_node, column=0)
flow.add_node(process_node, column=1)
flow.add_node(output_node, column=2)

flow.connect_nodes(input_node, process_node)
flow.connect_nodes(process_node, output_node)
```

### Fan-out Pattern

```python
# One input -> Multiple outputs
input_node = MQTTIn("sensors/all")
output1 = HTTPRequest("POST", "https://api1.com")
output2 = HTTPRequest("POST", "https://api2.com")
output3 = MQTTOut("processed/data")

flow.add_node(input_node, column=0)
flow.add_node(output1, column=2)
flow.add_node(output2, column=2)
flow.add_node(output3, column=2)

flow.connect_nodes(input_node, output1)
flow.connect_nodes(input_node, output2)
flow.connect_nodes(input_node, output3)
```

### Conditional Routing

```python
# Route based on conditions
input_node = MQTTIn("data/all")
router = Function(
    func="""
    if (msg.payload.priority === 'high') {
        return [msg, null];  // Output 0 (high priority)
    } else {
        return [null, msg];  // Output 1 (normal priority)
    }
    """,
    outputs=2
)

high_priority_handler = HTTPRequest("POST", "https://urgent.com")
normal_handler = HTTPRequest("POST", "https://normal.com")

flow.add_node(input_node, column=0)
flow.add_node(router, column=1)
flow.add_node(high_priority_handler, column=2)
flow.add_node(normal_handler, column=2)

flow.connect_nodes(input_node, router)
flow.connect_nodes(router, high_priority_handler, output_index=0)
flow.connect_nodes(router, normal_handler, output_index=1)
```

## Type Safety

The library leverages Python's type system:

```python
from typing import List, Dict, Any, Optional
from nodered_flowgen import Flow, Node

def create_sensor_flow(
    sensors: List[Node],
    processing_config: Dict[str, Any],
    output_url: Optional[str] = None
) -> Flow:
    """Type-safe flow creation."""
    flow = Flow("Sensor Flow")
    
    for sensor in sensors:
        flow.add_node(sensor, column=0)
    
    if output_url:
        output = HTTPRequest("POST", output_url)
        flow.add_node(output, column=2)
    
    return flow
```

## Best Practices

### 1. Meaningful Names

```python
# Good
temperature_sensor = MQTTIn("sensors/temperature")
data_validator = Function(name="Temperature Validator")
alert_sender = HTTPRequest("POST", "https://alerts.com")

# Avoid
node1 = MQTTIn("topic1")
node2 = Function(func="code")
node3 = HTTPRequest("POST", "url")
```

### 2. Logical Grouping

```python
# Group related nodes
input_flow = Flow("Data Inputs")
processing_flow = Flow("Data Processing")
output_flow = Flow("Data Outputs")
```

### 3. Consistent Layout

```python
# Use consistent column spacing
STANDARD_COLUMNS = [100, 300, 500, 700, 900]

flow = Flow("Standard Layout", columns=STANDARD_COLUMNS)
```

### 4. Error Handling

```python
from nodered_flowgen.exceptions import ValidationError

try:
    flow.add_node(node, column=column_index)
except ValidationError as e:
    print(f"Invalid column: {e}")
    flow.add_node(node, column=0)  # Fallback
```

## Next Steps

- **[Flow Management](flows.md)** - Learn advanced flow operations
- **[Node Types](nodes.md)** - Explore all available node types
- **[Grid Layout](layout.md)** - Master the positioning system
- **[Subflows](subflows.md)** - Create reusable components