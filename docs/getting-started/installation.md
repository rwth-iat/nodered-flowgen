# Installation

This guide covers different ways to install and use the NodeRED Flow Generator SDK.

## Requirements

- **Python 3.8 or higher**
- **No external dependencies** - uses only Python standard library

## Installation Methods

### Method 1: From Source (Recommended for Development)

=== "Clone and Install"
    ```bash
    # Clone the repository
    git clone https://github.com/rwth-iat/nodered-flowgen.git
    cd nodered-flowgen
    
    # Install in development mode
    pip install -e .
    ```

=== "Direct Usage"
    ```bash
    # Clone and use directly without installation
    git clone https://github.com/rwth-iat/nodered-flowgen.git
    cd nodered-flowgen
    
    # Add to your Python path or copy the package
    export PYTHONPATH="${PYTHONPATH}:$(pwd)"
    ```

### Method 2: From PyPI (Future Release)

!!! info "Coming Soon"
    PyPI package will be available in a future release:
    ```bash
    pip install nodered-flowgen
    ```

## Verify Installation

Test your installation by importing the package:

```python
# Test the installation
from nodered_flowgen import Flow, MQTTBroker, MQTTIn

# Create a simple flow to verify everything works
flow = Flow("Test Flow")
print(f"✅ SDK installed successfully! Flow ID: {flow.base_data['id']}")
```

Expected output:
```
✅ SDK installed successfully! Flow ID: a1b2c3d4e5f6g7h8
```

## Development Setup

For contributing or advanced usage:

=== "Virtual Environment"
    ```bash
    # Create virtual environment
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    
    # Clone and install
    git clone https://github.com/rwth-iat/nodered-flowgen.git
    cd nodered-flowgen
    pip install -e .
    ```

=== "With Testing"
    ```bash
    # Install with development dependencies
    pip install -e ".[dev]"
    
    # Run tests to verify everything works
    python run_tests.py
    ```

## Workspace Setup

For projects using the SDK alongside development:

```bash
# Recommended project structure
your-workspace/
├── nodered-flowgen/          # SDK repository
└── your-main-project/        # Your application

# In your main project
cd your-main-project
pip install -e ../nodered-flowgen
```

This setup allows you to:
- Modify the SDK and see changes immediately
- Keep projects in separate repositories
- Maintain clean version control

## IDE Configuration

### VS Code
Add to your `.vscode/settings.json`:
```json
{
    "python.analysis.extraPaths": ["./nodered-flowgen"],
    "python.linting.enabled": true,
    "python.linting.mypyEnabled": true
}
```

### PyCharm
1. Go to **File → Settings → Project → Python Interpreter**
2. Click the gear icon → **Add**
3. Choose **Existing environment** and select your Python interpreter
4. Add the SDK path to **Project Structure → Add Content Root**

## Troubleshooting

### Common Issues

??? question "Import Error: No module named 'nodered_flowgen'"
    **Solution**: Make sure you installed the package correctly
    ```bash
    # Verify installation
    pip list | grep nodered-flowgen
    
    # Reinstall if needed
    pip install -e /path/to/nodered-flowgen
    ```

??? question "Python Version Error"
    **Solution**: Check your Python version
    ```bash
    python --version  # Should be 3.8 or higher
    
    # Use specific version if needed
    python3.8 -m pip install -e .
    ```

??? question "Permission Denied"
    **Solution**: Use virtual environment or user install
    ```bash
    # Option 1: Virtual environment (recommended)
    python -m venv venv && source venv/bin/activate
    
    # Option 2: User installation
    pip install --user -e .
    ```

### Validation Tests

Run these commands to verify your installation:

```bash
# Basic functionality test
python -c "from nodered_flowgen import Flow; print('✅ Basic import works')"

# Full feature test
python -c "
from nodered_flowgen import Flow, MQTTBroker, MQTTIn, HTTPRequest
flow = Flow('Test')
broker = MQTTBroker('Test', 'localhost')
mqtt = MQTTIn('test/topic', broker=broker.id)
http = HTTPRequest('GET', 'http://example.com')
flow.add_node(broker)
flow.add_node(mqtt, column=0)
flow.add_node(http, column=1)
flow.connect_nodes(mqtt, http)
json_output = flow.generate_json()
print('✅ Full SDK functionality works')
print(f'✅ Generated {len(json_output)} characters of JSON')
"
```

## Next Steps

With the SDK installed, you're ready to:

1. **[Follow the Quick Start](quickstart.md)** - Build your first flow
2. **[Explore Examples](../examples/index.md)** - See practical use cases  
3. **[Read the User Guide](../user-guide/index.md)** - Understand key concepts

!!! success "Installation Complete!"
    You now have the NodeRED Flow Generator SDK ready to use. Let's build something amazing! 🚀