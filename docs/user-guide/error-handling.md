# Error Handling

Implement robust error handling patterns for reliable flow generation and execution.

## Exception Hierarchy

The library provides a structured exception hierarchy for different types of errors:

```python
from nodered_flowgen.exceptions import (
    NodeRedFlowGenError,    # Base exception
    ValidationError,        # Input validation errors
    ConnectionError,        # Node connection errors
    ConfigurationError,     # Configuration issues
    LayoutError            # Grid layout problems
)
```

### Exception Types

| Exception | Use Case | Common Causes |
|-----------|----------|---------------|
| `ValidationError` | Invalid parameters or data | Wrong column index, invalid node types, bad QoS values |
| `ConnectionError` | Node wiring issues | Nodes not in flow, invalid connections |
| `ConfigurationError` | Setup problems | Missing template files, invalid broker config |
| `LayoutError` | Grid positioning errors | Column conflicts, invalid positions |
| `NodeRedFlowGenError` | General library errors | Base class for all library-specific errors |

## Basic Error Handling

### Simple Try-Catch Pattern

```python
from nodered_flowgen import Flow, MQTTIn, Function
from nodered_flowgen.exceptions import ValidationError, ConnectionError

def create_safe_flow():
    """Create a flow with basic error handling."""
    
    try:
        flow = Flow("Safe Flow Example")
        
        # Add nodes with validation
        input_node = MQTTIn("sensors/data", qos="1")
        processor = Function(func="return msg;", name="Data Processor")
        
        # Add to flow
        flow.add_node(input_node, column=0)
        flow.add_node(processor, column=1)
        
        # Connect nodes
        flow.connect_nodes(input_node, processor)
        
        # Generate JSON
        return flow.generate_json()
        
    except ValidationError as e:
        print(f"❌ Validation Error: {e}")
        return None
        
    except ConnectionError as e:
        print(f"❌ Connection Error: {e}")
        return None
        
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
        return None

# Usage
flow_json = create_safe_flow()
if flow_json:
    print("✅ Flow created successfully")
else:
    print("❌ Flow creation failed")
```

### Comprehensive Error Handler

```python
class FlowErrorHandler:
    """Centralized error handling for flow operations."""
    
    def __init__(self, logger=None):
        self.logger = logger or self._create_default_logger()
        self.error_count = 0
        self.warning_count = 0
    
    def _create_default_logger(self):
        import logging
        logger = logging.getLogger('nodered_flowgen')
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        return logger
    
    def handle_validation_error(self, error, context=""):
        """Handle validation errors with context."""
        self.error_count += 1
        message = f"Validation failed{' in ' + context if context else ''}: {error}"
        self.logger.error(message)
        return {
            'success': False,
            'error_type': 'validation',
            'message': str(error),
            'context': context
        }
    
    def handle_connection_error(self, error, source_node=None, target_node=None):
        """Handle connection errors with node details."""
        self.error_count += 1
        context = ""
        if source_node and target_node:
            context = f" (connecting {source_node.properties.get('name', source_node.id)} to {target_node.properties.get('name', target_node.id)})"
        
        message = f"Connection failed{context}: {error}"
        self.logger.error(message)
        return {
            'success': False,
            'error_type': 'connection',
            'message': str(error),
            'source_node': source_node.id if source_node else None,
            'target_node': target_node.id if target_node else None
        }
    
    def handle_configuration_error(self, error, component=""):
        """Handle configuration errors."""
        self.error_count += 1
        message = f"Configuration error{' in ' + component if component else ''}: {error}"
        self.logger.error(message)
        return {
            'success': False,
            'error_type': 'configuration',
            'message': str(error),
            'component': component
        }
    
    def warn(self, message, context=""):
        """Log warning message."""
        self.warning_count += 1
        full_message = f"{message}{' in ' + context if context else ''}"
        self.logger.warning(full_message)
    
    def get_summary(self):
        """Get error summary."""
        return {
            'errors': self.error_count,
            'warnings': self.warning_count,
            'has_errors': self.error_count > 0
        }

# Usage
error_handler = FlowErrorHandler()

def create_robust_flow():
    """Create flow with comprehensive error handling."""
    
    try:
        flow = Flow("Robust Flow")
        
        # Create nodes with validation
        input_node = MQTTIn("sensors/temperature", qos="1")
        flow.add_node(input_node, column=0)
        
        processor = Function(func="return msg;", name="Temperature Processor")
        flow.add_node(processor, column=1)
        
        # Connect with error handling
        flow.connect_nodes(input_node, processor)
        
        return flow.generate_json()
        
    except ValidationError as e:
        return error_handler.handle_validation_error(e, "flow creation")
        
    except ConnectionError as e:
        return error_handler.handle_connection_error(e, input_node, processor)
        
    except ConfigurationError as e:
        return error_handler.handle_configuration_error(e, "MQTT broker")
        
    except Exception as e:
        error_handler.logger.error(f"Unexpected error: {e}")
        return {'success': False, 'error_type': 'unknown', 'message': str(e)}
    
    finally:
        summary = error_handler.get_summary()
        if summary['has_errors']:
            print(f"❌ Flow creation completed with {summary['errors']} errors and {summary['warnings']} warnings")
```

