# Grid Layout System

Master the automatic positioning system for creating clean, organized Node-RED flows.

## Overview

The grid layout system automatically positions nodes in flows using a column-based approach. This eliminates manual coordinate calculation and ensures consistent, professional-looking flows.

**Key Benefits:**
- **Automatic positioning**: No manual X/Y coordinate management
- **Consistent spacing**: Professional appearance
- **Scalable design**: Easy to add more columns or nodes
- **Flexible layout**: Configurable column positions and spacing

## Basic Grid Concepts

### Column-Based Positioning

```python
from nodered_flowgen import Flow, Function

# Define a 4-column layout
flow = Flow(
    "Grid Example",
    columns=[100, 300, 500, 700]  # X positions for columns 0, 1, 2, 3
)

# Add nodes to specific columns
node1 = Function(func="return msg;", name="Node 1")
node2 = Function(func="return msg;", name="Node 2")
node3 = Function(func="return msg;", name="Node 3")

# Nodes in same column stack vertically
flow.add_node(node1, column=0)  # Position: (100, 140)
flow.add_node(node2, column=0)  # Position: (100, 260)
flow.add_node(node3, column=1)  # Position: (300, 140)
```

### Positioning Formula

```python
# X Position
x = columns[column_index]

# Y Position
y = y_offset + (row_in_column * vertical_spacing)

# Default values:
# y_offset = 40
# vertical_spacing = 120
```

### Grid Visualization

```
Columns:  [100,    300,    500,    700]
Index:     0       1       2       3
           |       |       |       |
y=140:    [N1]    [N3]    [ ]     [ ]
y=260:    [N2]    [ ]     [ ]     [ ]
y=380:    [ ]     [ ]     [ ]     [ ]
```

## Layout Configuration

### Basic Configuration

```python
# Simple layout with default settings
basic_flow = Flow("Basic", columns=[150, 350, 550])

# Custom spacing configuration
custom_flow = Flow(
    name="Custom Layout",
    columns=[80, 240, 400, 560, 720],  # 5 columns
    x_offset=50,                       # Left margin
    y_offset=100,                      # Top margin
    vertical_spacing=150               # Space between rows
)
```

### Layout Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `columns` | `List[int]` | `[170, 400, 770]` | X coordinates for each column |
| `x_offset` | `int` | `40` | Additional left margin |
| `y_offset` | `int` | `40` | Top margin for first row |
| `vertical_spacing` | `int` | `120` | Pixels between rows |

### Column Design Strategies

#### Equal Spacing

```python
# Equal spacing between columns
column_width = 200
num_columns = 5
start_x = 100

equal_columns = [start_x + (i * column_width) for i in range(num_columns)]
# Result: [100, 300, 500, 700, 900]

flow = Flow("Equal Spacing", columns=equal_columns)
```

#### Functional Spacing

```python
# Different spacing based on content
functional_flow = Flow(
    "Functional Layout",
    columns=[
        80,   # Inputs (narrow)
        200,  # Validation (narrow)
        400,  # Processing (wide - more complex nodes)
        650,  # API calls (medium)
        850   # Outputs (narrow)
    ]
)
```

#### Responsive Design

```python
# Calculate columns based on screen width
def create_responsive_layout(screen_width, margin=50):
    """Create responsive column layout."""
    available_width = screen_width - (2 * margin)
    num_columns = max(3, min(8, available_width // 180))  # 180px per column
    
    column_width = available_width / num_columns
    columns = [margin + (i * column_width) for i in range(num_columns)]
    
    return Flow("Responsive", columns=columns, x_offset=0)

# Usage
desktop_flow = create_responsive_layout(1920)  # Desktop
tablet_flow = create_responsive_layout(1024)   # Tablet
```

## Advanced Layout Patterns

### Data Flow Pipeline

```python
def create_pipeline_layout():
    """Create a data processing pipeline layout."""
    
    # Pipeline stages with appropriate spacing
    pipeline = Flow(
        "Data Pipeline",
        columns=[
            50,   # Data Sources
            200,  # Input Validation
            380,  # Data Transformation
            580,  # Business Logic
            780,  # Output Formatting
            950   # Data Destinations
        ],
        vertical_spacing=130  # Extra space for larger nodes
    )
    
    return pipeline

# Use descriptive stage names
STAGE_INPUT = 0
STAGE_VALIDATION = 1
STAGE_TRANSFORM = 2
STAGE_BUSINESS = 3
STAGE_FORMAT = 4
STAGE_OUTPUT = 5

pipeline = create_pipeline_layout()

# Add nodes to appropriate stages
input_mqtt = MQTTIn("sensors/data")
pipeline.add_node(input_mqtt, column=STAGE_INPUT)

validator = Function(func="/* validation logic */")
pipeline.add_node(validator, column=STAGE_VALIDATION)
```

