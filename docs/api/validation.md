# Validation

Input validation utilities and helper functions for ensuring data integrity.

## Validation Functions

::: nodered_flowgen.validation
    options:
      show_root_heading: true
      show_source: true

## Usage Examples

### Basic Validation

```python
from nodered_flowgen.validation import (
    validate_node_instance,
    validate_column_index,
    validate_json_action
)
from nodered_flowgen import Node, Flow

# Validate node instances
node = Node("test-node")
validate_node_instance(node, "my_node")  # OK

try:
    validate_node_instance("not-a-node", "invalid")
except ValidationError as e:
    print(f"Validation failed: {e}")

# Validate column indices
flow = Flow("Test", columns=[100, 300, 500])  # 3 columns (0-2)
validate_column_index(1, len(flow.columns))  # OK

try:
    validate_column_index(5, len(flow.columns))  # Out of range
except ValueError as e:
    print(f"Column validation failed: {e}")

# Validate JSON actions
validate_json_action("obj")  # OK
validate_json_action("")    # OK

try:
    validate_json_action("invalid")
except ValueError as e:
    print(f"JSON action validation failed: {e}")
```

### Custom Validation Workflows

```python
from nodered_flowgen.validation import validate_node_instance
from nodered_flowgen.exceptions import ValidationError

def validate_flow_structure(flow):
    """Custom validation for flow structure."""
    
    # Check minimum number of nodes
    if len(flow.nodes) < 2:  # At least tab + 1 node
        raise ValidationError("Flow must contain at least one node")
    
    # Validate all nodes are proper instances
    for node_id, node in flow.node_lookup.items():
        validate_node_instance(node, f"node_{node_id}")
    
    # Check for isolated nodes
    isolated_nodes = []
    for node_id, node in flow.node_lookup.items():
        if hasattr(node, 'wires'):
            # Check if node has outputs
            has_outputs = bool(node.wires)
            
            # Check if node receives inputs from others
            has_inputs = any(
                node_id in wire_list
                for other_node in flow.node_lookup.values()
                if hasattr(other_node, 'wires')
                for wire_list in other_node.wires
            )
            
            if not has_outputs and not has_inputs:
                isolated_nodes.append(node_id)
    
    if isolated_nodes:
        raise ValidationError(f"Isolated nodes found: {isolated_nodes}")
    
    print("✅ Flow structure validation passed")

# Usage
try:
    validate_flow_structure(my_flow)
except ValidationError as e:
    print(f"Flow validation failed: {e}")
```

### Input Sanitization

```python
def create_safe_mqtt_topic(user_input: str) -> str:
    """Create a safe MQTT topic from user input."""
    import re
    
    # Remove dangerous characters
    safe_topic = re.sub(r'[^\w\-/+#]', '_', user_input)
    
    # Validate MQTT topic rules
    from nodered_flowgen.validation import validate_mqtt_topic
    
    try:
        validate_mqtt_topic(safe_topic)
        return safe_topic
    except ValidationError:
        # If still invalid, create a simple safe topic
        return f"sanitized/{hash(user_input) % 10000}"

# Usage
user_topic = "sensors/building #1/temperature!"
safe_topic = create_safe_mqtt_topic(user_topic)
print(f"Safe topic: {safe_topic}")  # "sensors/building_1/temperature_"
```

### Validation Decorators

```python
from functools import wraps
from nodered_flowgen.validation import validate_node_instance

def validate_inputs(**validators):
    """Decorator for input validation."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Validate positional arguments
            for i, (arg, validator) in enumerate(zip(args, validators.values())):
                if validator:
                    validator(arg, f"argument_{i}")
            
            # Validate keyword arguments
            for key, value in kwargs.items():
                if key in validators and validators[key]:
                    validators[key](value, key)
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

# Usage
@validate_inputs(
    flow=None,  # No validation
    node=validate_node_instance,
    column=lambda col, name: validate_column_index(col, 10)  # Max 10 columns
)
def add_node_safely(flow, node, column=0):
    return flow.add_node(node, column=column)
```

### Batch Validation

```python
def validate_node_collection(nodes, node_type=None):
    """Validate a collection of nodes."""
    errors = []
    
    for i, node in enumerate(nodes):
        try:
            validate_node_instance(node, f"node_{i}")
            
            # Optional type checking
            if node_type and node.type != node_type:
                errors.append(f"Node {i}: expected type '{node_type}', got '{node.type}'")
                
        except ValidationError as e:
            errors.append(f"Node {i}: {e}")
    
    if errors:
        raise ValidationError(f"Node collection validation failed: {'; '.join(errors)}")
    
    return True

# Usage
mqtt_nodes = [MQTTIn("topic1"), MQTTIn("topic2"), "invalid_node"]

try:
    validate_node_collection(mqtt_nodes, "mqtt in")
except ValidationError as e:
    print(f"Collection validation failed: {e}")
```

### Flow Configuration Validation