## Flow-Level Error Handling

### Defensive Flow Building

```python
class SafeFlowBuilder:
    """Flow builder with built-in error handling and recovery."""
    
    def __init__(self, name, columns=None):
        self.name = name
        self.flow = None
        self.error_log = []
        self.fallback_column = 0
        
        try:
            self.flow = Flow(name, columns=columns or [100, 300, 500])
        except Exception as e:
            self.error_log.append(f"Flow creation failed: {e}")
            # Create minimal fallback flow
            self.flow = Flow(name, columns=[100, 300, 500])
    
    def safe_add_node(self, node, column=None, fallback_column=None):
        """Add node with automatic fallback on column errors."""
        
        if not self.flow:
            self.error_log.append("Cannot add node: no flow available")
            return None
        
        # Use fallback column if primary fails
        fallback = fallback_column or self.fallback_column
        
        try:
            return self.flow.add_node(node, column=column)
            
        except ValidationError as e:
            if "column" in str(e).lower() and fallback is not None:
                self.error_log.append(
                    f"Column {column} invalid for {node.properties.get('name', 'node')}, "
                    f"using fallback column {fallback}: {e}"
                )
                try:
                    return self.flow.add_node(node, column=fallback)
                except Exception as fallback_error:
                    self.error_log.append(f"Fallback also failed: {fallback_error}")
                    return None
            else:
                self.error_log.append(f"Failed to add node: {e}")
                return None
        
        except Exception as e:
            self.error_log.append(f"Unexpected error adding node: {e}")
            return None
    
    def safe_connect_nodes(self, source, target, output_index=0, max_retries=3):
        """Connect nodes with retry logic."""
        
        if not self.flow:
            self.error_log.append("Cannot connect nodes: no flow available")
            return False
        
        for attempt in range(max_retries):
            try:
                self.flow.connect_nodes(source, target, output_index=output_index)
                return True
                
            except ConnectionError as e:
                if "not in flow" in str(e).lower():
                    # Try to add missing nodes
                    if source.id not in self.flow.node_lookup:
                        self.error_log.append(f"Adding missing source node: {source.id}")
                        self.safe_add_node(source, column=self.fallback_column)
                    
                    if target.id not in self.flow.node_lookup:
                        self.error_log.append(f"Adding missing target node: {target.id}")
                        self.safe_add_node(target, column=self.fallback_column + 1)
                    
                    # Retry connection
                    continue
                else:
                    self.error_log.append(f"Connection attempt {attempt + 1} failed: {e}")
                    if attempt == max_retries - 1:
                        return False
            
            except Exception as e:
                self.error_log.append(f"Unexpected connection error on attempt {attempt + 1}: {e}")
                if attempt == max_retries - 1:
                    return False
        
        return False
    
    def validate_and_generate(self):
        """Validate flow and generate JSON with comprehensive error checking."""
        
        if not self.flow:
            return {
                'success': False,
                'error': 'No valid flow available',
                'error_log': self.error_log
            }
        
        # Pre-generation validation
        validation_errors = self._validate_flow_integrity()
        if validation_errors:
            self.error_log.extend(validation_errors)
        
        try:
            json_output = self.flow.generate_json()
            
            return {
                'success': True,
                'json': json_output,
                'warnings': self.error_log,
                'node_count': len(self.flow.nodes),
                'connection_count': sum(
                    len(node.wires) for node in self.flow.nodes 
                    if hasattr(node, 'wires')
                )
            }
            
        except Exception as e:
            self.error_log.append(f"JSON generation failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'error_log': self.error_log
            }
    
    def _validate_flow_integrity(self):
        """Validate flow integrity before JSON generation."""
        errors = []
        
        if not self.flow.nodes:
            errors.append("Flow contains no nodes")
            return errors
        
        # Check for isolated nodes
        isolated_nodes = []
        for node_id, node in self.flow.node_lookup.items():
            if hasattr(node, 'wires'):
                has_outputs = bool(node.wires)
                has_inputs = any(
                    node_id in wire_list
                    for other_node in self.flow.node_lookup.values()
                    if hasattr(other_node, 'wires')
                    for wire_list in other_node.wires
                )
                
                if not has_outputs and not has_inputs:
                    isolated_nodes.append(node_id)
        
        if isolated_nodes:
            errors.append(f"Isolated nodes detected: {isolated_nodes}")
        
        # Check for missing required properties
        for node_id, node in self.flow.node_lookup.items():
            if node.type == "mqtt in" and not node.properties.get('broker'):
                errors.append(f"MQTT input node {node_id} missing broker configuration")
            
            if node.type == "http request" and not node.properties.get('url'):
                errors.append(f"HTTP request node {node_id} missing URL")
        
        return errors

# Usage example
builder = SafeFlowBuilder("Robust Flow Example")

# Add nodes with error handling
input_node = MQTTIn("sensors/data", qos="1")
processor = Function(func="return msg;", name="Data Processor")
output_node = HTTPRequest("POST", "https://api.example.com")

builder.safe_add_node(input_node, column=0)
builder.safe_add_node(processor, column=1)
builder.safe_add_node(output_node, column=2)

# Connect with error handling
builder.safe_connect_nodes(input_node, processor)
builder.safe_connect_nodes(processor, output_node)

# Generate with validation
result = builder.validate_and_generate()

if result['success']:
    print("✅ Flow generated successfully")
    if result['warnings']:
        print(f"⚠️  Warnings: {len(result['warnings'])}")
else:
    print(f"❌ Flow generation failed: {result['error']}")
    print("Error log:")
    for error in result['error_log']:
        print(f"  - {error}")
```