### Multi-Layer Architecture

```python
def create_layered_architecture():
    """Create a layered service architecture."""
    
    # Layers with different responsibilities
    architecture = Flow(
        "Service Architecture",
        columns=[
            70,   # External Interfaces
            220,  # API Gateway Layer
            370,  # Service Layer
            520,  # Business Logic Layer
            670,  # Data Access Layer
            820   # External Systems
        ],
        y_offset=60,
        vertical_spacing=140
    )
    
    return architecture

# Layer constants
LAYER_EXTERNAL = 0
LAYER_GATEWAY = 1
LAYER_SERVICE = 2
LAYER_BUSINESS = 3
LAYER_DATA = 4
LAYER_SYSTEMS = 5
```

### Event-Driven Layout

```python
def create_event_layout():
    """Create an event-driven processing layout."""
    
    # Event flow with fan-out/fan-in patterns
    event_flow = Flow(
        "Event Processing",
        columns=[
            60,   # Event Sources
            180,  # Event Classification
            300,  # Event Routing
            450,  # Event Handlers (wider for multiple handlers)
            600,  # Event Aggregation
            750   # Event Storage
        ],
        vertical_spacing=110
    )
    
    return event_flow
```

## Dynamic Layout Management

### Runtime Column Addition

```python
class DynamicFlow(Flow):
    """Flow with dynamic column management."""
    
    def add_column(self, x_position):
        """Add a new column at the specified X position."""
        self.columns.append(x_position)
        self.columns.sort()  # Keep columns sorted
        return len(self.columns) - 1
    
    def get_optimal_column(self, preferred_x):
        """Find the column closest to the preferred X position."""
        if not self.columns:
            return 0
        
        closest_column = 0
        min_distance = abs(self.columns[0] - preferred_x)
        
        for i, column_x in enumerate(self.columns):
            distance = abs(column_x - preferred_x)
            if distance < min_distance:
                min_distance = distance
                closest_column = i
        
        return closest_column
    
    def auto_balance_columns(self):
        """Automatically balance node distribution across columns."""
        # Count nodes per column
        column_counts = {i: 0 for i in range(len(self.columns))}
        
        for node in self.nodes:
            if hasattr(node, 'x'):
                # Find which column this node belongs to
                for i, column_x in enumerate(self.columns):
                    if node.x == column_x:
                        column_counts[i] += 1
                        break
        
        # Find overloaded columns
        avg_nodes = sum(column_counts.values()) / len(column_counts)
        overloaded = [col for col, count in column_counts.items() if count > avg_nodes * 1.5]
        
        if overloaded:
            # Add new columns to balance load
            for col_idx in overloaded:
                if col_idx < len(self.columns) - 1:
                    new_x = (self.columns[col_idx] + self.columns[col_idx + 1]) // 2
                    self.add_column(new_x)
```

### Responsive Grid

```python
class ResponsiveGrid:
    """Responsive grid system that adapts to content."""
    
    def __init__(self, min_columns=3, max_columns=8, target_width=180):
        self.min_columns = min_columns
        self.max_columns = max_columns
        self.target_width = target_width
    
    def calculate_layout(self, content_width, num_nodes):
        """Calculate optimal layout based on content."""
        
        # Calculate ideal number of columns
        ideal_columns = max(
            self.min_columns,
            min(self.max_columns, content_width // self.target_width)
        )
        
        # Adjust based on node count
        if num_nodes < ideal_columns:
            ideal_columns = max(self.min_columns, num_nodes)
        
        # Calculate column positions
        margin = 50
        available_width = content_width - (2 * margin)
        column_spacing = available_width / (ideal_columns - 1) if ideal_columns > 1 else 0
        
        columns = [
            margin + (i * column_spacing)
            for i in range(ideal_columns)
        ]
        
        return columns
    
    def create_flow(self, name, content_width=1200, estimated_nodes=10):
        """Create a flow with responsive layout."""
        columns = self.calculate_layout(content_width, estimated_nodes)
        
        return Flow(
            name,
            columns=columns,
            vertical_spacing=120
        )

# Usage
responsive = ResponsiveGrid()
flow = responsive.create_flow("Responsive Flow", content_width=1600)
```

## Layout Optimization

### Node Distribution Analysis

