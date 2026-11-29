"""
Mobile Greedy-EDF Baseline (Section V-B)
=========================================
Selects feasible task requests by Earliest-Deadline-First (EDF) and link/resource
heuristics while moving greedily toward target cluster centroids and obeying the
same mobility, battery, and communication constraints.
"""

import os
import json
import numpy as np


class GreedyOffloadingAgent:
    """
    Mobile Greedy-EDF heuristic baseline (no neural network training).
    Moves UAVs directly toward their assigned cluster centroid, allocates high CPU
    capacity when workload is present, and sets full EDF admission willingness.
    """

    METHOD = "Mobile_Greedy_EDF"

    def __init__(self, obs_dim, state_dim, action_dim, n_agents, device="cpu", share_actor=False):
        self.obs_dim = obs_dim
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.n_agents = n_agents
        self.device = device
        self.total_updates = 0
        self.GREEDY_MODE = True

    def get_actions(self, obs_all, state, action_mask=None, num_active=None, **kwargs):
        n_active = num_active or self.n_agents
        actions = np.zeros((self.n_agents, self.action_dim), dtype=np.float32)
        log_probs = np.zeros(self.n_agents, dtype=np.float32)
        values = np.zeros(self.n_agents, dtype=np.float32)

        for i in range(n_active):
            # obs[0:2] = UAV (x,y)/R, obs[12:14] = target centroid (x,y)/R, obs[6] = cluster_idx/C
            uav_xy = obs_all[i, 0:2]
            target_xy = obs_all[i, 12:14]
            diff = target_xy - uav_xy
            norm = float(np.linalg.norm(diff))
            dx, dy = (diff / norm) if norm > 0.05 else (0.0, 0.0)

            # Keep assigned cluster centered around UAV's home cluster (shift=0 -> c_act=0.0)
            c_act = 0.0

            # High CPU when queue > 0 or reachable tasks present, else moderate
            has_load = (obs_all[i, 4] > 0.01) or (obs_all[i, 10] > 0.02)
            cpu_act = 0.8 if has_load else 0.0

            # Full EDF admission willingness
            admit_act = 1.0

            actions[i] = np.array([dx, dy, cpu_act, c_act, admit_act], dtype=np.float32)
            if action_mask is not None:
                actions[i] *= action_mask[i]

        return actions, log_probs, values

    def get_values(self, state, **kwargs):
        return np.zeros(self.n_agents, dtype=np.float32)

    def update(self, buffer=None) -> dict:
        return dict(actor_loss=0.0, critic_loss=0.0, entropy=0.0, approx_kl=0.0)

    def save(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path.replace('.pt', '.json'), 'w') as f:
            json.dump({'method': self.METHOD, 'total_updates': self.total_updates}, f, indent=2)

    def load(self, path: str):
        return True