## Node-Level Error Handling

### Robust Function Nodes

```python
def create_error_safe_function(func_code, error_handling="return_error"):
    """Create Function node with built-in error handling."""
    
    error_handlers = {
        "return_error": """
            try {
                {original_code}
            } catch (error) {
                msg.payload = {
                    error: error.message,
                    error_type: error.name,
                    original_payload: msg.payload,
                    timestamp: new Date().toISOString(),
                    node_id: node.id
                };
                return [null, msg];  // Error output
            }
        """,
        
        "log_and_continue": """
            try {
                {original_code}
            } catch (error) {
                node.error(error.message, msg);
                // Return original message to continue flow
                return msg;
            }
        """,
        
        "retry_with_fallback": """
            const maxRetries = 3;
            const retryCount = msg.retryCount || 0;
            
            try {
                {original_code}
            } catch (error) {
                if (retryCount < maxRetries) {
                    msg.retryCount = retryCount + 1;
                    msg.error = error.message;
                    // Send to retry output
                    return [null, msg];
                } else {
                    // Max retries reached, send to error output
                    msg.payload = {
                        error: "Max retries exceeded",
                        last_error: error.message,
                        retry_count: retryCount,
                        original_payload: msg.original_payload || msg.payload
                    };
                    return [null, null, msg];  // Error output
                }
            }
        """
    }
    
    if error_handling not in error_handlers:
        raise ValueError(f"Unknown error handling mode: {error_handling}")
    
    wrapped_code = error_handlers[error_handling].format(original_code=func_code)
    
    outputs = {
        "return_error": 2,
        "log_and_continue": 1,
        "retry_with_fallback": 3
    }[error_handling]
    
    return Function(
        func=wrapped_code,
        outputs=outputs,
        name=f"Error-Safe Function ({error_handling})"
    )

# Usage examples

# Simple error handling - returns error object
safe_processor = create_error_safe_function(
    func_code="""
    if (!msg.payload.temperature) {
        throw new Error("Missing temperature data");
    }
    msg.payload.temperature_f = (msg.payload.temperature * 9/5) + 32;
    return msg;
    """,
    error_handling="return_error"
)

# Retry logic with fallback
retry_processor = create_error_safe_function(
    func_code="""
    // Simulate unreliable processing
    if (Math.random() < 0.3) {
        throw new Error("Random processing failure");
    }
    msg.payload.processed = true;
    return msg;
    """,
    error_handling="retry_with_fallback"
)
```

