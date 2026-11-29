"""
Training Script — Trust- and Fault-Aware Action-Masked MAPPO & Baselines
=========================================================================
Supports all compared methods:
  TF-MAPPO (MAPPO), Standard_MAPPO (MAPPO_NoMask), IPPO, MADDPG, MATD3,
  A3C, IDDPG, Mobile_Greedy_EDF (Greedy), Random_Feasible (Random), Local.
Runs multi-seed training + held-out evaluation and computes 95% CIs.
"""

import os
import sys
import argparse
import time
import json
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config as _cfg
from src.env import MultiUAVMECEnv
from src.agent_factory import make_agent
from src.buffer import RolloutBuffer
from src.metrics import MetricTracker


def evaluate_policy(agent, num_uavs, num_iot, num_clusters, eval_episodes=10, eval_seed=9000):
    """Evaluate trained/heuristic policy on fixed held-out episodes."""
    ep_summaries = []
    infer_times_ms = []

    for ep in range(eval_episodes):
        env = MultiUAVMECEnv(
            num_users=num_iot,
            num_uavs=num_uavs,
            num_clusters=num_clusters,
            seed=eval_seed + ep,
        )
        obs, state = env.reset(seed=eval_seed + ep)
        tracker = MetricTracker()

        for _ in range(_cfg.NUM_TIME_SLOTS):
            t0 = time.perf_counter()
            action_mask = env.get_action_mask()
            actions, _, _ = agent.get_actions(obs, state, action_mask=action_mask, deterministic=True)
            infer_times_ms.append((time.perf_counter() - t0) * 1000.0)

            next_obs, next_state, rewards, done, info = env.step(actions)
            tracker.update_step(env, rewards, info)
            obs, state = next_obs, next_state
            if done:
                break

        ep_summaries.append(tracker.get_episode_summary())

    agg = {}
    keys = ep_summaries[0].keys()
    for k in keys:
        vals = [s[k] for s in ep_summaries]
        agg[k] = float(np.mean(vals))
    agg['inference_ms_mean'] = float(np.mean(infer_times_ms))
    agg['inference_ms_p95'] = float(np.percentile(infer_times_ms, 95))
    return agg