```python
def analyze_layout(flow):
    """Analyze the distribution of nodes in a flow."""
    
    column_stats = {}
    
    for i, column_x in enumerate(flow.columns):
        nodes_in_column = [
            node for node in flow.nodes
            if hasattr(node, 'x') and node.x == column_x
        ]
        
        column_stats[i] = {
            'x_position': column_x,
            'node_count': len(nodes_in_column),
            'node_types': [node.type for node in nodes_in_column],
            'height_usage': len(nodes_in_column) * flow.vertical_spacing
        }
    
    return column_stats

def optimize_layout(flow, max_nodes_per_column=5):
    """Optimize layout by redistributing nodes."""
    
    stats = analyze_layout(flow)
    
    # Find overloaded columns
    overloaded = [
        col_idx for col_idx, stats_data in stats.items()
        if stats_data['node_count'] > max_nodes_per_column
    ]
    
    if overloaded:
        print(f"⚠️  Overloaded columns detected: {overloaded}")
        print("Consider:")
        print("- Adding more columns")
        print("- Restructuring the flow logic")
        print("- Using subflows to group related nodes")
    
    # Calculate balance score
    node_counts = [stats_data['node_count'] for stats_data in stats.values()]
    avg_nodes = sum(node_counts) / len(node_counts)
    balance_score = 1 - (max(node_counts) - min(node_counts)) / avg_nodes
    
    print(f"Layout balance score: {balance_score:.2f} (1.0 = perfect balance)")
    
    return stats

# Usage
stats = optimize_layout(flow)
for col_idx, data in stats.items():
    print(f"Column {col_idx}: {data['node_count']} nodes at x={data['x_position']}")
```

### Visual Layout Debugging

```python
def visualize_layout(flow, output_file="layout.txt"):
    """Create a text visualization of the flow layout."""
    
    if not flow.nodes:
        print("No nodes in flow")
        return
    
    # Find bounds
    max_y = max(node.y for node in flow.nodes if hasattr(node, 'y'))
    min_x = min(flow.columns)
    max_x = max(flow.columns)
    
    # Create grid
    rows = (max_y - flow.y_offset) // flow.vertical_spacing + 1
    
    visualization = []
    visualization.append(f"Flow: {flow.name}")
    visualization.append(f"Columns: {flow.columns}")
    visualization.append("")
    
    # Header with column numbers
    header = "Row  "
    for i, col_x in enumerate(flow.columns):
        header += f"Col{i}({col_x:3d})  "
    visualization.append(header)
    visualization.append("-" * len(header))
    
    # Grid content
    for row in range(int(rows)):
        y_pos = flow.y_offset + (row * flow.vertical_spacing)
        row_content = f"{row:3d}  "
        
        for i, col_x in enumerate(flow.columns):
            # Find node at this position
            node_at_pos = None
            for node in flow.nodes:
                if (hasattr(node, 'x') and hasattr(node, 'y') and 
                    node.x == col_x and node.y == y_pos):
                    node_at_pos = node
                    break
            
            if node_at_pos:
                node_name = node_at_pos.properties.get('name', node_at_pos.type)[:8]
                row_content += f"{node_name:<10} "
            else:
                row_content += f"{'':10} "
        
        visualization.append(row_content)
    
    # Write to file and print
    layout_text = "\n".join(visualization)
    
    with open(output_file, 'w') as f:
        f.write(layout_text)
    
    print(layout_text)
    print(f"\nLayout saved to {output_file}")

# Usage
visualize_layout(flow)
```

## Common Layout Patterns

### Linear Pipeline

```python
# Simple left-to-right data flow
linear_flow = Flow(
    "Linear Pipeline",
    columns=[100, 300, 500, 700, 900],  # Even spacing
    vertical_spacing=120
)

# Usage pattern: one node per column
input_node = MQTTIn("data/input")
processor = Function(func="return msg;")
validator = Function(func="return msg;")
output_node = HTTPRequest("POST", "https://api.com")

linear_flow.add_node(input_node, column=0)
linear_flow.add_node(processor, column=1)
linear_flow.add_node(validator, column=2)
linear_flow.add_node(output_node, column=3)
```

### Fan-Out Layout

```python
# One input, multiple processing paths
fan_out_flow = Flow(
    "Fan-Out Pattern",
    columns=[
        100,  # Single input
        300,  # Distribution point
        500,  # Multiple processors (wide column)
        700   # Outputs
    ],
    vertical_spacing=100  # Tighter spacing for multiple paths
)

# Input
input_node = MQTTIn("data/all")
fan_out_flow.add_node(input_node, column=0)

# Distribution
router = Function(func="return [msg, msg, msg];", outputs=3)
fan_out_flow.add_node(router, column=1)

# Multiple processors in same column
processor1 = Function(func="/* path 1 */")
processor2 = Function(func="/* path 2 */")
processor3 = Function(func="/* path 3 */")

fan_out_flow.add_node(processor1, column=2)
fan_out_flow.add_node(processor2, column=2)
fan_out_flow.add_node(processor3, column=2)
```

