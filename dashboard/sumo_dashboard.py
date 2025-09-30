<!-- filepath: c:\PC\Projects\SIH\dashboard\sumo_dashboard.py -->
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import xml.etree.ElementTree as ET
import os
import subprocess
import time
from datetime import datetime
import numpy as np

# Page configuration
st.set_page_config(
    page_title="SUMO Traffic Simulation Dashboard",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

class SUMODashboard:
    def __init__(self):
        self.simulation_running = False
        self.output_dir = "../sumo_intersection/output/"
        self.ensure_output_directory()
    
    def ensure_output_directory(self):
        """Create output directory if it doesn't exist"""
        os.makedirs(self.output_dir, exist_ok=True)
    
    def parse_route_file(self, route_file):
        """Parse SUMO route file to get vehicle information"""
        try:
            tree = ET.parse(route_file)
            root = tree.getroot()
            
            vehicles = []
            vehicle_types = {}
            
            # Parse vehicle types
            for vtype in root.findall('vType'):
                vehicle_types[vtype.get('id')] = {
                    'maxSpeed': float(vtype.get('maxSpeed', 0)),
                    'accel': float(vtype.get('accel', 0)),
                    'length': float(vtype.get('length', 0))
                }
            
            # Parse vehicles
            for vehicle in root.findall('vehicle'):
                vehicles.append({
                    'id': vehicle.get('id'),
                    'type': vehicle.get('type'),
                    'route': vehicle.get('route'),
                    'depart': int(vehicle.get('depart', 0))
                })
            
            # Parse flows
            for flow in root.findall('flow'):
                vehicles.append({
                    'id': flow.get('id'),
                    'type': flow.get('type'),
                    'route': flow.get('route'),
                    'depart': int(flow.get('begin', 0)),
                    'vehsPerHour': int(flow.get('vehsPerHour', 0))
                })
            
            return vehicles, vehicle_types
        except Exception as e:
            st.error(f"Error parsing route file: {e}")
            return [], {}
    
    def run_simulation_with_output(self, config_file, duration=300):
        """Run SUMO simulation with output files"""
        try:
            cmd = [
                'sumo',
                '-c', f'../sumo_intersection/cfg/{config_file}',
                '--tripinfo-output', f'{self.output_dir}tripinfo.xml',
                '--summary-output', f'{self.output_dir}summary.xml',
                '--statistic-output', f'{self.output_dir}statistics.xml',
                '--queue-output', f'{self.output_dir}queue.xml',
                '--end', str(duration),
                '--no-warnings'
            ]
            
            with st.spinner('Running SUMO simulation...'):
                result = subprocess.run(cmd, capture_output=True, text=True, cwd='../sumo_intersection/cfg/')
                
            if result.returncode == 0:
                st.success("✅ Simulation completed successfully!")
                return True
            else:
                st.error(f"❌ Simulation failed: {result.stderr}")
                return False
                
        except Exception as e:
            st.error(f"Error running simulation: {e}")
            return False
    
    def parse_summary_output(self):
        """Parse SUMO summary output file"""
        summary_file = f"{self.output_dir}summary.xml"
        if not os.path.exists(summary_file):
            return pd.DataFrame()
        
        try:
            tree = ET.parse(summary_file)
            root = tree.getroot()
            
            data = []
            for step in root.findall('step'):
                data.append({
                    'time': float(step.get('time')),
                    'loaded': int(step.get('loaded', 0)),
                    'inserted': int(step.get('inserted', 0)),
                    'running': int(step.get('running', 0)),
                    'waiting': int(step.get('waiting', 0)),
                    'ended': int(step.get('ended', 0)),
                    'meanWaitingTime': float(step.get('meanWaitingTime', 0)),
                    'meanTravelTime': float(step.get('meanTravelTime', 0))
                })
            
            return pd.DataFrame(data)
        except Exception as e:
            st.error(f"Error parsing summary: {e}")
            return pd.DataFrame()
    
    def parse_queue_output(self):
        """Parse queue length data"""
        queue_file = f"{self.output_dir}queue.xml"
        if not os.path.exists(queue_file):
            return pd.DataFrame()
        
        try:
            tree = ET.parse(queue_file)
            root = tree.getroot()
            
            data = []
            for timestep in root.findall('timestep'):
                time_val = float(timestep.get('time'))
                for edge in timestep.findall('edge'):
                    for lane in edge.findall('lane'):
                        data.append({
                            'time': time_val,
                            'edge': edge.get('id'),
                            'lane': lane.get('id'),
                            'queueing_length': float(lane.get('queueing_length', 0)),
                            'queueing_time': float(lane.get('queueing_time', 0))
                        })
            
            return pd.DataFrame(data)
        except Exception as e:
            st.error(f"Error parsing queue data: {e}")
            return pd.DataFrame()

def main():
    st.title("🚦 SUMO Indian Traffic Intersection Dashboard")
    st.markdown("---")
    
    dashboard = SUMODashboard()
    
    # Sidebar
    st.sidebar.title("Control Panel")
    
    # Configuration selection
    config_files = ['simulation.sumocfg', 'pyscript.sumocfg']
    selected_config = st.sidebar.selectbox("Select Configuration", config_files)
    
    # Simulation duration
    duration = st.sidebar.slider("Simulation Duration (seconds)", 60, 600, 300)
    
    # Route file analysis
    st.sidebar.markdown("### Route Analysis")
    route_files = ['routes.rou.xml', 'single_vehicle_routes.rou.xml']
    selected_route = st.sidebar.selectbox("Select Route File", route_files)
    
    # Run simulation button
    if st.sidebar.button("🚀 Run Simulation", type="primary"):
        success = dashboard.run_simulation_with_output(selected_config, duration)
        if success:
            st.rerun()
    
    # Main dashboard layout
    col1, col2, col3 = st.columns(3)
    
    # Route File Information
    st.markdown("## 📋 Route Configuration")
    route_path = f"../sumo_intersection/routes/{selected_route}"
    
    if os.path.exists(route_path):
        vehicles, vehicle_types = dashboard.parse_route_file(route_path)
        
        if vehicles:
            df_vehicles = pd.DataFrame(vehicles)
            
            with col1:
                st.metric("Total Vehicles", len(vehicles))
            
            with col2:
                unique_types = df_vehicles['type'].nunique() if 'type' in df_vehicles.columns else 0
                st.metric("Vehicle Types", unique_types)
            
            with col3:
                avg_depart = df_vehicles['depart'].mean() if 'depart' in df_vehicles.columns else 0
                st.metric("Avg Departure Time", f"{avg_depart:.1f}s")
            
            # Vehicle type distribution
            if 'type' in df_vehicles.columns:
                fig_pie = px.pie(df_vehicles, names='type', title="Vehicle Type Distribution")
                st.plotly_chart(fig_pie, use_container_width=True)
            
            # Route distribution
            if 'route' in df_vehicles.columns:
                route_counts = df_vehicles['route'].value_counts()
                fig_bar = px.bar(x=route_counts.index, y=route_counts.values, 
                               title="Traffic Distribution by Route")
                fig_bar.update_xaxes(title="Route")
                fig_bar.update_yaxes(title="Number of Vehicles")
                st.plotly_chart(fig_bar, use_container_width=True)
    
    # Simulation Results
    st.markdown("## 📊 Simulation Results")
    
    # Parse simulation outputs
    summary_df = dashboard.parse_summary_output()
    queue_df = dashboard.parse_queue_output()
    
    if not summary_df.empty:
        # Real-time metrics
        latest_data = summary_df.iloc[-1]
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Vehicles Running", int(latest_data['running']))
        with col2:
            st.metric("Vehicles Waiting", int(latest_data['waiting']))
        with col3:
            st.metric("Mean Waiting Time", f"{latest_data['meanWaitingTime']:.1f}s")
        with col4:
            st.metric("Mean Travel Time", f"{latest_data['meanTravelTime']:.1f}s")
        
        # Time series plots
        fig_timeseries = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Vehicle Count Over Time', 'Waiting Time Analysis', 
                          'Traffic Flow', 'Congestion Metrics'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Vehicle count over time
        fig_timeseries.add_trace(
            go.Scatter(x=summary_df['time'], y=summary_df['running'], 
                      name='Running', line=dict(color='green')), row=1, col=1
        )
        fig_timeseries.add_trace(
            go.Scatter(x=summary_df['time'], y=summary_df['waiting'], 
                      name='Waiting', line=dict(color='red')), row=1, col=1
        )
        
        # Waiting time
        fig_timeseries.add_trace(
            go.Scatter(x=summary_df['time'], y=summary_df['meanWaitingTime'], 
                      name='Mean Waiting Time', line=dict(color='orange')), row=1, col=2
        )
        
        # Traffic flow
        fig_timeseries.add_trace(
            go.Scatter(x=summary_df['time'], y=summary_df['inserted'], 
                      name='Inserted', line=dict(color='blue')), row=2, col=1
        )
        fig_timeseries.add_trace(
            go.Scatter(x=summary_df['time'], y=summary_df['ended'], 
                      name='Ended', line=dict(color='purple')), row=2, col=1
        )
        
        # Congestion (waiting vehicles)
        congestion_level = summary_df['waiting'] / (summary_df['running'] + 1) * 100
        fig_timeseries.add_trace(
            go.Scatter(x=summary_df['time'], y=congestion_level, 
                      name='Congestion %', line=dict(color='red')), row=2, col=2
        )
        
        fig_timeseries.update_layout(height=800, showlegend=True)
        st.plotly_chart(fig_timeseries, use_container_width=True)
        
    else:
        st.info("🔄 Run a simulation to see real-time traffic data and analytics")
    
    # Queue Analysis
    if not queue_df.empty:
        st.markdown("## 🚧 Queue Analysis")
        
        # Average queue length by edge
        avg_queue = queue_df.groupby('edge')['queueing_length'].mean().sort_values(ascending=False)
        
        fig_queue = px.bar(x=avg_queue.index, y=avg_queue.values, 
                          title="Average Queue Length by Road Segment")
        fig_queue.update_xaxes(title="Road Segment")
        fig_queue.update_yaxes(title="Average Queue Length (m)")
        st.plotly_chart(fig_queue, use_container_width=True)
    
    # Log Files Section
    st.markdown("## 📄 Simulation Logs")
    
    log_files = ['tripinfo.xml', 'summary.xml', 'statistics.xml', 'queue.xml']
    
    for log_file in log_files:
        file_path = f"{dashboard.output_dir}{log_file}"
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            
            with st.expander(f"📁 {log_file} ({file_size} bytes, modified: {mod_time})"):
                if st.button(f"Download {log_file}", key=f"download_{log_file}"):
                    with open(file_path, 'r') as f:
                        st.download_button(
                            label=f"💾 Download {log_file}",
                            data=f.read(),
                            file_name=log_file,
                            mime='application/xml'
                        )
                
                # Show file preview
                try:
                    with open(file_path, 'r') as f:
                        content = f.read()[:1000]  # First 1000 characters
                        st.code(content, language='xml')
                        if len(content) >= 1000:
                            st.text("... (file truncated)")
                except:
                    st.error("Could not read file content")

if __name__ == "__main__":
    main()