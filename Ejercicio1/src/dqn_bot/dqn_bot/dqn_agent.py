import numpy as np
import random
from collections import deque
from sklearn.neural_network import MLPRegressor
import copy
import pickle

class DQNAgent:
    def __init__(self, state_size, action_size):
        self.state_size = state_size
        self.action_size = action_size
        
        self.gamma = 0.99           
        self.epsilon = 1.0          
        self.epsilon_min = 0.05     
        
        # --- AJUSTE PARA 300 EPISODIOS ---
        self.epsilon_decay = 0.99995 
        
        self.learning_rate = 0.001
        self.batch_size = 64
        self.memory = deque(maxlen=20000) 

        self.model = MLPRegressor(hidden_layer_sizes=(128, 128), 
                                  activation='relu', 
                                  solver='adam', 
                                  learning_rate_init=self.learning_rate,
                                  warm_start=True, 
                                  max_iter=1) 

        dummy_input = np.zeros((1, state_size))
        dummy_target = np.zeros((1, action_size))
        self.model.fit(dummy_input, dummy_target)
        self.target_model = copy.deepcopy(self.model)

    def update_target_model(self):
        self.target_model = copy.deepcopy(self.model)

    def remember(self, state, action, reward, next_state, done):
        self.memory.append((state, action, reward, next_state, done))

    def act(self, state):
        if np.random.rand() <= self.epsilon:
            return random.randrange(self.action_size) 
        q_values = self.model.predict(state)
        return np.argmax(q_values[0]) 

    def replay(self):
        if len(self.memory) < self.batch_size: return
        minibatch = random.sample(self.memory, self.batch_size)
        states = np.array([i[0][0] for i in minibatch])
        next_states = np.array([i[3][0] for i in minibatch])
        q_current_batch = self.model.predict(states)
        q_next_batch = self.target_model.predict(next_states)
        X = []
        y = []
        for i, (state, action, reward, next_state, done) in enumerate(minibatch):
            target = q_current_batch[i] 
            if done: target[action] = reward
            else: target[action] = reward + self.gamma * np.amax(q_next_batch[i])
            X.append(state[0])
            y.append(target)
        self.model.partial_fit(np.array(X), np.array(y))
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def save(self, filename):
        with open(filename, 'wb') as f: pickle.dump(self.model, f)

    def load(self, filename):
        with open(filename, 'rb') as f: self.model = pickle.load(f)
        self.epsilon = 0.05
