import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import traci
import time
import sys
import os

# Add the smart controller
sys.path.append(os.path.dirname(__file__))
from smart_traffic_controller import SmartTrafficController

st.set_page_config(
    page_title="🧠 Smart Dynamic Traffic Control",
    page_icon="🧠",
    layout="wide"
)

class SmartTrafficDashboard:
    def __init__(self):
        self.base_dir = "C:/PC/Projects/SIH/sumo_intersection"
        self.cfg_dir = f"{self.base_dir}/cfg"
        
        # Initialize smart controller
        self.smart_controller = SmartTrafficController()
        
        # Session state
        if 'smart_session' not in st.session_state:
            st.session_state.smart_session = {
                'simulation_active': False,
                'smart_control_active': False,
                'phase_changes': [],
                'vehicle_detections': [],
                'demand_history': [],
                'step_count': 0
            }
    
    def start_simulation(self, config_file):
        """Start SUMO with smart control"""
        try:
            config_path = f"{self.cfg_dir}/{config_file}"
            traci.start(['sumo-gui', '-c', config_path, '--start'])
            
            st.session_state.smart_session['simulation_active'] = True
            st.success("✅ SUMO simulation started with smart control!")
            return True
            
        except Exception as e:
            st.error(f"❌ Error starting simulation: {e}")
            return False
    
    def execute_smart_control_step(self):
        """Execute one smart control cycle"""
        try:
            # Update smart controller
            result = self.smart_controller.update()
            
            # Log phase changes
            if result['action'] == 'phase_changed':
                st.session_state.smart_session['phase_changes'].append(result['change_info'])
            
            # Log current status for history
            status = self.smart_controller.get_status()
            
            detection_data = {
                'time': traci.simulation.getTime(),
                'step': st.session_state.smart_session['step_count'],
                **status
            }
            
            st.session_state.smart_session['vehicle_detections'].append(detection_data)
            st.session_state.smart_session['demand_history'].append({
                'time': traci.simulation.getTime(),
                **status['phase_demands']
            })
            
            # Keep only recent history
            max_history = 100
            for key in ['vehicle_detections', 'demand_history']:
                if len(st.session_state.smart_session[key]) > max_history:
                    st.session_state.smart_session[key] = st.session_state.smart_session[key][-max_history:]
            
            st.session_state.smart_session['step_count'] += 1
            
            # Advance simulation
            traci.simulationStep()
            
            return result, status
            
        except Exception as e:
            st.sidebar.error(f"Smart control error: {e}")
            return None, None

    def check_connection(self):
        try:
            traci.simulation.getTime()
            return True
        except:
            return False

    def get_traffic_light_ids(self):
        try:
            tl_ids = traci.trafficlight.getIDList()
            if tl_ids:
                self.intersection_id = tl_ids[0]
            return self.intersection_id
        except:
            return None