### Input Validation Patterns

```python
class NodeValidator:
    """Validation utilities for node creation."""
    
    @staticmethod
    def validate_mqtt_config(topic, qos, broker_id):
        """Validate MQTT node configuration."""
        errors = []
        
        if not topic or not isinstance(topic, str):
            errors.append("Topic must be a non-empty string")
        
        if qos not in ["0", "1", "2"]:
            errors.append(f"QoS must be '0', '1', or '2', got: {qos}")
        
        if not broker_id or not isinstance(broker_id, str):
            errors.append("Broker ID must be a non-empty string")
        
        # Check for invalid MQTT topic characters
        if topic and any(char in topic for char in ['\0', '\n', '\r']):
            errors.append("Topic contains invalid characters")
        
        if errors:
            raise ValidationError(f"MQTT configuration invalid: {'; '.join(errors)}")
        
        return True
    
    @staticmethod
    def validate_http_config(method, url):
        """Validate HTTP request configuration."""
        errors = []
        
        valid_methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']
        if method not in valid_methods:
            errors.append(f"Method must be one of {valid_methods}, got: {method}")
        
        if url and not isinstance(url, str):
            errors.append("URL must be a string")
        
        # Basic URL validation
        if url and not (url.startswith('http://') or url.startswith('https://') or url.startswith('/')):
            errors.append("URL must start with http://, https://, or / for relative URLs")
        
        if errors:
            raise ValidationError(f"HTTP configuration invalid: {'; '.join(errors)}")
        
        return True
    
    @staticmethod
    def validate_function_code(func_code):
        """Basic validation for Function node code."""
        errors = []
        
        if not func_code or not isinstance(func_code, str):
            errors.append("Function code must be a non-empty string")
            return False
        
        # Check for potentially dangerous patterns
        dangerous_patterns = [
            'require("fs")',
            'require("child_process")',
            'require("os")',
            'process.exit',
            'global.',
            '__dirname',
            '__filename'
        ]
        
        for pattern in dangerous_patterns:
            if pattern in func_code:
                errors.append(f"Function code contains potentially dangerous pattern: {pattern}")
        
        if errors:
            raise ValidationError(f"Function code validation failed: {'; '.join(errors)}")
        
        return True

# Safe node creation functions
def create_safe_mqtt_in(topic, qos="1", broker_id=None, **kwargs):
    """Create MQTT input with validation."""
    try:
        NodeValidator.validate_mqtt_config(topic, qos, broker_id)
        return MQTTIn(topic=topic, qos=qos, broker=broker_id, **kwargs)
    except ValidationError as e:
        print(f"MQTT Input validation failed: {e}")
        # Return a safe fallback
        return MQTTIn(topic="fallback/topic", qos="0", broker=broker_id or "default")

def create_safe_function(func_code, name="Safe Function", **kwargs):
    """Create Function node with validation."""
    try:
        NodeValidator.validate_function_code(func_code)
        return Function(func=func_code, name=name, **kwargs)
    except ValidationError as e:
        print(f"Function validation failed: {e}")
        # Return a safe passthrough function
        return Function(func="return msg;", name=f"{name} (Fallback)", **kwargs)

def create_safe_http_request(method, url, **kwargs):
    """Create HTTP request with validation."""
    try:
        NodeValidator.validate_http_config(method, url)
        return HTTPRequest(method=method, url=url, **kwargs)
    except ValidationError as e:
        print(f"HTTP Request validation failed: {e}")
        # Return a safe mock endpoint
        return HTTPRequest(method="GET", url="https://httpbin.org/status/200", name="Fallback Endpoint")
```

