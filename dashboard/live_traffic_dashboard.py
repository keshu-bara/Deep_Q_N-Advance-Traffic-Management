import streamlit as st
import pandas as pd
import plotly.express as px
import xml.etree.ElementTree as ET
import os
import time
from datetime import datetime
import traci
import threading

# Install traci: pip install traci

st.set_page_config(
    page_title="🚦 REAL-TIME SUMO Dashboard",
    page_icon="🚦",
    layout="wide"
)

class RealTimeSUMODashboard:
    def __init__(self):
        self.base_dir = "C:/PC/Projects/SIH/sumo_intersection"
        self.cfg_dir = os.path.join(self.base_dir, "cfg")
        
        if 'live_data' not in st.session_state:
            st.session_state.live_data = {
                'traci_df': pd.DataFrame(),
                'traci_active': False,
                'auto_step': False
            }
    
    def start_traci_simulation(self, config_file):
        """Start real-time SUMO with TraCI"""
        try:
            config_path = os.path.join(self.cfg_dir, config_file)
            
            # Start SUMO with TraCI
            traci.start(['sumo-gui', '-c', config_path])
            
            st.session_state.live_data['traci_active'] = True
            st.success("✅ Real-time SUMO started!")
            return True
            
        except Exception as e:
            st.error(f"❌ TraCI error: {e}")
            return False
    
    def get_real_time_data(self):
        """Get live data from running simulation"""
        if not st.session_state.live_data['traci_active']:
            return pd.DataFrame()
        
        try:
            current_time = traci.simulation.getTime()
            
            # Vehicle counts
            vehicle_ids = traci.vehicle.getIDList()
            departed = traci.simulation.getDepartedNumber()
            arrived = traci.simulation.getArrivedNumber()
            
            # Calculate waiting vehicles
            waiting_count = 0
            total_wait_time = 0
            
            for vid in vehicle_ids:
                try:
                    wait_time = traci.vehicle.getWaitingTime(vid)
                    if wait_time > 1:  # Waiting more than 1 second
                        waiting_count += 1
                        total_wait_time += wait_time
                except:
                    continue
            
            avg_wait = total_wait_time / max(len(vehicle_ids), 1)
            
            # Create data point
            data = {
                'time': current_time,
                'running': len(vehicle_ids),
                'waiting': waiting_count,
                'departed': departed,
                'arrived': arrived,
                'meanWaitingTime': avg_wait
            }
            
            # Add to session state
            if st.session_state.live_data['traci_df'].empty:
                st.session_state.live_data['traci_df'] = pd.DataFrame([data])
            else:
                new_df = pd.concat([
                    st.session_state.live_data['traci_df'],
                    pd.DataFrame([data])
                ], ignore_index=True)
                
                # Keep last 50 points
                st.session_state.live_data['traci_df'] = new_df.tail(50)
            
            return st.session_state.live_data['traci_df']
            
        except Exception as e:
            st.sidebar.error(f"Data error: {e}")
            return st.session_state.live_data['traci_df']
    
    def step_simulation(self):
        """Advance simulation by one step"""
        try:
            if st.session_state.live_data['traci_active']:
                traci.simulationStep()
                return True
        except:
            return False
    
    def stop_simulation(self):
        """Stop TraCI simulation"""
        try:
            if st.session_state.live_data['traci_active']:
                traci.close()
                st.session_state.live_data['traci_active'] = False
                st.success("🛑 Simulation stopped")
        except:
            pass

def main():
    st.title("🚦 REAL-TIME SUMO Traffic Dashboard")
    st.markdown("---")
    
    dashboard = RealTimeSUMODashboard()
    
    # Sidebar Controls
    st.sidebar.title("🎛️ Real-Time Control")
    
    config_files = ['csv_vehicles.sumocfg', 'simulation.sumocfg']
    selected_config = st.sidebar.selectbox("Config File", config_files)
    
    # Control buttons
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        if st.button("🚀 Start Real-Time"):
            dashboard.start_traci_simulation(selected_config)
            st.rerun()
    
    with col2:
        if st.button("🛑 Stop"):
            dashboard.stop_simulation()
            st.rerun()
    
    # Manual step control
    if st.session_state.live_data['traci_active']:
        if st.sidebar.button("➡️ Step Forward"):
            dashboard.step_simulation()
            st.rerun()
        
        auto_step = st.sidebar.checkbox("🔄 Auto Step", value=False)
        if auto_step:
            step_speed = st.sidebar.slider("Speed (steps/sec)", 0.1, 5.0, 1.0)
    
    # Status
    status = "🟢 LIVE" if st.session_state.live_data['traci_active'] else "🔴 Stopped"
    st.sidebar.markdown(f"**Status:** {status}")
    
    # Add this after your existing sidebar controls
    if st.session_state.live_data['traci_active']:
        st.sidebar.markdown("### ⚡ Speed Control")
        
        # Speed slider
        speed_mode = st.sidebar.selectbox(
            "Speed Mode",
            ["Slow (Good for viewing)", "Normal", "Fast", "Very Fast", "Maximum Speed"]
        )
        
        # Set speed based on selection
        if speed_mode == "Slow (Good for viewing)":
            delay = 200
            step_length = 1.0
        elif speed_mode == "Normal":
            delay = 100
            step_length = 0.5
        elif speed_mode == "Fast":
            delay = 50
            step_length = 0.1
        elif speed_mode == "Very Fast":
            delay = 10
            step_length = 0.1
        else:  # Maximum Speed
            delay = 0
            step_length = 0.1
        
        # Apply speed settings
        if st.sidebar.button("🚀 Apply Speed"):
            try:
                traci.gui.setDelay(traci.gui.DEFAULT_VIEW, delay)
                st.sidebar.success(f"✅ Speed set to {speed_mode}")
            except:
                st.sidebar.warning("⚠️ Speed change may require restart")
    
    # Main dashboard
    if st.session_state.live_data['traci_active']:
        # Get current data
        df = dashboard.get_real_time_data()
        
        if not df.empty:
            latest = df.iloc[-1]
            
            # Real-time metrics
            st.markdown("## 📊 LIVE Traffic Metrics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("🚗 Running Now", int(latest['running']))
            with col2:
                st.metric("⏳ Waiting Now", int(latest['waiting']))
            with col3:
                total_vehicles = latest['running'] + latest['waiting']
                congestion = (latest['waiting'] / max(total_vehicles, 1)) * 100
                st.metric("🚨 Live Congestion", f"{congestion:.1f}%")
            with col4:
                st.metric("⏱️ Avg Wait Time", f"{latest['meanWaitingTime']:.1f}s")
            
            # Live charts
            st.markdown("## 📈 LIVE Traffic Flow")
            chart_data = df.set_index('time')[['running', 'waiting']]
            st.line_chart(chart_data)
            
            # Current simulation time
            st.markdown(f"**🕒 Simulation Time:** {latest['time']:.1f} seconds")
            
            # Auto-step functionality
            if auto_step and st.session_state.live_data['traci_active']:
                dashboard.step_simulation()
                time.sleep(1.0 / step_speed)  # Control speed
                st.rerun()
        
        else:
            st.info("⏳ Starting real-time data collection...")
    
    else:
        st.markdown("## 🔄 Ready for Real-Time Simulation")
        st.info("Click 'Start Real-Time' to begin live traffic monitoring")
        
        # Placeholder metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🚗 Running Now", "0")
        with col2:
            st.metric("⏳ Waiting Now", "0")
        with col3:
            st.metric("🚨 Live Congestion", "0%")
        with col4:
            st.metric("⏱️ Avg Wait Time", "0s")

if __name__ == "__main__":
    main()