def main():
    st.title("🧠 Smart Dynamic Traffic Signal Control")
    st.markdown("**Real-time Vehicle Detection & Adaptive Phase Management**")
    st.markdown("---")
    
    dashboard = SmartTrafficDashboard()
    
    # Sidebar Controls
    st.sidebar.title("🎛️ Smart Control Center")
    
    # Configuration
    config_files = ['csv_vehicles.sumocfg', 'simulation.sumocfg']
    selected_config = st.sidebar.selectbox("Configuration", config_files)
    
    # Control buttons
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        if st.button("🧠 Start Smart Control", type="primary"):
            if dashboard.start_simulation(selected_config):
                st.session_state.smart_session['smart_control_active'] = True
                st.rerun()
    
    with col2:
        if st.button("🛑 Stop"):
            try:
                traci.close()
                st.session_state.smart_session['simulation_active'] = False
                st.session_state.smart_session['smart_control_active'] = False
                st.success("Stopped!")
            except:
                pass
            st.rerun()
    
    # Smart Control Settings
    if st.session_state.smart_session['simulation_active']:
        st.sidebar.markdown("### ⚙️ Smart Settings")
        
        # Detection distance slider
        detection_distance = st.sidebar.slider(
            "Detection Distance (m)", 
            20, 100, 
            dashboard.smart_controller.detection_distance
        )
        dashboard.smart_controller.detection_distance = detection_distance
        
        # Phase timing controls
        min_phase_time = st.sidebar.slider(
            "Min Phase Time (s)", 
            5, 30, 
            dashboard.smart_controller.min_phase_time
        )
        dashboard.smart_controller.min_phase_time = min_phase_time
        
        max_phase_time = st.sidebar.slider(
            "Max Phase Time (s)", 
            30, 120, 
            dashboard.smart_controller.max_phase_time
        )
        dashboard.smart_controller.max_phase_time = max_phase_time
        
        # Manual phase override
        st.sidebar.markdown("### 🚨 Manual Override")
        manual_phase = st.sidebar.selectbox(
            "Force Phase", 
            options=list(dashboard.smart_controller.phases.keys()),
            format_func=lambda x: dashboard.smart_controller.phases[x]['name']
        )
        
        if st.sidebar.button("🚨 Override Phase"):
            success, info = dashboard.smart_controller.change_phase(manual_phase)
            if success:
                st.sidebar.success(f"Phase changed to {dashboard.smart_controller.phases[manual_phase]['name']}")
    
    # Status
    sim_status = "🟢 ACTIVE" if st.session_state.smart_session['simulation_active'] else "🔴 STOPPED"
    smart_status = "🧠 SMART CONTROL" if st.session_state.smart_session['smart_control_active'] else "⏸️ MANUAL"
    
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Simulation:** {sim_status}")
    st.sidebar.markdown(f"**Control Mode:** {smart_status}")
    
    # Main Dashboard
    if st.session_state.smart_session['simulation_active']:
        
        # Execute smart control
        if st.session_state.smart_session['smart_control_active']:
            result, status = dashboard.execute_smart_control_step()
            
            if status:
                # Real-time Status Display
                st.markdown("## 🚦 Current Traffic Signal Status")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    current_phase_name = status['current_phase_name']
                    st.metric("🚦 Active Phase", current_phase_name)
                
                with col2:
                    st.metric("⏱️ Phase Duration", f"{status['phase_duration']:.1f}s")
                
                with col3:
                    total_waiting = sum(status['waiting_vehicles'].values())
                    st.metric("⏳ Total Waiting", total_waiting)
                
                with col4:
                    max_demand = max(status['phase_demands'].values()) if status['phase_demands'] else 0
                    st.metric("📊 Peak Demand", f"{max_demand:.1f}")
                
                # Vehicle Detection Display
                st.markdown("## 🚗 Real-Time Vehicle Detection")
                
                detection_cols = st.columns(4)
                phase_names = ["North", "East", "South", "West"]
                
                for i, (phase_id, phase_info) in enumerate(dashboard.smart_controller.phases.items()):
                    with detection_cols[i]:
                        approaching = len(status['approaching_vehicles'].get(phase_id, []))
                        waiting = status['waiting_vehicles'].get(phase_id, 0)
                        demand = status['phase_demands'].get(phase_id, 0)
                        
                        # Color code based on current phase
                        if phase_id == status['current_phase']:
                            st.success(f"**🟢 {phase_names[i]} (ACTIVE)**")
                        else:
                            st.info(f"**🔴 {phase_names[i]}**")
                        
                        st.metric("🚗 Approaching", approaching)
                        st.metric("⏳ Waiting", waiting)
                        st.metric("📊 Demand", f"{demand:.1f}")
                
                # Phase Demand Chart
                if st.session_state.smart_session['demand_history']:
                    st.markdown("## 📈 Phase Demand Trends")
                    
                    demand_df = pd.DataFrame(st.session_state.smart_session['demand_history'][-50:])
                    
                    if not demand_df.empty and len(demand_df.columns) > 1:
                        fig = go.Figure()
                        
                        colors = ['red', 'blue', 'green', 'orange']
                        for i, phase_name in enumerate(phase_names):
                            if i in demand_df.columns:
                                fig.add_trace(go.Scatter(
                                    x=demand_df['time'],
                                    y=demand_df[i],
                                    name=f"{phase_name} Demand",
                                    line=dict(color=colors[i], width=2)
                                ))
                        
                        fig.update_layout(
                            title="Real-Time Phase Demand Analysis",
                            xaxis_title="Simulation Time (s)",
                            yaxis_title="Demand Score",
                            height=400
                        )
                        st.plotly_chart(fig, use_container_width=True)
                
                # Recent Phase Changes
                if st.session_state.smart_session['phase_changes']:
                    st.markdown("## 🔄 Recent Phase Changes")
                    
                    recent_changes = st.session_state.smart_session['phase_changes'][-10:]
                    
                    if recent_changes:
                        changes_data = []
                        for change in recent_changes:
                            changes_data.append({
                                'Time': f"{change['time']:.1f}s",
                                'From': change['from_name'], 
                                'To': change['to_name'],
                                'Reason': f"Demand: {change['demands'].get(change['to_phase'], 0):.1f}"
                            })
                        
                        changes_df = pd.DataFrame(changes_data)
                        st.dataframe(changes_df, use_container_width=True, hide_index=True)
                
                # Vehicle Detection Details
                with st.expander("🔍 Detailed Vehicle Detection", expanded=False):
                    for phase_id, vehicles in status['approaching_vehicles'].items():
                        if vehicles:
                            phase_name = dashboard.smart_controller.phases[phase_id]['name']
                            st.markdown(f"### {phase_name} Direction")
                            
                            vehicle_data = []
                            for v in vehicles:
                                vehicle_data.append({
                                    'Vehicle ID': v['id'],
                                    'Distance (m)': f"{v['distance']:.1f}",
                                    'Speed (m/s)': f"{v['speed']:.1f}",
                                    'Waiting Time (s)': f"{v['waiting_time']:.1f}",
                                    'Lane': v['lane']
                                })
                            
                            if vehicle_data:
                                vehicle_df = pd.DataFrame(vehicle_data)
                                st.dataframe(vehicle_df, use_container_width=True, hide_index=True)
        
        # Auto-refresh
        time.sleep(0.5)
        st.rerun()
    
    else:
        # Welcome Screen
        st.markdown("## 🧠 Smart Dynamic Traffic Control System")
        
        st.info("""
        **Welcome to the Smart Traffic Signal Control System**
        
        This system uses real-time vehicle detection and demand-based algorithms to optimize traffic flow.
        
        ### 🚀 Key Features:
        - **Real-time Vehicle Detection**: Monitors approaching vehicles within configurable distance
        - **Dynamic Phase Calculation**: Calculates optimal signal timing based on traffic demand
        - **Adaptive Control**: Changes phases based on waiting vehicles and traffic patterns
        - **Smart Algorithms**: Considers vehicle count, waiting time, distance, and speed factors
        """)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Detection Parameters")
            st.markdown("""
            - **Detection Distance**: 50m from intersection
            - **Minimum Phase Time**: 10 seconds
            - **Maximum Phase Time**: 60 seconds
            - **Decision Frequency**: Every simulation step
            """)
        
        with col2:
            st.markdown("### 🧮 Calculation Factors")
            st.markdown("""
            - **Vehicle Count**: Base demand calculation
            - **Waiting Vehicles**: Heavy penalty multiplier
            - **Waiting Time**: Cumulative delay consideration
            - **Vehicle Distance**: Priority for closer vehicles
            - **Vehicle Speed**: Priority for slower/stopped vehicles
            """)

if __name__ == "__main__":
    main()