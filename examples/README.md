# NodeRED Flow Generator - Examples

This directory contains practical examples demonstrating how to use the NodeRED Flow Generator SDK to create flows that can be imported directly into Node-RED.

## Quick Start

```bash
# Run all examples at once
python run_all_examples.py

# Or run individual examples
python 01_basic_mqtt_http.py
python 02_data_processing_pipeline.py
python 03_subflow_example.py
python 04_iot_dashboard.py
```

## Examples Overview

### 1. Basic MQTT to HTTP Bridge (`01_basic_mqtt_http.py`)
**Difficulty: Beginner** | **Concepts: Basic flow, MQTT, HTTP, Function nodes**

A simple flow that demonstrates the fundamentals:
- MQTT input from temperature sensor
- JavaScript function for data processing
- HTTP output to webhook

**Generated file**: `01_basic_mqtt_http_flow.json`

### 2. Data Processing Pipeline (`02_data_processing_pipeline.py`)
**Difficulty: Intermediate** | **Concepts: Multiple inputs, routing, error handling**

A more complex flow showing real-world data processing:
- Multiple MQTT sensor inputs (temperature, humidity)
- Data validation and parsing
- Conditional routing based on sensor values
- Error handling and logging
- Multiple output endpoints

**Generated file**: `02_data_processing_pipeline.json`

### 3. Subflow Components (`03_subflow_example.py`)
**Difficulty: Intermediate** | **Concepts: Reusable components, subflows**

Demonstrates creating and using reusable subflow components:
- Creates a data transformation subflow
- Uses the subflow multiple times for different sensors
- Shows modular, organized flow design
- Specialized processing for different data types

**Generated file**: `03_subflow_example.json`

### 4. Complete IoT Dashboard (`04_iot_dashboard.py`)
**Difficulty: Advanced** | **Concepts: Complex flows, statistics, alerting, groups**

A comprehensive IoT monitoring system:
- Multiple sensor types (temperature, humidity, pressure, motion)
- Statistical analysis with sliding window
- Threshold-based alerting system
- Dashboard data preparation
- Multiple output destinations
- Node organization with groups

**Generated file**: `04_iot_dashboard.json`

## Using the Generated Flows

### Import into Node-RED

1. **Start Node-RED**: Open Node-RED in your browser (typically `http://localhost:1880`)

2. **Access Import Menu**: 
   - Click the hamburger menu (☰) in the top right
   - Select "Import"

3. **Import Flow**:
   - Choose "select a file to import"
   - Select any of the generated `.json` files
   - Click "Import"

4. **Deploy**: Click the "Deploy" button to activate the flow

### Customizing the Examples

Each example is fully customizable. Common modifications:

#### Change MQTT Settings
```python
# In any example, modify the MQTTBroker configuration
mqtt_broker = MQTTBroker(
    name="Your Broker Name",
    broker="your-mqtt-broker.com",  # Your broker address
    port=8883,                      # Your port (1883 for non-TLS, 8883 for TLS)
    usetls=True,                    # Enable TLS if needed
    clientid="your_client_id"       # Unique client ID
)

# Change MQTT topics
mqtt_input = MQTTIn(
    topic="your/custom/topic",      # Your topic
    qos="1",                        # Quality of service
    broker=mqtt_broker.id
)
```

#### Update HTTP Endpoints
```python
# Change HTTP destinations
http_request = HTTPRequest(
    name="Your API",
    method="POST",                  # GET, POST, PUT, DELETE, etc.
    url="https://your-api.com/endpoint",
    headers=[                       # Add custom headers
        {"Authorization": "Bearer your-token"},
        {"Content-Type": "application/json"}
    ]
)
```

#### Modify Processing Logic
```python
# Customize JavaScript functions
function_node = Function(
    name="Your Custom Logic",
    func="""
    // Your custom JavaScript processing
    const input = msg.payload;
    
    // Process the data
    msg.payload = {
        processed: input * 2,
        timestamp: new Date().toISOString()
    };
    
    return msg;
    """
)
```

## Real-World Usage Patterns

### IoT Data Collection
- Use Example 1 for simple sensor-to-cloud data flows
- Use Example 2 for multi-sensor environments with data validation
- Use Example 4 for comprehensive monitoring systems

### Industrial Automation
- Example 2's conditional routing works well for process control
- Example 3's subflows are perfect for repetitive industrial processes
- Example 4's alerting system handles equipment monitoring

### Smart Building Management
- Example 4 demonstrates environmental monitoring
- Multiple sensor types (temperature, humidity, pressure, motion)
- Statistical analysis for trend detection
- Alert generation for maintenance

### Data Integration
- All examples show integration between MQTT and HTTP systems
- Examples demonstrate data transformation and enrichment
- Error handling patterns for robust production systems

## Troubleshooting

### Common Issues

**Import Errors**:
- Ensure you have the nodered-flowgen package in your Python path
- Run `pip install -e /path/to/nodered-flowgen` if needed

**MQTT Connection Issues**:
- Update broker addresses in the examples
- Check firewall settings for MQTT ports (1883, 8883)
- Verify authentication if required

**HTTP Endpoint Errors**:
- Replace example URLs with your actual endpoints
- Add proper authentication headers
- Check network connectivity

### Testing Flows

1. **Use Debug Nodes**: Add debug nodes to see data flow
2. **Check Node Status**: Look for error indicators on nodes
3. **Monitor Logs**: Check Node-RED logs for error messages
4. **Test with Inject Nodes**: Use inject nodes to send test data

## Performance Considerations

### For Production Use

- **Resource Usage**: Complex flows (Example 4) use more CPU and memory
- **Message Rate**: High-frequency sensors may require flow optimization
- **Data Storage**: Consider message retention policies for statistical analysis
- **Error Handling**: Implement proper error recovery mechanisms

### Optimization Tips

- **Batch Processing**: Group multiple sensor readings for efficiency
- **Filter Unnecessary Data**: Add filtering to reduce message volume
- **Use Appropriate QoS**: Choose MQTT QoS based on criticality
- **Monitor Performance**: Use Node-RED's built-in performance monitoring

## Contributing

To add more examples:

1. Follow the existing naming pattern: `##_descriptive_name.py`
2. Include comprehensive comments explaining the flow logic
3. Add example to `run_all_examples.py`
4. Update this README with the new example description

## Support

- **NodeRED Flow Generator Issues**: Check the main package documentation
- **Node-RED Issues**: Consult [Node-RED documentation](https://nodered.org/docs/)
- **MQTT Issues**: Refer to MQTT broker documentation
- **JavaScript Issues**: Check Node-RED function node documentation