```python
def validate_flow_config(name, columns, spacing=None):
    """Validate flow configuration parameters."""
    errors = []
    
    # Validate name
    if not isinstance(name, str) or not name.strip():
        errors.append("Flow name must be a non-empty string")
    
    # Validate columns
    if not isinstance(columns, list) or len(columns) < 1:
        errors.append("Columns must be a non-empty list")
    elif not all(isinstance(col, int) and col >= 0 for col in columns):
        errors.append("All column positions must be non-negative integers")
    elif len(set(columns)) != len(columns):
        errors.append("Column positions must be unique")
    
    # Validate spacing
    if spacing is not None and (not isinstance(spacing, int) or spacing < 0):
        errors.append("Spacing must be a non-negative integer")
    
    if errors:
        raise ValidationError(f"Flow configuration invalid: {'; '.join(errors)}")
    
    return True

# Usage in Flow creation
def create_validated_flow(name, columns, **kwargs):
    validate_flow_config(name, columns, kwargs.get('vertical_spacing'))
    return Flow(name, columns=columns, **kwargs)
```

## Validation Patterns

### 1. Early Validation

```python
# Good: Validate early
def process_sensor_data(flow, sensors):
    # Validate inputs first
    for sensor in sensors:
        validate_node_instance(sensor, "sensor")
    
    # Then process
    for sensor in sensors:
        flow.add_node(sensor, column=0)

# Avoid: Validate during processing
def process_sensor_data_bad(flow, sensors):
    for sensor in sensors:
        validate_node_instance(sensor, "sensor")  # May fail late
        flow.add_node(sensor, column=0)
```

### 2. Compound Validation

```python
def validate_mqtt_setup(broker, inputs):
    """Validate complete MQTT setup."""
    # Validate broker
    if not isinstance(broker, MQTTBroker):
        raise ValidationError("Broker must be MQTTBroker instance")
    
    # Validate inputs reference the broker
    for inp in inputs:
        validate_node_instance(inp, "MQTT input")
        if inp.properties.get('broker') != broker.id:
            raise ValidationError(f"MQTT input {inp.id} references wrong broker")
    
    return True
```

### 3. Conditional Validation

```python
def validate_subflow_connection(subflow, node, connection_type):
    """Validate subflow connections based on type."""
    validate_node_instance(node, "connection_node")
    
    if node.id not in subflow.node_lookup:
        raise ValidationError("Node must be added to subflow before connecting")
    
    if connection_type == "input":
        # Additional input-specific validation
        if len(subflow.base_data.get("in", [])) > 0:
            print("⚠️  Subflow already has input connection")
    
    elif connection_type == "output":
        # Additional output-specific validation
        pass
    
    else:
        raise ValidationError(f"Invalid connection type: {connection_type}")
```

### 4. Progressive Validation

```python
class FlowValidator:
    """Progressive validation with detailed reporting."""
    
    def __init__(self):
        self.warnings = []
        self.errors = []
    
    def validate_node(self, node, context=""):
        try:
            validate_node_instance(node, context)
        except ValidationError as e:
            self.errors.append(f"Node validation: {e}")
    
    def validate_connection(self, source, target, flow):
        if source.id not in flow.node_lookup:
            self.errors.append(f"Source node {source.id} not in flow")
        if target.id not in flow.node_lookup:
            self.errors.append(f"Target node {target.id} not in flow")
    
    def validate_layout(self, column, max_columns):
        try:
            validate_column_index(column, max_columns)
        except ValueError as e:
            self.errors.append(f"Layout validation: {e}")
    
    def get_report(self):
        return {
            "valid": len(self.errors) == 0,
            "errors": self.errors,
            "warnings": self.warnings,
            "summary": f"{len(self.errors)} errors, {len(self.warnings)} warnings"
        }

# Usage
validator = FlowValidator()
validator.validate_node(my_node, "input_node")
validator.validate_layout(column, len(flow.columns))

report = validator.get_report()
if not report["valid"]:
    print(f"Validation failed: {report['summary']}")
    for error in report["errors"]:
        print(f"  ❌ {error}")
```

## Best Practices

### 1. Validate at Boundaries

```python
# Validate user inputs
def create_flow_from_config(config):
    validate_flow_config(
        config["name"], 
        config["columns"], 
        config.get("spacing")
    )
    return Flow(**config)
```

### 2. Provide Clear Error Messages

```python
# Good: Specific error message
if not isinstance(qos, str) or qos not in ["0", "1", "2"]:
    raise ValidationError(f"QoS must be '0', '1', or '2', got: {qos}")

# Avoid: Generic error message
if invalid:
    raise ValidationError("Invalid input")
```

### 3. Use Type Hints with Validation

```python
from typing import List, Union

def add_multiple_nodes(flow: Flow, nodes: List[Node], column: int = 0) -> List[str]:
    """Add multiple nodes with validation."""
    validate_column_index(column, len(flow.columns))
    
    node_ids = []
    for node in nodes:
        validate_node_instance(node, "batch_node")
        node_id = flow.add_node(node, column=column)
        node_ids.append(node_id)
    
    return node_ids
```

### 4. Document Validation Requirements

```python
def create_mqtt_pipeline(broker_config: dict, topics: List[str]) -> Flow:
    """Create MQTT pipeline with validation.
    
    Args:
        broker_config: Must contain 'name', 'broker', and optionally 'port'
        topics: List of valid MQTT topic strings (no wildcards for output)
    
    Raises:
        ValidationError: If configuration is invalid
        
    Returns:
        Configured Flow ready for JSON export
    """
    # Validation implementation...
```