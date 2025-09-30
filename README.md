# 🚦 Advanced AI Traffic Management System

A comprehensive intelligent traffic simulation system built with SUMO, featuring real-time monitoring, smart adaptive control, and Deep Q-Network (DQN) reinforcement learning for optimal traffic signal management.

## 🌟 Project Overview

This project simulates realistic Indian traffic intersections using SUMO (Simulation of Urban Mobility) with advanced AI-powered traffic control systems. It includes multiple control modes from basic fixed timing to sophisticated deep reinforcement learning algorithms.

## 🚀 Key Features

### 🔴 **Real-Time Dashboard**
- **Live Traffic Monitoring**: Real-time vehicle tracking and metrics
- **Interactive Controls**: Start/stop simulation, step-by-step control
- **Speed Control**: Adjustable simulation speed (slow to maximum)
- **Live Charts**: Dynamic traffic flow visualization
- **Traffic Light Integration**: Real-time signal phase monitoring

### 🧠 **Smart Adaptive Control**
- **Real-time Vehicle Detection**: Monitors approaching vehicles within configurable distance
- **Dynamic Phase Calculation**: AI decides optimal signal timing based on traffic demand
- **Adaptive Control**: Changes phases based on waiting vehicles and traffic patterns
- **Smart Algorithms**: Considers vehicle count, waiting time, distance, and speed factors

### 🤖 **Deep Q-Network (DQN) AI Control**
- **Reinforcement Learning**: Neural network learns optimal signal timing patterns
- **Experience Replay**: Learns from historical traffic scenarios
- **Continuous Improvement**: Performance improves over time through training
- **Multi-scenario Training**: Handles rush hour, light traffic, and emergency situations

### 📊 **Analysis Dashboard**
- **Batch Simulation**: Run multiple scenarios automatically
- **Traffic Analytics**: Comprehensive traffic flow analysis
- **Export Results**: Download simulation data and reports
- **Performance Comparison**: Compare Fixed vs Smart vs DQN control methods

## 📁 Enhanced Project Structure

```
📦 SIH Traffic Management System
├── 🚀 main.py                           # Main launcher application
├── 📋 requirements.txt                  # Python dependencies
├── 📖 README.md                         # This comprehensive guide
│
├── 📁 dashboard/                        # Interactive dashboards
│   ├── 🔴 live_traffic_dashboard.py    # Real-time monitoring
│   ├── 📊 sumo_dashboard.py            # Analysis dashboard
│   └── 🧠 smart_traffic_dashboard.py   # Smart adaptive control
│
├── 📁 Ai_traffic_cycle/                 # AI/DQN Implementation
│   ├── 🧠 smart_traffic_controller.py  # Smart adaptive controller
│   ├── 🤖 traffic_dqn_environment.py   # DQN gym environment
│   ├── 🧮 dqn_agent.py                 # Deep Q-Network agent
│   ├── 🧪 test_environment.py          # Environment testing
│   └── 📊 dqn_training.py              # Training scripts
│
├── 📁 ai_management/                    # Advanced AI system
│   ├── 📁 controllers/                 # AI controllers
│   ├── 📁 models/                      # Trained models
│   ├── 📁 dashboard/                   # AI management interface
│   └── 📁 utils/                       # Utilities and helpers
│
├── 📁 data/                            # Traffic data
│   └── 📊 vehicles.csv                 # Vehicle configuration data
│
├── 📁 scripts/                         # Data generation utilities
│   ├── 🔄 generate_csv_to_sumo_sorted.py    # CSV to SUMO converter
│   ├── 🚗 generate_single_vehicle.py        # Single vehicle tester
│   └── 📁 create_directories.py             # Directory setup
│
└── 📁 sumo_intersection/               # SUMO simulation files
    ├── 📁 cfg/                         # Configuration files
    │   ├── 📊 csv_vehicles.sumocfg     # CSV-based simulation
    │   ├── 🔧 simulation.sumocfg       # Standard simulation
    │   └── 🧪 pyscript.sumocfg         # Test simulation
    │
    ├── 📁 net/                         # Network definition
    │   ├── 🏗️ network.net.xml         # Generated network
    │   ├── 📍 nodes.nod.xml            # Junction nodes
    │   ├── 🛣️ edges.edg.xml            # Road segments
    │   ├── 🔄 connections.con.xml      # Lane connections
    │   ├── 🚦 traffic_lights.tll.xml   # Signal timing
    │   └── ⚙️ network.netccfg          # Network config
    │
    ├── 📁 routes/                      # Traffic scenarios
    │   ├── 🚗 routes.rou.xml           # Standard traffic flows
    │   ├── 📊 csv_vehicles_sorted.rou.xml # CSV-based vehicles
    │   └── 🧪 single_vehicle_routes.rou.xml # Test scenario
    │
    └── 📁 output/                      # Simulation results
        └── 📄 (generated files)
```

## 🚀 Quick Start Guide

### Prerequisites
- **Python 3.8+**
- **SUMO** (Simulation of Urban Mobility) - [Download here](https://eclipse.org/sumo/)
- **Git** (for cloning)

### Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-username/SIH-traffic-management.git
   cd SIH-traffic-management
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch Main Application**
   ```bash
   streamlit run main.py
   ```

4. **Follow Setup Wizard**
   - System requirements check
   - Install missing packages
   - Generate simulation data
   - Choose your dashboard

## 📋 Requirements & Dependencies

````txt
# Core Dependencies
streamlit==1.28.0
pandas==2.0.3
plotly==5.17.0
numpy==1.24.3

# SUMO Integration  
traci
libsumo

# AI/ML Dependencies
torch>=1.9.0
gym>=0.21.0
tensorflow>=2.8.0
scikit-learn>=1.0.0

# Utilities
opencv-python
matplotlib
seaborn
````