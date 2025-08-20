# API Reference

Complete API documentation for the NodeRED Flow Generator Library.

## Overview

The API is organized into several key modules:

- **[Core Classes](core.md)** - Foundation classes (`NodeBase`, `Node`, `ConfigNode`)
- **[Node Types](nodes.md)** - All available node implementations
- **[Flow Management](flows.md)** - Flow and Subflow classes
- **[Exceptions](exceptions.md)** - Error handling and custom exceptions
- **[Validation](validation.md)** - Input validation utilities

## Quick Reference

### Core Classes

| Class | Purpose | Example |
|-------|---------|---------|
| `NodeBase` | Abstract base for all objects | N/A (abstract) |
| `Node` | Base for flow nodes with wires | `Node("custom-type")` |
| `ConfigNode` | Base for configuration nodes | `ConfigNode("config-type")` |

### Node Types

| Node | Purpose | Example |
|------|---------|---------|
| `MQTTBroker` | MQTT broker configuration | `MQTTBroker("Broker", "localhost")` |
| `MQTTIn` | MQTT input node | `MQTTIn("topic/name", qos="1")` |
| `HTTPRequest` | HTTP request node | `HTTPRequest("GET", "http://api.com")` |
| `Function` | JavaScript function node | `Function(func="return msg;")` |
| `Change` | Message transformation | `Change([{"t": "set", "p": "topic"}])` |
| `Json` | JSON parsing/formatting | `Json(action="obj")` |
| `Group` | Node organization | `Group("My Group")` |

### Flow Management

| Class | Purpose | Example |
|-------|---------|---------|
| `Flow` | Main flow container | `Flow("My Flow", columns=[100, 300])` |
| `Subflow` | Reusable subflow | `Subflow("Data Processor")` |

## Type Annotations

The library uses comprehensive type hints for excellent IDE support:

```python
from typing import Any, Dict, List, Optional, Union
from nodered_flowgen import Flow, Node, MQTTBroker

# Type-safe flow creation
flow: Flow = Flow("Typed Flow")
node: Node = Node("custom-type")
broker: MQTTBroker = MQTTBroker("Broker", "localhost")

# Method signatures are fully typed
node_id: str = flow.add_node(node, column=Optional[int])
json_output: str = flow.generate_json()
node_dict: Dict[str, Any] = node.to_dict()
```

## Error Handling

All methods raise appropriate exceptions for error conditions:

```python
from nodered_flowgen.exceptions import ValidationError, ConnectionError

try:
    flow.add_node(node, column=99)  # Out of range
except ValidationError as e:
    print(f"Validation failed: {e}")

try:
    flow.connect_nodes(node1, node2)  # Not in flow
except ConnectionError as e:
    print(f"Connection failed: {e}")
```

## Navigation

Browse the detailed API documentation:

<div class="grid cards" markdown>

-   :material-cube-outline: **[Core Classes](core.md)**

    ---

    Foundation classes that all other components inherit from

-   :material-nodejs: **[Node Types](nodes.md)**

    ---

    All available Node-RED node implementations and their APIs

-   :material-sitemap: **[Flow Management](flows.md)**

    ---

    Flow and Subflow classes for organizing and managing nodes

-   :material-alert-circle-outline: **[Exceptions](exceptions.md)**

    ---

    Error handling classes and exception hierarchy

-   :material-check-circle-outline: **[Validation](validation.md)**

    ---

    Input validation utilities and helper functions

</div>