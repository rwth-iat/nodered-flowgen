# Subflows

Create reusable components and patterns with subflows for better organization and code reuse.

## What are Subflows?

Subflows are reusable flow components that can be used multiple times within flows. They encapsulate common functionality and provide a clean interface for complex operations.

**Benefits:**
- **Code Reuse**: Write once, use many times
- **Modularity**: Break complex flows into manageable pieces
- **Maintenance**: Update logic in one place
- **Testing**: Test components independently
- **Organization**: Keep flows clean and focused

## Basic Subflow Creation

### Simple Data Processor

```python
from nodered_flowgen import Subflow, Function, Change, Json

# Create a data validation and transformation subflow
data_processor = Subflow(
    name="Data Processor",
    columns=[50, 200, 350]
)

# Step 1: Validate input
validator = Function(
    name="Validate Input",
    func="""
    const errors = [];
    
    if (!msg.payload) {
        errors.push("Missing payload");
    }
    
    if (!msg.payload.id) {
        errors.push("Missing ID");
    }
    
    if (typeof msg.payload.value !== 'number') {
        errors.push("Value must be a number");
    }
    
    if (errors.length > 0) {
        msg.payload = {
            error: "Validation failed",
            details: errors,
            original: msg.payload
        };
        return [null, msg];  // Error output
    }
    
    return [msg, null];  // Success output
    """,
    outputs=2
)

# Step 2: Transform data
transformer = Change([
    {
        "t": "set",
        "p": "payload.processed_at",
        "pt": "msg",
        "to": "",
        "tot": "date"
    },
    {
        "t": "set",
        "p": "payload.source",
        "pt": "msg",
        "to": "data-processor-v1",
        "tot": "str"
    }
])

# Step 3: Format output
formatter = Function(
    name="Format Output",
    func="""
    msg.payload = {
        id: msg.payload.id,
        value: msg.payload.value,
        metadata: {
            processed_at: msg.payload.processed_at,
            source: msg.payload.source
        }
    };
    return msg;
    """
)

# Add nodes to subflow
data_processor.add_node(validator, column=0)
data_processor.add_node(transformer, column=1)
data_processor.add_node(formatter, column=2)

# Connect internal nodes
data_processor.connect_nodes(validator, transformer, output_index=0)
data_processor.connect_nodes(transformer, formatter)

# Define subflow interface
data_processor.connect_to_input(validator)
data_processor.connect_to_output(formatter)  # Success output

# Optional: Connect error output directly
# This requires adding an error output to the subflow interface
```

### Using the Subflow

```python
from nodered_flowgen import Flow, MQTTIn, HTTPRequest

# Create main flow
main_flow = Flow("Data Processing Pipeline")

# Add the subflow definition
main_flow.add_subflow(data_processor)

# Create instances of the subflow
processor_instance1 = data_processor.get_instance()
processor_instance1.properties["name"] = "Sensor Data Processor"

processor_instance2 = data_processor.get_instance()
processor_instance2.properties["name"] = "API Data Processor"

# Add input and output nodes
sensor_input = MQTTIn("sensors/raw", qos="1")
api_input = MQTTIn("api/raw", qos="1")
output_endpoint = HTTPRequest("POST", "https://processed.api.com")

# Add nodes to main flow
main_flow.add_node(sensor_input, column=0)
main_flow.add_node(api_input, column=0)
main_flow.add_node(processor_instance1, column=1)
main_flow.add_node(processor_instance2, column=1)
main_flow.add_node(output_endpoint, column=2)

# Connect the flow
main_flow.connect_nodes(sensor_input, processor_instance1)
main_flow.connect_nodes(api_input, processor_instance2)
main_flow.connect_nodes(processor_instance1, output_endpoint)
main_flow.connect_nodes(processor_instance2, output_endpoint)
```

## Advanced Subflow Patterns

### Multi-Input/Output Subflow

