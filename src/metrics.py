"""
Metrics & Performance Evaluation Manager
=========================================
Tracks all evaluation metrics from Section V of the paper:
  1. Realized undiscounted objective J_P1 (Eq. 48)
  2. Average Completed-Task Latency T^avg (Eq. 46) & Service-Latency Cost T^svc (Eq. 47)
  3. UAV Fleet Energy E_UAV^tot (kJ), per-slot energy, & decomposition (E_prop, E_cpu, E_u2u)
  4. Deadline Task Completion Ratio eta^task (Eq. 33) & task breakdown
  5. Latency decomposition (T_up, T_que, T_exe)
  6. Total UAV Fleet Trajectory Distance (m)
  7. Trust & Fault Recovery metrics (failures_recovered, recovery time, eligibility)
  8. Safety-shield interventions & blocked infeasible access attempts
"""

import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OMEGA_E, OMEGA_T, OMEGA_D, E_REF, T_REF


class MetricTracker:
    """Tracks and computes statistical summaries for all paper evaluation metrics."""

    def __init__(self):
        self.reset()

    def reset(self):
        self.episode_rewards = []
        self.episode_energies = []
        self.e_prop_sum = 0.0
        self.e_cpu_sum = 0.0
        self.e_u2u_sum = 0.0

        self.tasks_generated = 0
        self.tasks_admitted = 0
        self.tasks_completed_total = 0
        self.tasks_completed = 0  # completed on time (N_ddl)
        self.tasks_expired = 0

        self.total_latency_completed = 0.0
        self.total_service_latency_cost = 0.0
        self.t_up_sum = 0.0
        self.t_que_sum = 0.0
        self.t_exe_sum = 0.0

        self.trajectory_distances = []
        self.prev_uav_positions = None

        self.safety_interventions = 0
        self.blocked_infeasible = 0
        self.eligibilities = []

        self.failures_recovered = 0
        self.recovery_times = []
        self.trust_violations_blocked = 0

    def update_step(self, env, rewards, info):
        """Update metric counters for one environment timestep."""
        self.episode_rewards.append(float(np.mean(rewards)))

        step_energy = float(info.get('total_energy', 0.0))
        self.episode_energies.append(step_energy)
        self.e_prop_sum += float(info.get('e_prop', 0.0))
        self.e_cpu_sum += float(info.get('e_cpu', 0.0))
        self.e_u2u_sum += float(info.get('e_u2u', 0.0))

        self.tasks_completed += int(info.get('completed_tasks', 0))
        self.tasks_completed_total += int(info.get('completed_total', info.get('completed_tasks', 0)))
        self.tasks_admitted += int(info.get('admitted_tasks', 0))
        self.tasks_expired += int(info.get('expired_tasks', info.get('deadline_violations', 0)))
        self.tasks_generated += int(info.get('tasks_generated', max(info.get('completed_tasks', 0) + info.get('deadline_violations', 0), 1)))

        self.total_latency_completed += float(info.get('total_latency', 0.0))
        self.total_service_latency_cost += float(info.get('total_service_latency_cost', info.get('total_latency', 0.0)))
        self.t_up_sum += float(info.get('t_up_sum', 0.0))
        self.t_que_sum += float(info.get('t_que_sum', 0.0))
        self.t_exe_sum += float(info.get('t_exe_sum', 0.0))

        self.safety_interventions += int(info.get('safety_interventions', 0))
        self.blocked_infeasible += int(info.get('blocked_infeasible', 0))

        if 'eligibility' in info:
            self.eligibilities.append(float(np.mean(info['eligibility'])))

        # UAV Trajectory Distance
        curr_positions = np.array([u.position[:2].copy() for u in env.uavs])
        if self.prev_uav_positions is not None and curr_positions.shape == self.prev_uav_positions.shape:
            step_dist = np.sum(np.linalg.norm(curr_positions - self.prev_uav_positions, axis=1))
            self.trajectory_distances.append(step_dist)
        self.prev_uav_positions = curr_positions

        # Trust & Fault Metrics
        if hasattr(env, 'trust_manager'):
            tm = env.trust_manager
            self.failures_recovered = tm.failures_recovered
            self.recovery_times = list(tm.recovery_times)
            self.trust_violations_blocked = tm.trust_violations_blocked

    def get_episode_summary(self):
        """Compute statistical episode/horizon metrics."""
        n_gen = max(self.tasks_generated, 1)
        n_comp = max(self.tasks_completed_total, 1)

        t_avg = self.total_latency_completed / n_comp
        t_svc = self.total_service_latency_cost / n_gen
        eta_task = self.tasks_completed / n_gen
        comp_ratio_pct = eta_task * 100.0

        avg_eng = np.mean(self.episode_energies) if len(self.episode_energies) > 0 else 0.0
        tot_energy = np.sum(self.episode_energies) if len(self.episode_energies) > 0 else 0.0
        # Normalized to 500-slot episode scale for J_P1 if horizon differs
        n_steps = max(len(self.episode_energies), 1)
        ep_scale_energy = avg_eng * 500.0

        j_p1 = (
            OMEGA_E * (ep_scale_energy / E_REF)
            + OMEGA_T * (t_svc / T_REF)
            + OMEGA_D * (1.0 - eta_task)
        )

        traj_dist = np.sum(self.trajectory_distances) if len(self.trajectory_distances) > 0 else 0.0
        mean_rec_time = np.mean(self.recovery_times) if len(self.recovery_times) > 0 else 0.0
        avg_rew = np.mean(self.episode_rewards) if len(self.episode_rewards) > 0 else 0.0
        avg_elig = (np.mean(self.eligibilities) * 100.0) if len(self.eligibilities) > 0 else 100.0

        return {
            'j_p1': float(j_p1),
            'avg_reward': float(avg_rew),
            'avg_latency': float(t_avg),
            'service_latency': float(t_svc),
            'avg_energy': float(avg_eng),
            'total_energy': float(tot_energy),
            'ep_energy_kj': float(ep_scale_energy / 1000.0),
            'e_prop_kj': float((self.e_prop_sum / n_steps) * 500.0 / 1000.0),
            'e_cpu_kj': float((self.e_cpu_sum / n_steps) * 500.0 / 1000.0),
            'e_u2u_kj': float((self.e_u2u_sum / n_steps) * 500.0 / 1000.0),
            't_up_avg': float(self.t_up_sum / n_comp),
            't_que_avg': float(self.t_que_sum / n_comp),
            't_exe_avg': float(self.t_exe_sum / n_comp),
            'completion_ratio_pct': float(comp_ratio_pct),
            'tasks_generated': int(self.tasks_generated),
            'tasks_admitted': int(self.tasks_admitted),
            'tasks_completed_on_time': int(self.tasks_completed),
            'tasks_expired': int(self.tasks_expired),
            'trajectory_distance_m': float(traj_dist),
            'safety_interventions': int(self.safety_interventions),
            'blocked_infeasible': int(self.blocked_infeasible),
            'avg_eligibility_pct': float(avg_elig),
            'failures_recovered': int(self.failures_recovered),
            'avg_recovery_time_slots': float(mean_rec_time),
            'trust_violations_blocked': int(self.trust_violations_blocked),
        }

    @staticmethod
    def compute_confidence_interval(data, confidence=0.95):
        """Compute mean and 95% Confidence Interval bounds (mean +/- 1.96 * std / sqrt(N))."""
        arr = np.array(data, dtype=float)
        mean = float(np.mean(arr))
        std = float(np.std(arr))
        n = max(len(arr), 1)
        ci95 = float(1.96 * std / np.sqrt(n))
        return {
            'mean': mean,
            'std': std,
            'ci95': ci95,
            'low_ci': mean - ci95,
            'high_ci': mean + ci95,
        }
