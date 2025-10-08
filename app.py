import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import time
import json
import numpy as np
from plotly.subplots import make_subplots
import sqlite3
import os
import warnings
warnings.filterwarnings('ignore')

# Page config
st.set_page_config(
    page_title="IoT Monitoring System Pro", 
    page_icon="🏭", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1rem;
    border-radius: 10px;
    color: white;
    margin: 0.5rem 0;
}
.alert-high { background-color: #ff4444; }
.alert-medium { background-color: #ffaa00; }
.alert-low { background-color: #00aa00; }
.device-online { color: #00ff00; }
.device-offline { color: #ff0000; }
</style>
""", unsafe_allow_html=True)

# Initialize database
def init_db():
    conn = sqlite3.connect('iot_data.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            device_id TEXT,
            device_name TEXT,
            sensor_type TEXT,
            value REAL,
            unit TEXT,
            location TEXT,
            alert_level TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Initialize session state
if 'devices' not in st.session_state:
    st.session_state.devices = {
        'temp_sensor_01': {'name': 'Temperature Sensor - Lab A', 'type': 'temperature', 'status': 'online', 'location': 'Lab A', 'battery': 85},
        'temp_sensor_02': {'name': 'Temperature Sensor - Lab B', 'type': 'temperature', 'status': 'online', 'location': 'Lab B', 'battery': 92},
        'humidity_01': {'name': 'Humidity Sensor - Warehouse', 'type': 'humidity', 'status': 'online', 'location': 'Warehouse', 'battery': 78},
        'pressure_01': {'name': 'Pressure Sensor - Main Hall', 'type': 'pressure', 'status': 'online', 'location': 'Main Hall', 'battery': 95},
        'motion_01': {'name': 'Motion Detector - Entry', 'type': 'motion', 'status': 'online', 'location': 'Entry Point', 'battery': 67},
        'motion_02': {'name': 'Motion Detector - Exit', 'type': 'motion', 'status': 'online', 'location': 'Exit Point', 'battery': 89},
        'air_quality_01': {'name': 'Air Quality Sensor', 'type': 'air_quality', 'status': 'online', 'location': 'Office', 'battery': 73},
        'light_01': {'name': 'Light Sensor - Room 1', 'type': 'light', 'status': 'online', 'location': 'Room 1', 'battery': 81}
    }

if 'sensor_data' not in st.session_state:
    st.session_state.sensor_data = []

if 'alerts' not in st.session_state:
    st.session_state.alerts = []

def generate_sensor_data():
    """Generate realistic sensor data with trends and anomalies"""
    current_time = datetime.now()
    
    for device_id, device_info in st.session_state.devices.items():
        if device_info['status'] == 'online':
            # Add some randomness to device status
            if random.random() < 0.02:  # 2% chance of going offline
                st.session_state.devices[device_id]['status'] = 'offline'
                continue
            
            # Generate realistic sensor values with trends
            if device_info['type'] == 'temperature':
                base_temp = 22 + 5 * np.sin(current_time.hour * np.pi / 12)  # Daily cycle
                value = round(base_temp + random.uniform(-3, 3), 1)
                unit = '°C'
                alert_level = 'high' if value > 30 or value < 15 else 'normal'
                
            elif device_info['type'] == 'humidity':
                base_humidity = 50 + 15 * np.sin((current_time.hour + 6) * np.pi / 12)
                value = round(max(20, min(90, base_humidity + random.uniform(-10, 10))), 1)
                unit = '%'
                alert_level = 'high' if value > 75 or value < 30 else 'normal'
                
            elif device_info['type'] == 'pressure':
                value = round(random.uniform(995, 1015), 1)
                unit = 'hPa'
                alert_level = 'medium' if value < 1000 or value > 1010 else 'normal'
                
            elif device_info['type'] == 'motion':
                # More motion during day hours
                motion_prob = 0.3 if 8 <= current_time.hour <= 18 else 0.1
                value = 1 if random.random() < motion_prob else 0
                unit = 'detected'
                alert_level = 'normal'
                
            elif device_info['type'] == 'air_quality':
                value = round(random.uniform(50, 300), 0)  # AQI
                unit = 'AQI'
                alert_level = 'high' if value > 150 else 'medium' if value > 100 else 'normal'
                
            elif device_info['type'] == 'light':
                # Light follows day/night cycle
                base_light = max(0, 500 * np.sin((current_time.hour - 6) * np.pi / 12))
                value = round(max(0, base_light + random.uniform(-100, 100)), 0)
                unit = 'lux'
                alert_level = 'normal'
            
            # Battery drain simulation
            if random.random() < 0.1:  # 10% chance of battery drain
                st.session_state.devices[device_id]['battery'] = max(0, 
                    st.session_state.devices[device_id]['battery'] - random.uniform(0.1, 0.5))
            
            reading = {
                'timestamp': current_time,
                'device_id': device_id,
                'device_name': device_info['name'],
                'type': device_info['type'],
                'value': value,
                'unit': unit,
                'location': device_info['location'],
                'alert_level': alert_level
            }
            
            st.session_state.sensor_data.append(reading)
            
            # Save to database
            save_to_db(reading)
            
            # Generate alerts
            if alert_level in ['high', 'medium']:
                alert = {
                    'timestamp': current_time,
                    'device_name': device_info['name'],
                    'message': f"{device_info['name']}: {value} {unit}",
                    'level': alert_level,
                    'location': device_info['location']
                }
                st.session_state.alerts.append(alert)
    
    # Keep only last 200 readings
    if len(st.session_state.sensor_data) > 200:
        st.session_state.sensor_data = st.session_state.sensor_data[-200:]
    
    # Keep only last 50 alerts
    if len(st.session_state.alerts) > 50:
        st.session_state.alerts = st.session_state.alerts[-50:]

def save_to_db(reading):
    """Save reading to database"""
    conn = sqlite3.connect('iot_data.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO sensor_readings 
        (timestamp, device_id, device_name, sensor_type, value, unit, location, alert_level)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        reading['timestamp'].isoformat(),
        reading['device_id'],
        reading['device_name'],
        reading['type'],
        reading['value'],
        reading['unit'],
        reading['location'],
        reading['alert_level']
    ))
    conn.commit()
    conn.close()

def get_historical_data(hours=24):
    """Get historical data from database"""
    conn = sqlite3.connect('iot_data.db')
    since = datetime.now() - timedelta(hours=hours)
    df = pd.read_sql_query('''
        SELECT * FROM sensor_readings 
        WHERE timestamp > ? 
        ORDER BY timestamp DESC
    ''', conn, params=[since.isoformat()])
    conn.close()
    return df

def main():
    st.title("🏭 IoT Monitoring System Pro")
    st.markdown("**Real-time Industrial IoT Dashboard**")
    
    # Sidebar
    st.sidebar.header("🎛️ Control Panel")
    
    # Auto-refresh settings
    auto_refresh = st.sidebar.checkbox("Auto Refresh", value=True)
    refresh_interval = st.sidebar.selectbox("Refresh Interval", [1, 2, 5, 10], index=0)
    
    # Location filter
    locations = list(set([device['location'] for device in st.session_state.devices.values()]))
    selected_location = st.sidebar.selectbox("Filter by Location", ['All'] + locations)
    
    # Time range for historical data
    time_range = st.sidebar.selectbox("Historical Data Range", [1, 6, 12, 24], index=3, format_func=lambda x: f"{x} hours")
    
    if auto_refresh:
        generate_sensor_data()
        st.rerun()
    
    if st.sidebar.button("🔄 Manual Refresh"):
        generate_sensor_data()
        st.rerun()
    
    # Device status with battery levels
    st.sidebar.subheader("📱 Device Status")
    online_count = 0
    for device_id, device_info in st.session_state.devices.items():
        if selected_location == 'All' or device_info['location'] == selected_location:
            status_icon = "🟢" if device_info['status'] == 'online' else "🔴"
            battery_level = device_info.get('battery', 100)
            battery_icon = "🔋" if battery_level > 50 else "🪫" if battery_level > 20 else "⚠️"
            
            if device_info['status'] == 'online':
                online_count += 1
            
            st.sidebar.write(f"{status_icon} {device_info['name']}")
            st.sidebar.write(f"   📍 {device_info['location']} {battery_icon} {battery_level:.0f}%")
    
    st.sidebar.metric("Online Devices", f"{online_count}/{len(st.session_state.devices)}")
    
    # Alerts section
    if st.session_state.alerts:
        st.sidebar.subheader("🚨 Recent Alerts")
        recent_alerts = sorted(st.session_state.alerts, key=lambda x: x['timestamp'], reverse=True)[:5]
        for alert in recent_alerts:
            alert_color = "🔴" if alert['level'] == 'high' else "🟡"
            st.sidebar.write(f"{alert_color} {alert['message']}")
            st.sidebar.caption(f"📍 {alert['location']} - {alert['timestamp'].strftime('%H:%M:%S')}")
    
    # Main dashboard
    if st.session_state.sensor_data:
        df = pd.DataFrame(st.session_state.sensor_data)
        
        # Filter by location
        if selected_location != 'All':
            df = df[df['location'] == selected_location]
        
        if df.empty:
            st.warning(f"No data available for location: {selected_location}")
            return
        
        # Key metrics dashboard
        st.subheader("📊 Live Metrics")
        
        # Create metrics columns
        metric_cols = st.columns(4)
        
        # Temperature metrics
        temp_data = df[df['type'] == 'temperature']
        if not temp_data.empty:
            latest_temp = temp_data['value'].iloc[-1]
            avg_temp = temp_data['value'].mean()
            with metric_cols[0]:
                st.metric(
                    "🌡️ Temperature", 
                    f"{latest_temp}°C",
                    delta=f"{latest_temp - avg_temp:.1f}°C from avg"
                )
        
        # Humidity metrics
        humidity_data = df[df['type'] == 'humidity']
        if not humidity_data.empty:
            latest_humidity = humidity_data['value'].iloc[-1]
            avg_humidity = humidity_data['value'].mean()
            with metric_cols[1]:
                st.metric(
                    "💧 Humidity", 
                    f"{latest_humidity}%",
                    delta=f"{latest_humidity - avg_humidity:.1f}% from avg"
                )
        
        # Air Quality metrics
        air_data = df[df['type'] == 'air_quality']
        if not air_data.empty:
            latest_aqi = air_data['value'].iloc[-1]
            aqi_status = "Good" if latest_aqi < 50 else "Moderate" if latest_aqi < 100 else "Unhealthy"
            with metric_cols[2]:
                st.metric(
                    "🌬️ Air Quality", 
                    f"{latest_aqi} AQI",
                    delta=aqi_status
                )
        
        # Motion activity
        motion_data = df[df['type'] == 'motion']
        if not motion_data.empty:
            motion_count = motion_data['value'].sum()
            with metric_cols[3]:
                st.metric(
                    "🚶 Motion Events", 
                    f"{int(motion_count)}",
                    delta="Last hour"
                )
        
        # Advanced Charts
        st.subheader("📈 Real-time Analytics")
        
        # Multi-sensor dashboard
        chart_tabs = st.tabs(["Environmental", "Security", "System Health", "Historical Trends"])
        
        with chart_tabs[0]:
            # Environmental sensors subplot
            fig_env = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Temperature', 'Humidity', 'Pressure', 'Air Quality'),
                specs=[[{"secondary_y": False}, {"secondary_y": False}],
                       [{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            if not temp_data.empty:
                fig_env.add_trace(
                    go.Scatter(x=temp_data['timestamp'], y=temp_data['value'], 
                              name='Temperature', line=dict(color='red')),
                    row=1, col=1
                )
            
            if not humidity_data.empty:
                fig_env.add_trace(
                    go.Scatter(x=humidity_data['timestamp'], y=humidity_data['value'], 
                              name='Humidity', line=dict(color='blue')),
                    row=1, col=2
                )
            
            pressure_data = df[df['type'] == 'pressure']
            if not pressure_data.empty:
                fig_env.add_trace(
                    go.Scatter(x=pressure_data['timestamp'], y=pressure_data['value'], 
                              name='Pressure', line=dict(color='green')),
                    row=2, col=1
                )
            
            if not air_data.empty:
                fig_env.add_trace(
                    go.Scatter(x=air_data['timestamp'], y=air_data['value'], 
                              name='Air Quality', line=dict(color='orange')),
                    row=2, col=2
                )
            
            fig_env.update_layout(height=600, showlegend=False)
            st.plotly_chart(fig_env, use_container_width=True)
        
        with chart_tabs[1]:
            # Security monitoring
            col1, col2 = st.columns(2)
            
            with col1:
                if not motion_data.empty:
                    fig_motion = px.bar(
                        motion_data.groupby(motion_data['timestamp'].dt.hour)['value'].sum().reset_index(),
                        x='timestamp', y='value',
                        title='Motion Activity by Hour',
                        labels={'value': 'Motion Events', 'timestamp': 'Hour'}
                    )
                    st.plotly_chart(fig_motion, use_container_width=True)
            
            with col2:
                # Light sensor data
                light_data = df[df['type'] == 'light']
                if not light_data.empty:
                    fig_light = px.area(
                        light_data, x='timestamp', y='value',
                        title='Light Levels',
                        labels={'value': 'Lux'}
                    )
                    st.plotly_chart(fig_light, use_container_width=True)
        
        with chart_tabs[2]:
            # System health
            col1, col2 = st.columns(2)
            
            with col1:
                # Device battery levels
                battery_data = [(name, info['battery']) for name, info in st.session_state.devices.items()]
                battery_df = pd.DataFrame(battery_data, columns=['Device', 'Battery'])
                
                fig_battery = px.bar(
                    battery_df, x='Device', y='Battery',
                    title='Device Battery Levels',
                    color='Battery',
                    color_continuous_scale='RdYlGn'
                )
                fig_battery.update_layout(xaxis_tickangle=45)
                st.plotly_chart(fig_battery, use_container_width=True)
            
            with col2:
                # Alert distribution
                if st.session_state.alerts:
                    alert_df = pd.DataFrame(st.session_state.alerts)
                    alert_counts = alert_df['level'].value_counts()
                    
                    fig_alerts = px.pie(
                        values=alert_counts.values,
                        names=alert_counts.index,
                        title='Alert Distribution',
                        color_discrete_map={'high': 'red', 'medium': 'orange', 'low': 'green'}
                    )
                    st.plotly_chart(fig_alerts, use_container_width=True)
        
        with chart_tabs[3]:
            # Historical trends
            historical_df = get_historical_data(time_range)
            if not historical_df.empty:
                historical_df['timestamp'] = pd.to_datetime(historical_df['timestamp'])
                
                # Trend analysis
                sensor_types = historical_df['sensor_type'].unique()
                selected_sensors = st.multiselect(
                    "Select sensors for trend analysis",
                    sensor_types,
                    default=sensor_types[:3] if len(sensor_types) > 3 else sensor_types
                )
                
                if selected_sensors:
                    trend_data = historical_df[historical_df['sensor_type'].isin(selected_sensors)]
                    
                    fig_trends = px.line(
                        trend_data, x='timestamp', y='value',
                        color='sensor_type', facet_col='sensor_type',
                        title=f'Historical Trends - Last {time_range} Hours'
                    )
                    fig_trends.update_layout(height=400)
                    st.plotly_chart(fig_trends, use_container_width=True)
        
        # Data export
        st.subheader("📋 Data Management")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Export Current Data"):
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"iot_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            st.metric("Total Readings", len(df))
        
        with col3:
            st.metric("Active Alerts", len([a for a in st.session_state.alerts if a['level'] in ['high', 'medium']]))
        
        # Recent readings table with enhanced formatting
        st.subheader("📊 Recent Sensor Readings")
        recent_data = df.tail(15)[['timestamp', 'device_name', 'location', 'value', 'unit', 'alert_level']]
        recent_data['timestamp'] = recent_data['timestamp'].dt.strftime('%H:%M:%S')
        
        # Color code alerts
        def highlight_alerts(row):
            if row['alert_level'] == 'high':
                return ['background-color: #ffebee'] * len(row)
            elif row['alert_level'] == 'medium':
                return ['background-color: #fff3e0'] * len(row)
            else:
                return [''] * len(row)
        
        st.dataframe(
            recent_data.style.apply(highlight_alerts, axis=1),
            use_container_width=True
        )
        
    else:
        st.info("🔄 No sensor data available. System is initializing...")
        st.button("🚀 Start Monitoring", on_click=lambda: generate_sensor_data())

# Offline device recovery simulation
def recover_offline_devices():
    for device_id, device_info in st.session_state.devices.items():
        if device_info['status'] == 'offline' and random.random() < 0.1:  # 10% chance of recovery
            st.session_state.devices[device_id]['status'] = 'online'

if __name__ == "__main__":
    # Run device recovery check
    recover_offline_devices()
    main()