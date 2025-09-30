import traci
import numpy as np
from collections import defaultdict, deque
import time

class SmartTrafficController:
    def __init__(self, intersection_id="J"):
        self.intersection_id = intersection_id
        self.detection_distance = 50  # meters from intersection
        self.min_phase_time = 10      # minimum green time
        self.max_phase_time = 60      # maximum green time
        
        # Traffic light phases
        self.phases = {
            0: {"name": "North", "state": "GGGrrrrrrrrr", "edges": ["A0"]},
            1: {"name": "East", "state": "rrrGGGrrrrrr", "edges": ["D0"]}, 
            2: {"name": "South", "state": "rrrrrrGGGrrr", "edges": ["C0"]},
            3: {"name": "West", "state": "rrrrrrrrrGGG", "edges": ["B0"]}
        }
        
        # Current state
        self.current_phase = 0
        self.phase_start_time = 0
        self.phase_duration = 0
        
        # Vehicle detection data
        self.approaching_vehicles = defaultdict(list)
        self.waiting_vehicles = defaultdict(int)
        self.vehicle_history = deque(maxlen=1000)
        
        # Decision metrics
        self.phase_demands = defaultdict(float)
        self.last_decision_time = 0
        
    def detect_approaching_vehicles(self):
        """Detect vehicles approaching the intersection from all directions"""
        current_time = traci.simulation.getTime()
        
        # Clear previous detection
        self.approaching_vehicles.clear()
        self.waiting_vehicles.clear()
        
        # Check each incoming edge
        for phase_id, phase_info in self.phases.items():
            for edge in phase_info["edges"]:
                try:
                    # Get vehicles on this edge
                    vehicle_ids = traci.edge.getLastStepVehicleIDs(edge)
                    
                    approaching = []
                    waiting = 0
                    
                    for vid in vehicle_ids:
                        try:
                            # Get vehicle position and speed
                            position = traci.vehicle.getLanePosition(vid)
                            speed = traci.vehicle.getSpeed(vid)
                            lane_length = traci.lane.getLength(f"{edge}_0")
                            
                            # Distance from intersection
                            distance_to_intersection = lane_length - position
                            
                            # Check if vehicle is approaching (within detection distance)
                            if distance_to_intersection <= self.detection_distance:
                                vehicle_data = {
                                    'id': vid,
                                    'distance': distance_to_intersection,
                                    'speed': speed,
                                    'lane': traci.vehicle.getLaneID(vid),
                                    'waiting_time': traci.vehicle.getWaitingTime(vid),
                                    'arrival_time': current_time
                                }
                                approaching.append(vehicle_data)
                                
                                # Count waiting vehicles (speed < 0.5 m/s)
                                if speed < 0.5:
                                    waiting += 1
                        
                        except traci.TraCIException:
                            continue
                    
                    self.approaching_vehicles[phase_id] = approaching
                    self.waiting_vehicles[phase_id] = waiting
                    
                except traci.TraCIException:
                    continue
        
        return self.approaching_vehicles, self.waiting_vehicles
    
    def calculate_phase_demand(self):
        """Calculate demand for each phase based on approaching vehicles"""
        current_time = traci.simulation.getTime()
        
        for phase_id in self.phases.keys():
            vehicles = self.approaching_vehicles.get(phase_id, [])
            waiting = self.waiting_vehicles.get(phase_id, 0)
            
            if not vehicles:
                self.phase_demands[phase_id] = 0
                continue
            
            # Base demand calculation
            vehicle_count = len(vehicles)
            waiting_penalty = waiting * 2  # Heavy penalty for waiting vehicles
            
            # Priority based on waiting time
            total_waiting_time = sum(v['waiting_time'] for v in vehicles)
            avg_waiting_time = total_waiting_time / max(vehicle_count, 1)
            
            # Distance factor (closer vehicles have higher priority)
            avg_distance = sum(v['distance'] for v in vehicles) / vehicle_count
            distance_factor = max(0, (self.detection_distance - avg_distance) / self.detection_distance)
            
            # Speed factor (slower vehicles need more help)
            avg_speed = sum(max(v['speed'], 0.1) for v in vehicles) / vehicle_count
            speed_factor = 1.0 / avg_speed  # Inverse relationship
            
            # Calculate final demand
            demand = (
                vehicle_count * 10 +           # Base vehicle count
                waiting_penalty +             # Penalty for waiting vehicles
                avg_waiting_time * 0.5 +      # Waiting time factor
                distance_factor * 20 +        # Distance priority
                speed_factor * 5              # Speed factor
            )
            
            self.phase_demands[phase_id] = demand
        
        return self.phase_demands
    
    def should_change_phase(self):
        """Determine if phase should be changed based on current conditions"""
        current_time = traci.simulation.getTime()
        
        # Check minimum phase time
        if self.phase_duration < self.min_phase_time:
            return False, "Minimum time not reached"
        
        # Check maximum phase time
        if self.phase_duration >= self.max_phase_time:
            return True, "Maximum time reached"
        
        # Get current phase demand
        current_demand = self.phase_demands.get(self.current_phase, 0)
        
        # Get highest demand from other phases
        other_demands = {
            pid: demand for pid, demand in self.phase_demands.items() 
            if pid != self.current_phase
        }
        
        if not other_demands:
            return False, "No other phase demands"
        
        max_other_phase = max(other_demands.keys(), key=lambda x: other_demands[x])
        max_other_demand = other_demands[max_other_phase]
        
        # Decision thresholds
        demand_threshold = 1.5  # Other phase must have 1.5x more demand
        waiting_threshold = 3   # If other phase has 3+ waiting vehicles
        
        # Check if we should switch
        should_switch = (
            max_other_demand > current_demand * demand_threshold or
            self.waiting_vehicles.get(max_other_phase, 0) >= waiting_threshold
        )
        
        if should_switch:
            reason = f"Switch to {self.phases[max_other_phase]['name']}: demand={max_other_demand:.1f}, waiting={self.waiting_vehicles.get(max_other_phase, 0)}"
            return True, reason
        
        return False, f"Stay in {self.phases[self.current_phase]['name']}: current_demand={current_demand:.1f}"
    
    def change_phase(self, new_phase):
        """Change to new traffic light phase"""
        try:
            if new_phase != self.current_phase:
                # Set new phase
                traci.trafficlight.setRedYellowGreenState(
                    self.intersection_id, 
                    self.phases[new_phase]["state"]
                )
                
                # Update state
                old_phase = self.current_phase
                self.current_phase = new_phase
                self.phase_start_time = traci.simulation.getTime()
                self.phase_duration = 0
                
                # Log the change
                change_info = {
                    'time': self.phase_start_time,
                    'from_phase': old_phase,
                    'to_phase': new_phase,
                    'from_name': self.phases[old_phase]['name'],
                    'to_name': self.phases[new_phase]['name'],
                    'demands': dict(self.phase_demands),
                    'waiting': dict(self.waiting_vehicles)
                }
                
                return True, change_info
        
        except traci.TraCIException as e:
            return False, f"Error changing phase: {e}"
    
    def get_next_optimal_phase(self):
        """Get the next optimal phase based on current demands"""
        if not self.phase_demands:
            return (self.current_phase + 1) % len(self.phases)
        
        # Find phase with highest demand (excluding current)
        other_phases = {
            pid: demand for pid, demand in self.phase_demands.items() 
            if pid != self.current_phase
        }
        
        if not other_phases:
            return (self.current_phase + 1) % len(self.phases)
        
        optimal_phase = max(other_phases.keys(), key=lambda x: other_phases[x])
        return optimal_phase
    
    def update(self):
        """Main update function to be called every simulation step"""
        current_time = traci.simulation.getTime()
        
        # Update phase duration
        if self.phase_start_time == 0:
            self.phase_start_time = current_time
        
        self.phase_duration = current_time - self.phase_start_time
        
        # Detect approaching vehicles
        self.detect_approaching_vehicles()
        
        # Calculate phase demands
        self.calculate_phase_demand()
        
        # Check if phase should change
        should_change, reason = self.should_change_phase()
        
        if should_change:
            optimal_phase = self.get_next_optimal_phase()
            success, change_info = self.change_phase(optimal_phase)
            
            if success:
                return {
                    'action': 'phase_changed',
                    'change_info': change_info,
                    'reason': reason
                }
        
        return {
            'action': 'phase_maintained',
            'current_phase': self.current_phase,
            'phase_duration': self.phase_duration,
            'demands': dict(self.phase_demands),
            'waiting': dict(self.waiting_vehicles),
            'reason': reason
        }
    
    def get_status(self):
        """Get current controller status"""
        return {
            'current_phase': self.current_phase,
            'current_phase_name': self.phases[self.current_phase]['name'],
            'phase_duration': self.phase_duration,
            'approaching_vehicles': dict(self.approaching_vehicles),
            'waiting_vehicles': dict(self.waiting_vehicles),
            'phase_demands': dict(self.phase_demands),
            'detection_distance': self.detection_distance
        }