```python
def create_api_gateway_subflow():
    """Create a subflow that handles API authentication and routing."""
    
    api_gateway = Subflow(
        name="API Gateway",
        columns=[80, 220, 360, 500]
    )
    
    # Input: Authentication check
    auth_validator = Function(
        name="Auth Validator",
        func="""
        const token = msg.headers && msg.headers.authorization;
        
        if (!token || !token.startsWith('Bearer ')) {
            msg.statusCode = 401;
            msg.payload = { error: "Missing or invalid authorization header" };
            return [null, msg, null];  // Unauthorized output
        }
        
        // Simulate token validation
        const validTokens = ['valid-token-1', 'valid-token-2'];
        const tokenValue = token.substring(7);  // Remove 'Bearer '
        
        if (!validTokens.includes(tokenValue)) {
            msg.statusCode = 403;
            msg.payload = { error: "Invalid token" };
            return [null, msg, null];  // Forbidden output
        }
        
        // Add user context
        msg.user = {
            id: tokenValue === 'valid-token-1' ? 'user1' : 'user2',
            role: tokenValue === 'valid-token-1' ? 'admin' : 'user'
        };
        
        return [msg, null, null];  // Authorized output
        """,
        outputs=3
    )
    
    # Request routing based on method and path
    request_router = Function(
        name="Request Router",
        func="""
        const method = msg.req.method;
        const path = msg.req.url;
        
        // Route based on method and path
        if (method === 'GET' && path.startsWith('/api/users')) {
            msg.route = 'get_users';
            return [msg, null, null];  // GET users
        } else if (method === 'POST' && path.startsWith('/api/users')) {
            msg.route = 'create_user';
            return [null, msg, null];  // POST users
        } else {
            msg.statusCode = 404;
            msg.payload = { error: "Endpoint not found" };
            return [null, null, msg];  // Not found
        }
        """,
        outputs=3
    )
    
    # Rate limiting
    rate_limiter = Function(
        name="Rate Limiter",
        func="""
        const clientId = msg.user.id;
        const now = Date.now();
        const windowMs = 60000;  // 1 minute
        const maxRequests = 100;
        
        // Get request history from context
        const requests = context.get(`requests_${clientId}`) || [];
        
        // Clean old requests
        const validRequests = requests.filter(time => now - time < windowMs);
        
        if (validRequests.length >= maxRequests) {
            msg.statusCode = 429;
            msg.payload = { error: "Rate limit exceeded" };
            return [null, msg];  // Rate limited
        }
        
        // Add current request
        validRequests.push(now);
        context.set(`requests_${clientId}`, validRequests);
        
        return [msg, null];  // Allowed
        """,
        outputs=2
    )
    
    # Response formatter
    response_formatter = Function(
        name="Response Formatter",
        func="""
        // Add standard response headers
        msg.headers = msg.headers || {};
        msg.headers['Content-Type'] = 'application/json';
        msg.headers['X-API-Version'] = '1.0';
        msg.headers['X-Request-ID'] = require('crypto').randomUUID();
        
        // Ensure payload is properly formatted
        if (typeof msg.payload !== 'string') {
            msg.payload = JSON.stringify(msg.payload);
        }
        
        return msg;
        """
    )
    
    # Add nodes to subflow
    api_gateway.add_node(auth_validator, column=0)
    api_gateway.add_node(request_router, column=1)
    api_gateway.add_node(rate_limiter, column=2)
    api_gateway.add_node(response_formatter, column=3)
    
    # Connect internal nodes
    api_gateway.connect_nodes(auth_validator, request_router, output_index=0)
    api_gateway.connect_nodes(request_router, rate_limiter, output_index=0)
    api_gateway.connect_nodes(request_router, rate_limiter, output_index=1)
    api_gateway.connect_nodes(rate_limiter, response_formatter, output_index=0)
    
    # Define subflow interfaces
    api_gateway.connect_to_input(auth_validator)
    
    # Multiple outputs for different scenarios
    api_gateway.connect_to_output(response_formatter, output_interface_number=1)  # Success
    api_gateway.connect_to_output(auth_validator, output_interface_number=2)      # Auth errors
    api_gateway.connect_to_output(request_router, output_interface_number=3)      # Route errors
    api_gateway.connect_to_output(rate_limiter, output_interface_number=4)        # Rate limit errors
    
    return api_gateway
```

### Data Aggregation Subflow

