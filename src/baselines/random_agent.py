"""
Random Feasible Baseline (Section V-B)
=======================================
Samples random actions filtered by the state-dependent feasibility mask
and executed under the same physical simulator and safety executor.
Requires no neural network training.
"""

import os
import json
import numpy as np


class RandomFeasibleAgent:
    """Random Feasible policy obeying action masks and physical executor."""

    METHOD = "Random_Feasible"

    def __init__(self, obs_dim, state_dim, action_dim, n_agents, device="cpu"):
        self.obs_dim = obs_dim
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.n_agents = n_agents
        self.device = device
        self.total_updates = 0

    def get_actions(self, obs_all, state, action_mask=None, num_active=None, **kwargs):
        n_active = num_active or self.n_agents
        actions = np.random.uniform(-1.0, 1.0, size=(self.n_agents, self.action_dim)).astype(np.float32)
        if action_mask is not None:
            actions[:n_active] = actions[:n_active] * action_mask[:n_active]
        log_probs = np.zeros(self.n_agents, dtype=np.float32)
        values = np.zeros(self.n_agents, dtype=np.float32)
        return actions, log_probs, values

    def get_values(self, state, **kwargs):
        return np.zeros(self.n_agents, dtype=np.float32)

    def update(self, buffer=None) -> dict:
        return dict(actor_loss=0.0, critic_loss=0.0, entropy=0.0, approx_kl=0.0)

    def save(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path.replace('.pt', '.json'), 'w') as f:
            json.dump({'method': self.METHOD, 'total_updates': 0}, f, indent=2)

    def load(self, path: str):
        return True

