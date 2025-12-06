import rclpy
from rclpy.node import Node
from dqn_bot.environment import EnvWrapper
from dqn_bot.dqn_agent import DQNAgent
from dqn_bot.state_processor import StateProcessor
import time
import numpy as np
import warnings
from sklearn.exceptions import ConvergenceWarning
warnings.filterwarnings("ignore", category=ConvergenceWarning)

def main():
    rclpy.init()
    print("--- Entorno DQN TURBO (7 Acciones) ---")
    env = EnvWrapper()

    state_size = 26            
    action_size = 7  
    agent = DQNAgent(state_size, action_size)
    processor = StateProcessor(lidar_size=24)

    # --- CONFIGURACIÓN DE EPISODIOS ---
    EPISODES = 300
    max_steps = 400 
    target_update_counter = 0

    print("--- Iniciando entrenamiento Rápido ---")

    for e in range(EPISODES):
        raw_lidar, dist, angle = env.reset()
        retry = 0
        while raw_lidar is None:
            rclpy.spin_once(env, timeout_sec=0.1)
            raw_lidar = env.lidar_data
            retry += 1
            if retry > 20: 
                raw_lidar = [3.5]*360
                break
        
        if raw_lidar is None: continue
        success = False 
        total_reward = 0
        steps = 0
        done = False
        
        state = processor.process(raw_lidar, dist, angle)
        episode_start_time = time.time()
        print(f"\n[EPISODIO {e+1}] Meta a: {dist:.2f}m")

        while not done and steps < max_steps:
            if time.time() - episode_start_time > 120.0:
                print(f"   [TIMEOUT] Tiempo agotado.")
                break
            try:
                action = agent.act(state)
                step_result = env.step(action)
                
                if not isinstance(step_result, tuple) or len(step_result) != 6:
                    print(f"[ERROR CRÍTICO] env.step falló")
                    break
                
                next_raw_lidar, next_dist, next_angle, reward, done, succ = step_result
                success = succ

                if next_raw_lidar is None:
                    rclpy.spin_once(env, timeout_sec=0.05)
                    next_raw_lidar = env.lidar_data
                    if next_raw_lidar is None: next_raw_lidar = [3.5] * 360

                next_state = processor.process(next_raw_lidar, next_dist, next_angle)
                agent.remember(state, action, reward, next_state, done)
                agent.replay()
                state = next_state
                total_reward += reward
                steps += 1
                target_update_counter += 1
                if target_update_counter >= 200:
                    agent.update_target_model()
                    target_update_counter = 0
                
                # Reporte cada 50 pasos
                if steps % 50 == 0:
                    print(f"   > Paso {steps} | Dist: {next_dist:.2f}m")

            except Exception as ex:
                print(f"[ERROR] {ex}")
                break

        status = "EXITO 🌟" if success else "FALLO"
        if not done and not success: status = "TIMEOUT"
        print(f"FIN Ep {e+1} | {status} | Reward: {total_reward:.1f} | Pasos: {steps} | Eps: {agent.epsilon:.2f}")

        if (e + 1) % 50 == 0: agent.save(f"trained_model_{e+1}.pkl")

    agent.save("trained_model_final.pkl")
    env.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