```python
def create_data_aggregator_subflow():
    """Create a subflow that aggregates data over time windows."""
    
    aggregator = Subflow(
        name="Data Aggregator",
        columns=[70, 210, 350]
    )
    
    # Buffer incoming data
    data_buffer = Function(
        name="Data Buffer",
        func="""
        const windowMs = 60000;  // 1 minute window
        const maxSize = 1000;    // Maximum buffer size
        
        // Get current buffer
        let buffer = context.get('data_buffer') || [];
        let windowStart = context.get('window_start') || Date.now();
        
        const now = Date.now();
        
        // Check if window has expired
        if (now - windowStart >= windowMs || buffer.length >= maxSize) {
            // Process current buffer if not empty
            if (buffer.length > 0) {
                const aggregated = {
                    window_start: new Date(windowStart).toISOString(),
                    window_end: new Date(now).toISOString(),
                    count: buffer.length,
                    values: buffer.map(item => item.value),
                    timestamps: buffer.map(item => item.timestamp)
                };
                
                // Send aggregated data and start new window
                msg.payload = aggregated;
                context.set('data_buffer', [msg.payload]);
                context.set('window_start', now);
                
                return [msg, null];  // Aggregated output
            } else {
                // Start new window with current message
                context.set('data_buffer', [msg.payload]);
                context.set('window_start', now);
                return [null, msg];  // Buffered output
            }
        } else {
            // Add to current buffer
            buffer.push({
                value: msg.payload.value,
                timestamp: msg.payload.timestamp || now
            });
            context.set('data_buffer', buffer);
            
            return [null, msg];  // Buffered output
        }
        """,
        outputs=2
    )
    
    # Calculate statistics
    stats_calculator = Function(
        name="Statistics Calculator",
        func="""
        const values = msg.payload.values;
        
        if (!values || values.length === 0) {
            return null;
        }
        
        // Calculate basic statistics
        const sum = values.reduce((a, b) => a + b, 0);
        const avg = sum / values.length;
        const min = Math.min(...values);
        const max = Math.max(...values);
        
        // Calculate median
        const sorted = [...values].sort((a, b) => a - b);
        const mid = Math.floor(sorted.length / 2);
        const median = sorted.length % 2 === 0 
            ? (sorted[mid - 1] + sorted[mid]) / 2 
            : sorted[mid];
        
        // Calculate standard deviation
        const variance = values.reduce((acc, val) => acc + Math.pow(val - avg, 2), 0) / values.length;
        const stdDev = Math.sqrt(variance);
        
        msg.payload.statistics = {
            count: values.length,
            sum: sum,
            average: avg,
            median: median,
            min: min,
            max: max,
            std_deviation: stdDev,
            variance: variance
        };
        
        return msg;
        """
    )
    
    # Format output
    output_formatter = Function(
        name="Output Formatter",
        func="""
        msg.payload = {
            type: 'aggregated_data',
            aggregation_id: require('crypto').randomUUID(),
            period: {
                start: msg.payload.window_start,
                end: msg.payload.window_end
            },
            metrics: msg.payload.statistics,
            raw_data: {
                count: msg.payload.count,
                sample_timestamps: msg.payload.timestamps.slice(0, 5)  // First 5 timestamps
            },
            generated_at: new Date().toISOString()
        };
        
        return msg;
        """
    )
    
    # Add nodes to subflow
    aggregator.add_node(data_buffer, column=0)
    aggregator.add_node(stats_calculator, column=1)
    aggregator.add_node(output_formatter, column=2)
    
    # Connect nodes
    aggregator.connect_nodes(data_buffer, stats_calculator, output_index=0)
    aggregator.connect_nodes(stats_calculator, output_formatter)
    
    # Define interface
    aggregator.connect_to_input(data_buffer)
    aggregator.connect_to_output(output_formatter)
    
    return aggregator
```

## Subflow Design Patterns

### 1. Input Validation Pattern

