import rclpy
from rclpy.node import Node
from dqn_bot.environment import EnvWrapper
from dqn_bot.dqn_agent import DQNAgent
from dqn_bot.state_processor import StateProcessor
import numpy as np

def main():
    rclpy.init()
    print("--- INICIANDO MODO PRUEBA (SOLO EXPLOTACIÓN) ---")
    env = EnvWrapper()
    
    # Configuración IGUAL a la del entrenamiento
    state_size = 26
    action_size = 7  # <--- IMPORTANTE: Debe coincidir con el entrenamiento
    
    agent = DQNAgent(state_size, action_size)
    processor = StateProcessor(lidar_size=24)
    
    # Cargar cerebro entrenado
    try:
        print("Cargando modelo...")
        agent.load('trained_model_final.pkl')
        print("¡Modelo cargado con éxito!")
    except Exception as e:
        print(f"Error cargando modelo: {e}")
        print("Asegúrate de estar en la carpeta correcta y que el archivo exista.")
        return

    # Forzar epsilon a 0 para que NO tome decisiones aleatorias
    agent.epsilon = 0.0 

    TOTAL_TESTS = 10
    success_count = 0
    
    for e in range(TOTAL_TESTS):
        print(f"\n--- Test {e+1} ---")
        raw_lidar, dist, angle = env.reset()
        
        # Espera de seguridad del sensor
        while raw_lidar is None:
            rclpy.spin_once(env, timeout_sec=0.1)
            raw_lidar = env.lidar_data

        state = processor.process(raw_lidar, dist, angle)
        done = False
        steps = 0
        
        while not done and steps < 500:
            # El agente decide la mejor acción basada en lo aprendido
            action = agent.act(state)
            
            # Ejecutar
            next_raw_lidar, next_dist, next_angle, reward, done, success = env.step(action)
            
            if next_raw_lidar is None:
                rclpy.spin_once(env, timeout_sec=0.1)
                next_raw_lidar = env.lidar_data
                if next_raw_lidar is None: next_raw_lidar = [3.5]*360

            state = processor.process(next_raw_lidar, next_dist, next_angle)
            steps += 1
            
            if success:
                print("¡OBJETIVO ALCANZADO!")
                success_count += 1
                
        if not success:
            print("Tiempo agotado o choque.")

    print(f"\nRESULTADOS FINALES:")
    print(f"Éxitos: {success_count}/{TOTAL_TESTS}")
    print(f"Tasa de éxito: {(success_count/TOTAL_TESTS)*100}%")

    env.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