## Error Recovery Strategies

### Automatic Recovery Patterns

```python
class FlowRecoveryManager:
    """Manages automatic recovery strategies for flow errors."""
    
    def __init__(self):
        self.recovery_strategies = {
            'missing_broker': self._recover_missing_broker,
            'invalid_column': self._recover_invalid_column,
            'connection_failed': self._recover_connection_failed,
            'node_creation_failed': self._recover_node_creation_failed
        }
    
    def _recover_missing_broker(self, flow, error_context):
        """Recover from missing MQTT broker."""
        print("⚠️  Recovering from missing MQTT broker...")
        
        # Create a default broker
        default_broker = MQTTBroker(
            name="Default Broker",
            broker="localhost",
            port=1883
        )
        
        flow.add_node(default_broker)
        
        # Update all MQTT nodes to use the default broker
        for node in flow.nodes:
            if hasattr(node, 'type') and node.type in ['mqtt in', 'mqtt out']:
                if not node.properties.get('broker'):
                    node.properties['broker'] = default_broker.id
        
        return {'success': True, 'message': 'Added default MQTT broker'}
    
    def _recover_invalid_column(self, flow, error_context):
        """Recover from invalid column index."""
        print("⚠️  Recovering from invalid column...")
        
        node = error_context.get('node')
        invalid_column = error_context.get('column')
        
        if node:
            # Try to add node to the last valid column
            fallback_column = len(flow.columns) - 1
            try:
                flow.add_node(node, column=fallback_column)
                return {
                    'success': True, 
                    'message': f'Added node to fallback column {fallback_column}'
                }
            except Exception as e:
                return {
                    'success': False, 
                    'message': f'Fallback column also failed: {e}'
                }
        
        return {'success': False, 'message': 'No node provided for recovery'}
    
    def _recover_connection_failed(self, flow, error_context):
        """Recover from failed node connection."""
        print("⚠️  Recovering from connection failure...")
        
        source = error_context.get('source')
        target = error_context.get('target')
        
        if not source or not target:
            return {'success': False, 'message': 'Missing source or target node'}
        
        # Check if nodes are in the flow
        missing_nodes = []
        if source.id not in flow.node_lookup:
            missing_nodes.append(('source', source))
        if target.id not in flow.node_lookup:
            missing_nodes.append(('target', target))
        
        # Add missing nodes
        for node_type, node in missing_nodes:
            try:
                # Add to first available column
                flow.add_node(node, column=0)
                print(f"Added missing {node_type} node: {node.id}")
            except Exception as e:
                return {
                    'success': False, 
                    'message': f'Failed to add missing {node_type} node: {e}'
                }
        
        # Retry connection
        try:
            flow.connect_nodes(source, target)
            return {'success': True, 'message': 'Connection recovered successfully'}
        except Exception as e:
            return {'success': False, 'message': f'Connection retry failed: {e}'}
    
    def _recover_node_creation_failed(self, flow, error_context):
        """Recover from node creation failure."""
        print("⚠️  Recovering from node creation failure...")
        
        node_type = error_context.get('node_type', 'unknown')
        
        # Create a simple fallback node
        try:
            fallback_node = Function(
                func="return msg;",
                name=f"Fallback for {node_type}"
            )
            return {
                'success': True, 
                'node': fallback_node,
                'message': f'Created fallback node for {node_type}'
            }
        except Exception as e:
            return {
                'success': False, 
                'message': f'Failed to create fallback node: {e}'
            }
    
    def attempt_recovery(self, flow, strategy_name, error_context):
        """Attempt to recover from an error using the specified strategy."""
        
        if strategy_name not in self.recovery_strategies:
            return {
                'success': False, 
                'message': f'Unknown recovery strategy: {strategy_name}'
            }
        
        try:
            return self.recovery_strategies[strategy_name](flow, error_context)
        except Exception as e:
            return {
                'success': False, 
                'message': f'Recovery strategy failed: {e}'
            }

# Usage with automatic recovery
def create_self_healing_flow():
    """Create a flow with automatic error recovery."""
    
    recovery_manager = FlowRecoveryManager()
    
    try:
        flow = Flow("Self-Healing Flow")
        
        # Attempt to create nodes
        try:
            input_node = MQTTIn("sensors/data", qos="1", broker="missing-broker")
        except ValidationError as e:
            print(f"Node creation failed: {e}")
            recovery_result = recovery_manager.attempt_recovery(
                flow, 'missing_broker', {'error': e}
            )
            if recovery_result['success']:
                input_node = MQTTIn("sensors/data", qos="1")
            else:
                raise e
        
        # Add nodes with recovery
        try:
            flow.add_node(input_node, column=0)
        except ValidationError as e:
            recovery_result = recovery_manager.attempt_recovery(
                flow, 'invalid_column', {'node': input_node, 'column': 0, 'error': e}
            )
            if not recovery_result['success']:
                raise e
        
        processor = Function(func="return msg;", name="Processor")
        flow.add_node(processor, column=1)
        
        # Connect with recovery
        try:
            flow.connect_nodes(input_node, processor)
        except ConnectionError as e:
            recovery_result = recovery_manager.attempt_recovery(
                flow, 'connection_failed', {
                    'source': input_node, 
                    'target': processor, 
                    'error': e
                }
            )
            if not recovery_result['success']:
                raise e
        
        return flow.generate_json()
        
    except Exception as e:
        print(f"❌ Self-healing flow creation failed: {e}")
        return None

# Test the self-healing flow
flow_json = create_self_healing_flow()
if flow_json:
    print("✅ Self-healing flow created successfully")
```