```python
def create_validation_subflow(schema):
    """Create a reusable validation subflow."""
    
    validator = Subflow(f"Validator ({schema['name']})", columns=[100, 250])
    
    # Create validation function based on schema
    validation_code = f"""
    const schema = {json.dumps(schema)};
    const errors = [];
    
    // Check required fields
    for (const field of schema.required || []) {{
        if (!(field in msg.payload)) {{
            errors.push(`Missing required field: ${{field}}`);
        }}
    }}
    
    // Check field types
    for (const [field, rules] of Object.entries(schema.fields || {{}})) {{
        const value = msg.payload[field];
        if (value !== undefined) {{
            if (rules.type && typeof value !== rules.type) {{
                errors.push(`Field ${{field}} must be of type ${{rules.type}}`);
            }}
            if (rules.min && value < rules.min) {{
                errors.push(`Field ${{field}} must be >= ${{rules.min}}`);
            }}
            if (rules.max && value > rules.max) {{
                errors.push(`Field ${{field}} must be <= ${{rules.max}}`);
            }}
        }}
    }}
    
    if (errors.length > 0) {{
        msg.payload = {{
            error: "Validation failed",
            details: errors,
            original: msg.payload
        }};
        return [null, msg];  // Error output
    }}
    
    msg.payload.validated = true;
    return [msg, null];  // Success output
    """
    
    validate_node = Function(
        name="Validate Data",
        func=validation_code,
        outputs=2
    )
    
    # Add metadata
    metadata_node = Function(
        name="Add Metadata",
        func="""
        msg.payload.validation = {
            validated_at: new Date().toISOString(),
            validator_version: '1.0',
            schema_name: '{}'
        };
        return msg;
        """.format(schema['name'])
    )
    
    validator.add_node(validate_node, column=0)
    validator.add_node(metadata_node, column=1)
    
    validator.connect_nodes(validate_node, metadata_node, output_index=0)
    
    validator.connect_to_input(validate_node)
    validator.connect_to_output(metadata_node, output_interface_number=1)  # Success
    validator.connect_to_output(validate_node, output_interface_number=2)  # Error
    
    return validator

# Usage
user_schema = {
    'name': 'User',
    'required': ['id', 'email', 'name'],
    'fields': {
        'id': {'type': 'number', 'min': 1},
        'email': {'type': 'string'},
        'name': {'type': 'string'},
        'age': {'type': 'number', 'min': 0, 'max': 150}
    }
}

user_validator = create_validation_subflow(user_schema)
```

### 2. Error Handling Pattern

```python
def create_error_handler_subflow():
    """Create a centralized error handling subflow."""
    
    error_handler = Subflow("Error Handler", columns=[80, 220, 360])
    
    # Classify errors
    error_classifier = Function(
        name="Error Classifier",
        func="""
        const error = msg.payload.error || msg.error || 'Unknown error';
        const errorType = classifyError(error);
        
        msg.payload = {
            error_id: require('crypto').randomUUID(),
            error_message: error,
            error_type: errorType.type,
            severity: errorType.severity,
            retryable: errorType.retryable,
            original_payload: msg.payload.original || msg.payload,
            timestamp: new Date().toISOString(),
            node_id: msg._msgid
        };
        
        return msg;
        
        function classifyError(error) {
            const errorStr = error.toString().toLowerCase();
            
            if (errorStr.includes('validation')) {
                return { type: 'validation', severity: 'warning', retryable: false };
            } else if (errorStr.includes('network') || errorStr.includes('connection')) {
                return { type: 'network', severity: 'error', retryable: true };
            } else if (errorStr.includes('timeout')) {
                return { type: 'timeout', severity: 'warning', retryable: true };
            } else if (errorStr.includes('unauthorized') || errorStr.includes('forbidden')) {
                return { type: 'auth', severity: 'error', retryable: false };
            } else {
                return { type: 'unknown', severity: 'error', retryable: false };
            }
        }
        """
    )
    
    # Route errors based on type
    error_router = Function(
        name="Error Router",
        func="""
        const errorType = msg.payload.error_type;
        const retryable = msg.payload.retryable;
        
        if (retryable) {
            return [msg, null, null];  // Retry queue
        } else if (errorType === 'validation') {
            return [null, msg, null];  // Validation errors
        } else {
            return [null, null, msg];  // Fatal errors
        }
        """,
        outputs=3
    )
    
    # Log error
    error_logger = Function(
        name="Error Logger",
        func="""
        // Prepare log entry
        const logEntry = {
            level: msg.payload.severity === 'error' ? 'ERROR' : 'WARN',
            message: msg.payload.error_message,
            error_id: msg.payload.error_id,
            error_type: msg.payload.error_type,
            timestamp: msg.payload.timestamp,
            metadata: {
                retryable: msg.payload.retryable,
                node_id: msg.payload.node_id
            }
        };
        
        // Send to logging system
        msg.payload = logEntry;
        msg.topic = 'application/errors';
        
        return msg;
        """
    )
    
    error_handler.add_node(error_classifier, column=0)
    error_handler.add_node(error_router, column=1)
    error_handler.add_node(error_logger, column=2)
    
    error_handler.connect_nodes(error_classifier, error_router)
    error_handler.connect_nodes(error_router, error_logger, output_index=0)
    error_handler.connect_nodes(error_router, error_logger, output_index=1)
    error_handler.connect_nodes(error_router, error_logger, output_index=2)
    
    error_handler.connect_to_input(error_classifier)
    error_handler.connect_to_output(error_router, output_interface_number=1)  # Retry
    error_handler.connect_to_output(error_router, output_interface_number=2)  # Validation
    error_handler.connect_to_output(error_router, output_interface_number=3)  # Fatal
    error_handler.connect_to_output(error_logger, output_interface_number=4)  # Logs
    
    return error_handler
```

