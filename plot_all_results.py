"""
plot_all_results.py
===================
Generates all publication figures for:
  1. main.pdf Section V (C, D, E, F, G, H)
  2. TA-requested comparative & sensitivity figures (Images 1–4)

All plots read strictly from real experiment JSON/JSONL logs in results/logs/.
Output directory: results/plots/
"""

import os
import sys
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LOG_DIR = os.path.join("results", "logs")
OUT_DIR = os.path.join("results", "plots")
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 9.5,
    "legend.fontsize": 7.5,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "axes.linewidth": 0.8,
    "grid.linewidth": 0.35,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

METHOD_LABELS = {
    "TF-MAPPO": "TF-MAPPO (Proposed)",
    "Standard_MAPPO": "Standard MAPPO",
    "IPPO": "IPPO",
    "MADDPG": "MADDPG",
    "MATD3": "MATD3",
    "A3C": "A3C",
    "IDDPG": "IDDPG",
    "Mobile_Greedy_EDF": "Mobile Greedy-EDF",
    "Random_Feasible": "Random Feasible",
}

METHOD_COLORS = {
    "TF-MAPPO": "#1F77B4",
    "Standard_MAPPO": "#2CA02C",
    "IPPO": "#17BECF",
    "MADDPG": "#FF7F0E",
    "MATD3": "#9467BD",
    "A3C": "#8C564B",
    "IDDPG": "#E377C2",
    "Mobile_Greedy_EDF": "#7F7F7F",
    "Random_Feasible": "#D62728",
}

METHOD_MARKERS = {
    "TF-MAPPO": "o",
    "Standard_MAPPO": "s",
    "IPPO": "^",
    "MADDPG": "D",
    "MATD3": "v",
    "A3C": "p",
    "IDDPG": "*",
    "Mobile_Greedy_EDF": "X",
    "Random_Feasible": "P",
}


def _save(fig, stem):
    fig.savefig(os.path.join(OUT_DIR, f"{stem}.png"), dpi=300)
    fig.savefig(os.path.join(OUT_DIR, f"{stem}.pdf"), dpi=300)
    plt.close(fig)
    print(f"  Saved {stem}.png/.pdf")


def _load_json(name):
    p = os.path.join(LOG_DIR, name)
    if not os.path.exists(p):
        print(f"  [Skip] Missing {p}")
        return None
    with open(p) as f:
        return json.load(f)


def plot_clustering_analysis():
    d = _load_json("clustering_analysis.json")
    if not d:
        return
    cands = d['candidates']
    cs = [r['C'] for r in cands]
    inertias = [r['inertia'] / 1e6 for r in cands]
    sils = [r['silhouette'] for r in cands]
    rmax = [r['r_max'] for r in cands]
    r_plan = d['R_plan']
    c_geo = d['C_geo']
    pos = np.array(d['device_positions'])

    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.3))

    axs[0].plot(cs, inertias, "-o", color="#1F77B4", lw=1.6)
    axs[0].set_xlabel("Number of Clusters ($C$)")
    axs[0].set_ylabel("Inertia $J_{clu}(C)$ ($\\times 10^6$)")
    axs[0].set_title("(a) K-Means++ Elbow Diagnostic")
    axs[0].set_xticks(cs)
    axs[0].grid(True, alpha=0.35)

    ax2 = axs[1].twinx()
    l1, = axs[1].plot(cs, sils, "-s", color="#2CA02C", lw=1.6, label="Silhouette $\\bar{s}(C)$")
    l2, = ax2.plot(cs, rmax, "-^", color="#D62728", lw=1.6, label="Max Radius $r_{max}(C)$")
    l3 = ax2.axhline(r_plan, color="#555555", ls="--", lw=1.1, label=f"$R_{{plan}}={r_plan:.0f}$ m")
    axs[1].axvline(c_geo, color="#1F77B4", ls=":", lw=1.3)
    axs[1].set_xlabel("Number of Clusters ($C$)")
    axs[1].set_ylabel("Mean Silhouette $\\bar{s}(C)$", color="#2CA02C")
    ax2.set_ylabel("Max Cluster Radius (m)", color="#D62728")
    axs[1].set_title(f"(b) Geometric Selection ($C_{{geo}}={c_geo}$)")
    axs[1].set_xticks(cs)
    axs[1].grid(True, alpha=0.35)
    axs[1].legend([l1, l2, l3], [l1.get_label(), l2.get_label(), l3.get_label()], loc="best", fontsize=7)

    chosen = [r for r in cands if r['C'] == c_geo][0]
    cents = np.array(chosen['centroids'])
    axs[2].scatter(pos[:, 0], pos[:, 1], c="#4B5563", s=14, alpha=0.65, label="IoT Devices")
    axs[2].scatter(cents[:, 0], cents[:, 1], c="#DC2626", marker="*", s=110, label=f"Centroids ($C={c_geo}$)")
    for k, c_xy in enumerate(cents):
        circ = plt.Circle(c_xy, r_plan, color="#1F77B4", fill=False, ls="--", lw=0.8, alpha=0.5)
        axs[2].add_patch(circ)
    axs[2].set_xlim(-520, 520)
    axs[2].set_ylim(-520, 520)
    axs[2].set_aspect("equal")
    axs[2].set_xlabel("X Coordinate (m)")
    axs[2].set_ylabel("Y Coordinate (m)")
    axs[2].set_title(f"(c) Deployment Layout ($N={len(pos)}, C_{{geo}}={c_geo}$)")
    axs[2].legend(loc="upper right", fontsize=7)
    axs[2].grid(True, alpha=0.3)

    fig.tight_layout()
    _save(fig, "fig_clustering_analysis")


