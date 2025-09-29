# SUMO Indian Traffic Intersection Simulation

## Overview
This project simulates a realistic Indian traffic intersection using SUMO (Simulation of Urban Mobility) with multi-lane roads, mixed vehicle types, and Indian-style traffic signal timing. The simulation features a 4-way intersection with dedicated lanes for different turning movements and a fixed cycle traffic light system.

## Features
- **Multi-lane roads**: 3 lanes per direction (Right turn, Straight, Left turn)
- **Indian vehicle types**: Cars, motorcycles, autorickshaws, buses, and trucks
- **Realistic traffic behavior**: Mixed traffic with Indian driving patterns
- **Fixed cycle traffic lights**: 15 seconds per direction (N→E→S→W cycle)
- **Total cycle time**: 80 seconds with proper yellow and all-red phases

## Prerequisites
- **SUMO**: Download and install from [https://eclipse.org/sumo/](https://eclipse.org/sumo/)
- **Git**: For cloning the repository
- **Python** (optional): For advanced analysis and modifications

## Installation Steps

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/SIH-traffic-simulation.git
cd SIH-traffic-simulation
```

### 2. Verify SUMO Installation
```bash
# Check if SUMO is installed correctly
sumo --version
netconvert --version
```

### 3. Navigate to Project Directory
```bash
cd sumo_intersection
```

## Project Structure
```
sumo_intersection/
├── net/
│   ├── nodes.nod.xml          # Junction nodes definition
│   ├── edges.edg.xml          # Road edges with 3 lanes each
│   ├── connections.con.xml    # Lane connections for turning movements
│   ├── traffic_lights.tll.xml # Traffic light logic (15s per direction)
│   ├── network.netccfg        # Network generation configuration
│   └── network.net.xml        # Generated network file
├── routes/
│   └── routes.rou.xml         # Vehicle types and traffic flows
├── cfg/
│   └── simulation.sumocfg     # Simulation configuration
└── README.md
```

## Running the Simulation

### Step 1: Generate the Network (if needed)
```bash
cd net
netconvert -c network.netccfg
```

### Step 2: Run the Simulation
```bash
cd ../cfg
sumo-gui -c simulation.sumocfg
```

### Step 3: Alternative Command Line Mode
```bash
sumo -c simulation.sumocfg
```

## Traffic Light Cycle Details

The intersection follows a **fixed 4-phase cycle**:

| Phase | Direction | Duration | State Pattern |
|-------|-----------|----------|---------------|
| 1 | North (A→all) | 15s green + 3s yellow + 2s red | `GGGrrrrrrrrr` |
| 2 | East (D→all) | 15s green + 3s yellow + 2s red | `rrrGGGrrrrrr` |
| 3 | South (C→all) | 15s green + 3s yellow + 2s red | `rrrrrrGGGrrr` |
| 4 | West (B→all) | 15s green + 3s yellow + 2s red | `rrrrrrrrrGGG` |

**Total cycle time**: 80 seconds

## Vehicle Types & Characteristics

| Vehicle Type | Acceleration | Deceleration | Sigma | Max Speed | Proportion |
|--------------|--------------|--------------|-------|-----------|------------|
| Car | 2.5 m/s² | 4.5 m/s² | 0.8 | 15.0 m/s | ~25% |
| Motorcycle | 3.5 m/s² | 6.0 m/s² | 0.9 | 18.0 m/s | ~55% |
| Autorickshaw | 2.0 m/s² | 4.0 m/s² | 0.7 | 12.0 m/s | ~15% |
| Bus | 1.5 m/s² | 3.5 m/s² | 0.3 | 13.0 m/s | ~3% |
| Truck | 1.2 m/s² | 3.0 m/s² | 0.2 | 12.0 m/s | ~2% |

## Customization Options

### Modify Traffic Light Timing
Edit `net/traffic_lights.tll.xml`:
```xml
<!-- Change duration values for different timing -->
<phase duration="20" state="GGGrrrrrrrrr"/>  <!-- 20s instead of 15s -->
```

### Adjust Vehicle Flow Rates
Edit `routes/routes.rou.xml`:
```xml
<!-- Increase motorcycle flow -->
<flow id="bikes_ns" type="motorcycle" route="north_to_south" 
      begin="0" end="3600" vehsPerHour="1000"/>  <!-- Was 800 -->
```

### Add New Routes
```xml
<!-- Add diagonal movements -->
<route id="north_to_southeast" edges="A0 C1 D1"/>
```

## Analysis and Output

### Generate Traffic Statistics
```bash
sumo -c simulation.sumocfg --statistic-output statistics.xml
```

### Export Trajectory Data
```bash
sumo -c simulation.sumocfg --fcd-output trajectory.xml
```

### View in GUI with Traffic Lights
```bash
sumo-gui -c simulation.sumocfg --gui-settings-file gui.xml
```

## Troubleshooting

### Common Issues

1. **"Links mismatch" error**
   - Ensure traffic light state strings have exactly 12 characters
   - Check `traffic_lights.tll.xml` phase states

2. **"Node not found" error**
   - Verify all files are in correct directories
   - Regenerate network: `netconvert -c network.netccfg`

3. **No vehicles appearing**
   - Check route definitions in `routes.rou.xml`
   - Verify vehicle types are properly defined

4. **Traffic lights not working**
   - Ensure junction `J` is set as `type="traffic_light"` in `nodes.nod.xml`
   - Check traffic light ID matches junction ID

### File Dependencies
```
nodes.nod.xml → edges.edg.xml → connections.con.xml → traffic_lights.tll.xml → network.net.xml
```

## Advanced Modifications

### Add Pedestrians
```xml
<!-- In network.netccfg -->
<pedestrian>
    <walkingareas>true</walkingareas>
    <crossings.guess>true</crossings.guess>
</pedestrian>
```

### Create Adaptive Signals
Replace static logic with SUMO's adaptive traffic light control:
```bash
sumo -c simulation.sumocfg --tls.actuated.detector-length 100
```

### Add Traffic Detectors
```xml
<!-- In additional.add.xml -->
<e1Detector id="det_north" lane="A0_1" pos="50" freq="60" file="detector.xml"/>
```

## Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test the simulation
5. Submit a pull request

## Educational Objectives
This simulation helps students understand:
- Traffic flow dynamics
- Signal timing optimization
- Mixed traffic behavior
- Urban intersection design
- SUMO simulation platform

## References
- [SUMO Documentation](https://sumo.dlr.de/docs/)
- [Traffic Engineering Principles](https://www.fhwa.dot.gov/publications/)
- [Indian Road Design Standards](https://morth.nic.in/)

## License
MIT License - Feel free to use for educational purposes

## Contact
For questions or support, please open an issue on GitHub or contact the development team.

---

**Happy Simulating! 🚦🚗🏍️**