### 3. Data Transformation Pipeline

```python
def create_transformation_pipeline():
    """Create a configurable data transformation pipeline."""
    
    pipeline = Subflow("Transform Pipeline", columns=[60, 180, 300, 420])
    
    # Input normalization
    normalizer = Function(
        name="Normalize Input",
        func="""
        // Ensure consistent input format
        if (typeof msg.payload === 'string') {
            try {
                msg.payload = JSON.parse(msg.payload);
            } catch (e) {
                msg.payload = { raw: msg.payload };
            }
        }
        
        // Add processing metadata
        msg.payload._meta = {
            pipeline_id: require('crypto').randomUUID(),
            stage: 'normalize',
            timestamp: new Date().toISOString()
        };
        
        return msg;
        """
    )
    
    # Field mapping
    field_mapper = Change([
        {
            "t": "set",
            "p": "payload._meta.stage",
            "pt": "msg",
            "to": "field_mapping",
            "tot": "str"
        }
        # Additional field mappings would be configured here
    ])
    
    # Data enrichment
    enricher = Function(
        name="Enrich Data",
        func="""
        // Add computed fields
        msg.payload.computed = {
            hash: require('crypto').createHash('md5')
                .update(JSON.stringify(msg.payload))
                .digest('hex').substring(0, 8),
            processed_at: new Date().toISOString(),
            version: '1.0'
        };
        
        // Update stage
        msg.payload._meta.stage = 'enrichment';
        
        return msg;
        """
    )
    
    # Output formatting
    formatter = Function(
        name="Format Output",
        func="""
        // Remove internal metadata
        const meta = msg.payload._meta;
        delete msg.payload._meta;
        
        // Wrap in standard format
        msg.payload = {
            data: msg.payload,
            metadata: {
                pipeline_id: meta.pipeline_id,
                processed_at: meta.timestamp,
                processing_stages: ['normalize', 'field_mapping', 'enrichment', 'format'],
                version: '1.0'
            }
        };
        
        return msg;
        """
    )
    
    pipeline.add_node(normalizer, column=0)
    pipeline.add_node(field_mapper, column=1)
    pipeline.add_node(enricher, column=2)
    pipeline.add_node(formatter, column=3)
    
    pipeline.connect_nodes(normalizer, field_mapper)
    pipeline.connect_nodes(field_mapper, enricher)
    pipeline.connect_nodes(enricher, formatter)
    
    pipeline.connect_to_input(normalizer)
    pipeline.connect_to_output(formatter)
    
    return pipeline
```

## Subflow Library Management

### Creating a Subflow Library

```python
class SubflowLibrary:
    """Manage a collection of reusable subflows."""
    
    def __init__(self):
        self.subflows = {}
    
    def register(self, name, subflow):
        """Register a subflow in the library."""
        self.subflows[name] = subflow
    
    def get(self, name):
        """Get a subflow by name."""
        return self.subflows.get(name)
    
    def list_available(self):
        """List all available subflows."""
        return list(self.subflows.keys())
    
    def create_instance(self, name, instance_name=None):
        """Create an instance of a registered subflow."""
        if name not in self.subflows:
            raise ValueError(f"Subflow '{name}' not found")
        
        instance = self.subflows[name].get_instance()
        if instance_name:
            instance.properties["name"] = instance_name
        
        return instance

# Initialize library
library = SubflowLibrary()

# Register common subflows
library.register("data_validator", create_validation_subflow(user_schema))
library.register("error_handler", create_error_handler_subflow())
library.register("data_aggregator", create_data_aggregator_subflow())
library.register("api_gateway", create_api_gateway_subflow())

# Usage in flows
def create_complete_flow():
    flow = Flow("Complete Data Pipeline")
    
    # Add all required subflows
    flow.add_subflow(library.get("data_validator"))
    flow.add_subflow(library.get("error_handler"))
    flow.add_subflow(library.get("data_aggregator"))
    
    # Create instances
    validator = library.create_instance("data_validator", "Input Validator")
    error_handler = library.create_instance("error_handler", "Central Error Handler")
    aggregator = library.create_instance("data_aggregator", "Metrics Aggregator")
    
    # Add input/output
    data_input = MQTTIn("sensors/data")
    processed_output = HTTPRequest("POST", "https://api.processed.com")
    error_output = HTTPRequest("POST", "https://api.errors.com")
    
    # Build flow
    flow.add_node(data_input, column=0)
    flow.add_node(validator, column=1)
    flow.add_node(aggregator, column=2)
    flow.add_node(processed_output, column=3)
    flow.add_node(error_handler, column=2)
    flow.add_node(error_output, column=3)
    
    # Connect nodes
    flow.connect_nodes(data_input, validator)
    flow.connect_nodes(validator, aggregator, output_index=0)  # Valid data
    flow.connect_nodes(validator, error_handler, output_index=1)  # Errors
    flow.connect_nodes(aggregator, processed_output)
    flow.connect_nodes(error_handler, error_output)
    
    return flow
```