def plot_convergence_all():
    rl_methods = ["TF-MAPPO", "Standard_MAPPO", "IPPO", "MADDPG", "MATD3", "A3C", "IDDPG"]
    seeds = [42, 43, 44]

    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.6))

    for m in rl_methods:
        rew_runs, jp1_runs = [], []
        eps_axis = None
        for s in seeds:
            p = os.path.join(LOG_DIR, f"{m}_seed{s}_episodes.jsonl")
            if not os.path.exists(p):
                continue
            rows = [json.loads(line) for line in open(p) if line.strip()]
            if not rows:
                continue
            eps_axis = np.array([r['episode'] for r in rows])
            rew_runs.append([r['avg_reward'] for r in rows])
            jp1_runs.append([r['j_p1'] for r in rows])
        if not rew_runs:
            continue
        min_len = min(len(r) for r in rew_runs)
        eps_axis = eps_axis[:min_len]
        rew_arr = np.array([r[:min_len] for r in rew_runs])
        jp1_arr = np.array([r[:min_len] for r in jp1_runs])

        col = METHOD_COLORS[m]
        lbl = METHOD_LABELS[m]
        lw = 2.0 if m == "TF-MAPPO" else 1.25

        rm, rs = rew_arr.mean(axis=0), rew_arr.std(axis=0)
        jm, js = jp1_arr.mean(axis=0), jp1_arr.std(axis=0)

        axs[0].plot(eps_axis, rm, color=col, lw=lw, label=lbl)
        axs[0].fill_between(eps_axis, rm - rs, rm + rs, color=col, alpha=0.14)

        axs[1].plot(eps_axis, jm, color=col, lw=lw, label=lbl)
        axs[1].fill_between(eps_axis, jm - js, jm + js, color=col, alpha=0.14)

    axs[0].set_xlabel("Training Episode")
    axs[0].set_ylabel("Mean Step Reward")
    axs[0].set_title("(a) Cooperative Reward Convergence")
    axs[0].grid(True, alpha=0.35)

    axs[1].set_xlabel("Training Episode")
    axs[1].set_ylabel("Undiscounted Objective $J_{P1}$")
    axs[1].set_title("(b) Problem P1 Cost Convergence (Lower is Better)")
    axs[1].grid(True, alpha=0.35)

    handles, labels = axs[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=4, frameon=True)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    _save(fig, "fig_convergence_all_baselines")


