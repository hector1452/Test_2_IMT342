import numpy as np

class StateProcessor:
    def __init__(self, lidar_size=24):
        self.lidar_size = lidar_size

    def process(self, scan_data, goal_distance, goal_angle):
        # 1. Limpiar datos LiDAR (infinitos o nans)
        raw_ranges = np.array(scan_data)
        raw_ranges[np.isinf(raw_ranges)] = 3.5 # Rango máximo del sensor
        raw_ranges[np.isnan(raw_ranges)] = 3.5

        # 2. Reducir 360 puntos a 'lidar_size' sectores (tomando el mínimo por sector)
        step = len(raw_ranges) // self.lidar_size
        lidar_reduced = [np.min(raw_ranges[i:i+step]) for i in range(0, len(raw_ranges), step)]
        
        # 3. Normalizar (valores entre 0 y 1)
        lidar_norm = np.array(lidar_reduced) / 3.5
        
        # 4. Estado final: [LiDAR (24), DistanciaGoal (1), AnguloGoal (1)]
        state = np.concatenate((lidar_norm, [goal_distance, goal_angle]))
        return state.reshape(1, -1) # Formato para sklearn