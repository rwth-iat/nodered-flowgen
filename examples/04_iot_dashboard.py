#!/usr/bin/env python3
"""
Complete IoT Dashboard Example

This example creates a comprehensive IoT monitoring flow:
1. Multiple sensor inputs (temperature, humidity, pressure, motion)
2. Data aggregation and statistical analysis
3. Alert generation based on thresholds
4. Dashboard data preparation
5. Multiple outputs (database, dashboard, alerts)

Demonstrates: Complex flows, groups, multiple outputs, real-world IoT patterns
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from nodered_flowgen import Flow, MQTTBroker, MQTTIn, Function, Change, HTTPRequest, Json, Group

def create_iot_dashboard_flow():
    """Create a complete IoT monitoring and dashboard flow."""
    
    # Create main flow with expanded layout
    flow = Flow(
        name="IoT Monitoring Dashboard",
        columns=[80, 280, 480, 680, 880, 1080],  # 6 columns for complex flow
        vertical_spacing=100,
        y_offset=80
    )
    
    # MQTT broker for IoT devices
    iot_broker = MQTTBroker(
        name="IoT Device Broker",
        broker="iot.company.local",
        port=1883,
        clientid="dashboard_collector",
        keepalive=60,
        cleansession=True
    )
    flow.add_node(iot_broker)
    
    # === SENSOR INPUTS ===
    # Temperature sensors
    temp_indoor = MQTTIn(
        topic="building/indoor/temperature",
        qos="1",
        broker=iot_broker.id,
        name="Indoor Temperature"
    )
    flow.add_node(temp_indoor, column=0)
    
    temp_outdoor = MQTTIn(
        topic="building/outdoor/temperature", 
        qos="1",
        broker=iot_broker.id,
        name="Outdoor Temperature"
    )
    flow.add_node(temp_outdoor, column=0)
    
    # Environmental sensors
    humidity_sensor = MQTTIn(
        topic="building/+/humidity",
        qos="1",
        broker=iot_broker.id,
        name="Humidity Sensors"
    )
    flow.add_node(humidity_sensor, column=0)
    
    pressure_sensor = MQTTIn(
        topic="building/+/pressure",
        qos="1", 
        broker=iot_broker.id,
        name="Pressure Sensors"
    )
    flow.add_node(pressure_sensor, column=0)
    
    # Motion/occupancy sensors
    motion_sensor = MQTTIn(
        topic="building/+/motion",
        qos="0",  # Motion events don't need guaranteed delivery
        broker=iot_broker.id,
        name="Motion Detectors"
    )
    flow.add_node(motion_sensor, column=0)
    
    # === DATA PROCESSING ===
    # Universal data parser and validator
    data_parser = Function(
        name="Parse Sensor Data",
        func="""
// Parse incoming sensor data
try {
    // Handle both JSON and plain text payloads
    if (typeof msg.payload === 'string') {
        // Try to parse as JSON first
        try {
            msg.payload = JSON.parse(msg.payload);
        } catch (e) {
            // If not JSON, treat as numeric value
            const numValue = parseFloat(msg.payload);
            if (!isNaN(numValue)) {
                msg.payload = { value: numValue };
            } else {
                throw new Error("Invalid payload format");
            }
        }
    }
    
    // Extract metadata from topic
    const topicParts = msg.topic.split('/');
    const sensorType = topicParts[topicParts.length - 1]; // last part is sensor type
    const location = topicParts[1]; // second part is location
    
    // Standardize data structure
    msg.sensorData = {
        type: sensorType,
        location: location,
        value: msg.payload.value || msg.payload,
        timestamp: msg.payload.timestamp || new Date().toISOString(),
        unit: msg.payload.unit || getSensorUnit(sensorType),
        device_id: msg.payload.device_id || `${location}_${sensorType}`
    };
    
    // Helper function for units
    function getSensorUnit(type) {
        switch(type) {
            case 'temperature': return '°C';
            case 'humidity': return '%';
            case 'pressure': return 'hPa';
            case 'motion': return 'boolean';
            default: return '';
        }
    }
    
    return msg;
    
} catch (error) {
    msg.error = `Data parsing failed: ${error.message}`;
    return msg;
}
        """.strip()
    )
    flow.add_node(data_parser, column=1)
    
    # Statistical aggregator
    stats_calculator = Function(
        name="Calculate Statistics",
        func="""
// Initialize context storage for historical data
const historyKey = `history_${msg.sensorData.device_id}`;
let history = context.get(historyKey) || [];

// Add current reading to history
history.push({
    value: msg.sensorData.value,
    timestamp: msg.sensorData.timestamp
});