### Microservices Layout

```python
# Service-oriented architecture layout
microservices_flow = Flow(
    "Microservices Architecture",
    columns=[
        80,   # API Gateway
        250,  # Authentication Service
        420,  # Business Services (wider for multiple services)
        590,  # Data Services
        760   # External Systems
    ],
    vertical_spacing=140  # More space for service nodes
)
```

### Event-Driven Layout

```python
# Event processing with multiple event types
event_flow = Flow(
    "Event Processing",
    columns=[
        70,   # Event Sources
        200,  # Event Router
        350,  # Event Handlers (multiple handlers per column)
        500,  # Event Storage
        650   # Notifications
    ],
    vertical_spacing=110
)
```

## Layout Best Practices

### 1. Plan Your Flow Direction

```python
# Good: Clear left-to-right data flow
data_flow = Flow(
    "Data Processing",
    columns=[100, 300, 500, 700]  # Clear progression
)

# Avoid: Random or unclear flow direction
confusing_flow = Flow(
    "Confusing Layout",
    columns=[500, 100, 800, 200]  # Jumbled order
)
```

### 2. Group Related Functionality

```python
# Group related nodes in adjacent columns
processing_flow = Flow(
    "Processing Pipeline",
    columns=[
        80,   # Inputs
        220,  # Input validation
        360,  # Input transformation
        500,  # Business logic
        640,  # Output formatting
        780   # Outputs
    ]
)
```

### 3. Use Consistent Spacing

```python
# Good: Consistent spacing
COLUMN_SPACING = 180
START_X = 100
NUM_COLUMNS = 5

consistent_columns = [
    START_X + (i * COLUMN_SPACING) 
    for i in range(NUM_COLUMNS)
]

flow = Flow("Consistent", columns=consistent_columns)
```

### 4. Consider Node Width

```python
# Adjust spacing based on node content
node_widths = {
    'mqtt in': 120,
    'function': 160,
    'http request': 140,
    'change': 100
}

# Calculate spacing to accommodate widest nodes
max_width = max(node_widths.values())
min_spacing = max_width + 40  # 40px margin

wide_flow = Flow(
    "Wide Nodes",
    columns=[100, 100 + min_spacing, 100 + (2 * min_spacing)]
)
```

### 5. Test Different Screen Sizes

```python
# Test layouts on different screen sizes
def test_layouts():
    layouts = {
        'mobile': Flow("Mobile", columns=[50, 200, 350]),
        'tablet': Flow("Tablet", columns=[80, 280, 480, 680]),
        'desktop': Flow("Desktop", columns=[100, 300, 500, 700, 900])
    }
    
    for name, layout in layouts.items():
        print(f"{name}: {layout.columns}")
    
    return layouts
```

## Performance Considerations

### Optimize for Large Flows

```python
# For flows with many nodes, use efficient column distribution
def create_large_flow_layout(num_nodes, max_nodes_per_column=8):
    """Create optimized layout for large flows."""
    
    num_columns = max(3, (num_nodes + max_nodes_per_column - 1) // max_nodes_per_column)
    
    # Calculate optimal spacing
    base_spacing = 180
    columns = [100 + (i * base_spacing) for i in range(num_columns)]
    
    return Flow(
        f"Large Flow ({num_nodes} nodes)",
        columns=columns,
        vertical_spacing=100  # Tighter spacing for many nodes
    )

# Usage
large_flow = create_large_flow_layout(50)  # 50 nodes
print(f"Created {len(large_flow.columns)} columns for efficient distribution")
```

### Memory-Efficient Layouts

```python
# Minimize memory usage for complex layouts
class EfficientLayout:
    def __init__(self, base_spacing=160):
        self.base_spacing = base_spacing
        self._column_cache = {}
    
    def get_columns(self, num_columns, start_x=100):
        """Get columns with caching."""
        cache_key = (num_columns, start_x)
        
        if cache_key not in self._column_cache:
            self._column_cache[cache_key] = [
                start_x + (i * self.base_spacing)
                for i in range(num_columns)
            ]
        
        return self._column_cache[cache_key]

# Usage
layout_manager = EfficientLayout()
columns = layout_manager.get_columns(5)  # Cached result
```

## Next Steps

- **[Error Handling](error-handling.md)** - Implement robust error handling
- **[Examples](../examples/index.md)** - See complete layout examples
- **[API Reference](../api/flows.md)** - Detailed Flow class documentation
- **[Subflows](subflows.md)** - Create reusable components with proper layout