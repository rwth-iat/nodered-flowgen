# Exceptions

Error handling classes and exception hierarchy for the library.

## Exception Hierarchy

::: nodered_flowgen.exceptions
    options:
      show_root_heading: true
      show_source: true

## Usage Examples

### Basic Error Handling

```python
from nodered_flowgen import Flow, Node
from nodered_flowgen.exceptions import ValidationError, ConnectionError

flow = Flow("Error Handling Example")

try:
    # This will raise ValidationError - column out of range
    node = Node("test-node")
    flow.add_node(node, column=999)
    
except ValidationError as e:
    print(f"Validation error: {e}")
    # Handle validation errors (user input issues)
    
except ConnectionError as e:
    print(f"Connection error: {e}")
    # Handle connection errors (flow state issues)
```

### Comprehensive Error Handling

```python
from nodered_flowgen.exceptions import (
    NodeRedFlowGenError,
    ValidationError, 
    ConnectionError,
    ConfigurationError,
    LayoutError
)

def safe_flow_creation():
    try:
        flow = Flow("Safe Flow")
        
        # Add nodes with validation
        node1 = Node("input-node", name="Input")
        node2 = Node("output-node", name="Output")
        
        flow.add_node(node1, column=0)
        flow.add_node(node2, column=1)
        
        # Connect with error handling
        flow.connect_nodes(node1, node2)
        
        return flow.generate_json()
        
    except ValidationError as e:
        print(f"❌ Validation Error: {e}")
        return None
        
    except ConnectionError as e:
        print(f"❌ Connection Error: {e}")
        return None
        
    except ConfigurationError as e:
        print(f"❌ Configuration Error: {e}")
        return None
        
    except LayoutError as e:
        print(f"❌ Layout Error: {e}")
        return None
        
    except NodeRedFlowGenError as e:
        print(f"❌ General Library Error: {e}")
        return None
```

### Specific Error Scenarios

#### Validation Errors

```python
from nodered_flowgen import MQTTBroker, Json
from nodered_flowgen.exceptions import ValidationError

# Invalid JSON action
try:
    json_node = Json(action="invalid_action")
except ValidationError as e:
    print(f"Invalid JSON action: {e}")

# Invalid column index
try:
    flow.add_node(node, column=-1)
except ValidationError as e:
    print(f"Invalid column: {e}")

# Invalid node type for group
try:
    from nodered_flowgen import Group
    group = Group("Test Group")
    group.add_nodes("not-a-node")  # String instead of Node
except ValidationError as e:
    print(f"Invalid node for group: {e}")
```

#### Connection Errors

```python
from nodered_flowgen.exceptions import ConnectionError

# Nodes not in flow
try:
    node1 = Node("input")
    node2 = Node("output")
    # Forgot to add nodes to flow!
    flow.connect_nodes(node1, node2)
except ConnectionError as e:
    print(f"Nodes not in flow: {e}")

# Subflow connection errors
try:
    subflow = Subflow("Test")
    external_node = Node("external")
    subflow.connect_to_input(external_node)  # Node not in subflow
except ValidationError as e:  # Note: Subflow uses ValidationError
    print(f"Subflow connection error: {e}")
```

#### Configuration Errors

```python
from nodered_flowgen.exceptions import ConfigurationError

# Missing template file
try:
    # If MQTT broker template is missing
    broker = MQTTBroker("Test", "localhost")
except ConfigurationError as e:
    print(f"Configuration error: {e}")
```

### Custom Error Handling Decorators

```python
from functools import wraps
from nodered_flowgen.exceptions import NodeRedFlowGenError

def handle_flow_errors(func):
    """Decorator to handle flow generation errors."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except NodeRedFlowGenError as e:
            print(f"Flow generation failed: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None
    return wrapper

@handle_flow_errors
def create_complex_flow():
    flow = Flow("Complex Flow")
    # ... complex flow creation logic
    return flow.generate_json()
```

### Error Recovery Patterns

```python
def robust_node_addition(flow, node, column=None, fallback_column=0):
    """Add node with fallback column if specified column fails."""
    try:
        return flow.add_node(node, column=column)
    except ValidationError as e:
        if "column" in str(e).lower() and fallback_column is not None:
            print(f"⚠️  Column {column} invalid, using fallback {fallback_column}")
            return flow.add_node(node, column=fallback_column)
        raise

def safe_connection(flow, source, target, max_retries=3):
    """Attempt connection with retries."""
    for attempt in range(max_retries):
        try:
            flow.connect_nodes(source, target)
            return True
        except ConnectionError as e:
            if attempt == max_retries - 1:
                print(f"❌ Connection failed after {max_retries} attempts: {e}")
                return False
            print(f"⚠️  Connection attempt {attempt + 1} failed, retrying...")
            # Could add delay here if needed
    return False
```

### Validation Helpers

```python
def validate_flow_before_export(flow):
    """Validate flow integrity before JSON export."""
    errors = []
    
    # Check for unconnected nodes
    for node_id, node in flow.node_lookup.items():
        if hasattr(node, 'wires') and not node.wires:
            # Node has no outputs - might be intentional (end node)
            pass
        
        # Check if node is connected as input to others
        connected_as_input = any(
            node_id in wire_list
            for other_node in flow.node_lookup.values()
            if hasattr(other_node, 'wires')
            for wire_list in other_node.wires
        )
        
        if not connected_as_input and not hasattr(node, 'wires'):
            errors.append(f"Node {node_id} appears to be isolated")
    
    # Check for circular dependencies (basic check)
    # ... more validation logic
    
    if errors:
        raise ValidationError(f"Flow validation failed: {'; '.join(errors)}")
    
    return True

# Usage
try:
    validate_flow_before_export(flow)
    json_output = flow.generate_json()
except ValidationError as e:
    print(f"Flow validation failed: {e}")
```

## Error Reference

| Exception | When Raised | Common Causes |
|-----------|-------------|---------------|
| `ValidationError` | Invalid input parameters | Wrong column index, invalid node types, bad parameters |
| `ConnectionError` | Node connection issues | Nodes not in flow, invalid connections |
| `ConfigurationError` | Configuration problems | Missing template files, invalid config |
| `LayoutError` | Grid layout issues | Column conflicts, positioning errors |
| `NodeRedFlowGenError` | General library errors | Base class for all library errors |

## Best Practices

### 1. Always Handle Expected Errors

```python
# Good: Handle specific expected errors
try:
    flow.add_node(node, column=user_input_column)
except ValidationError:
    flow.add_node(node, column=0)  # Use fallback
```

### 2. Use Specific Exception Types

```python
# Good: Catch specific exceptions
try:
    flow.connect_nodes(source, target)
except ConnectionError:
    # Handle connection-specific error
    pass
except ValidationError:
    # Handle validation-specific error  
    pass

# Avoid: Catching too broadly
except Exception:  # Too broad
    pass
```

### 3. Provide Meaningful Error Context

```python
def add_sensor_nodes(flow, sensors):
    for i, sensor in enumerate(sensors):
        try:
            flow.add_node(sensor, column=0)
        except ValidationError as e:
            raise ValidationError(f"Failed to add sensor {i} ({sensor.properties.get('name', 'unnamed')}): {e}")
```

### 4. Log Errors Appropriately

```python
import logging

logger = logging.getLogger(__name__)

try:
    flow.generate_json()
except NodeRedFlowGenError as e:
    logger.error(f"Flow generation failed: {e}", exc_info=True)
    raise
```