"""
Multi-Agent A3C Baseline
=========================
Advantage Actor-Critic (Mnih et al., 2016) adapted for Multi-UAV MEC:
  - Stochastic Gaussian actor + local/centralized value critic
  - Single-pass on-policy Advantage Policy Gradient update (no PPO clipping)
  - Entropy regularization for exploration
"""

import os
import sys
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import (
    MAPPO_LR_ACTOR, MAPPO_LR_CRITIC, MAPPO_ENTROPY_COEF,
    MAPPO_MAX_GRAD_NORM, MAPPO_HIDDEN_DIM, MAPPO_CRITIC_HIDDEN_DIM,
)
from src.actor import GaussianOnlyActor


class _A3CCritic(nn.Module):
    def __init__(self, state_dim, n_agents, hidden_dim=MAPPO_CRITIC_HIDDEN_DIM):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Linear(hidden_dim // 2, n_agents),
        )

    def forward(self, state):
        return self.net(state)


class A3CAgent:
    """Multi-Agent Advantage Actor-Critic (A3C) baseline without PPO clipping."""

    METHOD = "A3C"

    def __init__(self, obs_dim, state_dim, action_dim, n_agents, device='cpu'):
        self.obs_dim = obs_dim
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.n_agents = n_agents
        self.device = device

        self.actor = GaussianOnlyActor(obs_dim, action_dim, hidden_dim=MAPPO_HIDDEN_DIM).to(device)
        self.critic = _A3CCritic(state_dim, n_agents, hidden_dim=MAPPO_CRITIC_HIDDEN_DIM).to(device)

        self.actor_opt = optim.Adam(self.actor.parameters(), lr=MAPPO_LR_ACTOR)
        self.critic_opt = optim.Adam(self.critic.parameters(), lr=MAPPO_LR_CRITIC)
        self.total_updates = 0

    @torch.inference_mode()
    def get_actions(self, obs_all, state, action_mask=None, num_active=None, deterministic=False):
        n_active = num_active or self.n_agents
        actions = np.zeros((self.n_agents, self.action_dim), dtype=np.float32)
        log_probs = np.zeros(self.n_agents, dtype=np.float32)

        obs_batch = torch.from_numpy(np.ascontiguousarray(obs_all[:n_active], dtype=np.float32)).to(self.device)
        if deterministic:
            a_batch = self.actor.get_action(obs_batch, action_mask=None, deterministic=True)
            actions[:n_active] = a_batch.cpu().numpy()
        else:
            a_batch, lp_batch = self.actor.get_action_and_log_prob(obs_batch, action_mask=None)
            actions[:n_active] = a_batch.cpu().numpy()
            log_probs[:n_active] = lp_batch.cpu().numpy().flatten()

        state_t = torch.from_numpy(np.ascontiguousarray(state, dtype=np.float32)).unsqueeze(0).to(self.device)
        values = self.critic(state_t).cpu().numpy().flatten()
        return actions, log_probs, values

    @torch.inference_mode()
    def get_values(self, state):
        state_t = torch.from_numpy(np.ascontiguousarray(state, dtype=np.float32)).unsqueeze(0).to(self.device)
        return self.critic(state_t).cpu().numpy().flatten()

    def update(self, buffer):
        """Single-epoch A2C/A3C policy gradient update (no clipped surrogate)."""
        self.total_updates += 1
        metrics = {'actor_loss': 0.0, 'critic_loss': 0.0, 'entropy': 0.0, 'approx_kl': 0.0}
        n_upd = 0

        for batch in buffer.get_batches(num_mini_batches=4):
            obs = batch['obs'].to(self.device)
            states = batch['states'].to(self.device)
            actions = batch['actions'].to(self.device)
            adv = batch['advantages'].to(self.device)
            ret = batch['returns'].to(self.device)
            agent_ids = batch['agent_ids'].to(self.device)

            if obs.shape[0] < 2:
                continue
            adv_norm = (adv - adv.mean()) / (adv.std(unbiased=False) + 1e-8)

            log_probs, entropy = self.actor.evaluate_actions(obs, actions, action_mask=None)
            log_probs = log_probs.squeeze(-1)
            entropy = entropy.squeeze(-1)

            # Standard policy gradient loss (no PPO clip)
            actor_loss = -(log_probs * adv_norm.detach()).mean() - MAPPO_ENTROPY_COEF * entropy.mean()

            v_pred = self.critic(states).gather(1, agent_ids.unsqueeze(1)).squeeze(1)
            critic_loss = 0.5 * F.mse_loss(v_pred, ret)

            self.actor_opt.zero_grad()
            actor_loss.backward()
            nn.utils.clip_grad_norm_(self.actor.parameters(), MAPPO_MAX_GRAD_NORM)
            self.actor_opt.step()

            self.critic_opt.zero_grad()
            critic_loss.backward()
            nn.utils.clip_grad_norm_(self.critic.parameters(), MAPPO_MAX_GRAD_NORM)
            self.critic_opt.step()

            metrics['actor_loss'] += actor_loss.item()
            metrics['critic_loss'] += critic_loss.item()
            metrics['entropy'] += entropy.mean().item()
            n_upd += 1

        for k in metrics:
            metrics[k] /= max(n_upd, 1)
        return metrics

    def save(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        torch.save({
            'actor': self.actor.state_dict(),
            'critic': self.critic.state_dict(),
            'total_updates': self.total_updates,
        }, path)

    def load(self, path: str):
        try:
            ckpt = torch.load(path, map_location=self.device)
            self.actor.load_state_dict(ckpt['actor'])
            self.critic.load_state_dict(ckpt['critic'])
            self.total_updates = ckpt.get('total_updates', 0)
            return True
        except Exception:
            return False