def plot_baseline_comparison():
    d = _load_json("all_baselines_comparison.json")
    if not d:
        return
    methods = [m for m in METHOD_LABELS.keys() if m in d]
    labels = [METHOD_LABELS[m].replace(" (Proposed)", "") for m in methods]
    colors = [METHOD_COLORS[m] for m in methods]
    x = np.arange(len(methods))

    fig, axs = plt.subplots(2, 2, figsize=(11.5, 6.8))

    # (a) J_P1
    jp1_m = [d[m]['metrics_ci95']['j_p1']['mean'] for m in methods]
    jp1_ci = [d[m]['metrics_ci95']['j_p1']['ci95'] for m in methods]
    axs[0, 0].bar(x, jp1_m, yerr=jp1_ci, color=colors, capsize=3, alpha=0.88)
    axs[0, 0].set_ylabel("Objective $J_{P1}$ (Lower is Better)")
    axs[0, 0].set_title("(a) Realized Undiscounted Objective $J_{P1}$")
    axs[0, 0].set_xticks(x)
    axs[0, 0].set_xticklabels(labels, rotation=28, ha="right", fontsize=7.5)
    axs[0, 0].grid(True, axis="y", alpha=0.35)

    # (b) Completion Ratio
    eta_m = [d[m]['metrics_ci95']['completion_ratio_pct']['mean'] for m in methods]
    eta_ci = [d[m]['metrics_ci95']['completion_ratio_pct']['ci95'] for m in methods]
    axs[0, 1].bar(x, eta_m, yerr=eta_ci, color=colors, capsize=3, alpha=0.88)
    axs[0, 1].axhline(85.0, color="#DC2626", ls="--", lw=1.0, label="SLA Target ($\\eta_{min}=85\\%$)")
    axs[0, 1].set_ylabel("Completion Ratio $\\eta^{task}$ (%)")
    axs[0, 1].set_title("(b) Deadline-Constrained Completion Ratio")
    axs[0, 1].set_xticks(x)
    axs[0, 1].set_xticklabels(labels, rotation=28, ha="right", fontsize=7.5)
    axs[0, 1].set_ylim(0, 108)
    axs[0, 1].legend(loc="lower right", fontsize=7.5)
    axs[0, 1].grid(True, axis="y", alpha=0.35)

    # (c) T_avg vs T_svc
    t_avg_m = [d[m]['metrics_ci95']['latency_s']['mean'] for m in methods]
    t_svc_m = [d[m]['metrics_ci95']['service_latency_s']['mean'] for m in methods]
    w = 0.36
    axs[1, 0].bar(x - w / 2, t_avg_m, w, color="#2563EB", alpha=0.85, label="Completed Latency $T^{avg}$")
    axs[1, 0].bar(x + w / 2, t_svc_m, w, color="#F97316", alpha=0.85, label="Service-Latency Cost $T^{svc}$")
    axs[1, 0].set_ylabel("Latency (seconds)")
    axs[1, 0].set_title("(c) Completed Latency vs. Service-Latency Cost")
    axs[1, 0].set_xticks(x)
    axs[1, 0].set_xticklabels(labels, rotation=28, ha="right", fontsize=7.5)
    axs[1, 0].legend(loc="upper left", fontsize=7.5)
    axs[1, 0].grid(True, axis="y", alpha=0.35)

    # (d) Total Fleet Energy
    eng_m = [d[m]['metrics_ci95']['ep_energy_kj']['mean'] for m in methods]
    eng_ci = [d[m]['metrics_ci95']['ep_energy_kj']['ci95'] for m in methods]
    axs[1, 1].bar(x, eng_m, yerr=eng_ci, color=colors, capsize=3, alpha=0.88)
    axs[1, 1].set_ylabel("Total UAV Fleet Energy (kJ / episode)")
    axs[1, 1].set_title("(d) Total UAV Fleet Energy Expenditure")
    axs[1, 1].set_xticks(x)
    axs[1, 1].set_xticklabels(labels, rotation=28, ha="right", fontsize=7.5)
    axs[1, 1].grid(True, axis="y", alpha=0.35)

    fig.tight_layout()
    _save(fig, "fig_baseline_comparison")


