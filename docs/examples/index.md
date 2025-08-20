# Examples

Comprehensive examples demonstrating real-world usage of the NodeRED Flow Generator Library.

## Quick Examples

### Basic MQTT to HTTP Bridge

```python
from nodered_flowgen import Flow, MQTTBroker, MQTTIn, HTTPRequest

# Create flow
flow = Flow("MQTT to HTTP Bridge")

# Configure MQTT broker
broker = MQTTBroker(
    name="Local Broker",
    broker="localhost",
    port=1883
)

# Create nodes
mqtt_input = MQTTIn(
    topic="sensors/temperature",
    qos="1",
    broker=broker.id,
    name="Temperature Sensor"
)

api_call = HTTPRequest(
    method="POST",
    url="https://api.example.com/data",
    headers={"Content-Type": "application/json"},
    name="Send to API"
)

# Build flow
flow.add_node(broker)
flow.add_node(mqtt_input, column=0)
flow.add_node(api_call, column=1)
flow.connect_nodes(mqtt_input, api_call)

# Generate Node-RED compatible JSON
print(flow.generate_json())
```

### Data Processing Pipeline

```python
from nodered_flowgen import Flow, Function, Change, Json

# Create data processing flow
flow = Flow("Data Processing Pipeline", columns=[100, 300, 500, 700])

# Input validation
validator = Function(
    name="Validate Input",
    func="""
    if (!msg.payload.temperature || typeof msg.payload.temperature !== 'number') {
        msg.payload = { error: "Invalid temperature data" };
        return [null, msg];  // Error output
    }
    return [msg, null];  // Valid output
    """,
    outputs=2
)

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
        "t": "set",
        "p": "payload.fahrenheit",
        "pt": "msg",
        "to": "($number(payload.temperature) * 9/5) + 32",
        "tot": "jsonata"
    }
])

# JSON formatting
formatter = Json(action="str", name="Format as JSON")

# Error handler
error_handler = Function(
    name="Error Handler",
    func="""
    node.error(msg.payload.error, msg);
    return null;  // Stop processing
    """
)

# Build pipeline
flow.add_node(validator, column=0)
flow.add_node(transformer, column=1)
flow.add_node(formatter, column=2)
flow.add_node(error_handler, column=3)

# Connect pipeline
flow.connect_nodes(validator, transformer, output_index=0)  # Valid data
flow.connect_nodes(validator, error_handler, output_index=1)  # Errors
flow.connect_nodes(transformer, formatter)

print(flow.generate_json())
```

## Complete Examples

Explore complete, production-ready examples:

### [Basic Examples](basic.md)
- Simple MQTT-HTTP bridge
- Data validation and transformation
- Error handling patterns
- JSON processing workflows

### [IoT Examples](iot.md)
- Sensor data collection
- Device management
- Real-time monitoring
- Alert systems

### [API Integration](api.md)
- REST API orchestration
- Webhook processing
- Authentication flows
- Rate limiting

### [Data Processing](data-processing.md)
- ETL pipelines
- Stream processing
- Batch operations
- Data aggregation

### [Advanced Patterns](advanced.md)
- Subflow libraries
- Dynamic routing
- Event-driven architectures
- Complex error handling

### [Real-World Use Cases](real-world.md)
- Production deployments
- Integration scenarios
- Performance optimization
- Maintenance strategies

## Running the Examples

### Prerequisites

```bash
# Install the library
pip install nodered-flowgen

# Or install from source
git clone https://github.com/rwth-iat/nodered-flowgen.git
cd nodered-flowgen
pip install -e .
```

### Example Structure

Each example includes:

1. **Python code** - Complete implementation
2. **Generated JSON** - Node-RED compatible output
3. **Documentation** - Explanation and use cases
4. **Variations** - Alternative implementations

### Running Examples

```bash
# Navigate to examples directory
cd examples/

# Run individual examples
python basic_mqtt_http.py
python data_processing_pipeline.py
python subflow_demo.py
python iot_dashboard.py

# Or run all examples
python run_all_examples.py
```

### Generated Output

Each example generates:

- **JSON files** - Ready to import into Node-RED
- **Console output** - Formatted JSON and status messages
- **Validation results** - Flow integrity checks

## Example Categories

### By Complexity

#### Beginner
- Basic node creation
- Simple connections
- JSON generation

#### Intermediate
- Multi-node flows
- Error handling
- Configuration management

#### Advanced
- Subflow creation
- Dynamic routing
- Complex architectures

### By Use Case

#### IoT & Sensors
- MQTT integration
- Device monitoring
- Data collection

#### API & Web Services
- HTTP integration
- Webhook handling
- Service orchestration

