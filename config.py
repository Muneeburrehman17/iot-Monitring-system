# IoT Monitoring System Configuration

# Sensor thresholds for alerts
SENSOR_THRESHOLDS = {
    'temperature': {'min': 15, 'max': 30, 'critical_min': 10, 'critical_max': 35},
    'humidity': {'min': 30, 'max': 75, 'critical_min': 20, 'critical_max': 85},
    'pressure': {'min': 1000, 'max': 1010, 'critical_min': 995, 'critical_max': 1015},
    'air_quality': {'good': 50, 'moderate': 100, 'unhealthy': 150}
}

# Device locations
LOCATIONS = [
    'Lab A', 'Lab B', 'Warehouse', 'Main Hall', 
    'Entry Point', 'Exit Point', 'Office', 'Room 1'
]

# Refresh intervals (seconds)
REFRESH_INTERVALS = [1, 2, 5, 10]

# Database settings
DB_NAME = 'iot_data.db'
MAX_RECORDS = 10000  # Maximum records to keep in database