def plot_cluster_count_study():
    d = _load_json("cluster_count_study.json")
    if not d:
        return
    sw = d['cluster_sweep']
    cs = [r['C'] for r in sw]
    jp1 = [r['j_p1']['mean'] for r in sw]
    eta = [r['completion_ratio_pct']['mean'] for r in sw]
    c_geo, c_val = d['C_geo'], d['C_val']

    fig, axs = plt.subplots(1, 2, figsize=(10.2, 3.4))

    ax2 = axs[0].twinx()
    l1, = axs[0].plot(cs, jp1, "-o", color="#1F77B4", lw=1.7, label="Objective $J_{P1}$")
    l2, = ax2.plot(cs, eta, "-s", color="#2CA02C", lw=1.7, label="Completion Ratio (%)")
    axs[0].axvline(c_geo, color="#FF7F0E", ls="--", lw=1.1, label=f"$C_{{geo}}={c_geo}$")
    axs[0].axvline(c_val, color="#9467BD", ls=":", lw=1.4, label=f"$C_{{val}}={c_val}$")
    axs[0].set_xlabel("Spatial Cluster Count ($C$)")
    axs[0].set_ylabel("Objective $J_{P1}$", color="#1F77B4")
    ax2.set_ylabel("Completion Ratio (%)", color="#2CA02C")
    axs[0].set_xticks(cs)
    axs[0].set_title("(a) Influence of Cluster Count $C$ on TF-MAPPO")
    axs[0].grid(True, alpha=0.35)
    axs[0].legend([l1, l2], [l1.get_label(), l2.get_label()], loc="center right", fontsize=7.5)

    inter_cs = d['interaction_cs']
    inter = d['interaction']
    x = np.arange(len(inter_cs))
    w = 0.25
    for idx, m in enumerate(["TF-MAPPO", "Standard_MAPPO", "Mobile_Greedy_EDF"]):
        vals = [inter[f"{m}_C{c}"]['j_p1']['mean'] for c in inter_cs]
        axs[1].bar(x + (idx - 1) * w, vals, w, color=METHOD_COLORS[m], label=METHOD_LABELS[m])
    axs[1].set_xticks(x)
    axs[1].set_xticklabels([f"C={c}" for c in inter_cs])
    axs[1].set_ylabel("Realized Objective $J_{P1}$")
    axs[1].set_title("(b) Algorithm & Cluster-Count Interaction")
    axs[1].legend(fontsize=7.5)
    axs[1].grid(True, axis="y", alpha=0.35)

    fig.tight_layout()
    _save(fig, "fig_cluster_count_study")


