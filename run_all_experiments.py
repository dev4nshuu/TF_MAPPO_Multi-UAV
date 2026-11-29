"""
run_all_experiments.py
======================
Master reproducible experiment runner for all Section V evaluations (main.pdf)
and all TA-requested comparative/sensitivity experiments.

Runs:
  Phase 1: Spatial Clustering & Geometric Selection (C in {2, 4, 6, 8, 12})
  Phase 2: Multi-Seed Training & Held-Out Evaluation of ALL 9 Algorithms:
           TF-MAPPO, Standard_MAPPO, IPPO, MADDPG, MATD3, A3C, IDDPG,
           Mobile_Greedy_EDF, Random_Feasible
  Phase 3: Cluster Count Influence & Interaction Study
  Phase 4: Detailed Trajectory, Uplink Occupancy, Queue, Latency/Energy Decomp,
           Fault/Cert Recovery Timeline, Ablation Study & Inference Runtime
  Phase 5: TA-Requested Experiments:
           - Training curves vs Episode for varying N={40,60,80,100} (M=5 fixed)
           - Training curves vs Episode for varying M={3,4,5,6} (N=100 fixed)
           - 3-Panel Sensitivity (Bandwidth, Task Arrival Rate, TX Power) across algos
           - Task Size (MB) Grouped Bar Comparison (Task Latency & Total UAV Energy)
"""

import os
import sys
import json
import time
import argparse
import numpy as np
import torch
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

_MP_CTX = mp.get_context("spawn")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config as _cfg
from src.env import MultiUAVMECEnv
from src.agent_factory import make_agent
from src.buffer import RolloutBuffer
from src.metrics import MetricTracker

LOG_DIR = _cfg.LOG_DIR
CKPT_DIR = _cfg.CHECKPOINT_DIR
TRAJ_DIR = os.path.join("results", "trajectories")
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(CKPT_DIR, exist_ok=True)
os.makedirs(TRAJ_DIR, exist_ok=True)

ALL_METHODS = [
    "TF-MAPPO",
    "Standard_MAPPO",
    "IPPO",
    "MADDPG",
    "MATD3",
    "A3C",
    "IDDPG",
    "Mobile_Greedy_EDF",
    "Random_Feasible",
]


def _silhouette_score(positions, labels):
    """Pure-NumPy mean silhouette coefficient s(C)."""
    n = len(positions)
    unique = np.unique(labels)
    if len(unique) <= 1 or len(unique) >= n:
        return 0.0
    dists = np.linalg.norm(positions[:, None, :] - positions[None, :, :], axis=2)
    s_vals = np.zeros(n)
    for i in range(n):
        c_i = labels[i]
        same = (labels == c_i)
        same_count = np.sum(same) - 1
        if same_count <= 0:
            s_vals[i] = 0.0
            continue
        a_i = np.sum(dists[i, same]) / same_count
        b_i = np.inf
        for c_other in unique:
            if c_other == c_i:
                continue
            other = (labels == c_other)
            b_i = min(b_i, float(np.mean(dists[i, other])))
        s_vals[i] = (b_i - a_i) / max(a_i, b_i, 1e-9)
    return float(np.mean(s_vals))


