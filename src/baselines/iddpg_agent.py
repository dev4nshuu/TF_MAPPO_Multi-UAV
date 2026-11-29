"""
IDDPG Baseline (Independent DDPG)
==================================
Decentralized Deterministic Policy Gradient per agent:
  - Deterministic actor mu_i(o_i) -> a_i
  - Independent local Q-critic Q_i(o_i, a_i) -> scalar (no global state or joint actions)
  - Off-policy experience replay buffer
"""

import os
import sys
import copy
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import MAPPO_LR_ACTOR, MAPPO_LR_CRITIC, MAPPO_MAX_GRAD_NORM, MAPPO_HIDDEN_DIM

IDDPG_GAMMA = 0.99
IDDPG_TAU = 0.005
IDDPG_NOISE_STD = 0.1
IDDPG_BATCH_SIZE = 128
IDDPG_REPLAY_CAP = 100_000


class _Actor(nn.Module):
    def __init__(self, obs_dim, action_dim, hidden_dim=MAPPO_HIDDEN_DIM):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden_dim), nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim), nn.ReLU(),
            nn.LayerNorm(hidden_dim),
            nn.Linear(hidden_dim, action_dim), nn.Tanh(),
        )

    def forward(self, obs):
        return self.net(obs)


class _LocalQCritic(nn.Module):
    def __init__(self, obs_dim, action_dim, hidden_dim=MAPPO_HIDDEN_DIM):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim + action_dim, hidden_dim), nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim), nn.ReLU(),
            nn.LayerNorm(hidden_dim),
            nn.Linear(hidden_dim, 1),
        )

    def forward(self, obs, act):
        return self.net(torch.cat([obs, act], dim=-1)).squeeze(-1)


class _ReplayBuffer:
    def __init__(self, capacity, n_agents, obs_dim, action_dim):
        self.cap = capacity
        self.n = n_agents
        self.ptr = 0
        self.size = 0
        self.obs = np.zeros((capacity, n_agents, obs_dim), dtype=np.float32)
        self.actions = np.zeros((capacity, n_agents, action_dim), dtype=np.float32)
        self.rewards = np.zeros((capacity, n_agents), dtype=np.float32)
        self.next_obs = np.zeros((capacity, n_agents, obs_dim), dtype=np.float32)
        self.dones = np.zeros((capacity,), dtype=np.float32)

    def push(self, obs, actions, rewards, next_obs, done):
        i = self.ptr % self.cap
        self.obs[i] = obs
        self.actions[i] = actions
        self.rewards[i] = rewards
        self.next_obs[i] = next_obs
        self.dones[i] = float(done)
        self.ptr += 1
        self.size = min(self.size + 1, self.cap)

    def sample(self, batch_size, device):
        idx = np.random.randint(0, self.size, size=batch_size)
        def _t(arr): return torch.from_numpy(arr[idx]).to(device)
        return _t(self.obs), _t(self.actions), _t(self.rewards), _t(self.next_obs), _t(self.dones)

    def __len__(self):
        return self.size