def plot_trace_fault_and_ablation():
    d = _load_json("detailed_trace_and_ablation.json")
    if not d:
        return
    tr = d['trace']
    slots = np.array(tr['slots'])
    links = np.array(tr['active_links'])  # (T, M)
    queues = np.array(tr['queue_backlogs'])  # (T, M)
    tau0 = np.array(tr['tau_uav0'])
    phi1 = np.array(tr['phi_uav1'])
    comp = np.array(tr['completion_ratio_pct'])
    k_comm = d['k_comm']

    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.3))

    for m in range(min(links.shape[1], 5)):
        axs[0].plot(slots, links[:, m], lw=1.0, alpha=0.85, label=f"UAV-{m+1}")
    axs[0].axhline(k_comm, color="#DC2626", ls="--", lw=1.2, label=f"Cap $K_{{comm}}={k_comm}$")
    axs[0].set_xlabel("Time Slot $t$")
    axs[0].set_ylabel("Active Uplink Links")
    axs[0].set_title("(a) Per-UAV Uplink Occupancy")
    axs[0].legend(loc="upper right", fontsize=6.5, ncol=2)
    axs[0].grid(True, alpha=0.35)

    for m in range(min(queues.shape[1], 5)):
        axs[1].plot(slots, queues[:, m], lw=1.1, label=f"UAV-{m+1}")
    axs[1].set_xlabel("Time Slot $t$")
    axs[1].set_ylabel("CPU Queue Backlog (Gcycles)")
    axs[1].set_title("(b) Persistent CPU Queue Dynamics")
    axs[1].legend(loc="upper right", fontsize=6.5)
    axs[1].grid(True, alpha=0.35)

    ax3r = axs[2].twinx()
    l1, = axs[2].plot(slots, tau0, color="#2563EB", lw=1.3, label="Auth $\\tau_1(t)$ (UAV-1)")
    l2, = axs[2].plot(slots, phi1 - 0.04, color="#DC2626", lw=1.3, ls="--", label="Avail $\\phi_2(t)$ (UAV-2)")
    l3, = ax3r.plot(slots, comp, color="#16A34A", lw=1.1, alpha=0.75, label="Completion (%)")
    axs[2].set_xlabel("Time Slot $t$")
    axs[2].set_ylabel("Eligibility State $\\tau, \\phi$")
    ax3r.set_ylabel("Slot Completion (%)", color="#16A34A")
    axs[2].set_ylim(-0.15, 1.25)
    ax3r.set_ylim(0, 110)
    axs[2].set_title("(c) Trust Expiry & Fault Recovery")
    axs[2].legend([l1, l2, l3], [l1.get_label(), l2.get_label(), l3.get_label()], loc="lower left", fontsize=6.5)
    axs[2].grid(True, alpha=0.35)

    fig.tight_layout()
    _save(fig, "fig_uplink_queue_fault_recovery")

    # Latency / Energy Decomposition & Ablation Figure
    comp_data = _load_json("all_baselines_comparison.json")
    abls = d['ablations']

    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.5))

    if comp_data:
        ms = ["TF-MAPPO", "Standard_MAPPO", "IPPO", "MADDPG", "MATD3", "A3C", "Mobile_Greedy_EDF"]
        ms = [m for m in ms if m in comp_data]
        lbls = [METHOD_LABELS[m].replace(" (Proposed)", "") for m in ms]
        x = np.arange(len(ms))

        tup = np.array([comp_data[m]['metrics_ci95']['t_up_avg']['mean'] for m in ms])
        tque = np.array([comp_data[m]['metrics_ci95']['t_que_avg']['mean'] for m in ms])
        texe = np.array([comp_data[m]['metrics_ci95']['t_exe_avg']['mean'] for m in ms])

        axs[0].bar(x, tup, color="#3B82F6", label="Upload $T^{up}$")
        axs[0].bar(x, tque, bottom=tup, color="#F59E0B", label="Queue $T^{que}$")
        axs[0].bar(x, texe, bottom=tup + tque, color="#10B981", label="Exec $T^{exe}$")
        axs[0].set_xticks(x)
        axs[0].set_xticklabels(lbls, rotation=28, ha="right", fontsize=7)
        axs[0].set_ylabel("Latency Breakdown (s)")
        axs[0].set_title("(a) Latency Decomposition")
        axs[0].legend(fontsize=7)
        axs[0].grid(True, axis="y", alpha=0.35)

        ep = np.array([comp_data[m]['metrics_ci95']['e_prop_kj']['mean'] for m in ms])
        ec = np.array([comp_data[m]['metrics_ci95']['e_cpu_kj']['mean'] for m in ms])
        eu = np.array([comp_data[m]['metrics_ci95']['e_u2u_kj']['mean'] for m in ms])

        axs[1].bar(x, ep, color="#6366F1", label="Propulsion $E^{prop}$")
        axs[1].bar(x, ec, bottom=ep, color="#EC4899", label="Compute $E^{cpu}$")
        axs[1].bar(x, eu, bottom=ep + ec, color="#14B8A6", label="U2U $E^{u2u}$")
        axs[1].set_xticks(x)
        axs[1].set_xticklabels(lbls, rotation=28, ha="right", fontsize=7)
        axs[1].set_ylabel("Energy Breakdown (kJ)")
        axs[1].set_title("(b) Energy Decomposition")
        axs[1].legend(fontsize=7)
        axs[1].grid(True, axis="y", alpha=0.35)

    ab_names = list(abls.keys())
    ab_x = np.arange(len(ab_names))
    ab_jp1 = [abls[k]['j_p1']['mean'] for k in ab_names]
    ab_ci = [abls[k]['j_p1']['ci95'] for k in ab_names]
    ab_cols = ["#1F77B4", "#2CA02C", "#FF7F0E", "#17BECF", "#9467BD"][:len(ab_names)]
    axs[2].bar(ab_x, ab_jp1, yerr=ab_ci, color=ab_cols, capsize=3, alpha=0.88)
    axs[2].set_xticks(ab_x)
    axs[2].set_xticklabels(ab_names, rotation=25, ha="right", fontsize=7)
    axs[2].set_ylabel("Realized Objective $J_{P1}$")
    axs[2].set_title("(c) Component Ablation Study")
    axs[2].grid(True, axis="y", alpha=0.35)

    fig.tight_layout()
    _save(fig, "fig_latency_energy_ablation")


