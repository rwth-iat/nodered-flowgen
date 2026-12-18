# NodeRED Flow Generator Library

A Python library for programmatically generating Node-RED flows with object-oriented abstractions and automatic grid layout management.

## Installation

### From Source (Current Method)

```bash
# Clone the repository
git clone <repository-url>
cd nodered-flowgen

# Install in development mode
pip install -e .
```

### Alternative: Direct Usage

```bash
# Clone and use directly
git clone <repository-url>
cd nodered-flowgen

# Add to your Python path or copy the nodered_flowgen directory to your project
```

## Quick Start

```python
from nodered_flowgen import Flow, MQTTBroker, MQTTIn, HTTPRequest

# Create a flow with grid layout
flow = Flow("My IoT Flow", columns=[170, 400, 770])

# Add MQTT broker configuration
mqtt_broker = MQTTBroker(name="Local Broker", broker="localhost", port=1883)
flow.add_node(mqtt_broker)

# Add MQTT input node
mqtt_in = MQTTIn(topic="sensor/temperature", qos="2", broker=mqtt_broker.id)
flow.add_node(mqtt_in, column=0)

# Add HTTP request node
http_request = HTTPRequest(method="POST", url="https://api.example.com/data")
flow.add_node(http_request, column=1)

# Connect the nodes
flow.connect_nodes(mqtt_in, http_request)

# Generate Node-RED compatible JSON
json_output = flow.generate_json()
print(json_output)
```

## Features

- **Grid Layout System**: Automatic node positioning with configurable columns
- **Type Safety**: Full type hint coverage for better IDE support
- **Node-RED Compatibility**: Generates JSON that can be imported into Node-RED
- **Multiple Node Types**: MQTT, HTTP, Function, Change, JSON, Group, Inject, OPC UA support
- **Subflow Support**: Create reusable subflow components
- **Input Validation**: Built-in validation for common errors
- **Zero External Dependencies**: Uses only Python standard library

## Available Node Types

- `Flow` - Main flow container with grid layout
- `Subflow` - Reusable subflow components
- `MQTTBroker` - MQTT broker configuration
- `MQTTIn` - MQTT input nodes
- `HTTPRequest` - HTTP request nodes
- `Function` - JavaScript function nodes
- `Change` - Message transformation nodes
- `Json` - JSON parsing/formatting nodes
- `Group` - Node organization and grouping
- `Inject` - Manual or timer-based flow triggers
- `OpcUaEndpoint` - OPC UA server connection configuration
- `OpcUaItem` - OPC UA NodeId to read
- `OpcUaClient` - OPC UA read/subscribe/monitor client

## Testing

```bash
# Run all tests
python run_tests.py

# Or run specific test files
python -m unittest tests.test_flow -v
```

## Project Status

This is a refactored version of the NodeRED Flow Generator, restructured into a professional library with:
- Modular architecture (split from single 578-line file)
- Comprehensive type hints
- Input validation and error handling
- Complete test suite (98 tests passing)
- Modern Python packaging

## Development

The project uses modern Python development practices:
- Type hints throughout
- Comprehensive test coverage
- Clean modular architecture
- Input validation and security considerations

## License

MIT License (see LICENSE file for details)

## Funding

<p align="center">
  <img src="docs/images/funding-logo.png" alt="Funded by the European Union – NextGenerationEU." width="400">
</p>
