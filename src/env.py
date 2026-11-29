"""
Multi-Agent Environment for Trust- and Fault-Aware Multi-UAV Edge IoT Networks
=================================================================================
Features:
  - Static ground IoT devices with stochastic task generation & pending buffer
  - Pre-deployment spatial K-Means++ IoT clustering (configurable C)
  - Dynamic UAV-cluster target association x_{m,c}(t) with target guidance beta_tar
  - Fly-then-hover interval timing (Delta t_fly, Delta t_hov) & safety filter
  - Elevation-dependent A2G LoS/NLoS communication channel & per-UAV link limit K_comm
  - Persistent computation queue backlog Q_m(t+1) with task expiration tracking
  - Rotary-wing UAV propulsion, CPU computation, and U2U coordination energy model
  - Authentication trust tau_m(t) and operational availability phi_m(t)
  - Feasible state-dependent action masking M_m(t)
  - Undiscounted Problem P1 metrics: J_P1, eta_task, T_avg, T_svc, energy & latency breakdowns
"""

import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import *
from src.channel_model import ChannelModel
from src.clustering import WorkloadAwareClusterManager
from src.trust_fault_manager import TrustFaultManager


class IoTDevice:
    """Represents a static ground IoT device generating computation tasks."""
    def __init__(self, device_id, position, cpu_freq=IOT_CPU_FREQUENCY, tx_power=IOT_TX_POWER):
        self.id = device_id
        self.position = np.array(position, dtype=float)
        self.cpu_freq = cpu_freq
        self.tx_power = tx_power
        self.cluster_id = -1
        self.latency = 0.0
        self.served_this_slot = False
        self.current_task = None

    def reset(self):
        self.latency = 0.0
        self.served_this_slot = False
        self.current_task = None

    def generate_task(self, rng, gen_prob=TASK_GENERATION_PROB,
                      data_size_range=TASK_DATA_SIZE_RANGE,
                      cpu_cycles_range=TASK_CPU_CYCLES_RANGE,
                      deadline_range=TASK_DEADLINE_RANGE,
                      current_slot=0):
        """Generate computation task Omega_i(t) = {D_i(t), C_i(t), delta_i(t)}."""
        if self.current_task is None and rng.uniform() < gen_prob:
            data_size = rng.uniform(data_size_range[0], data_size_range[1])
            cpu_cycles = rng.uniform(cpu_cycles_range[0], cpu_cycles_range[1])
            deadline = rng.uniform(deadline_range[0], deadline_range[1])
            self.current_task = {
                'data_size': data_size,
                'cpu_cycles': cpu_cycles,
                'deadline': deadline,
                'workload': cpu_cycles,
                'generated_slot': current_slot,
                'age': 0.0,
            }
        elif self.current_task is not None:
            self.current_task['age'] += SLOT_DURATION
        return self.current_task


class UAV:
    """Represents a rotary-wing UAV-MEC server."""
    def __init__(self, uav_id, position, profile=None, bandwidth_override=None):
        self.id = uav_id
        self.position = np.array(position, dtype=float)
        self.initial_position = np.array(position, dtype=float)
        profile = profile or UAV_PROFILES[uav_id % len(UAV_PROFILES)]
        self.profile = profile

        self.cpu_freq = profile['cpu_freq']
        self.bandwidth = bandwidth_override if bandwidth_override is not None else profile['bandwidth']
        self.altitude = profile['altitude']
        self.max_displacement = profile['max_displacement']
        self.battery = BATTERY_CAPACITY
        self.queue_backlog = 0.0
        self.total_energy = 0.0
        self.assigned_cluster = -1

    def reset(self, initial_pos=None):
        if initial_pos is not None:
            self.position = np.array(initial_pos, dtype=float)
        else:
            self.position = self.initial_position.copy()
        self.battery = BATTERY_CAPACITY
        self.queue_backlog = 0.0
        self.total_energy = 0.0
        self.assigned_cluster = -1