# =========================================================================
# TA-REQUESTED PLOTS (Images 3 & 4)
# =========================================================================
def plot_ta_varying_nodes_and_uavs():
    d = _load_json("ta_experiments.json")
    if not d:
        return

    # 1. Varying IoT Nodes N with M=5 fixed (Image 4 Top)
    vi = d['varying_iot']
    n_vals = vi['N_values']
    cols = ["#1F2937", "#DC2626", "#2563EB", "#16A34A"]
    markers = ["o", "s", "^", "D"]

    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.5))
    for idx, n_val in enumerate(n_vals):
        runs = vi['curves'][str(n_val)]
        min_l = min(len(r) for r in runs)
        eps = np.array([r['episode'] for r in runs[0][:min_l]])
        lat_arr = np.array([[r['avg_latency'] for r in run[:min_l]] for run in runs])
        eng_arr = np.array([[r['ep_energy_kj'] for r in run[:min_l]] for run in runs])

        lm, ls = lat_arr.mean(axis=0), lat_arr.std(axis=0)
        em, es = eng_arr.mean(axis=0), eng_arr.std(axis=0)

        axs[0].plot(eps, lm, f"-{markers[idx]}", ms=3.5, lw=1.3, color=cols[idx], label=f"N = {n_val}")
        axs[0].fill_between(eps, lm - ls, lm + ls, color=cols[idx], alpha=0.14)

        axs[1].plot(eps, em, f"-{markers[idx]}", ms=3.5, lw=1.3, color=cols[idx], label=f"N = {n_val}")
        axs[1].fill_between(eps, em - es, em + es, color=cols[idx], alpha=0.14)

    axs[0].set_xlabel("Episode")
    axs[0].set_ylabel("Mean Task Latency (s)")
    axs[0].set_title("(a) Mean Task Latency vs. Episode (M = 5 Fixed)")
    axs[0].legend(title="IoT Devices", loc="best", fontsize=7.5)
    axs[0].grid(True, alpha=0.35)

    axs[1].set_xlabel("Episode")
    axs[1].set_ylabel("Total UAV Energy (kJ)")
    axs[1].set_title("(b) Total UAV Energy vs. Episode (M = 5 Fixed)")
    axs[1].legend(title="IoT Devices", loc="best", fontsize=7.5)
    axs[1].grid(True, alpha=0.35)

    fig.tight_layout()
    _save(fig, "fig_ta_varying_iot_nodes")

    # 2. Varying UAVs M in {3, 4, 5, 6} with N=100 fixed
    vu = d['varying_uavs']
    m_vals = vu['M_values']
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.5))
    for idx, m_val in enumerate(m_vals):
        runs = vu['curves'][str(m_val)]
        min_l = min(len(r) for r in runs)
        eps = np.array([r['episode'] for r in runs[0][:min_l]])
        lat_arr = np.array([[r['avg_latency'] for r in run[:min_l]] for run in runs])
        eng_arr = np.array([[r['ep_energy_kj'] for r in run[:min_l]] for run in runs])

        lm, ls = lat_arr.mean(axis=0), lat_arr.std(axis=0)
        em, es = eng_arr.mean(axis=0), eng_arr.std(axis=0)

        axs[0].plot(eps, lm, f"-{markers[idx]}", ms=3.5, lw=1.3, color=cols[idx], label=f"M = {m_val}")
        axs[0].fill_between(eps, lm - ls, lm + ls, color=cols[idx], alpha=0.14)

        axs[1].plot(eps, em, f"-{markers[idx]}", ms=3.5, lw=1.3, color=cols[idx], label=f"M = {m_val}")
        axs[1].fill_between(eps, em - es, em + es, color=cols[idx], alpha=0.14)

    axs[0].set_xlabel("Episode")
    axs[0].set_ylabel("Mean Task Latency (s)")
    axs[0].set_title("(a) Mean Task Latency vs. Episode (N = 100 Fixed)")
    axs[0].legend(title="Number of UAVs", loc="best", fontsize=7.5)
    axs[0].grid(True, alpha=0.35)

    axs[1].set_xlabel("Episode")
    axs[1].set_ylabel("Total UAV Energy (kJ)")
    axs[1].set_title("(b) Total UAV Energy vs. Episode (N = 100 Fixed)")
    axs[1].legend(title="Number of UAVs", loc="best", fontsize=7.5)
    axs[1].grid(True, alpha=0.35)

    fig.tight_layout()
    _save(fig, "fig_ta_varying_uavs")