## Testing Subflows

```python
def test_subflow_functionality():
    """Test subflow behavior."""
    
    # Create test subflow
    test_subflow = Subflow("Test Subflow", columns=[100, 200])
    
    processor = Function(
        func="msg.payload.processed = true; return msg;",
        name="Test Processor"
    )
    
    test_subflow.add_node(processor, column=0)
    test_subflow.connect_to_input(processor)
    test_subflow.connect_to_output(processor)
    
    # Test JSON generation
    json_output = test_subflow.generate_json()
    assert json_output is not None
    
    # Test instance creation
    instance = test_subflow.get_instance()
    assert instance.type == "subflow:" + test_subflow.id
    
    # Test in main flow
    main_flow = Flow("Test Flow")
    main_flow.add_subflow(test_subflow)
    main_flow.add_node(instance, column=0)
    
    flow_json = main_flow.generate_json()
    assert test_subflow.id in flow_json
    
    print("✅ All subflow tests passed")

# Run tests
test_subflow_functionality()
```

## Best Practices

### 1. Single Responsibility

```python
# Good: Focused subflow
email_validator = Subflow("Email Validator")
# Only validates email addresses

# Avoid: Multi-purpose subflow
everything_processor = Subflow("Process Everything")
# Tries to do validation, transformation, routing, etc.
```

### 2. Clear Interface Design

```python
# Good: Clear input/output interface
subflow.connect_to_input(first_node)
subflow.connect_to_output(success_node, output_interface_number=1)
subflow.connect_to_output(error_node, output_interface_number=2)

# Document what each output represents
# Output 1: Successfully processed data
# Output 2: Validation errors
```

### 3. Configuration Through Properties

```python
# Make subflows configurable
config_processor = Function(
    func="""
    const config = msg.subflow_config || {};
    const timeout = config.timeout || 5000;
    const retries = config.retries || 3;
    
    // Use configuration in processing
    """
)
```

### 4. Error Handling

```python
# Always include error handling in subflows
robust_subflow = Function(
    func="""
    try {
        // Main processing
        return [msg, null];
    } catch (error) {
        msg.payload = { error: error.message };
        return [null, msg];
    }
    """,
    outputs=2
)
```

### 5. Documentation

```python
# Document subflow purpose and usage
def create_documented_subflow():
    """
    Creates a data transformation subflow.
    
    Inputs:
        - Raw sensor data with 'value' and 'timestamp' fields
    
    Outputs:
        1. Transformed data (success path)
        2. Validation errors (error path)
    
    Configuration:
        - Set msg.transform_config for custom behavior
        - Supported fields: scale_factor, offset, precision
    """
    pass
```

## Performance Considerations

### Memory Management

```python
# Avoid memory leaks in subflows
memory_safe_subflow = Function(
    func="""
    // Clear old context data periodically
    const contextKeys = context.keys();
    if (contextKeys.length > 100) {
        contextKeys.slice(50).forEach(key => context.set(key, undefined));
    }
    
    // Process current message
    return msg;
    """
)
```

### Efficient Processing

```python
# Optimize for common cases
optimized_processor = Function(
    func="""
    // Fast path for common case
    if (msg.payload.type === 'simple') {
        msg.payload.processed = true;
        return msg;
    }
    
    // Complex processing only when needed
    return complexProcessing(msg);
    """
)
```

## Next Steps

- **[Grid Layout](layout.md)** - Understand advanced positioning
- **[Error Handling](error-handling.md)** - Implement robust error handling
- **[Examples](../examples/index.md)** - See complete subflow examples
- **[API Reference](../api/flows.md)** - Detailed Subflow class documentation