def train_single_seed(args, seed, method="MAPPO"):
    """Train agent on a single random seed and evaluate on held-out scenarios."""
    print(f"\n{'='*70}")
    print(f"  STARTING TRAINING [Seed {seed}] | Method: {method}")
    print(f"  Config: {args.num_uavs} UAVs, {args.num_iot} IoT, C={args.num_clusters}, {args.total_steps:,} Steps")
    print(f"{'='*70}")

    np.random.seed(seed)
    torch.manual_seed(seed)

    env = MultiUAVMECEnv(
        num_users=args.num_iot,
        num_uavs=args.num_uavs,
        num_clusters=args.num_clusters,
        seed=seed,
    )
    agent = make_agent(
        method=method,
        obs_dim=env.local_obs_dim,
        state_dim=env.global_state_dim,
        action_dim=env.agent_action_dim,
        n_agents=env.n_agents,
        device=args.device,
    )

    is_off_policy = hasattr(agent, 'push_transition')

    buffer = RolloutBuffer(
        rollout_length=_cfg.MAPPO_ROLLOUT_LENGTH,
        n_agents=env.n_agents,
        obs_dim=env.local_obs_dim,
        state_dim=env.global_state_dim,
        action_dim=env.agent_action_dim,
        action_mask_dim=env.agent_action_dim,
    )

    ep_tracker = MetricTracker()
    obs, state = env.reset(seed=seed)

    safe_method = method.replace(" ", "_")
    out_dir = os.path.join(_cfg.CHECKPOINT_DIR, f"{safe_method}_seed{seed}")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(_cfg.LOG_DIR, exist_ok=True)

    metrics_file = None
    if safe_method in ["MAPPO", "TF_MAPPO"] and seed == args.seed:
        metrics_file = open(os.path.join(_cfg.LOG_DIR, "training_metrics.jsonl"), "w")

    ep_log_path = os.path.join(_cfg.LOG_DIR, f"{safe_method}_seed{seed}_episodes.jsonl")
    ep_log_file = open(ep_log_path, "w")

    global_step = 0
    episode_count = 0
    best_j_p1 = 1e9
    start_time = time.time()
    last_ep_summary = None

    while global_step < args.total_steps:
        for _ in range(_cfg.MAPPO_ROLLOUT_LENGTH):
            global_step += 1

            action_mask = env.get_action_mask()
            actions, log_probs, values = agent.get_actions(obs, state, action_mask=action_mask)
            next_obs, next_state, rewards, done, info = env.step(actions)

            if is_off_policy:
                agent.push_transition(obs, state, actions, rewards, next_obs, next_state, done)
                if global_step % 25 == 0:
                    agent.update(n_updates=2)
            else:
                buffer.insert(obs, state, actions, log_probs, rewards, float(done), values, action_masks=action_mask)

            ep_tracker.update_step(env, rewards, info)

            if metrics_file is not None:
                step_data = {
                    'step': global_step,
                    'reward': float(np.mean(rewards)),
                    'avg_latency': float(info.get('mean_completed_latency', 0.0)),
                    'service_latency': float(info.get('mean_service_latency', 0.0)),
                    'total_energy': float(info.get('total_energy', 0.0)),
                    'completed_tasks': int(info.get('completed_tasks', 0)),
                    'deadline_violations': int(info.get('deadline_violations', 0)),
                    'completion_ratio_pct': float(info.get('completed_tasks', 0) / max(info.get('tasks_generated', 1), 1) * 100.0),
                }
                metrics_file.write(json.dumps(step_data) + "\n")

            obs, state = next_obs, next_state

            if done:
                episode_count += 1
                last_ep_summary = ep_tracker.get_episode_summary()
                ep_row = {
                    'episode': episode_count,
                    'step': global_step,
                    'j_p1': last_ep_summary['j_p1'],
                    'avg_reward': last_ep_summary['avg_reward'],
                    'avg_latency': last_ep_summary['avg_latency'],
                    'service_latency': last_ep_summary['service_latency'],
                    'ep_energy_kj': last_ep_summary['ep_energy_kj'],
                    'completion_ratio_pct': last_ep_summary['completion_ratio_pct'],
                }
                ep_log_file.write(json.dumps(ep_row) + "\n")

                if last_ep_summary['j_p1'] < best_j_p1:
                    best_j_p1 = last_ep_summary['j_p1']
                    agent.save(os.path.join(out_dir, "best_model.pt"))
                    if safe_method in ["MAPPO", "TF_MAPPO"] and seed == args.seed:
                        agent.save(os.path.join(_cfg.CHECKPOINT_DIR, "best_model.pt"))

                ep_tracker.reset()
                obs, state = env.reset()

            if global_step >= args.total_steps:
                break

        if not is_off_policy and buffer.step == _cfg.MAPPO_ROLLOUT_LENGTH:
            with torch.no_grad():
                last_values = agent.get_values(state)
            buffer.compute_gae(last_values, float(done))
            agent.update(buffer)
            buffer.reset()

        log_interval = max(_cfg.MAPPO_ROLLOUT_LENGTH, args.total_steps // 5)
        if (global_step % log_interval < _cfg.MAPPO_ROLLOUT_LENGTH) or (global_step >= args.total_steps):
            s = last_ep_summary if last_ep_summary is not None else ep_tracker.get_episode_summary()
            sps = global_step / max(time.time() - start_time, 1.0)
            print(
                f"  [Seed {seed} | Step {global_step:6,d}/{args.total_steps:,d}] "
                f"SPS: {sps:4.0f} | J_P1: {s['j_p1']:5.3f} | T_avg: {s['avg_latency']:5.3f}s | "
                f"Ratio: {s['completion_ratio_pct']:5.1f}% | E_ep: {s['ep_energy_kj']:5.1f}kJ"
            )

    if metrics_file is not None:
        metrics_file.close()
    ep_log_file.close()

    agent.save(os.path.join(out_dir, "final_model.pt"))
    if safe_method in ["MAPPO", "TF_MAPPO"] and seed == args.seed:
        agent.save(os.path.join(_cfg.CHECKPOINT_DIR, "final_model.pt"))

    # Load best checkpoint if available for held-out evaluation
    best_path = os.path.join(out_dir, "best_model.pt")
    if os.path.exists(best_path):
        agent.load(best_path)

    eval_summary = evaluate_policy(
        agent,
        num_uavs=args.num_uavs,
        num_iot=args.num_iot,
        num_clusters=args.num_clusters,
        eval_episodes=args.eval_episodes,
    )
    print(
        f"  Held-out Eval [Seed {seed}]: J_P1={eval_summary['j_p1']:.3f} | "
        f"eta={eval_summary['completion_ratio_pct']:.2f}% | "
        f"T_avg={eval_summary['avg_latency']:.3f}s | T_svc={eval_summary['service_latency']:.3f}s | "
        f"E={eval_summary['ep_energy_kj']:.1f}kJ"
    )
    return eval_summary


def train_multi_seeds(args):
    """Train across multiple random seeds and compute 95% Confidence Intervals."""
    n_seeds = args.seeds
    seed_list = [args.seed + i for i in range(n_seeds)]

    print("=" * 75)
    print(f"  MULTI-SEED TRAINING & HELD-OUT EVALUATION | Method: {args.method}")
    print(f"  Seeds ({n_seeds}): {seed_list} | Steps/Seed: {args.total_steps:,}")
    print("=" * 75)

    all_seed_results = []
    for seed in seed_list:
        summary = train_single_seed(args, seed, method=args.method)
        all_seed_results.append(summary)

    def _ci(key):
        return MetricTracker.compute_confidence_interval([r[key] for r in all_seed_results])

    summary_results = {
        'method': args.method,
        'num_seeds': n_seeds,
        'total_steps_per_seed': args.total_steps,
        'num_uavs': args.num_uavs,
        'num_iot': args.num_iot,
        'num_clusters': args.num_clusters,
        'metrics_ci95': {
            'j_p1': _ci('j_p1'),
            'latency_s': _ci('avg_latency'),
            'service_latency_s': _ci('service_latency'),
            'energy_j': _ci('avg_energy'),
            'ep_energy_kj': _ci('ep_energy_kj'),
            'completion_ratio_pct': _ci('completion_ratio_pct'),
            'trajectory_distance_m': _ci('trajectory_distance_m'),
            'safety_interventions': _ci('safety_interventions'),
            'blocked_infeasible': _ci('blocked_infeasible'),
            'inference_ms_mean': _ci('inference_ms_mean'),
            'e_prop_kj': _ci('e_prop_kj'),
            'e_cpu_kj': _ci('e_cpu_kj'),
            'e_u2u_kj': _ci('e_u2u_kj'),
            't_up_avg': _ci('t_up_avg'),
            't_que_avg': _ci('t_que_avg'),
            't_exe_avg': _ci('t_exe_avg'),
        }
    }

    safe_method = args.method.replace(" ", "_")
    out_json = os.path.join(_cfg.LOG_DIR, f"{safe_method}_multi_seed_results.json")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w") as f:
        json.dump(summary_results, f, indent=4)

    m = summary_results['metrics_ci95']
    print("\n" + "=" * 75)
    print(f"  FINAL SUMMARY [{args.method}] (Mean +/- 95% CI):")
    print(f"    - Objective J_P1          : {m['j_p1']['mean']:.4f} +/- {m['j_p1']['ci95']:.4f}")
    print(f"    - Completion Ratio        : {m['completion_ratio_pct']['mean']:.2f}% +/- {m['completion_ratio_pct']['ci95']:.2f}%")
    print(f"    - Completed Latency T_avg : {m['latency_s']['mean']:.4f} +/- {m['latency_s']['ci95']:.4f} s")
    print(f"    - Service Latency T_svc   : {m['service_latency_s']['mean']:.4f} +/- {m['service_latency_s']['ci95']:.4f} s")
    print(f"    - Episode Energy (kJ)     : {m['ep_energy_kj']['mean']:.2f} +/- {m['ep_energy_kj']['ci95']:.2f} kJ")
    print(f"  Saved: {out_json}")
    print("=" * 75)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train TF-MAPPO & Baselines")
    parser.add_argument("--method", type=str, default="MAPPO")
    parser.add_argument("--total-steps", type=int, default=15000)
    parser.add_argument("--num-uavs", type=int, default=_cfg.NUM_UAVS)
    parser.add_argument("--num-iot", type=int, default=_cfg.NUM_USERS)
    parser.add_argument("--num-clusters", type=int, default=_cfg.NUM_CLUSTERS)
    parser.add_argument("--eval-episodes", type=int, default=10)
    parser.add_argument("--seeds", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", type=str, default="cpu")
    args = parser.parse_args()
    train_multi_seeds(args)