def plot_ta_3panel_sensitivity():
    d = _load_json("ta_experiments.json")
    if not d:
        return
    sens = d['sensitivity']
    methods = sens['methods']
    bw_vals = sens['bandwidth_mhz']
    arr_vals = sens['arrival_rate']
    pwr_vals = sens['tx_power_dbm']
    data = sens['data']

    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.6))

    for m in methods:
        col = METHOD_COLORS[m]
        mk = METHOD_MARKERS[m]
        lbl = METHOD_LABELS[m]
        lw = 1.9 if m == "TF-MAPPO" else 1.15

        y_bw = [data['bw'][m][str(v)]['latency_mean'] for v in bw_vals]
        y_arr = [data['arr'][m][str(v)]['latency_mean'] for v in arr_vals]
        y_pwr = [data['pwr'][m][str(v)]['latency_mean'] for v in pwr_vals]

        axs[0].plot(bw_vals, y_bw, f"-{mk}", color=col, lw=lw, ms=4, label=lbl)
        axs[1].plot(arr_vals, y_arr, f"-{mk}", color=col, lw=lw, ms=4, label=lbl)
        axs[2].plot(pwr_vals, y_pwr, f"-{mk}", color=col, lw=lw, ms=4, label=lbl)

    axs[0].set_xlabel("Uplink Channel Bandwidth $B$ (MHz)")
    axs[0].set_ylabel("Mean Task Latency (s)")
    axs[0].set_title("(a) Latency vs. Channel Bandwidth")
    axs[0].grid(True, alpha=0.35)

    axs[1].set_xlabel("Task Arrival Probability $\\lambda_a$ (tasks/slot)")
    axs[1].set_ylabel("Mean Task Latency (s)")
    axs[1].set_title("(b) Latency vs. Task Arrival Rate")
    axs[1].grid(True, alpha=0.35)

    axs[2].set_xlabel("IoT Transmission Power $P_{tx}$ (dBm)")
    axs[2].set_ylabel("Mean Task Latency (s)")
    axs[2].set_title("(c) Latency vs. Transmission Power")
    axs[2].grid(True, alpha=0.35)

    handles, labels = axs[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.09), ncol=5, frameon=True)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    _save(fig, "fig_ta_3panel_sensitivity")


def plot_ta_task_size_bars():
    d = _load_json("ta_experiments.json")
    if not d:
        return
    tb = d['task_size_bars']
    # Pick representative subset matching TA Image 3 readability + all key methods
    methods = [m for m in ["TF-MAPPO", "MADDPG", "MATD3", "IPPO", "A3C", "Mobile_Greedy_EDF", "Random_Feasible"] if m in tb['methods']]
    sizes = tb['task_sizes_mb']
    data = tb['data']

    hatches = ["/", "\\", "x", "-", "+", ".", "o"]
    x = np.arange(len(sizes))
    n_m = len(methods)
    w = 0.80 / n_m

    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.8))

    for idx, m in enumerate(methods):
        offset = (idx - (n_m - 1) / 2.0) * w
        lat_vals = [data[m][str(s)]['latency_mean'] for s in sizes]
        eng_vals = [data[m][str(s)]['energy_kj_mean'] for s in sizes]
        col = METHOD_COLORS[m]
        lbl = METHOD_LABELS[m]
        ht = hatches[idx % len(hatches)]

        axs[0].bar(x + offset, lat_vals, w, color=col, hatch=ht, edgecolor="white", lw=0.5, label=lbl)
        axs[1].bar(x + offset, eng_vals, w, color=col, hatch=ht, edgecolor="white", lw=0.5, label=lbl)

    for ax in axs:
        ax.set_xticks(x)
        ax.set_xticklabels([f"{s:.1f}" for s in sizes])
        ax.set_xlabel("Task Size per IoT Device (Mbits)")
        ax.grid(True, axis="y", alpha=0.35)

    axs[0].set_ylabel("Average Task Latency (s)")
    axs[0].set_title("(a) Task Latency vs. Task Size")

    axs[1].set_ylabel("Total UAV Energy (kJ)")
    axs[1].set_title("(b) Total UAV Energy vs. Task Size")

    handles, labels = axs[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=4, frameon=True)
    fig.tight_layout(rect=[0, 0, 1, 0.91])
    _save(fig, "fig_ta_task_size_bars")