// Keep only last 50 readings (sliding window)
if (history.length > 50) {
    history = history.slice(-50);
}
context.set(historyKey, history);

// Calculate statistics
const values = history.map(h => h.value).filter(v => typeof v === 'number');

if (values.length > 0) {
    const sum = values.reduce((a, b) => a + b, 0);
    const avg = sum / values.length;
    const min = Math.min(...values);
    const max = Math.max(...values);
    
    // Calculate standard deviation
    const variance = values.reduce((sum, val) => sum + Math.pow(val - avg, 2), 0) / values.length;
    const stdDev = Math.sqrt(variance);
    
    // Add statistics to message
    msg.statistics = {
        count: values.length,
        current: msg.sensorData.value,
        average: parseFloat(avg.toFixed(2)),
        minimum: min,
        maximum: max,
        std_deviation: parseFloat(stdDev.toFixed(2)),
        trend: values.length > 1 ? (values[values.length - 1] > values[values.length - 2] ? 'rising' : 'falling') : 'stable'
    };
}

return msg;
        """.strip()
    )
    flow.add_node(stats_calculator, column=2)
    
    # Alert generator
    alert_generator = Function(
        name="Generate Alerts", 
        func="""
const sensor = msg.sensorData;
const stats = msg.statistics;
let alerts = [];

// Define thresholds per sensor type
const thresholds = {
    temperature: { min: 18, max: 26, critical_min: 10, critical_max: 35 },
    humidity: { min: 30, max: 70, critical_min: 20, critical_max: 90 },
    pressure: { min: 980, max: 1030, critical_min: 950, critical_max: 1050 }
};

if (thresholds[sensor.type]) {
    const t = thresholds[sensor.type];
    const value = sensor.value;
    
    // Check for critical alerts
    if (value <= t.critical_min || value >= t.critical_max) {
        alerts.push({
            level: 'CRITICAL',
            message: `${sensor.type} ${value < t.critical_min ? 'critically low' : 'critically high'}: ${value}${sensor.unit}`,
            device_id: sensor.device_id,
            location: sensor.location,
            value: value,
            threshold: value < t.critical_min ? t.critical_min : t.critical_max
        });
    }
    // Check for warning alerts
    else if (value <= t.min || value >= t.max) {
        alerts.push({
            level: 'WARNING',
            message: `${sensor.type} ${value < t.min ? 'low' : 'high'}: ${value}${sensor.unit}`,
            device_id: sensor.device_id,
            location: sensor.location,
            value: value,
            threshold: value < t.min ? t.min : t.max
        });
    }
}

// Check for rapid changes (using std deviation)
if (stats && stats.std_deviation > (stats.average * 0.3)) {
    alerts.push({
        level: 'INFO',
        message: `High variability detected in ${sensor.type} readings`,
        device_id: sensor.device_id,
        std_deviation: stats.std_deviation,
        average: stats.average
    });
}

// Add alerts to message
msg.alerts = alerts;
msg.alert_count = alerts.length;

return msg;
        """.strip(),
        outputs=2  # Normal output + Alert output
    )
    flow.add_node(alert_generator, column=3)
    
    # === DATA ROUTING ===
    # Dashboard data formatter
    dashboard_formatter = Change([
        {
            "t": "set",
            "p": "dashboard",
            "pt": "msg",
            "to": "{}",
            "tot": "json"
        },
        {
            "t": "set",
            "p": "dashboard.sensor",
            "pt": "msg", 
            "to": "sensorData",
            "tot": "msg"
        },
        {
            "t": "set",
            "p": "dashboard.statistics",
            "pt": "msg",
            "to": "statistics", 
            "tot": "msg"
        },
        {
            "t": "set",
            "p": "dashboard.timestamp",
            "pt": "msg",
            "to": "",
            "tot": "date"
        }
    ], name="Format for Dashboard")
    flow.add_node(dashboard_formatter, column=4)
    
    # Alert formatter
    alert_formatter = Function(
        name="Format Alerts",
        func="""
// Only process messages with alerts
if (!msg.alerts || msg.alerts.length === 0) {
    return null;
}

// Format alerts for notification system
msg.payload = {
    timestamp: new Date().toISOString(),
    source: 'IoT Monitoring System',
    device_id: msg.sensorData.device_id,
    location: msg.sensorData.location,
    alerts: msg.alerts,
    sensor_context: {
        type: msg.sensorData.type,
        current_value: msg.sensorData.value,
        unit: msg.sensorData.unit,
        statistics: msg.statistics
    }
};

// Set topic based on highest alert level
const levels = msg.alerts.map(a => a.level);
if (levels.includes('CRITICAL')) {
    msg.topic = 'alerts/critical';
    msg.priority = 1;
} else if (levels.includes('WARNING')) {
    msg.topic = 'alerts/warning';  
    msg.priority = 2;
} else {
    msg.topic = 'alerts/info';
    msg.priority = 3;
}

