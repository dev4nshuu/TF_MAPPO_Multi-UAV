"""
Agent Factory — Single-Point Switcher for Proposed & Baseline Methods
======================================================================
Supported Methods (Section V-B + TA Recommendations):
  1. MAPPO / TF-MAPPO      - Proposed Trust- and Fault-Aware Action-Masked MAPPO
  2. Standard_MAPPO / NoMask - Standard MAPPO without policy-level feasibility masks
  3. IPPO                  - Independent PPO with matched feasibility masks
  4. MADDPG                - Multi-Agent Deep Deterministic Policy Gradient
  5. MATD3                 - Multi-Agent Twin Delayed DDPG
  6. A3C                   - Multi-Agent Advantage Actor-Critic
  7. IDDPG                 - Independent DDPG (local Q-critics)
  8. Greedy / Mobile_Greedy_EDF - Mobile Greedy-EDF heuristic
  9. Random / Random_Feasible   - Random Feasible policy
 10. Local                 - Local-Only IoT computation baseline
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.mappo_agent import MAPPOAgent
from src.baselines.ippo_agent import IPPOAgent
from src.baselines.maddpg_agent import MADDPGAgent
from src.baselines.matd3_agent import MATD3Agent
from src.baselines.a3c_agent import A3CAgent
from src.baselines.iddpg_agent import IDDPGAgent
from src.baselines.greedy_agent import GreedyOffloadingAgent
from src.baselines.random_agent import RandomFeasibleAgent
from src.baselines.local_agent import LocalExecutionAgent


def make_agent(method, obs_dim, state_dim, action_dim, n_agents, device='cpu'):
    """Factory function instantiating agent specified by method string."""
    m = method.upper().replace("-", "_").replace(" ", "_")

    if m in ["MAPPO", "TF_MAPPO", "DMJO"]:
        return MAPPOAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device, share_actor=True, use_action_mask=True,
        )

    elif m in ["MAPPO_NOMASK", "NOMASK", "STANDARD_MAPPO", "STD_MAPPO"]:
        agent = MAPPOAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device, share_actor=True, use_action_mask=False,
        )
        agent.METHOD = "Standard_MAPPO"
        return agent

    elif m in ["IPPO"]:
        return IPPOAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device,
        )

    elif m in ["MADDPG"]:
        return MADDPGAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device,
        )

    elif m in ["MATD3"]:
        return MATD3Agent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device,
        )

    elif m in ["A3C"]:
        return A3CAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device,
        )

    elif m in ["IDDPG"]:
        return IDDPGAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device,
        )

    elif m in ["GREEDY", "GREEDYOFFLOADING", "MOBILE_GREEDY_EDF", "GREEDY_EDF"]:
        return GreedyOffloadingAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device,
        )

    elif m in ["RANDOM", "RANDOM_FEASIBLE"]:
        return RandomFeasibleAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device,
        )

    elif m in ["LOCAL", "LOCALEXECUTION"]:
        return LocalExecutionAgent(
            obs_dim=obs_dim, state_dim=state_dim, action_dim=action_dim,
            n_agents=n_agents, device=device,
        )

    else:
        raise ValueError(f"Unknown agent method: {method}")