def plot_real_trajectories():
    p = os.path.join("results", "trajectories", "flight_path_final.npz")
    if not os.path.exists(p):
        return
    z = np.load(p)
    traj = z["uav_trajectories"]  # (T, M, 3)
    iot = z["iot_positions"]      # (N, 2)
    cents = z["cluster_centroids"]
    assign = z["cluster_assignments"]

    fig = plt.figure(figsize=(10.5, 4.4))
    ax2d = fig.add_subplot(1, 2, 1)
    ax3d = fig.add_subplot(1, 2, 2, projection="3d")

    uav_cols = ["#1F77B4", "#FF7F0E", "#2CA02C", "#9467BD", "#D62728", "#17BECF"]
    ax2d.scatter(iot[:, 0], iot[:, 1], c="#94A3B8", s=12, alpha=0.65, label="IoT Devices")
    ax2d.scatter(cents[:, 0], cents[:, 1], c="#1E293B", marker="*", s=95, zorder=5, label="Cluster Centroids")

    ax3d.scatter(iot[:, 0], iot[:, 1], np.zeros(len(iot)), c="#94A3B8", s=8, alpha=0.5, label="IoT Devices")

    for m in range(traj.shape[1]):
        c = uav_cols[m % len(uav_cols)]
        ax2d.plot(traj[:, m, 0], traj[:, m, 1], color=c, lw=1.4, alpha=0.88, label=f"UAV-{m+1}")
        ax2d.scatter(traj[0, m, 0], traj[0, m, 1], color=c, marker="o", s=38, edgecolor="black", zorder=6)
        ax2d.scatter(traj[-1, m, 0], traj[-1, m, 1], color=c, marker="^", s=55, edgecolor="black", zorder=7)

        ax3d.plot(traj[:, m, 0], traj[:, m, 1], traj[:, m, 2], color=c, lw=1.4, alpha=0.88, label=f"UAV-{m+1}")
        ax3d.scatter(traj[0, m, 0], traj[0, m, 1], traj[0, m, 2], color=c, marker="o", s=30, edgecolor="black")

    ax2d.set_xlim(-520, 520)
    ax2d.set_ylim(-520, 520)
    ax2d.set_aspect("equal")
    ax2d.set_xlabel("X Position (m)")
    ax2d.set_ylabel("Y Position (m)")
    ax2d.set_title("(a) 2D Executed Multi-UAV Trajectories")
    ax2d.legend(loc="upper right", fontsize=6.5, ncol=2)
    ax2d.grid(True, alpha=0.3)

    ax3d.set_xlim(-500, 500)
    ax3d.set_ylim(-500, 500)
    ax3d.set_zlim(0, 140)
    ax3d.set_xlabel("X (m)")
    ax3d.set_ylabel("Y (m)")
    ax3d.set_zlabel("Altitude (m)")
    ax3d.set_title("(b) 3D Aerial Flight Profile")
    ax3d.view_init(elev=25, azim=42)

    fig.tight_layout()
    _save(fig, "fig_uav_trajectories")


if __name__ == "__main__":
    print("Generating all Section V & TA-requested plots...")
    plot_clustering_analysis()
    plot_convergence_all()
    plot_baseline_comparison()
    plot_cluster_count_study()
    plot_trace_fault_and_ablation()
    plot_ta_varying_nodes_and_uavs()
    plot_ta_3panel_sensitivity()
    plot_ta_task_size_bars()
    plot_real_trajectories()
    print("All plots generated in results/plots/!")

