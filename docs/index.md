# NodeRED Flow Generator Library

<div align="center">

**A modern Python library for programmatically generating Node-RED flows**

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/rwth-iat/nodered-flowgen/blob/main/LICENSE)
[![Tests](https://img.shields.io/badge/tests-98%20passed-brightgreen.svg)](https://github.com/rwth-iat/nodered-flowgen/actions)

</div>

## Overview

The NodeRED Flow Generator Library empowers developers to create sophisticated Node-RED flows using Python code instead of the visual editor. Build IoT pipelines, data processing workflows, and automation systems with clean, maintainable, and version-controlled code.

## ✨ Key Features

- **🎯 Intuitive API** - Clean, Pythonic interface for flow creation
- **🏗️ Modular Architecture** - Well-organized, extensible codebase  
- **📐 Grid Layout System** - Automatic node positioning with configurable columns
- **🔄 Subflow Support** - Create reusable components for complex workflows
- **🛡️ Type Safety** - Full type hints for excellent IDE support
- **⚡ Zero Dependencies** - Uses only Python standard library
- **📊 Production Ready** - Comprehensive test suite with 98 tests passing

## Quick Example

```python
from nodered_flowgen import Flow, MQTTBroker, MQTTIn, Function, HTTPRequest

# Create flow with automatic grid layout
flow = Flow("IoT Data Pipeline", columns=[100, 350, 600])

# Add MQTT broker configuration
broker = MQTTBroker("IoT Broker", "mqtt.company.com", port=1883)
flow.add_node(broker)

# Add sensor input
sensor = MQTTIn("sensors/temperature", qos="1", broker=broker.id)
flow.add_node(sensor, column=0)

# Add data processing
processor = Function(
    name="Process Data",
    func="""
    msg.payload = {
        temperature: parseFloat(msg.payload),
        timestamp: new Date().toISOString(),
        alert: parseFloat(msg.payload) > 30 ? "HIGH" : "NORMAL"
    };
    return msg;
    """
)
flow.add_node(processor, column=1)

# Add output endpoint
webhook = HTTPRequest("POST", "https://api.company.com/sensor-data")
flow.add_node(webhook, column=2)

# Connect the pipeline
flow.connect_nodes(sensor, processor)
flow.connect_nodes(processor, webhook)

# Generate Node-RED compatible JSON
json_output = flow.generate_json()
```

## Architecture Overview

```mermaid
graph TB
    A[NodeBase] --> B[Node]
    A --> C[ConfigNode]
    
    B --> D[MQTTIn]
    B --> E[HTTPRequest]
    B --> F[Function]
    B --> G[Change]
    B --> H[Json]
    
    C --> I[MQTTBroker]
    
    J[Flow] --> K[Grid Layout]
    J --> L[Node Management]
    J --> M[JSON Export]
    
    N[Subflow] --> J
    
    style A fill:#e1f5fe
    style J fill:#f3e5f5
    style N fill:#e8f5e8
```

## Use Cases

### 🏭 Industrial IoT
- **Sensor Data Collection**: MQTT → Processing → Database storage
- **Equipment Monitoring**: Real-time metrics with alerting
- **Process Automation**: Complex control logic with fail-safes

### 🏢 Smart Buildings  
- **Environmental Monitoring**: Temperature, humidity, air quality
- **Energy Management**: Usage tracking and optimization
- **Security Systems**: Motion detection and access control

### 📊 Data Integration
- **API Orchestration**: Connect multiple services and APIs  
- **Data Transformation**: ETL pipelines with validation
- **Real-time Analytics**: Stream processing with dashboards

### 🔧 DevOps Automation
- **CI/CD Pipelines**: Deployment triggers and notifications
- **System Monitoring**: Health checks and alerting
- **Infrastructure Management**: Automated scaling and maintenance

## Why Choose This SDK?

| Feature | Visual Editor | **This SDK** |
|---------|---------------|-------------|
| **Version Control** | Manual export/import | ✅ Git-native workflow |
| **Code Reuse** | Copy/paste components | ✅ Object-oriented design |
| **Testing** | Manual validation | ✅ Automated test suites |
| **Documentation** | Screenshots & notes | ✅ Self-documenting code |
| **Team Collaboration** | Shared workspace | ✅ Standard dev practices |
| **Complex Logic** | Limited JS editing | ✅ Full IDE support |

## Getting Started

<div class="grid cards" markdown>

-   :material-rocket-launch-outline: **[Quick Start Guide](getting-started/quickstart.md)**

    ---

    Get up and running in minutes with our comprehensive quickstart guide

-   :material-book-open-page-variant-outline: **[Core Concepts](user-guide/concepts.md)**

    ---

    Understand the fundamental concepts and architecture of the SDK

-   :material-code-braces: **[Examples](examples/index.md)**

    ---

    Explore practical examples from basic flows to complex IoT systems

-   :material-api: **[API Reference](api/index.md)**

    ---

    Complete API documentation with detailed class and method references

</div>

## Community & Support

- **📖 Documentation**: Comprehensive guides and API reference
- **🧪 Examples**: Production-ready templates and patterns  
- **🐛 Issues**: Bug reports and feature requests on GitHub
- **💬 Discussions**: Community support and best practices
- **🚀 Contributions**: Welcome! See our contribution guidelines

---

<div align="center">

**Ready to build powerful Node-RED flows with Python?**

[Get Started](getting-started/installation.md){ .md-button .md-button--primary }
[View Examples](examples/index.md){ .md-button }

</div>