# Core Classes

The core classes provide the foundation for all Node-RED objects in the library.

## NodeBase

::: nodered_flowgen.base.NodeBase
    options:
      show_root_heading: true
      show_source: true
      members_order: source

## Node

::: nodered_flowgen.base.Node
    options:
      show_root_heading: true
      show_source: true
      members_order: source

## ConfigNode

::: nodered_flowgen.base.ConfigNode
    options:
      show_root_heading: true
      show_source: true
      members_order: source

## Usage Examples

### Basic Node Creation

```python
from nodered_flowgen.base import Node

# Create a custom node type
class CustomNode(Node):
    def __init__(self, custom_param: str, **kwargs):
        super().__init__("custom-node", custom_param=custom_param, **kwargs)

# Use the custom node
node = CustomNode("my_value", name="Custom Node", x=100, y=200)
print(node.to_dict())
```

### Configuration Node Example

```python
from nodered_flowgen.base import ConfigNode

# Create a custom configuration node
class DatabaseConfig(ConfigNode):
    def __init__(self, host: str, port: int, **kwargs):
        super().__init__("database-config", host=host, port=port, **kwargs)

# Use the configuration
db_config = DatabaseConfig("localhost", 5432, name="Main DB")
```

### Node Connections

```python
from nodered_flowgen.base import Node

# Create nodes
input_node = Node("input-type", name="Input")
output_node = Node("output-type", name="Output")

# Connect them
input_node.add_wire(output_node)

# Check the connection
print(input_node.to_dict()["wires"])  # [['output_node_id']]
```

## Class Hierarchy

```mermaid
classDiagram
    class NodeBase {
        <<abstract>>
        +str id
        +str type
        +dict properties
        +dict internal_properties
        +to_dict() dict
    }
    
    class Node {
        +list wires
        +add_wire(target_node, output_index)
        +to_dict() dict
    }
    
    class ConfigNode {
        +to_dict() dict
    }
    
    NodeBase <|-- Node
    NodeBase <|-- ConfigNode
    
    Node <|-- MQTTIn
    Node <|-- HTTPRequest
    Node <|-- Function
    Node <|-- Change
    
    ConfigNode <|-- MQTTBroker
```

## Best Practices

### ID Management
- **Auto-generated IDs**: Let the library generate unique IDs automatically
- **Custom IDs**: Only use custom IDs when you need specific references
- **ID Format**: Auto-generated IDs are 16-character hex strings

```python
# Auto-generated ID (recommended)
node1 = Node("mqtt in", topic="sensors/temp")
print(node1.id)  # e.g., "a1b2c3d4e5f6g7h8"

# Custom ID (when needed)
node2 = Node("mqtt in", id="temperature-sensor", topic="sensors/temp")
```

### Property Management
- **Immutable after creation**: Properties are set during initialization
- **Node-RED compatibility**: All properties become part of the JSON export
- **Type safety**: Use type hints for better development experience

```python
# Good: Clear, typed properties
node = Node("mqtt in", 
           topic="sensors/temperature",
           qos="1", 
           name="Temperature Sensor")

# Properties are accessible
print(node.properties["topic"])  # "sensors/temperature"
```

### Wire Management
- **Zero-based indexing**: Output indices start at 0
- **Multiple outputs**: Functions can have multiple outputs
- **Automatic expansion**: Wire arrays expand as needed

```python
# Single output (most common)
node1.add_wire(node2)  # Uses output 0

# Multiple outputs
function_node.add_wire(success_node, output_index=0)
function_node.add_wire(error_node, output_index=1)
```