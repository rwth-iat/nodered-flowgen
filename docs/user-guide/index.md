# User Guide

Comprehensive guide to using the NodeRED Flow Generator Library effectively.

## What You'll Learn

This user guide covers everything you need to know to master the library:

- **[Core Concepts](concepts.md)** - Fundamental concepts and architecture
- **[Flow Management](flows.md)** - Creating and organizing flows
- **[Node Types](nodes.md)** - Available nodes and their usage
- **[Subflows](subflows.md)** - Reusable components and patterns
- **[Grid Layout](layout.md)** - Automatic positioning system
- **[Error Handling](error-handling.md)** - Best practices for robust code

## Quick Navigation

<div class="grid cards" markdown>

-   :material-lightbulb-outline: **[Core Concepts](concepts.md)**

    ---

    Understand the fundamental building blocks: NodeBase, Node, ConfigNode, Flow

-   :material-sitemap: **[Flow Management](flows.md)**

    ---

    Learn to create, organize, and export flows with the grid layout system

-   :material-nodejs: **[Node Types](nodes.md)**

    ---

    Master all available node types from MQTT to HTTP to data processing

-   :material-repeat-variant: **[Subflows](subflows.md)**

    ---

    Create reusable components for complex workflows and better organization

-   :material-grid: **[Grid Layout](layout.md)**

    ---

    Understand the automatic positioning system for clean, organized flows

-   :material-alert-circle-outline: **[Error Handling](error-handling.md)**

    ---

    Handle errors gracefully and build robust flow generation code

</div>

## Learning Path

### Beginner (New to the Library)
1. Start with **[Core Concepts](concepts.md)** to understand the basics
2. Follow the **[Getting Started Guide](../getting-started/quickstart.md)** 
3. Learn about **[Node Types](nodes.md)** and their capabilities
4. Practice with **[Flow Management](flows.md)** techniques

### Intermediate (Building Real Flows)
1. Master **[Grid Layout](layout.md)** for professional-looking flows
2. Learn **[Subflows](subflows.md)** for code reuse and organization
3. Implement proper **[Error Handling](error-handling.md)**
4. Explore **[Advanced Examples](../examples/advanced.md)**

### Advanced (Production Usage)
1. Study **[Real-World Use Cases](../examples/real-world.md)**
2. Review **[API Reference](../api/index.md)** for detailed specifications
3. Contribute to **[Development](../development/index.md)**

## Common Workflows

### IoT Data Pipeline
```mermaid
graph LR
    A[MQTT Sensors] --> B[Data Validation]
    B --> C[Processing Logic]
    C --> D[Database Storage]
    D --> E[Dashboard API]
    
    style A fill:#e3f2fd
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style E fill:#fce4ec
```

### API Orchestration
```mermaid
graph LR
    A[HTTP Request] --> B[Authentication]
    B --> C[Data Transform]
    C --> D[Multiple APIs]
    D --> E[Response Aggregation]
    
    style A fill:#e3f2fd
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style E fill:#fce4ec
```

### Event Processing
```mermaid
graph LR
    A[Event Sources] --> B[Event Filter]
    B --> C[Event Router]
    C --> D[Event Handlers]
    D --> E[Notifications]
    
    style A fill:#e3f2fd
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style E fill:#fce4ec
```

## Key Principles

### 1. **Declarative Flow Building**
Define what you want, not how to build it:

```python
# Declare your intent clearly
sensor_flow = Flow("Temperature Monitoring")
temp_sensor = MQTTIn("sensors/temperature", qos="1")
alert_handler = Function(func="if (msg.payload > 30) return msg;")
notification = HTTPRequest("POST", "https://alerts.com/api")

# Library handles the details
sensor_flow.add_node(temp_sensor, column=0)
sensor_flow.add_node(alert_handler, column=1)
sensor_flow.add_node(notification, column=2)
sensor_flow.connect_nodes(temp_sensor, alert_handler)
sensor_flow.connect_nodes(alert_handler, notification)
```

### 2. **Composition Over Inheritance**
Build complex flows by combining simple components:

```python
# Create reusable components
data_validator = create_validation_subflow()
data_processor = create_processing_subflow()
data_router = create_routing_subflow()

# Compose into complete solution
main_flow = Flow("Data Pipeline")
main_flow.add_subflow(data_validator)
main_flow.add_subflow(data_processor)
main_flow.add_subflow(data_router)
```

### 3. **Type Safety First**
Leverage Python's type system for better development experience:

```python
from typing import List, Dict, Optional
from nodered_flowgen import Flow, Node

def create_sensor_flow(
    sensors: List[Node], 
    processing_config: Dict[str, Any],
    output_endpoint: Optional[str] = None
) -> Flow:
    # Type-safe flow creation
    ...
```

### 4. **Error Handling Throughout**
Plan for errors at every step:

```python
from nodered_flowgen.exceptions import ValidationError, ConnectionError

try:
    flow = create_complex_flow(config)
    json_output = flow.generate_json()
except ValidationError as e:
    logger.error(f"Configuration error: {e}")
    return create_fallback_flow()
except ConnectionError as e:
    logger.error(f"Flow connection error: {e}")
    return None
```

## Best Practices Summary

| Practice | Why | Example |
|----------|-----|---------|
| **Use meaningful names** | Improves readability | `temperature_sensor` not `node1` |
| **Group related nodes** | Better organization | Use Groups for logical sections |
| **Validate early** | Catch errors quickly | Validate inputs before processing |
| **Leverage grid layout** | Professional appearance | Plan columns for data flow direction |
| **Create reusable subflows** | Code reuse | Extract common patterns |
| **Handle errors gracefully** | Robust applications | Try/catch with specific exceptions |
| **Document your flows** | Team collaboration | Clear node names and comments |
| **Version control** | Change tracking | Git-friendly Python code |

## Getting Help

- **First time?** Start with **[Core Concepts](concepts.md)**
- **Specific question?** Check **[API Reference](../api/index.md)**
- **Need examples?** Browse **[Examples](../examples/index.md)**
- **Found a bug?** Report on GitHub Issues
- **Want to contribute?** See **[Development Guide](../development/index.md)**

---

**Ready to dive in?** Choose your path above or start with [Core Concepts](concepts.md) to build a solid foundation.