class IDDPGAgent:
    """Independent DDPG baseline with local Q-critics."""

    METHOD = "IDDPG"

    def __init__(self, obs_dim, state_dim, action_dim, n_agents, device="cpu"):
        self.obs_dim = obs_dim
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.n_agents = n_agents
        self.device = device

        self.actors = [_Actor(obs_dim, action_dim).to(device) for _ in range(n_agents)]
        self.target_actors = [copy.deepcopy(a) for a in self.actors]
        self.critics = [_LocalQCritic(obs_dim, action_dim).to(device) for _ in range(n_agents)]
        self.target_critics = [copy.deepcopy(c) for c in self.critics]

        for ta, tc in zip(self.target_actors, self.target_critics):
            ta.requires_grad_(False)
            tc.requires_grad_(False)

        self.actor_opts = [optim.Adam(a.parameters(), lr=MAPPO_LR_ACTOR) for a in self.actors]
        self.critic_opts = [optim.Adam(c.parameters(), lr=MAPPO_LR_CRITIC) for c in self.critics]
        self.replay = _ReplayBuffer(IDDPG_REPLAY_CAP, n_agents, obs_dim, action_dim)
        self.total_updates = 0

    @torch.inference_mode()
    def get_actions(self, obs_all, state, num_active=None, deterministic=False, **kwargs):
        n_active = num_active or self.n_agents
        actions = np.zeros((self.n_agents, self.action_dim), dtype=np.float32)
        log_probs = np.zeros(self.n_agents, dtype=np.float32)
        values = np.zeros(self.n_agents, dtype=np.float32)

        for i in range(n_active):
            obs_t = torch.from_numpy(np.ascontiguousarray(obs_all[i], dtype=np.float32)).unsqueeze(0).to(self.device)
            act = self.actors[i](obs_t).cpu().numpy().flatten()
            if deterministic:
                actions[i] = np.clip(act, -1.0, 1.0)
            else:
                noise = np.random.normal(0, IDDPG_NOISE_STD, act.shape)
                actions[i] = np.clip(act + noise, -1.0, 1.0)
        return actions, log_probs, values

    @torch.inference_mode()
    def get_values(self, state, **kwargs):
        return np.zeros(self.n_agents, dtype=np.float32)

    def push_transition(self, obs, state, actions, rewards, next_obs, next_state, done):
        self.replay.push(obs, actions, rewards, next_obs, done)

    def update(self, buffer=None, n_updates=4) -> dict:
        if len(self.replay) < IDDPG_BATCH_SIZE:
            return dict(actor_loss=0.0, critic_loss=0.0, entropy=0.0, approx_kl=0.0)

        a_loss_tot, c_loss_tot = 0.0, 0.0
        for _ in range(n_updates):
            self.total_updates += 1
            obs, actions, rewards, next_obs, dones = self.replay.sample(IDDPG_BATCH_SIZE, self.device)

            for i in range(self.n_agents):
                o_i = obs[:, i, :]
                a_i = actions[:, i, :]
                r_i = rewards[:, i]
                no_i = next_obs[:, i, :]

                q_curr = self.critics[i](o_i, a_i)
                with torch.no_grad():
                    na_i = self.target_actors[i](no_i)
                    q_targ = r_i + IDDPG_GAMMA * (1.0 - dones) * self.target_critics[i](no_i, na_i)

                c_loss = F.mse_loss(q_curr, q_targ)
                self.critic_opts[i].zero_grad()
                c_loss.backward()
                nn.utils.clip_grad_norm_(self.critics[i].parameters(), MAPPO_MAX_GRAD_NORM)
                self.critic_opts[i].step()
                c_loss_tot += c_loss.item()

                a_loss = -self.critics[i](o_i, self.actors[i](o_i)).mean()
                self.actor_opts[i].zero_grad()
                a_loss.backward()
                nn.utils.clip_grad_norm_(self.actors[i].parameters(), MAPPO_MAX_GRAD_NORM)
                self.actor_opts[i].step()
                a_loss_tot += a_loss.item()

                for p, tp in zip(self.actors[i].parameters(), self.target_actors[i].parameters()):
                    tp.data.copy_(IDDPG_TAU * p.data + (1.0 - IDDPG_TAU) * tp.data)
                for p, tp in zip(self.critics[i].parameters(), self.target_critics[i].parameters()):
                    tp.data.copy_(IDDPG_TAU * p.data + (1.0 - IDDPG_TAU) * tp.data)

        denom = max(n_updates * self.n_agents, 1)
        return dict(actor_loss=a_loss_tot / denom, critic_loss=c_loss_tot / denom, entropy=0.0, approx_kl=0.0)

    def save(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        state = {'total_updates': self.total_updates}
        for i in range(self.n_agents):
            state[f'actor_{i}'] = self.actors[i].state_dict()
            state[f'critic_{i}'] = self.critics[i].state_dict()
        torch.save(state, path)

    def load(self, path: str):
        try:
            ckpt = torch.load(path, map_location=self.device)
            self.total_updates = ckpt.get('total_updates', 0)
            for i in range(self.n_agents):
                self.actors[i].load_state_dict(ckpt[f'actor_{i}'])
                self.critics[i].load_state_dict(ckpt[f'critic_{i}'])
            return True
        except Exception:
            return False
