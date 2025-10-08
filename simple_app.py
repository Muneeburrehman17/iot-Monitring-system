import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import random
import numpy as np

# Page config
st.set_page_config(page_title="IoT Monitoring Pro", page_icon="🏭", layout="wide")

# Initialize session state
if 'devices' not in st.session_state:
    st.session_state.devices = {
        'temp_01': {'name': 'Temperature Sensor', 'type': 'temperature', 'status': 'online', 'location': 'Lab A'},
        'humidity_01': {'name': 'Humidity Sensor', 'type': 'humidity', 'status': 'online', 'location': 'Warehouse'},
        'pressure_01': {'name': 'Pressure Sensor', 'type': 'pressure', 'status': 'online', 'location': 'Main Hall'},
        'motion_01': {'name': 'Motion Detector', 'type': 'motion', 'status': 'online', 'location': 'Entry'},
        'air_01': {'name': 'Air Quality Sensor', 'type': 'air_quality', 'status': 'online', 'location': 'Office'}
    }

if 'sensor_data' not in st.session_state:
    st.session_state.sensor_data = []

def generate_data():
    current_time = datetime.now()
    
    for device_id, device_info in st.session_state.devices.items():
        if device_info['status'] == 'online':
            if device_info['type'] == 'temperature':
                value = round(20 + 10 * np.sin(current_time.hour * np.pi / 12) + random.uniform(-2, 2), 1)
                unit = '°C'
            elif device_info['type'] == 'humidity':
                value = round(50 + 20 * np.sin((current_time.hour + 6) * np.pi / 12) + random.uniform(-5, 5), 1)
                unit = '%'
            elif device_info['type'] == 'pressure':
                value = round(random.uniform(1000, 1020), 1)
                unit = 'hPa'
            elif device_info['type'] == 'motion':
                value = random.choice([0, 1])
                unit = 'detected'
            elif device_info['type'] == 'air_quality':
                value = round(random.uniform(50, 200), 0)
                unit = 'AQI'
            
            st.session_state.sensor_data.append({
                'timestamp': current_time,
                'device_name': device_info['name'],
                'type': device_info['type'],
                'value': value,
                'unit': unit,
                'location': device_info['location']
            })
    
    # Keep last 100 readings
    if len(st.session_state.sensor_data) > 100:
        st.session_state.sensor_data = st.session_state.sensor_data[-100:]

def main():
    st.title("🏭 IoT Monitoring System Pro")
    st.markdown("**Real-time Industrial IoT Dashboard**")
    
    # Sidebar controls
    st.sidebar.header("🎛️ Control Panel")
    
    auto_refresh = st.sidebar.checkbox("Auto Refresh", value=False)
    
    if auto_refresh:
        generate_data()
        st.rerun()
    
    if st.sidebar.button("🔄 Refresh Data"):
        generate_data()
        st.rerun()
    
    # Device status
    st.sidebar.subheader("📱 Device Status")
    online_count = 0
    for device_id, device_info in st.session_state.devices.items():
        status_icon = "🟢" if device_info['status'] == 'online' else "🔴"
        st.sidebar.write(f"{status_icon} {device_info['name']}")
        if device_info['status'] == 'online':
            online_count += 1
    
    st.sidebar.metric("Online Devices", f"{online_count}/{len(st.session_state.devices)}")
    
    # Main dashboard
    if st.session_state.sensor_data:
        df = pd.DataFrame(st.session_state.sensor_data)
        
        # Metrics
        st.subheader("📊 Live Metrics")
        col1, col2, col3, col4, col5 = st.columns(5)
        
        # Latest values
        temp_data = df[df['type'] == 'temperature']
        if not temp_data.empty:
            with col1:
                st.metric("🌡️ Temperature", f"{temp_data['value'].iloc[-1]}°C")
        
        humidity_data = df[df['type'] == 'humidity']
        if not humidity_data.empty:
            with col2:
                st.metric("💧 Humidity", f"{humidity_data['value'].iloc[-1]}%")
        
        pressure_data = df[df['type'] == 'pressure']
        if not pressure_data.empty:
            with col3:
                st.metric("🌪️ Pressure", f"{pressure_data['value'].iloc[-1]} hPa")
        
        motion_data = df[df['type'] == 'motion']
        if not motion_data.empty:
            with col4:
                motion_status = "Detected" if motion_data['value'].iloc[-1] == 1 else "Clear"
                st.metric("🚶 Motion", motion_status)
        
        air_data = df[df['type'] == 'air_quality']
        if not air_data.empty:
            with col5:
                aqi_value = air_data['value'].iloc[-1]
                aqi_status = "Good" if aqi_value < 100 else "Moderate" if aqi_value < 150 else "Poor"
                st.metric("🌬️ Air Quality", f"{aqi_value} AQI", delta=aqi_status)
        
        # Charts
        st.subheader("📈 Real-time Charts")
        
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            if not temp_data.empty:
                fig_temp = px.line(temp_data, x='timestamp', y='value', 
                                  title='Temperature Trend', 
                                  labels={'value': 'Temperature (°C)'})
                fig_temp.update_layout(height=400)
                st.plotly_chart(fig_temp, use_container_width=True)
        
        with chart_col2:
            if not humidity_data.empty:
                fig_humidity = px.line(humidity_data, x='timestamp', y='value',
                                      title='Humidity Trend',
                                      labels={'value': 'Humidity (%)'})
                fig_humidity.update_layout(height=400)
                st.plotly_chart(fig_humidity, use_container_width=True)
        
        # Additional charts
        chart_col3, chart_col4 = st.columns(2)
        
        with chart_col3:
            if not air_data.empty:
                fig_air = px.area(air_data, x='timestamp', y='value',
                                 title='Air Quality Index',
                                 labels={'value': 'AQI'})
                fig_air.update_layout(height=400)
                st.plotly_chart(fig_air, use_container_width=True)
        
        with chart_col4:
            if not motion_data.empty:
                motion_hourly = motion_data.groupby(motion_data['timestamp'].dt.hour)['value'].sum().reset_index()
                fig_motion = px.bar(motion_hourly, x='timestamp', y='value',
                                   title='Motion Activity by Hour',
                                   labels={'value': 'Motion Events', 'timestamp': 'Hour'})
                fig_motion.update_layout(height=400)
                st.plotly_chart(fig_motion, use_container_width=True)
        
        # Recent data table
        st.subheader("📋 Recent Readings")
        recent_data = df.tail(10)[['timestamp', 'device_name', 'location', 'value', 'unit']]
        recent_data['timestamp'] = recent_data['timestamp'].dt.strftime('%H:%M:%S')
        st.dataframe(recent_data, use_container_width=True)
        
        # Export data
        st.subheader("📥 Export Data")
        if st.button("Download CSV"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download CSV File",
                data=csv,
                file_name=f"iot_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    else:
        st.info("🔄 No sensor data available. Click 'Refresh Data' to start monitoring.")
        if st.button("🚀 Start Monitoring"):
            generate_data()
            st.rerun()

if __name__ == "__main__":
    main()