## Testing Error Scenarios

### Error Injection for Testing

```python
class ErrorInjector:
    """Inject errors for testing error handling code."""
    
    def __init__(self):
        self.error_scenarios = {
            'invalid_qos': lambda: MQTTIn("test/topic", qos="invalid"),
            'missing_url': lambda: HTTPRequest("POST", ""),
            'invalid_column': lambda flow: flow.add_node(Function(func="return msg;"), column=999),
            'connection_missing_node': lambda flow: flow.connect_nodes(
                Function(func="return msg;"), 
                Function(func="return msg;")
            )
        }
    
    def test_error_scenario(self, scenario_name, flow=None):
        """Test a specific error scenario."""
        
        if scenario_name not in self.error_scenarios:
            raise ValueError(f"Unknown scenario: {scenario_name}")
        
        try:
            if flow and 'flow' in str(self.error_scenarios[scenario_name]):
                self.error_scenarios[scenario_name](flow)
            else:
                self.error_scenarios[scenario_name]()
            
            return {'success': True, 'error': None}
            
        except Exception as e:
            return {'success': False, 'error': e, 'error_type': type(e).__name__}
    
    def run_all_scenarios(self):
        """Run all error scenarios and return results."""
        results = {}
        
        for scenario in self.error_scenarios:
            test_flow = Flow("Test Flow") if 'flow' in scenario else None
            results[scenario] = self.test_error_scenario(scenario, test_flow)
        
        return results

# Test error handling
injector = ErrorInjector()
results = injector.run_all_scenarios()

print("Error Scenario Test Results:")
for scenario, result in results.items():
    status = "✅ Caught" if not result['success'] else "❌ Missed"
    error_type = result.get('error_type', 'None')
    print(f"  {status} {scenario}: {error_type}")
```