#### Data Processing
- Transformation pipelines
- Validation workflows
- Aggregation patterns

#### System Integration
- Service connections
- Event processing
- Message routing

## Best Practices Demonstrated

### Code Organization

```python
# Good: Organized example structure
def create_sensor_flow():
    """Create a comprehensive sensor data flow."""
    
    # Configuration
    config = {
        'mqtt_broker': {'host': 'localhost', 'port': 1883},
        'api_endpoint': 'https://api.example.com/sensors',
        'validation_rules': {'min_temp': -40, 'max_temp': 80}
    }
    
    # Create flow
    flow = Flow("Sensor Data Flow", columns=[80, 280, 480, 680])
    
    # Add components
    broker = create_mqtt_broker(config['mqtt_broker'])
    input_nodes = create_input_nodes(broker)
    processing_nodes = create_processing_pipeline(config['validation_rules'])
    output_nodes = create_output_endpoints(config['api_endpoint'])
    
    # Assemble flow
    assemble_flow(flow, broker, input_nodes, processing_nodes, output_nodes)
    
    return flow

def main():
    flow = create_sensor_flow()
    
    # Generate and save
    json_output = flow.generate_json()
    save_flow_json(json_output, "sensor_flow.json")
    
    print("✅ Sensor flow created successfully")

if __name__ == "__main__":
    main()
```

### Error Handling

```python
# Demonstrate proper error handling
try:
    flow = create_complex_flow()
    json_output = flow.generate_json()
    
except ValidationError as e:
    print(f"❌ Validation Error: {e}")
    print("Check your node configurations and try again.")
    
except ConnectionError as e:
    print(f"❌ Connection Error: {e}")
    print("Ensure all nodes are added to the flow before connecting.")
    
except Exception as e:
    print(f"❌ Unexpected Error: {e}")
    print("Please check the error details and consult the documentation.")
```

### Documentation

```python
def create_authentication_flow():
    """
    Create an authentication flow for API requests.
    
    This example demonstrates:
    - HTTP input for authentication requests
    - Function node for token validation
    - Conditional routing based on auth status
    - Error responses for invalid tokens
    
    Flow Structure:
    1. HTTP Input (POST /auth)
    2. Token Validator (Function)
    3. Success Response (HTTP Response)
    4. Error Response (HTTP Response)
    
    Returns:
        Flow: Configured authentication flow
    """
    pass
```

## Testing Examples

### Validation Tests

```python
def test_example_flows():
    """Test that all examples generate valid JSON."""
    
    examples = [
        create_basic_mqtt_flow,
        create_data_processing_flow,
        create_iot_dashboard_flow,
        create_api_integration_flow
    ]
    
    for example_func in examples:
        try:
            flow = example_func()
            json_output = flow.generate_json()
            
            # Validate JSON structure
            import json
            parsed = json.loads(json_output)
            assert isinstance(parsed, list)
            assert len(parsed) > 0
            
            print(f"✅ {example_func.__name__} - Valid JSON generated")
            
        except Exception as e:
            print(f"❌ {example_func.__name__} - Failed: {e}")

if __name__ == "__main__":
    test_example_flows()
```

## Contributing Examples

### Example Template

```python
"""
Example: [Brief Description]

Description:
[Detailed explanation of what this example demonstrates]

Use Cases:
- [Use case 1]
- [Use case 2]
- [Use case 3]

Key Concepts:
- [Concept 1]
- [Concept 2]

Prerequisites:
- [Requirement 1]
- [Requirement 2]
"""

from nodered_flowgen import Flow, Node, Function  # Import required classes

def create_example_flow():
    """Create the example flow."""
    
    # Implementation
    pass

def main():
    """Main execution function."""
    
    try:
        flow = create_example_flow()
        json_output = flow.generate_json()
        
        # Save output
        with open('example_output.json', 'w') as f:
            f.write(json_output)
        
        print("✅ Example completed successfully")
        print(f"Generated JSON saved to example_output.json")
        
    except Exception as e:
        print(f"❌ Example failed: {e}")

if __name__ == "__main__":
    main()
```

### Submission Guidelines

1. **Clear Purpose**: Each example should demonstrate specific concepts
2. **Complete Code**: Include all necessary imports and setup
3. **Documentation**: Explain what the example does and why
4. **Error Handling**: Show proper error handling patterns
5. **Real-World Relevance**: Base examples on actual use cases

## Getting Help

- **First time?** Start with [Basic Examples](basic.md)
- **Specific question?** Check [API Reference](../api/index.md)
- **Need help?** See [User Guide](../user-guide/index.md)
- **Found an issue?** Report on GitHub Issues

---

**Ready to explore?** Choose an example category above or start with the [Basic Examples](basic.md) to learn the fundamentals.