class MultiUAVMECEnv:
    """
    Multi-UAV Mobile Edge Computing Environment.
    Supports matched comparison across all MARL and heuristic baselines.
    """

    def __init__(self,
                 num_users=NUM_USERS,
                 num_uavs=NUM_UAVS,
                 num_clusters=NUM_CLUSTERS,
                 num_jammers=0,
                 bandwidth_hz=None,
                 task_gen_prob=TASK_GENERATION_PROB,
                 iot_tx_power_dbm=IOT_TX_POWER_DBM,
                 data_size_range=TASK_DATA_SIZE_RANGE,
                 k_comm=K_COMM_LIMIT,
                 enable_cluster_guidance=True,
                 enable_trust_fault_checks=True,
                 use_workload_clustering=True,
                 seed=42):
        self.num_users = num_users
        self.num_uavs = num_uavs
        self.n_agents = num_uavs
        self.num_active = num_uavs
        self.num_clusters = num_clusters
        self.bandwidth_override = bandwidth_hz
        self.task_gen_prob = task_gen_prob
        self.iot_tx_power = dbm_to_watt(iot_tx_power_dbm)
        self.data_size_range = data_size_range
        self.k_comm = k_comm
        self.enable_cluster_guidance = enable_cluster_guidance
        self.enable_trust_fault_checks = enable_trust_fault_checks
        self.use_workload_clustering = use_workload_clustering

        self.rng = np.random.RandomState(seed)
        self.current_slot = 0

        self.channel_model = ChannelModel()
        fault_p = FAULT_PROBABILITY if enable_trust_fault_checks else 0.0
        cert_d = CERTIFICATE_DURATION if enable_trust_fault_checks else 10_000_000
        self.trust_manager = TrustFaultManager(
            n_uavs=num_uavs, fault_prob=fault_p, cert_duration=cert_d, random_state=seed
        )
        lam_w = LAMBDA_W if use_workload_clustering else 0.0
        self.cluster_manager = WorkloadAwareClusterManager(
            n_clusters=num_clusters, lambda_w=lam_w, random_state=seed
        )

        # Initialize static ground IoT devices (70% clustered around hotspots, 30% uniform)
        self.devices = []
        n_clustered = int(num_users * 0.70)
        hotspot_angles = np.linspace(0, 2 * np.pi, num_clusters, endpoint=False)
        hotspots = [
            np.array([AREA_RADIUS * 0.48 * np.cos(a), AREA_RADIUS * 0.48 * np.sin(a)])
            for a in hotspot_angles
        ]
        for i in range(num_users):
            if i < n_clustered and len(hotspots) > 0:
                hc = hotspots[i % len(hotspots)]
                xy = hc + self.rng.normal(0.0, AREA_RADIUS * 0.16, size=2)
                norm = np.linalg.norm(xy)
                if norm > AREA_RADIUS * 0.95:
                    xy = xy * (AREA_RADIUS * 0.95 / norm)
                pos = [xy[0], xy[1], 0.0]
            else:
                angle = self.rng.uniform(0, 2 * np.pi)
                r = AREA_RADIUS * np.sqrt(self.rng.uniform(0.02, 0.92))
                pos = [r * np.cos(angle), r * np.sin(angle), 0.0]
            dev = IoTDevice(device_id=i, position=pos, tx_power=self.iot_tx_power)
            self.devices.append(dev)

        # Pre-deployment spatial clustering
        uav_altitudes = [UAV_PROFILES[m % len(UAV_PROFILES)]['altitude'] for m in range(num_uavs)]
        init_positions = self.cluster_manager.get_initial_uav_positions(self.devices, uav_altitudes)

        self.uavs = [
            UAV(
                uav_id=m,
                position=init_positions[m],
                profile=UAV_PROFILES[m % len(UAV_PROFILES)],
                bandwidth_override=bandwidth_hz,
            )
            for m in range(num_uavs)
        ]
        for m, uav in enumerate(self.uavs):
            uav.assigned_cluster = m % self.num_clusters

        self.agent_action_dim = 5  # dx, dy, cpu_ratio, cluster_assoc, admission_score
        self.local_obs_dim = 15
        self.global_state_dim = self.n_agents * self.local_obs_dim + 10

    def reset(self, seed=None):
        """Reset environment to initial state."""
        if seed is not None:
            self.rng = np.random.RandomState(seed)
        self.current_slot = 0
        self.trust_manager.reset()

        for dev in self.devices:
            dev.reset()
            dev.generate_task(
                self.rng,
                gen_prob=self.task_gen_prob,
                data_size_range=self.data_size_range,
                current_slot=0,
            )

        uav_altitudes = [u.altitude for u in self.uavs]
        init_positions = self.cluster_manager.get_initial_uav_positions(self.devices, uav_altitudes)

        for m, uav in enumerate(self.uavs):
            uav.reset(initial_pos=init_positions[m])
            uav.assigned_cluster = m % self.num_clusters

        return self._get_obs_and_state()

    def get_action_mask(self):
        """Generate feasible state-dependent action mask matrix M_m(t)."""
        uav_positions = np.array([u.position for u in self.uavs])
        uav_batteries = np.array([u.battery for u in self.uavs])
        uav_capacities = np.array([u.cpu_freq for u in self.uavs])
        return self.trust_manager.compute_action_mask(
            uav_positions, uav_batteries, uav_capacities, action_dim=self.agent_action_dim
        )

    def _get_obs_and_state(self):
        """Construct local observations o_m(t) and global state s_t."""
        eligibility = self.trust_manager.step_states(
            self.current_slot, [u.battery for u in self.uavs]
        )

        # Compute pending demand summary for observations
        pending_devs = [d for d in self.devices if d.current_task is not None]
        obs_all = []
        centroids = self.cluster_manager.centroids

        for m, uav in enumerate(self.uavs):
            c_idx = int(np.clip(uav.assigned_cluster, 0, len(centroids) - 1)) if centroids is not None else 0
            centroid = centroids[c_idx] if centroids is not None else np.zeros(2)
            dist_to_target = float(np.linalg.norm(uav.position[:2] - centroid))

            # Reachable pending tasks & urgency
            reachable = [
                d for d in pending_devs
                if np.linalg.norm(d.position[:2] - uav.position[:2]) <= MAX_SERVICE_RADIUS
            ]
            frac_reachable = float(len(reachable)) / max(self.num_users, 1)
            mean_urgency = float(np.mean([
                max(0.0, d.current_task['deadline'] - d.current_task['age']) / 3.5
                for d in reachable
            ])) if len(reachable) > 0 else 0.0

            obs = np.array([
                uav.position[0] / AREA_RADIUS,
                uav.position[1] / AREA_RADIUS,
                uav.position[2] / UAV_ALT_MAX,
                uav.battery / BATTERY_CAPACITY,
                min(uav.queue_backlog / 1e9, 1.0),
                uav.cpu_freq / 3.5e9,
                float(m) / max(self.num_uavs - 1, 1),
                float(self.trust_manager.tau[m]),
                float(self.trust_manager.phi[m]),
                float(eligibility[m]),
                frac_reachable,
                min(dist_to_target / AREA_RADIUS, 1.5),
                float(centroid[0]) / AREA_RADIUS,
                float(centroid[1]) / AREA_RADIUS,
                mean_urgency,
            ], dtype=np.float32)
            obs_all.append(obs)

        obs_all = np.array(obs_all, dtype=np.float32)
        global_extra = np.array([
            float(len(pending_devs)) / max(self.num_users, 1),
            float(np.mean(eligibility)),
            float(np.mean([u.queue_backlog for u in self.uavs])) / 1e9,
            float(np.mean([u.battery for u in self.uavs])) / BATTERY_CAPACITY,
            float(self.current_slot) / max(NUM_TIME_SLOTS, 1),
            0.0, 0.0, 0.0, 0.0, 0.0
        ], dtype=np.float32)
        global_state = np.concatenate([obs_all.flatten(), global_extra])
        return obs_all, global_state

    def step(self, actions):
        """
        Execute environment step under physical constraints & safety executor.
        """
        self.current_slot += 1
        actions = np.array(actions, dtype=float)
        centroids = self.cluster_manager.centroids

        # Diagnostics counters
        safety_interventions = 0
        blocked_infeasible = 0

        # 1. UAV Trajectory Update with Cluster Guidance & Continuous Safety Filter
        uav_velocities = []
        fly_durations = []
        hov_durations = []
        prev_positions = [u.position.copy() for u in self.uavs]

        for m, uav in enumerate(self.uavs):
            if self.trust_manager.eligibility[m] == 1 and uav.battery > MIN_BATTERY_RESERVE:
                shift = int(np.round(np.clip(actions[m, 3], -1.0, 1.0) * (self.num_clusters / 2.0)))
                c_idx = (m + shift) % self.num_clusters
                uav.assigned_cluster = c_idx

                dx_raw = float(np.clip(actions[m, 0], -1.0, 1.0))
                dy_raw = float(np.clip(actions[m, 1], -1.0, 1.0))

                if self.enable_cluster_guidance and centroids is not None:
                    g_vec = centroids[c_idx] - uav.position[:2]
                    g_norm = max(float(np.linalg.norm(g_vec)), 1e-6)
                    h_vec = np.array([dx_raw, dy_raw]) + BETA_TAR * (g_vec / g_norm)
                else:
                    h_vec = np.array([dx_raw, dy_raw])

                h_norm = max(1.0, float(np.linalg.norm(h_vec)))
                disp = uav.max_displacement * (h_vec / h_norm)

                new_x = uav.position[0] + disp[0]
                new_y = uav.position[1] + disp[1]

                # Boundary clamping (safety filter)
                clipped_x = float(np.clip(new_x, -AREA_RADIUS, AREA_RADIUS))
                clipped_y = float(np.clip(new_y, -AREA_RADIUS, AREA_RADIUS))
                if abs(clipped_x - new_x) > 1e-3 or abs(clipped_y - new_y) > 1e-3:
                    safety_interventions += 1

                uav.position[0] = clipped_x
                uav.position[1] = clipped_y
            else:
                # Ineligible / faulted UAV proposes movement -> blocked by safety filter
                if abs(actions[m, 0]) > 0.1 or abs(actions[m, 1]) > 0.1:
                    blocked_infeasible += 1

        # Continuous-path / post-step inter-UAV safe distance enforcement (C16)
        for m in range(self.num_uavs):
            for n in range(m + 1, self.num_uavs):
                diff = self.uavs[m].position[:2] - self.uavs[n].position[:2]
                dist = float(np.linalg.norm(diff))
                if dist < SAFE_INTER_UAV_DISTANCE:
                    safety_interventions += 1
                    push_dir = diff / max(dist, 1e-6) if dist > 1e-6 else np.array([1.0, 0.0])
                    shift = 0.5 * (SAFE_INTER_UAV_DISTANCE - dist + 0.5) * push_dir
                    self.uavs[m].position[0] = float(np.clip(self.uavs[m].position[0] + shift[0], -AREA_RADIUS, AREA_RADIUS))
                    self.uavs[m].position[1] = float(np.clip(self.uavs[m].position[1] + shift[1], -AREA_RADIUS, AREA_RADIUS))
                    self.uavs[n].position[0] = float(np.clip(self.uavs[n].position[0] - shift[0], -AREA_RADIUS, AREA_RADIUS))
                    self.uavs[n].position[1] = float(np.clip(self.uavs[n].position[1] - shift[1], -AREA_RADIUS, AREA_RADIUS))

        for m, uav in enumerate(self.uavs):
            step_dist = float(np.linalg.norm(uav.position[:2] - prev_positions[m][:2]))
            v_m = step_dist / SLOT_DURATION
            uav_velocities.append(v_m)
            t_fly = min(SLOT_DURATION * 0.65, step_dist / max(uav.max_displacement / SLOT_DURATION, 1.0))
            t_hov = max(SLOT_DURATION - t_fly, 0.25)
            fly_durations.append(t_fly)
            hov_durations.append(t_hov)

        # 2. Task Admission, Link Scheduling (EDF + Link Limit K_comm) & Queue Processing
        completed_tasks = 0
        completed_on_time = 0
        admitted_tasks = 0
        expired_tasks = 0
        tasks_generated = 0
        total_latency_completed = 0.0
        total_service_latency_cost = 0.0
        t_up_sum = 0.0
        t_que_sum = 0.0
        t_exe_sum = 0.0

        incoming_workloads = [0.0 for _ in range(self.num_uavs)]
        incoming_data_bits = [0.0 for _ in range(self.num_uavs)]
        active_links_per_uav = [0 for _ in range(self.num_uavs)]

        # Precompute admission willingness per UAV from actions[m, 4]
        uav_admit_cap = []
        for m in range(self.num_uavs):
            if self.trust_manager.eligibility[m] == 0 or self.uavs[m].battery <= MIN_BATTERY_RESERVE:
                uav_admit_cap.append(0)
                if actions[m, 4] > 0.0:
                    blocked_infeasible += 1
            else:
                # Map actions[m, 4] in [-1, 1] -> willingness factor in [0.25, 1.0]
                # Action near -1.0 admits very few tasks; action >= 0.0 utilizes full K_comm
                w_norm = float(np.clip((actions[m, 4] + 1.0) / 2.0, 0.0, 1.0))
                cap = max(1, int(np.ceil(self.k_comm * (0.25 + 0.75 * w_norm))))
                uav_admit_cap.append(cap)

        # Sort pending tasks by Earliest-Deadline-First (EDF) slack
        pending_indices = [idx for idx, d in enumerate(self.devices) if d.current_task is not None]
        pending_indices.sort(
            key=lambda idx: self.devices[idx].current_task['deadline'] - self.devices[idx].current_task['age']
        )

        # First pass: determine active links per UAV so equal bandwidth splitting is consistent
        dev_assignments = {}
        for idx in pending_indices:
            dev = self.devices[idx]
            task = dev.current_task
            tasks_generated += 1
            c_id = dev.cluster_id

            # Prefer eligible UAVs assigned to device's cluster, fallback to nearest eligible within coverage
            eligible_uavs = [
                m for m in range(self.num_uavs)
                if self.trust_manager.eligibility[m] == 1
                and active_links_per_uav[m] < uav_admit_cap[m]
                and np.linalg.norm(dev.position[:2] - self.uavs[m].position[:2]) <= MAX_SERVICE_RADIUS
            ]
            cluster_uavs = [m for m in eligible_uavs if self.uavs[m].assigned_cluster == c_id]
            ordered_candidates = cluster_uavs if len(cluster_uavs) > 0 else eligible_uavs

            # Sort candidates by estimated queue + distance
            ordered_candidates.sort(
                key=lambda m: (
                    (self.uavs[m].queue_backlog + incoming_workloads[m]) / max(self.uavs[m].cpu_freq, 1e6)
                    + 0.0005 * np.linalg.norm(dev.position[:2] - self.uavs[m].position[:2])
                )
            )

            chosen_m = None
            for m in ordered_candidates:
                u = self.uavs[m]
                cpu_ratio = float(np.clip(0.2 + 0.8 * ((actions[m, 2] + 1.0) / 2.0), 0.2, 1.0))
                alloc_f = u.cpu_freq * cpu_ratio
                est_que = (u.queue_backlog + incoming_workloads[m]) / max(alloc_f, 1e6)
                est_exe = task['workload'] / max(alloc_f, 1e6)
                if est_que + est_exe <= task['deadline']:
                    chosen_m = m
                    break

            if chosen_m is not None:
                dev_assignments[idx] = chosen_m
                active_links_per_uav[chosen_m] += 1

        # Second pass: compute exact rates with equal bandwidth division & evaluate completion
        for idx in pending_indices:
            dev = self.devices[idx]
            task = dev.current_task
            dev.served_this_slot = False

            if idx in dev_assignments:
                target_uav_idx = dev_assignments[idx]
                uav = self.uavs[target_uav_idx]
                admitted_tasks += 1

                # Equal bandwidth division (Eq. 45)
                n_links = max(active_links_per_uav[target_uav_idx], 1)
                bw_alloc = uav.bandwidth / n_links

                # A2G Uplink Delay T_{i,m}^{up}(t)
                t_up = self.channel_model.compute_uploading_delay(
                    task['data_size'], dev.position, uav.position, dev.tx_power, bw_alloc
                )

                # CPU Execution Delay T_{i,m}^{exe}(t)
                cpu_ratio = float(np.clip(0.2 + 0.8 * ((actions[target_uav_idx, 2] + 1.0) / 2.0), 0.2, 1.0))
                allocated_cpu = uav.cpu_freq * cpu_ratio
                eff_workload = task['workload'] * (0.7 + 0.3 * (task['data_size'] / max(TASK_DATA_SIZE, 1.0)))
                t_exe = eff_workload / max(allocated_cpu, 1e6)

                # Queueing Delay T_m^{que}(t)
                current_queue = uav.queue_backlog + incoming_workloads[target_uav_idx]
                t_que = current_queue / max(allocated_cpu, 1e6)
                incoming_workloads[target_uav_idx] += eff_workload
                incoming_data_bits[target_uav_idx] += task['data_size']

                t_tot = task['age'] + t_up + t_que + t_exe
                dev.latency = t_tot

                completed_tasks += 1
                total_latency_completed += t_tot
                total_service_latency_cost += t_tot
                t_up_sum += t_up
                t_que_sum += t_que
                t_exe_sum += t_exe

                if t_tot <= task['deadline']:
                    completed_on_time += 1
                    dev.served_this_slot = True
                else:
                    expired_tasks += 1

                dev.current_task = None
            else:
                # Task not admitted to any UAV: attempt local execution on IoT MCU (0.2 GHz)
                t_local = task['age'] + task['workload'] / dev.cpu_freq
                dev.latency = t_local
                if t_local <= task['deadline']:
                    completed_tasks += 1
                    completed_on_time += 1
                    total_latency_completed += t_local
                    total_service_latency_cost += t_local
                    t_exe_sum += (task['workload'] / dev.cpu_freq)
                    dev.served_this_slot = True
                else:
                    expired_tasks += 1
                    total_service_latency_cost += (task['deadline'] + T_MISS_PENALTY)
                dev.current_task = None

        # Generate tasks for next slot
        for dev in self.devices:
            dev.generate_task(
                self.rng,
                gen_prob=self.task_gen_prob,
                data_size_range=self.data_size_range,
                current_slot=self.current_slot,
            )

        # 3. UAV Queue Drainage & Energy Expenditure Breakdown
        total_fleet_energy = 0.0
        e_prop_sum = 0.0
        e_cpu_sum = 0.0
        e_u2u_sum = 0.0

        for m, uav in enumerate(self.uavs):
            if self.trust_manager.eligibility[m] == 1:
                cpu_ratio = float(np.clip(0.2 + 0.8 * ((actions[m, 2] + 1.0) / 2.0), 0.2, 1.0))
                allocated_cpu = uav.cpu_freq * cpu_ratio
                processed_cycles = allocated_cpu * SLOT_DURATION
                uav.queue_backlog = max(0.0, uav.queue_backlog + incoming_workloads[m] - processed_cycles)

                # Rotary-wing propulsion power (cruise + hover), compute & RX energy
                v_m = uav_velocities[m]
                p_cruise = P1_BLADE * (1.0 + 3.0 * (v_m**2) / (ROTOR_TIP_SPEED**2)) + P2_INDUCED
                p_hover = P1_BLADE + P2_INDUCED
                e_fly = p_cruise * fly_durations[m] + p_hover * hov_durations[m]
                actual_cycles = min(uav.queue_backlog + incoming_workloads[m], processed_cycles)
                e_comp = EFFECTIVE_CAPACITANCE * (allocated_cpu**2) * actual_cycles + 2.0e-6 * incoming_data_bits[m]
                e_u2u = 5.0 * SLOT_DURATION
            else:
                e_fly = (P1_BLADE + P2_INDUCED) * SLOT_DURATION * 0.5  # Safe hover hold
                e_comp = 0.0
                e_u2u = 0.0

            e_step = e_fly + e_comp + e_u2u
            uav.battery = max(0.0, uav.battery - e_step)
            uav.total_energy += e_step
            total_fleet_energy += e_step
            e_prop_sum += e_fly
            e_cpu_sum += e_comp
            e_u2u_sum += e_u2u

        # 4. Multi-Objective Reward & Realized P1 Cost Calculation
        active_tasks = max(tasks_generated, 1)
        mean_svc_lat = total_service_latency_cost / active_tasks
        mean_comp_lat = total_latency_completed / max(completed_tasks, 1)
        eta_step = completed_on_time / active_tasks

        # Step reward (aligned with P1: latency, energy, deadline completion, safety)
        r_latency = -1.2 * OMEGA_T * mean_svc_lat
        r_energy = -1.0 * OMEGA_E * (total_fleet_energy / (self.num_uavs * 200.0))
        r_task = 0.15 * completed_on_time - 0.18 * expired_tasks - 0.03 * (safety_interventions + blocked_infeasible)

        reward = r_latency + r_energy + r_task
        rewards = np.full(self.n_agents, reward, dtype=np.float32)

        done = (self.current_slot >= NUM_TIME_SLOTS)
        next_obs, next_state = self._get_obs_and_state()

        info = {
            'completed_tasks': completed_on_time,
            'completed_total': completed_tasks,
            'admitted_tasks': admitted_tasks,
            'expired_tasks': expired_tasks,
            'tasks_generated': tasks_generated,
            'deadline_violations': expired_tasks,
            'total_latency': total_latency_completed,
            'total_service_latency_cost': total_service_latency_cost,
            'mean_completed_latency': mean_comp_lat,
            'mean_service_latency': mean_svc_lat,
            't_up_sum': t_up_sum,
            't_que_sum': t_que_sum,
            't_exe_sum': t_exe_sum,
            'total_energy': total_fleet_energy,
            'e_prop': e_prop_sum,
            'e_cpu': e_cpu_sum,
            'e_u2u': e_u2u_sum,
            'safety_interventions': safety_interventions,
            'blocked_infeasible': blocked_infeasible,
            'active_links': active_links_per_uav,
            'queue_backlogs': [float(u.queue_backlog) for u in self.uavs],
            'eligibility': self.trust_manager.eligibility.copy(),
            'tau': self.trust_manager.tau.copy(),
            'phi': self.trust_manager.phi.copy(),
        }

        return next_obs, next_state, rewards, done, info