## Best Practices

### 1. Fail Fast with Clear Messages

```python
# Good: Clear, specific error messages
if not isinstance(qos, str) or qos not in ["0", "1", "2"]:
    raise ValidationError(f"QoS must be '0', '1', or '2', got: {qos} ({type(qos).__name__})")

# Avoid: Generic error messages
if invalid:
    raise ValidationError("Invalid input")
```

### 2. Use Context Managers for Resource Cleanup

```python
class FlowContext:
    """Context manager for safe flow operations."""
    
    def __init__(self, name, **kwargs):
        self.name = name
        self.kwargs = kwargs
        self.flow = None
        self.temp_nodes = []
    
    def __enter__(self):
        self.flow = Flow(self.name, **self.kwargs)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            print(f"Flow creation failed: {exc_val}")
            # Cleanup temporary resources
            self.temp_nodes.clear()
        return False  # Don't suppress exceptions
    
    def add_node(self, node, **kwargs):
        if self.flow:
            self.temp_nodes.append(node)
            return self.flow.add_node(node, **kwargs)

# Usage
with FlowContext("Context Flow") as ctx:
    node1 = Function(func="return msg;")
    node2 = Function(func="return msg;")
    
    ctx.add_node(node1, column=0)
    ctx.add_node(node2, column=1)
    
    json_output = ctx.flow.generate_json()
```

### 3. Log Errors Appropriately

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger('nodered_flowgen')

def logged_flow_creation():
    """Flow creation with proper logging."""
    
    try:
        logger.info("Starting flow creation")
        
        flow = Flow("Logged Flow")
        
        node = MQTTIn("test/topic", qos="1")
        logger.debug(f"Created MQTT input node: {node.id}")
        
        flow.add_node(node, column=0)
        logger.info(f"Added node to flow: {node.id}")
        
        json_output = flow.generate_json()
        logger.info("Flow JSON generated successfully")
        
        return json_output
        
    except ValidationError as e:
        logger.error(f"Validation error during flow creation: {e}")
        raise
        
    except Exception as e:
        logger.critical(f"Unexpected error during flow creation: {e}", exc_info=True)
        raise
```

### 4. Provide Recovery Suggestions

```python
class InformativeError(Exception):
    """Error with recovery suggestions."""
    
    def __init__(self, message, suggestions=None):
        super().__init__(message)
        self.suggestions = suggestions or []
    
    def __str__(self):
        base_message = super().__str__()
        if self.suggestions:
            suggestions_text = "\n".join(f"  - {suggestion}" for suggestion in self.suggestions)
            return f"{base_message}\n\nSuggestions:\n{suggestions_text}"
        return base_message

def validate_with_suggestions(column, max_columns):
    """Validate column with helpful suggestions."""
    
    if column < 0 or column >= max_columns:
        suggestions = [
            f"Use a column index between 0 and {max_columns - 1}",
            f"Add more columns to the flow if you need column {column}",
            "Check if you're using 0-based indexing (first column is 0)"
        ]
        
        raise InformativeError(
            f"Column index {column} is out of range (0-{max_columns - 1})",
            suggestions
        )

# Usage
try:
    validate_with_suggestions(5, 3)
except InformativeError as e:
    print(e)  # Includes suggestions
```

## Next Steps

- **[Examples](../examples/index.md)** - See complete error handling examples
- **[API Reference](../api/exceptions.md)** - Detailed exception documentation
- **[Testing Guide](../development/testing.md)** - Learn to test error scenarios
- **[Best Practices](../development/best-practices.md)** - Advanced error handling patterns