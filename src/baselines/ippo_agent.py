"""
IPPO Baseline (Section V-B)
===========================
Independent Proximal Policy Optimization (IPPO):
  - Uses matched policy-level feasibility action masks (same as TF-MAPPO)
  - Independent decentralized local critics V_{phi_m}(o_m) per agent
    instead of a centralized global-state critic V_phi(s).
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
    MAPPO_LR_ACTOR, MAPPO_LR_CRITIC, MAPPO_CLIP_EPS,
    MAPPO_ENTROPY_COEF, MAPPO_MAX_GRAD_NORM,
    MAPPO_PPO_EPOCHS, MAPPO_NUM_MINI_BATCHES,
    MAPPO_HIDDEN_DIM, MAPPO_CRITIC_HIDDEN_DIM,
)
from src.actor import GaussianOnlyActor


class _LocalCritic(nn.Module):
    """Independent local critic V(o_m) -> scalar."""
    def __init__(self, obs_dim, hidden_dim=MAPPO_HIDDEN_DIM):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.LayerNorm(hidden_dim),
            nn.Linear(hidden_dim, 1),
        )

    def forward(self, obs):
        return self.net(obs).squeeze(-1)


class IPPOAgent:
    """Independent PPO with matched action masks and decentralized local critics."""

    METHOD = "IPPO"

    def __init__(self, obs_dim, state_dim, action_dim, n_agents, device='cpu'):
        self.obs_dim = obs_dim
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.n_agents = n_agents
        self.device = device

        self.actors = [GaussianOnlyActor(obs_dim, action_dim, hidden_dim=MAPPO_HIDDEN_DIM).to(device) for _ in range(n_agents)]
        self.critics = [_LocalCritic(obs_dim, hidden_dim=MAPPO_HIDDEN_DIM).to(device) for _ in range(n_agents)]

        self.actor_opts = [optim.Adam(a.parameters(), lr=MAPPO_LR_ACTOR) for a in self.actors]
        self.critic_opts = [optim.Adam(c.parameters(), lr=MAPPO_LR_CRITIC) for c in self.critics]
        self.total_updates = 0

    @torch.inference_mode()
    def get_actions(self, obs_all, state, action_mask=None, num_active=None, deterministic=False):
        n_active = num_active or self.n_agents
        actions = np.zeros((self.n_agents, self.action_dim), dtype=np.float32)
        log_probs = np.zeros(self.n_agents, dtype=np.float32)
        values = np.zeros(self.n_agents, dtype=np.float32)

        for i in range(n_active):
            obs_t = torch.from_numpy(np.ascontiguousarray(obs_all[i], dtype=np.float32)).unsqueeze(0).to(self.device)
            mask_t = None
            if action_mask is not None:
                mask_t = torch.from_numpy(np.ascontiguousarray(action_mask[i], dtype=np.float32)).unsqueeze(0).to(self.device)
            if deterministic:
                a = self.actors[i].get_action(obs_t, action_mask=mask_t, deterministic=True)
                actions[i] = a.cpu().numpy().flatten()
            else:
                a, lp = self.actors[i].get_action_and_log_prob(obs_t, action_mask=mask_t)
                actions[i] = a.cpu().numpy().flatten()
                log_probs[i] = lp.cpu().numpy().item()
            values[i] = self.critics[i](obs_t).cpu().numpy().item()

        return actions, log_probs, values

    @torch.inference_mode()
    def get_values(self, state, obs_all=None):
        if obs_all is None:
            # Extract per-agent local observations from global state prefix
            obs_all = state[:self.n_agents * self.obs_dim].reshape(self.n_agents, self.obs_dim)
        values = np.zeros(self.n_agents, dtype=np.float32)
        for i in range(self.n_agents):
            obs_t = torch.from_numpy(np.ascontiguousarray(obs_all[i], dtype=np.float32)).unsqueeze(0).to(self.device)
            values[i] = self.critics[i](obs_t).cpu().numpy().item()
        return values

    def update(self, buffer):
        self.total_updates += 1
        metrics = {'actor_loss': 0.0, 'critic_loss': 0.0, 'entropy': 0.0, 'approx_kl': 0.0}
        n_upd = 0

        for _ in range(MAPPO_PPO_EPOCHS):
            for batch in buffer.get_batches(MAPPO_NUM_MINI_BATCHES):
                obs = batch['obs'].to(self.device)
                actions = batch['actions'].to(self.device)
                masks = batch.get('action_masks', None)
                if masks is not None:
                    masks = masks.to(self.device)
                old_lp = batch['old_log_probs'].to(self.device)
                adv = batch['advantages'].to(self.device)
                ret = batch['returns'].to(self.device)
                agent_ids = batch['agent_ids'].to(self.device)

                if obs.shape[0] < 2:
                    continue
                adv_norm = (adv - adv.mean()) / (adv.std(unbiased=False) + 1e-8)

                for i in range(self.n_agents):
                    idx = (agent_ids == i)
                    if not torch.any(idx):
                        continue
                    o_i = obs[idx]
                    a_i = actions[idx]
                    m_i = masks[idx] if masks is not None else None
                    lp_old_i = old_lp[idx]
                    adv_i = adv_norm[idx]
                    ret_i = ret[idx]

                    lp_new, ent = self.actors[i].evaluate_actions(o_i, a_i, action_mask=m_i)
                    lp_new = lp_new.squeeze(-1)
                    ent = ent.squeeze(-1)

                    ratio = torch.exp(lp_new - lp_old_i)
                    s1 = ratio * adv_i
                    s2 = torch.clamp(ratio, 1.0 - MAPPO_CLIP_EPS, 1.0 + MAPPO_CLIP_EPS) * adv_i
                    a_loss = -torch.min(s1, s2).mean() - MAPPO_ENTROPY_COEF * ent.mean()

                    v_pred = self.critics[i](o_i)
                    c_loss = 0.5 * F.mse_loss(v_pred, ret_i)

                    self.actor_opts[i].zero_grad()
                    a_loss.backward()
                    nn.utils.clip_grad_norm_(self.actors[i].parameters(), MAPPO_MAX_GRAD_NORM)
                    self.actor_opts[i].step()

                    self.critic_opts[i].zero_grad()
                    c_loss.backward()
                    nn.utils.clip_grad_norm_(self.critics[i].parameters(), MAPPO_MAX_GRAD_NORM)
                    self.critic_opts[i].step()

                    with torch.no_grad():
                        kl = (lp_old_i - lp_new).mean().item()
                    metrics['actor_loss'] += a_loss.item()
                    metrics['critic_loss'] += c_loss.item()
                    metrics['entropy'] += ent.mean().item()
                    metrics['approx_kl'] += kl
                    n_upd += 1

        for k in metrics:
            metrics[k] /= max(n_upd, 1)
        return metrics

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