return msg;
        """.strip()
    )
    flow.add_node(alert_formatter, column=4)
    
    # === OUTPUTS ===
    # Time series database
    timeseries_db = HTTPRequest(
        name="InfluxDB Storage",
        method="POST",
        url="http://influxdb.local:8086/write?db=iot_sensors",
        ret="txt"
    )
    flow.add_node(timeseries_db, column=5)
    
    # Dashboard API
    dashboard_api = HTTPRequest(
        name="Dashboard API",
        method="POST", 
        url="https://dashboard.company.com/api/sensor-data",
        ret="obj"
    )
    flow.add_node(dashboard_api, column=5)
    
    # Alert notification service
    alert_service = HTTPRequest(
        name="Alert Notifications",
        method="POST",
        url="https://alerts.company.com/api/notify",
        ret="obj"
    )
    flow.add_node(alert_service, column=5)
    
    # === GROUPS FOR ORGANIZATION ===
    # Group sensor inputs
    sensor_group = Group(name="Sensor Inputs")
    sensor_group.add_nodes([temp_indoor, temp_outdoor, humidity_sensor, pressure_sensor, motion_sensor])
    flow.add_node(sensor_group)
    
    # Group processing nodes
    processing_group = Group(name="Data Processing")
    processing_group.add_nodes([data_parser, stats_calculator, alert_generator])
    flow.add_node(processing_group)
    
    # Group output nodes
    output_group = Group(name="Data Outputs")
    output_group.add_nodes([timeseries_db, dashboard_api, alert_service])
    flow.add_node(output_group)
    
    # === CONNECTIONS ===
    # All sensors to parser
    flow.connect_nodes(temp_indoor, data_parser)
    flow.connect_nodes(temp_outdoor, data_parser)
    flow.connect_nodes(humidity_sensor, data_parser)
    flow.connect_nodes(pressure_sensor, data_parser)
    flow.connect_nodes(motion_sensor, data_parser)
    
    # Parser to stats calculator
    flow.connect_nodes(data_parser, stats_calculator)
    
    # Stats to alert generator
    flow.connect_nodes(stats_calculator, alert_generator)
    
    # Alert generator normal output to dashboard formatter
    flow.connect_nodes(alert_generator, dashboard_formatter, output_index=0)
    
    # Alert generator alert output to alert formatter
    flow.connect_nodes(alert_generator, alert_formatter, output_index=1)
    
    # Formatters to outputs
    flow.connect_nodes(dashboard_formatter, timeseries_db)
    flow.connect_nodes(dashboard_formatter, dashboard_api)
    flow.connect_nodes(alert_formatter, alert_service)
    
    return flow

if __name__ == "__main__":
    # Generate the flow
    flow = create_iot_dashboard_flow()
    
    # Save to file
    json_output = flow.generate_json()
    
    output_file = "04_iot_dashboard.json"
    with open(output_file, "w") as f:
        f.write(json_output)
    
    print(f"✅ IoT Dashboard Flow generated!")
    print(f"📁 Saved to: {output_file}")
    print(f"📊 Total nodes: {len(flow.nodes)}")
    print("🏢 Features: Multi-sensor monitoring, statistical analysis, alerting, dashboard")
    print("🚀 Ready to import into Node-RED!")
    
    print(f"\n📋 System Architecture:")
    print(f"   📡 Sensor Inputs:")
    print(f"      • Indoor/Outdoor Temperature")
    print(f"      • Humidity (multiple locations)")
    print(f"      • Pressure monitoring")
    print(f"      • Motion detection")
    print(f"\n   ⚙️  Data Processing:")
    print(f"      • Universal data parsing & validation")
    print(f"      • Statistical analysis (avg, min, max, std dev)")
    print(f"      • Threshold-based alerting")
    print(f"      • Historical trending")
    print(f"\n   📤 Outputs:")
    print(f"      • InfluxDB time-series storage")
    print(f"      • Real-time dashboard API")
    print(f"      • Alert notification service")
    print(f"\n   🎯 Alert Levels:")
    print(f"      • CRITICAL: Immediate action required")
    print(f"      • WARNING: Attention needed") 
    print(f"      • INFO: Informational notifications")
    
    print(f"\n🔧 Customization Options:")
    print(f"   • Modify thresholds in 'Generate Alerts' function")
    print(f"   • Update API endpoints in HTTP request nodes")
    print(f"   • Add more sensor types by extending the parser")
    print(f"   • Adjust statistical window size (currently 50 readings)")