# =========================================================================
# PHASE 1: SPATIAL CLUSTERING & GEOMETRIC SELECTION (Sec V-C)
# =========================================================================
def run_clustering_study(num_iot=_cfg.NUM_USERS, seed=42):
    print("\n[Phase 1] Running Spatial Clustering & Geometric Selection (K={2,4,6,8,12})...")
    env = MultiUAVMECEnv(num_users=num_iot, num_uavs=_cfg.NUM_UAVS, num_clusters=4, seed=seed)
    positions = np.array([d.position[:2] for d in env.devices], dtype=float)
    candidates = [2, 4, 6, 8, 12]
    results = []

    for c in candidates:
        best_inertia = np.inf
        best_centroids = None
        best_assign = None
        for r in range(20):
            from src.clustering import WorkloadAwareClusterManager
            cm = WorkloadAwareClusterManager(n_clusters=c, lambda_w=0.0, random_state=seed + r)
            centroids, assign = cm.fit_clusters(env.devices)
            inertia = float(np.sum([
                np.sum((positions[assign == k] - centroids[k]) ** 2)
                for k in range(c) if np.any(assign == k)
            ]))
            if inertia < best_inertia:
                best_inertia = inertia
                best_centroids = centroids.copy()
                best_assign = assign.copy()

        sil = _silhouette_score(positions, best_assign)
        r_max = float(max(
            np.max(np.linalg.norm(positions[best_assign == k] - best_centroids[k], axis=1))
            for k in range(c) if np.any(best_assign == k)
        ))
        results.append({
            'C': c,
            'inertia': best_inertia,
            'silhouette': sil,
            'r_max': r_max,
            'meets_r_plan': bool(r_max <= _cfg.PLANNING_RADIUS),
            'centroids': best_centroids.tolist(),
        })
        print(f"  C={c:2d} | Inertia={best_inertia:10.1f} | Silhouette={sil:.3f} | r_max={r_max:.1f}m | <=R_plan: {r_max <= _cfg.PLANNING_RADIUS}")

    plan_valid = [r for r in results if r['meets_r_plan']]
    if plan_valid:
        c_geo = max(plan_valid, key=lambda r: r['silhouette'])['C']
    else:
        c_geo = min(results, key=lambda r: (r['r_max'], -r['silhouette'], r['C']))['C']

    out = {
        'R_plan': _cfg.PLANNING_RADIUS,
        'C_geo': c_geo,
        'candidates': results,
        'device_positions': positions.tolist(),
    }
    with open(os.path.join(LOG_DIR, "clustering_analysis.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"  Selected C_geo = {c_geo}")
    return out


# =========================================================================
# HELPER: TRAIN + EVALUATE ONE (METHOD, SEED) WORKER
# =========================================================================
def _train_and_eval_worker(task):
    torch.set_num_threads(2)
    method = task['method']
    seed = task['seed']
    total_steps = task['total_steps']
    num_uavs = task.get('num_uavs', _cfg.NUM_UAVS)
    num_iot = task.get('num_iot', _cfg.NUM_USERS)
    num_clusters = task.get('num_clusters', _cfg.NUM_CLUSTERS)
    eval_episodes = task.get('eval_episodes', 12)
    enable_guidance = task.get('enable_cluster_guidance', True)
    enable_tf = task.get('enable_trust_fault_checks', True)
    save_tag = task.get('save_tag', method.replace(" ", "_"))
    write_logs = task.get('write_logs', True)

    np.random.seed(seed)
    torch.manual_seed(seed)

    env = MultiUAVMECEnv(
        num_users=num_iot,
        num_uavs=num_uavs,
        num_clusters=num_clusters,
        enable_cluster_guidance=enable_guidance,
        enable_trust_fault_checks=enable_tf,
        seed=seed,
    )
    agent = make_agent(
        method=method,
        obs_dim=env.local_obs_dim,
        state_dim=env.global_state_dim,
        action_dim=env.agent_action_dim,
        n_agents=env.n_agents,
        device='cpu',
    )

    is_heuristic = method in ["Mobile_Greedy_EDF", "Random_Feasible", "Greedy", "Random", "Local"]
    is_off_policy = hasattr(agent, 'push_transition')

    buffer = RolloutBuffer(
        rollout_length=_cfg.MAPPO_ROLLOUT_LENGTH,
        n_agents=env.n_agents,
        obs_dim=env.local_obs_dim,
        state_dim=env.global_state_dim,
        action_dim=env.agent_action_dim,
        action_mask_dim=env.agent_action_dim,
    )

    ep_history = []
    step_history = []

    if not is_heuristic and total_steps > 0:
        ep_tracker = MetricTracker()
        obs, state = env.reset(seed=seed)
        global_step = 0
        ep_num = 0
        best_j_p1 = 1e9
        out_dir = os.path.join(CKPT_DIR, f"{save_tag}_seed{seed}")
        os.makedirs(out_dir, exist_ok=True)

        while global_step < total_steps:
            for _ in range(_cfg.MAPPO_ROLLOUT_LENGTH):
                global_step += 1
                action_mask = env.get_action_mask()
                actions, log_probs, values = agent.get_actions(obs, state, action_mask=action_mask)
                next_obs, next_state, rewards, done, info = env.step(actions)

                if is_off_policy:
                    agent.push_transition(obs, state, actions, rewards, next_obs, next_state, done)
                    if global_step % 40 == 0:
                        agent.update(n_updates=1)
                else:
                    buffer.insert(obs, state, actions, log_probs, rewards, float(done), values, action_masks=action_mask)

                ep_tracker.update_step(env, rewards, info)

                if write_logs and save_tag == "TF-MAPPO" and seed == 42:
                    step_history.append({
                        'step': global_step,
                        'reward': float(np.mean(rewards)),
                        'avg_latency': float(info.get('mean_completed_latency', 0.0)),
                        'service_latency': float(info.get('mean_service_latency', 0.0)),
                        'total_energy': float(info.get('total_energy', 0.0)),
                    })

                obs, state = next_obs, next_state

                if done:
                    ep_num += 1
                    s = ep_tracker.get_episode_summary()
                    ep_history.append({
                        'episode': ep_num,
                        'step': global_step,
                        'j_p1': s['j_p1'],
                        'avg_reward': s['avg_reward'],
                        'avg_latency': s['avg_latency'],
                        'service_latency': s['service_latency'],
                        'ep_energy_kj': s['ep_energy_kj'],
                        'completion_ratio_pct': s['completion_ratio_pct'],
                    })
                    if s['j_p1'] < best_j_p1:
                        best_j_p1 = s['j_p1']
                        agent.save(os.path.join(out_dir, "best_model.pt"))
                        if save_tag == "TF-MAPPO" and seed == 42:
                            agent.save(os.path.join(CKPT_DIR, "MAPPO_seed42", "best_model.pt"))
                            agent.save(os.path.join(CKPT_DIR, "best_model.pt"))
                    ep_tracker.reset()
                    obs, state = env.reset()

                if global_step >= total_steps:
                    break

            if not is_off_policy and buffer.step == _cfg.MAPPO_ROLLOUT_LENGTH:
                with torch.no_grad():
                    last_values = agent.get_values(state)
                buffer.compute_gae(last_values, float(done))
                agent.update(buffer)
                buffer.reset()

        agent.save(os.path.join(out_dir, "final_model.pt"))
        if save_tag == "TF-MAPPO" and seed == 42:
            agent.save(os.path.join(CKPT_DIR, "MAPPO_seed42", "final_model.pt"))
            agent.save(os.path.join(CKPT_DIR, "final_model.pt"))
        best_path = os.path.join(out_dir, "best_model.pt")
        if os.path.exists(best_path):
            agent.load(best_path)

    # Save training logs if requested
    if write_logs and len(ep_history) > 0:
        with open(os.path.join(LOG_DIR, f"{save_tag}_seed{seed}_episodes.jsonl"), "w") as f:
            for row in ep_history:
                f.write(json.dumps(row) + "\n")
    if write_logs and len(step_history) > 0:
        with open(os.path.join(LOG_DIR, "training_metrics.jsonl"), "w") as f:
            for row in step_history:
                f.write(json.dumps(row) + "\n")

    # Held-out deterministic evaluation
    eval_summaries = []
    infer_times_ms = []
    for ep in range(eval_episodes):
        ev = MultiUAVMECEnv(
            num_users=num_iot,
            num_uavs=num_uavs,
            num_clusters=num_clusters,
            enable_cluster_guidance=enable_guidance,
            enable_trust_fault_checks=enable_tf,
            seed=9000 + ep,
        )
        obs, state = ev.reset(seed=9000 + ep)
        tr = MetricTracker()
        for _ in range(_cfg.NUM_TIME_SLOTS):
            t0 = time.perf_counter()
            mask = ev.get_action_mask()
            act, _, _ = agent.get_actions(obs, state, action_mask=mask, deterministic=True)
            infer_times_ms.append((time.perf_counter() - t0) * 1000.0)
            obs, state, rew, done, info = ev.step(act)
            tr.update_step(ev, rew, info)
            if done:
                break
        eval_summaries.append(tr.get_episode_summary())

    agg = {k: float(np.mean([s[k] for s in eval_summaries])) for k in eval_summaries[0].keys()}
    agg['inference_ms_mean'] = float(np.mean(infer_times_ms))
    agg['inference_ms_p95'] = float(np.percentile(infer_times_ms, 95))
    agg['ep_history'] = ep_history
    return {
        'method': method,
        'save_tag': save_tag,
        'seed': seed,
        'eval': agg,
    }


def _aggregate_seed_results(method, seed_outputs, total_steps):
    evals = [r['eval'] for r in seed_outputs]
    def _ci(k):
        return MetricTracker.compute_confidence_interval([e[k] for e in evals])
    return {
        'method': method,
        'num_seeds': len(seed_outputs),
        'total_steps_per_seed': total_steps,
        'metrics_ci95': {
            'j_p1': _ci('j_p1'),
            'completion_ratio_pct': _ci('completion_ratio_pct'),
            'latency_s': _ci('avg_latency'),
            'service_latency_s': _ci('service_latency'),
            'energy_j': _ci('avg_energy'),
            'ep_energy_kj': _ci('ep_energy_kj'),
            'e_prop_kj': _ci('e_prop_kj'),
            'e_cpu_kj': _ci('e_cpu_kj'),
            'e_u2u_kj': _ci('e_u2u_kj'),
            't_up_avg': _ci('t_up_avg'),
            't_que_avg': _ci('t_que_avg'),
            't_exe_avg': _ci('t_exe_avg'),
            'trajectory_distance_m': _ci('trajectory_distance_m'),
            'safety_interventions': _ci('safety_interventions'),
            'blocked_infeasible': _ci('blocked_infeasible'),
            'inference_ms_mean': _ci('inference_ms_mean'),
            'inference_ms_p95': _ci('inference_ms_p95'),
            'tasks_generated': _ci('tasks_generated'),
            'tasks_admitted': _ci('tasks_admitted'),
            'tasks_completed_on_time': _ci('tasks_completed_on_time'),
            'tasks_expired': _ci('tasks_expired'),
        }
    }


# =========================================================================
# PHASE 2: ALL 9 BASELINES MULTI-SEED TRAINING & EVALUATION
# =========================================================================
def run_all_baselines(total_steps=20000, seeds=(42, 43, 44), max_workers=4):
    print(f"\n[Phase 2] Running Multi-Seed Training & Evaluation across {len(ALL_METHODS)} Methods ({total_steps:,} steps/seed, {len(seeds)} seeds)...")
    tasks = []
    for m in ALL_METHODS:
        for s in seeds:
            tasks.append({
                'method': m,
                'seed': s,
                'total_steps': total_steps,
                'num_uavs': _cfg.NUM_UAVS,
                'num_iot': _cfg.NUM_USERS,
                'num_clusters': _cfg.NUM_CLUSTERS,
                'eval_episodes': 5,
                'save_tag': m,
                'write_logs': True,
            })

    by_method = {m: [] for m in ALL_METHODS}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=_MP_CTX) as pool:
        futs = {pool.submit(_train_and_eval_worker, t): t for t in tasks}
        for fut in as_completed(futs):
            res = fut.result()
            m = res['method']
            by_method[m].append(res)
            e = res['eval']
            print(f"  Done [{m:18s} | Seed {res['seed']}] -> J_P1={e['j_p1']:.3f} | eta={e['completion_ratio_pct']:5.1f}% | T_avg={e['avg_latency']:.3f}s | T_svc={e['service_latency']:.3f}s | E={e['ep_energy_kj']:.1f}kJ")

    summary_all = {}
    for m in ALL_METHODS:
        agg = _aggregate_seed_results(m, by_method[m], total_steps)
        summary_all[m] = agg
        with open(os.path.join(LOG_DIR, f"{m}_multi_seed_results.json"), "w") as f:
            json.dump(agg, f, indent=2)
        if m == "TF-MAPPO":
            with open(os.path.join(LOG_DIR, "MAPPO_multi_seed_results.json"), "w") as f:
                json.dump(agg, f, indent=2)
        elif m == "Mobile_Greedy_EDF":
            with open(os.path.join(LOG_DIR, "Greedy_multi_seed_results.json"), "w") as f:
                json.dump(agg, f, indent=2)

    with open(os.path.join(LOG_DIR, "all_baselines_comparison.json"), "w") as f:
        json.dump(summary_all, f, indent=2)
    print(f"  [Phase 2 complete in {time.time()-t0:.1f}s]")
    return summary_all


# =========================================================================
# PHASE 3: CLUSTER COUNT INFLUENCE & INTERACTION STUDY (Sec V-E)
# =========================================================================
def run_cluster_count_study(c_geo, total_steps=12000, seeds=(42, 43), max_workers=4):
    print("\n[Phase 3] Running Spatial Cluster Count Study C in {2,4,6,8,12} + Interaction Study...")
    c_list = sorted(list(set([2, 4, 6, 8, 12, c_geo])))
    tasks = [
        {
            'method': 'TF-MAPPO',
            'seed': s,
            'total_steps': total_steps,
            'num_uavs': _cfg.NUM_UAVS,
            'num_iot': _cfg.NUM_USERS,
            'num_clusters': c,
            'eval_episodes': 4,
            'save_tag': f"ClusterStudy_C{c}",
            'write_logs': False,
        }
        for c in c_list for s in seeds
    ]

    by_c = {c: [] for c in c_list}
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=_MP_CTX) as pool:
        futs = {pool.submit(_train_and_eval_worker, t): t for t in tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            by_c[t['num_clusters']].append(fut.result())

    cluster_results = []
    for c in c_list:
        agg = _aggregate_seed_results(f"TF-MAPPO (C={c})", by_c[c], total_steps)
        cluster_results.append({
            'C': c,
            'j_p1': agg['metrics_ci95']['j_p1'],
            'completion_ratio_pct': agg['metrics_ci95']['completion_ratio_pct'],
            'latency_s': agg['metrics_ci95']['latency_s'],
            'service_latency_s': agg['metrics_ci95']['service_latency_s'],
            'ep_energy_kj': agg['metrics_ci95']['ep_energy_kj'],
        })
        print(f"  C={c:2d} -> J_P1={agg['metrics_ci95']['j_p1']['mean']:.3f} | eta={agg['metrics_ci95']['completion_ratio_pct']['mean']:.1f}%")

    c_val = min(cluster_results, key=lambda r: r['j_p1']['mean'])['C']
    interaction_cs = sorted(list(set([4, c_geo, c_val])))
    inter_tasks = [
        {
            'method': m,
            'seed': s,
            'total_steps': total_steps,
            'num_uavs': _cfg.NUM_UAVS,
            'num_iot': _cfg.NUM_USERS,
            'num_clusters': c,
            'eval_episodes': 4,
            'save_tag': f"Inter_{m}_C{c}",
            'write_logs': False,
        }
        for m in ["TF-MAPPO", "Standard_MAPPO", "Mobile_Greedy_EDF"]
        for c in interaction_cs
        for s in seeds
    ]
    inter_map = {(m, c): [] for m in ["TF-MAPPO", "Standard_MAPPO", "Mobile_Greedy_EDF"] for c in interaction_cs}
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=_MP_CTX) as pool:
        futs = {pool.submit(_train_and_eval_worker, t): t for t in inter_tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            inter_map[(t['method'], t['num_clusters'])].append(fut.result())

    interaction_out = {}
    for (m, c), outs in inter_map.items():
        agg = _aggregate_seed_results(m, outs, total_steps)
        interaction_out[f"{m}_C{c}"] = {
            'method': m,
            'C': c,
            'j_p1': agg['metrics_ci95']['j_p1'],
            'completion_ratio_pct': agg['metrics_ci95']['completion_ratio_pct'],
            'service_latency_s': agg['metrics_ci95']['service_latency_s'],
        }

    out = {
        'C_geo': c_geo,
        'C_val': c_val,
        'cluster_sweep': cluster_results,
        'interaction_cs': interaction_cs,
        'interaction': interaction_out,
    }
    with open(os.path.join(LOG_DIR, "cluster_count_study.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"  Selected C_val = {c_val}")
    return out


# =========================================================================
# PHASE 4: DETAILED TRACE, FAULT RECOVERY & ABLATIONS (Sec V-F, V-G, V-H)
# =========================================================================
def run_trace_and_ablations(total_steps=15000, seeds=(42, 43), max_workers=4):
    print("\n[Phase 4] Running Detailed Episode Trace (Fault/Cert Recovery, Uplink, Queue) + Ablation Study...")
    env = MultiUAVMECEnv(num_users=_cfg.NUM_USERS, num_uavs=_cfg.NUM_UAVS, num_clusters=_cfg.NUM_CLUSTERS, seed=42)
    agent = make_agent("TF-MAPPO", env.local_obs_dim, env.global_state_dim, env.agent_action_dim, env.n_agents)
    ckpt = os.path.join(CKPT_DIR, "TF-MAPPO_seed42", "best_model.pt")
    if os.path.exists(ckpt):
        agent.load(ckpt)

    obs, state = env.reset(seed=42)
    # Disable random faults so we can inject a clean controlled fault & cert expiry event
    env.trust_manager.fault_prob = 0.0

    trace = {
        'slots': [],
        'eligibility': [],
        'tau_uav0': [],
        'phi_uav1': [],
        'active_links': [],
        'queue_backlogs': [],
        'completion_ratio_pct': [],
        'uav_positions': [],
    }
    tr = MetricTracker()
    for t in range(1, 201):
        # Inject UAV-0 certificate expiry at t=60, renew at t=75
        if t == 60:
            env.trust_manager.certificates[0].signature_valid = False
        if t == 75:
            env.trust_manager.renew_uav_certificate(0, t)

        # Inject UAV-1 operational hardware fault at t=110, recover at t=125
        if t == 110:
            env.trust_manager.set_uav_fault(1, is_faulty=True, current_slot=t)
        if t == 125:
            env.trust_manager.set_uav_fault(1, is_faulty=False, current_slot=t)

        mask = env.get_action_mask()
        act, _, _ = agent.get_actions(obs, state, action_mask=mask)
        obs, state, rew, done, info = env.step(act)
        tr.update_step(env, rew, info)

        trace['slots'].append(t)
        trace['eligibility'].append(info['eligibility'].tolist())
        trace['tau_uav0'].append(int(info['tau'][0]))
        trace['phi_uav1'].append(int(info['phi'][1]))
        trace['active_links'].append(info['active_links'])
        trace['queue_backlogs'].append([q / 1e9 for q in info['queue_backlogs']])
        trace['completion_ratio_pct'].append(
            float(info['completed_tasks'] / max(info['tasks_generated'], 1) * 100.0)
        )
        trace['uav_positions'].append([u.position.tolist() for u in env.uavs])

    # Save trajectory .npz compatible with plot_ieee.py P8
    uav_traj = np.array(trace['uav_positions'])  # (T, M, 3)
    iot_pos = np.array([d.position[:2] for d in env.devices])
    np.savez(
        os.path.join(TRAJ_DIR, "flight_path_final.npz"),
        uav_trajectories=uav_traj,
        iot_positions=iot_pos,
        cluster_centroids=env.cluster_manager.centroids,
        cluster_assignments=env.cluster_manager.cluster_assignments,
    )

    # Ablations
    ablations = [
        {'name': 'Full TF-MAPPO', 'method': 'TF-MAPPO', 'enable_cluster_guidance': True, 'enable_trust_fault_checks': True},
        {'name': 'No Action Mask', 'method': 'Standard_MAPPO', 'enable_cluster_guidance': True, 'enable_trust_fault_checks': True},
        {'name': 'No Cluster Guidance', 'method': 'TF-MAPPO', 'enable_cluster_guidance': False, 'enable_trust_fault_checks': True},
        {'name': 'Independent Critic (IPPO)', 'method': 'IPPO', 'enable_cluster_guidance': True, 'enable_trust_fault_checks': True},
        {'name': 'No Trust/Fault Checks', 'method': 'TF-MAPPO', 'enable_cluster_guidance': True, 'enable_trust_fault_checks': False},
    ]
    abl_tasks = [
        {
            'ablation_name': ab['name'],
            'method': ab['method'],
            'seed': s,
            'total_steps': total_steps,
            'enable_cluster_guidance': ab['enable_cluster_guidance'],
            'enable_trust_fault_checks': ab['enable_trust_fault_checks'],
            'eval_episodes': 5,
            'save_tag': f"Abl_{idx}",
            'write_logs': False,
        }
        for idx, ab in enumerate(ablations) for s in seeds
    ]
    by_ab = {ab['name']: [] for ab in ablations}
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=_MP_CTX) as pool:
        futs = {pool.submit(_train_and_eval_worker, t): t for t in abl_tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            by_ab[t['ablation_name']].append(fut.result())

    ablation_summary = {}
    for ab in ablations:
        agg = _aggregate_seed_results(ab['name'], by_ab[ab['name']], total_steps)
        ablation_summary[ab['name']] = agg['metrics_ci95']

    out = {
        'trace': trace,
        'k_comm': _cfg.K_COMM_LIMIT,
        'ablations': ablation_summary,
    }
    with open(os.path.join(LOG_DIR, "detailed_trace_and_ablation.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("  [Phase 4 complete]")
    return out


# =========================================================================
# PHASE 5: TA-REQUESTED EXPERIMENTS (Images 3 & 4)
# =========================================================================
def _eval_sweep_condition(method, ckpt_paths, env_kwargs, eval_episodes=3):
    torch.set_num_threads(2)
    env0 = MultiUAVMECEnv(**env_kwargs, seed=8000)
    lats, svcs, engs, etas = [], [], [], []

    for s_idx, ckpt_path in enumerate(ckpt_paths):
        agent = make_agent(method, env0.local_obs_dim, env0.global_state_dim, env0.agent_action_dim, env0.n_agents)
        if ckpt_path and os.path.exists(ckpt_path):
            agent.load(ckpt_path)

        for ep in range(eval_episodes):
            ev = MultiUAVMECEnv(**env_kwargs, seed=8000 + ep)
            obs, state = ev.reset(seed=8000 + ep)
            tr = MetricTracker()
            for _ in range(_cfg.NUM_TIME_SLOTS):
                mask = ev.get_action_mask()
                act, _, _ = agent.get_actions(obs, state, action_mask=mask, deterministic=True)
                obs, state, rew, done, info = ev.step(act)
                tr.update_step(ev, rew, info)
                if done:
                    break
            s = tr.get_episode_summary()
            lats.append(s['avg_latency'])
            svcs.append(s['service_latency'])
            engs.append(s['ep_energy_kj'])
            etas.append(s['completion_ratio_pct'])

    return {
        'latency_mean': float(np.mean(lats)),
        'latency_std': float(np.std(lats)),
        'svc_latency_mean': float(np.mean(svcs)),
        'energy_kj_mean': float(np.mean(engs)),
        'energy_kj_std': float(np.std(engs)),
        'eta_mean': float(np.mean(etas)),
    }


def run_ta_experiments(total_steps_curve=15000, seeds=(42, 43), max_workers=4):
    print("\n[Phase 5] Running TA-Requested Experiments (Varying N, Varying M, 3-Panel Sensitivity, Task Size Bars)...")

    # 5A. Varying Number of IoT Nodes N in {40, 60, 80, 100} with fixed M = 5 UAVs
    n_values = [40, 60, 80, 100]
    n_tasks = [
        {
            'method': 'TF-MAPPO',
            'seed': s,
            'total_steps': total_steps_curve,
            'num_uavs': 5,
            'num_iot': n_val,
            'num_clusters': 5,
            'eval_episodes': 4,
            'save_tag': f"TA_N{n_val}",
            'write_logs': False,
        }
        for n_val in n_values for s in seeds
    ]
    n_curves = {str(n_val): [] for n_val in n_values}
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=_MP_CTX) as pool:
        futs = {pool.submit(_train_and_eval_worker, t): t for t in n_tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            res = fut.result()
            n_curves[str(t['num_iot'])].append(res['eval']['ep_history'])

    # 5B. Varying Number of UAVs M in {3, 4, 5, 6} with fixed N = 100 IoT Nodes
    m_values = [3, 4, 5, 6]
    m_tasks = [
        {
            'method': 'TF-MAPPO',
            'seed': s,
            'total_steps': total_steps_curve,
            'num_uavs': m_val,
            'num_iot': 100,
            'num_clusters': min(5, m_val),
            'eval_episodes': 4,
            'save_tag': f"TA_M{m_val}",
            'write_logs': False,
        }
        for m_val in m_values for s in seeds
    ]
    m_curves = {str(m_val): [] for m_val in m_values}
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=_MP_CTX) as pool:
        futs = {pool.submit(_train_and_eval_worker, t): t for t in m_tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            res = fut.result()
            m_curves[str(t['num_uavs'])].append(res['eval']['ep_history'])

    # 5C. 3-Panel Sensitivity Comparison + Task Size Grouped Bar Comparison across representative algos
    sweep_methods = [
        "TF-MAPPO",
        "Standard_MAPPO",
        "IPPO",
        "MADDPG",
        "MATD3",
        "A3C",
        "IDDPG",
        "Mobile_Greedy_EDF",
        "Random_Feasible",
    ]
    ckpt_map = {
        m: [os.path.join(CKPT_DIR, f"{m}_seed{s}", "best_model.pt") for s in [42, 43, 44]]
        for m in sweep_methods
    }

    bw_vals = [5.0, 10.0, 15.0, 20.0, 25.0]  # MHz
    arr_vals = [0.15, 0.25, 0.35, 0.45, 0.55]  # tasks/slot
    pwr_vals = [10, 15, 20, 25, 30]  # dBm
    task_sizes_mb = [0.5, 1.0, 1.5, 2.0]  # Mbits

    sweep_jobs = []
    for m in sweep_methods:
        for bw in bw_vals:
            sweep_jobs.append(('bw', bw, m, {'bandwidth_hz': bw * 1e6}))
        for ar in arr_vals:
            sweep_jobs.append(('arr', ar, m, {'task_gen_prob': ar}))
        for pw in pwr_vals:
            sweep_jobs.append(('pwr', pw, m, {'iot_tx_power_dbm': pw}))
        for ts in task_sizes_mb:
            sweep_jobs.append(('tsize', ts, m, {'data_size_range': (ts * 0.8e6, ts * 1.2e6)}))

    sweep_results = {'bw': {}, 'arr': {}, 'pwr': {}, 'tsize': {}}
    with ProcessPoolExecutor(max_workers=max_workers, mp_context=_MP_CTX) as pool:
        futs = {
            pool.submit(_eval_sweep_condition, m, ckpt_map[m], kw, 2): (kind, val, m)
            for (kind, val, m, kw) in sweep_jobs
        }
        for fut in as_completed(futs):
            kind, val, m = futs[fut]
            sweep_results[kind].setdefault(m, {})[str(val)] = fut.result()

    # Reformat cleanly
    ta_out = {
        'varying_iot': {'N_values': n_values, 'M_fixed': 5, 'curves': n_curves},
        'varying_uavs': {'M_values': m_values, 'N_fixed': 100, 'curves': m_curves},
        'sensitivity': {
            'methods': sweep_methods,
            'bandwidth_mhz': bw_vals,
            'arrival_rate': arr_vals,
            'tx_power_dbm': pwr_vals,
            'data': {
                'bw': sweep_results['bw'],
                'arr': sweep_results['arr'],
                'pwr': sweep_results['pwr'],
            }
        },
        'task_size_bars': {
            'methods': sweep_methods,
            'task_sizes_mb': task_sizes_mb,
            'data': sweep_results['tsize'],
        }
    }

    with open(os.path.join(LOG_DIR, "ta_experiments.json"), "w") as f:
        json.dump(ta_out, f, indent=2)

    # Also update eval_sweeps.json for plot_ieee.py compatibility
    eval_sweeps = {
        'P2': {
            'x': n_values,
            'y': [float(np.mean([c[-1]['avg_latency'] for c in n_curves[str(n)]])) for n in n_values],
            'yerr': [float(np.std([c[-1]['avg_latency'] for c in n_curves[str(n)]])) for n in n_values],
            'xlabel': 'Number of IoT Devices ($N$)',
            'ylabel': 'Average Task Latency (s)',
            'title': 'Average Task Latency vs. Number of IoT Devices',
        },
        'P3': {
            'x': m_values,
            'y': [float(np.mean([c[-1]['avg_latency'] for c in m_curves[str(m)]])) for m in m_values],
            'yerr': [float(np.std([c[-1]['avg_latency'] for c in m_curves[str(m)]])) for m in m_values],
            'xlabel': 'Number of UAVs ($M$)',
            'ylabel': 'Average Task Latency (s)',
            'title': 'Average Task Latency vs. Number of UAVs',
        },
        'P10': {
            'x_labels': [f"{ts:.1f}" for ts in task_sizes_mb],
            'y': [sweep_results['tsize']['TF-MAPPO'][str(ts)]['latency_mean'] for ts in task_sizes_mb],
            'yerr': [sweep_results['tsize']['TF-MAPPO'][str(ts)]['latency_std'] for ts in task_sizes_mb],
            'xlabel': 'Task Data Size (Mbits)',
            'ylabel': 'Average Task Latency (s)',
            'title': 'Task Latency vs. Task Size',
        },
        'P11': {
            'x': pwr_vals,
            'y': [sweep_results['pwr']['TF-MAPPO'][str(pw)]['latency_mean'] for pw in pwr_vals],
            'yerr': [sweep_results['pwr']['TF-MAPPO'][str(pw)]['latency_std'] for pw in pwr_vals],
            'xlabel': 'IoT Transmission Power (dBm)',
            'ylabel': 'Average Task Latency (s)',
            'title': 'Task Latency vs. TX Power',
        },
    }
    with open(os.path.join(LOG_DIR, "eval_sweeps.json"), "w") as f:
        json.dump(eval_sweeps, f, indent=2)

    print("  [Phase 5 complete]")
    return ta_out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=8000)
    parser.add_argument("--seeds", type=int, default=3)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--phase", type=str, default="all", help="Comma-separated phases 1,2,3,4,5 or all")
    args = parser.parse_args()

    phases = ["1", "2", "3", "4", "5"] if args.phase == "all" else [p.strip() for p in args.phase.split(",")]
    seed_list = tuple(42 + i for i in range(args.seeds))

    c_geo = 6
    if "1" in phases:
        c_study = run_clustering_study()
        c_geo = c_study['C_geo']
    elif os.path.exists(os.path.join(LOG_DIR, "clustering_analysis.json")):
        with open(os.path.join(LOG_DIR, "clustering_analysis.json")) as f:
            c_geo = json.load(f)['C_geo']

    if "2" in phases:
        run_all_baselines(total_steps=args.steps, seeds=seed_list, max_workers=args.workers)
    if "3" in phases:
        run_cluster_count_study(c_geo=c_geo, total_steps=max(6000, int(args.steps * 0.75)), seeds=seed_list[:2], max_workers=args.workers)
    if "4" in phases:
        run_trace_and_ablations(total_steps=max(6000, int(args.steps * 0.75)), seeds=seed_list[:2], max_workers=args.workers)
    if "5" in phases:
        run_ta_experiments(total_steps_curve=max(6000, int(args.steps * 0.75)), seeds=seed_list[:2], max_workers=args.workers)
    print("\nREQUESTED PHASES COMPLETE!")
