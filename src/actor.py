"""
Action-Masked Gaussian Actor for MAPPO
=======================================
Gaussian MLP actor for multi-agent policy optimization with
State-Dependent Action Masking support.
Maps local observations to continuous mean and std parameters, sampling
feasible actions bounded by Tanh and masking out infeasible dimensions
cleanly in both action output and log-probability computation.
"""

import torch
import torch.nn as nn
from torch.distributions import Normal
import numpy as np


class ObsEncoder(nn.Module):
    """Shared observation feature encoder for MAPPO."""
    def __init__(self, obs_dim, hidden_dim=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.LayerNorm(hidden_dim),
        )

    def forward(self, obs):
        return self.net(obs)


class GaussianOnlyActor(nn.Module):
    """
    Action-Masked Gaussian MLP actor for MAPPO.
    Generates continuous actions bounded in [-1, 1] using Tanh, while applying
    binary state-dependent action masks without corrupting log-probabilities.
    """
    def __init__(self, obs_dim, action_dim, hidden_dim=256, K=3):
        super().__init__()
        self.obs_dim = obs_dim
        self.action_dim = action_dim
        self.encoder = ObsEncoder(obs_dim, hidden_dim)

        self.mu_head = nn.Linear(hidden_dim, action_dim)
        self.log_std_head = nn.Linear(hidden_dim, action_dim)

        self.min_log_std = -5.0
        self.max_log_std = 1.0

    def forward(self, obs):
        features = self.encoder(obs)
        mu = torch.tanh(self.mu_head(features)) * 2.0
        log_std = self.log_std_head(features)
        log_std = torch.clamp(log_std, self.min_log_std, self.max_log_std)
        return mu, log_std

    def _prepare_mask(self, action_mask, ref_tensor):
        if action_mask is None:
            return None
        if isinstance(action_mask, np.ndarray):
            action_mask = torch.from_numpy(action_mask).to(ref_tensor.device, dtype=ref_tensor.dtype)
        else:
            action_mask = action_mask.to(ref_tensor.device, dtype=ref_tensor.dtype)
        if action_mask.shape != ref_tensor.shape:
            return None
        return (action_mask > 0.5).to(ref_tensor.dtype)

    def sample(self, obs, action_mask=None):
        mu, log_std = self.forward(obs)
        mask = self._prepare_mask(action_mask, mu)

        std = torch.exp(log_std)
        dist = Normal(mu, std)

        u = dist.rsample()
        action = torch.tanh(u)

        log_prob_dim = dist.log_prob(u) - torch.log(1.0 - action.pow(2) + 1e-6)
        entropy_dim = dist.entropy()

        if mask is not None:
            action = action * mask
            log_prob = (log_prob_dim * mask).sum(dim=-1, keepdim=True)
            entropy = (entropy_dim * mask).sum(dim=-1, keepdim=True)
        else:
            log_prob = log_prob_dim.sum(dim=-1, keepdim=True)
            entropy = entropy_dim.sum(dim=-1, keepdim=True)

        return action, log_prob, entropy

    def evaluate_actions(self, obs, actions, action_mask=None):
        mu, log_std = self.forward(obs)
        mask = self._prepare_mask(action_mask, mu)

        std = torch.exp(log_std)
        dist = Normal(mu, std)

        actions_clamped = torch.clamp(actions, -0.9999, 0.9999)
        u = torch.atanh(actions_clamped)

        log_prob_dim = dist.log_prob(u) - torch.log(1.0 - actions_clamped.pow(2) + 1e-6)
        entropy_dim = dist.entropy()

        if mask is not None:
            log_prob = (log_prob_dim * mask).sum(dim=-1, keepdim=True)
            entropy = (entropy_dim * mask).sum(dim=-1, keepdim=True)
        else:
            log_prob = log_prob_dim.sum(dim=-1, keepdim=True)
            entropy = entropy_dim.sum(dim=-1, keepdim=True)

        return log_prob, entropy

    def get_action(self, obs, action_mask=None, deterministic=False):
        if deterministic:
            mu, _ = self.forward(obs)
            action = torch.tanh(mu)
            mask = self._prepare_mask(action_mask, action)
            if mask is not None:
                action = action * mask
            return action
        action, _, _ = self.sample(obs, action_mask=action_mask)
        return action

    def get_action_and_log_prob(self, obs, action_mask=None):
        action, log_prob, _ = self.sample(obs, action_mask=action_mask)
        return action, log_prob

    def compute_diffusion_loss(self, obs, actions):
        return torch.tensor(0.0, device=obs.device)
