"""
Generate publication-grade IEEE architectural workflow diagram and check glyph helpers.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "serif"
plt.rcParams["mathtext.fontset"] = "stix"


def draw_box(ax, x, y, w, h, title, subtitle="", fc="#F4F7FA", ec="#1F3A5F", lw=1.2, title_fs=9.0, sub_fs=7.6):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.015,rounding_size=0.025",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                fontsize=title_fs, fontweight="bold", color="#102030", zorder=4)
        ax.text(x + w / 2, y + h * 0.29, subtitle, ha="center", va="center",
                fontsize=sub_fs, color="#2C3E50", zorder=4, linespacing=1.18)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_fs, fontweight="bold", color="#102030", zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, label="", color="#1F3A5F", rad=0.0, lw=1.25, lx=0.0, ly=0.0, ls="-"):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=5.5,head_width=3.2",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=lw, linestyle=ls, zorder=2
    )
    ax.add_patch(arr)
    if label:
        mx, my = (x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly
        ax.text(mx, my, label, ha="center", va="center", fontsize=7.3,
                color=color, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88), zorder=5)


def build_ctde_workflow(out_dir="results/plots"):
    os.makedirs(out_dir, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10.5, 4.4), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    # Background group zones
    dec_zone = FancyBboxPatch((0.15, 1.35), 10.2, 2.85, boxstyle="round,pad=0.02,rounding_size=0.04",
                              facecolor="#FAFBFD", edgecolor="#607D8B", linewidth=1.0, linestyle="--", zorder=1)
    ax.add_patch(dec_zone)
    ax.text(0.32, 4.02, "DECENTRALIZED EXECUTION PER UAV m (Stage 1: Pre-Flight -> Stage 2: Hovering)",
            fontsize=8.3, fontweight="bold", color="#1F3A5F", zorder=4)

    train_zone = FancyBboxPatch((0.15, 0.08), 10.2, 1.04, boxstyle="round,pad=0.02,rounding_size=0.04",
                                facecolor="#FFF9F2", edgecolor="#B25900", linewidth=1.0, linestyle="-.", zorder=1)
    ax.add_patch(train_zone)
    ax.text(10.18, 0.95, "CENTRALIZED TRAINING ONLY (Disabled During Inference)",
            ha="right", fontsize=8.1, fontweight="bold", color="#8A4200", zorder=4)

    # Row 1 (top decentralized chain)
    draw_box(ax, 0.30, 2.82, 1.75, 0.92,
             "Pre-Flight Obs $o_m^{\\mathrm{pre}}(t)$",
             "Pos, Batt, Queue $Q_m$,\nCentroids $\\{z_c\\}, \\tau_m, \\phi_m$",
             fc="#EBF2F7")
    draw_box(ax, 2.38, 2.82, 1.95, 0.92,
             "Shared Actor (256-d)",
             "Heads: Target $a_m^{\\mathrm{clu}}$, Move\n$a_m^{\\mathrm{mov}}$, CPU $a_m^{\\mathrm{cpu}}$",
             fc="#E3F2FD", ec="#0D47A1")
    draw_box(ax, 4.66, 2.82, 1.85, 0.92,
             "Safety Shield & Move",
             "Enforce $d^{\\mathrm{safe}}, E_m^{\\mathrm{res}}, V_m^{\\mathrm{cr}}$\nHover pos $q_m^{\\mathrm{hov}}(t)$",
             fc="#E8F5E9", ec="#1B5E20")
    draw_box(ax, 6.84, 2.82, 1.75, 0.92,
             "Hover Obs $o_m^{\\mathrm{hov}}(t)$",
             "LoS Link Probes $H_m(t)$,\nReachable Pending Tasks",
             fc="#EBF2F7")
    draw_box(ax, 8.88, 2.82, 1.32, 0.92,
             "Trust & Fault Gate",
             "$e_m(t)=\\tau_m(t)\\phi_m(t)$\nCheck $K_m^{\\mathrm{comm}}, R_{\\min}$",
             fc="#FFEBEE", ec="#B71C1C")

    # Row 2 (middle admission/link & env)
    draw_box(ax, 7.65, 1.52, 2.55, 0.88,
             "Binary Masking & Log-Prob",
             "Apply $\\mathcal{M}_m(t)\\in\\{0,1\\}$ on $a_m^{\\mathrm{adm}}, a_m^{\\mathrm{link}}$\nRenormalize + Arbitrate Duplicates",
             fc="#FCE4EC", ec="#880E4F")
    draw_box(ax, 4.25, 1.52, 2.85, 0.88,
             "Physical MEC Simulator",
             "EDF Uplink ($\\leq K_m^{\\mathrm{comm}}$), CPU Queue $Q_m$,\nEnergy $E^{\\mathrm{prop}}+E^{\\mathrm{cpu}}+E^{\\mathrm{u2u}}$, Reward $r(t)$",
             fc="#EDF7ED", ec="#2E7D32")
    draw_box(ax, 0.30, 1.52, 3.35, 0.88,
             "Pre-Deployment K-Means++",
             "Static Clusters $\\{\\mathcal{I}_c\\}_{c=1}^C$, $R_{\\mathrm{plan}}=250$ m\nSelect $C_{\\mathrm{geo}}=6$ (non-exclusive nav)",
             fc="#F3E5F5", ec="#4A148C")

    # Row 3 (centralized training)
    draw_box(ax, 0.30, 0.22, 2.85, 0.64,
             "Global State $s(t)$ & Buffer",
             "Store $(s, o, a, \\mathcal{M}_m, \\log\\tilde{\\pi}, r)$",
             fc="#FFF3E0", ec="#E65100")
    draw_box(ax, 3.70, 0.22, 3.05, 0.64,
             "Centralized Critic $V_\\phi(s(t))$",
             "512-d MLP + GAE Advantage $\\hat{A}_t$",
             fc="#FFF3E0", ec="#E65100")
    draw_box(ax, 7.30, 0.22, 2.90, 0.64,
             "Masked Clipped PPO Update",
             "Maximize $L^{\\mathrm{CLIP}}(\\theta)$ w/ Rollout Masks",
             fc="#FFF3E0", ec="#E65100")

    # Arrows Stage 1 -> Stage 2
    draw_arrow(ax, 2.05, 3.28, 2.38, 3.28)
    draw_arrow(ax, 4.33, 3.28, 4.66, 3.28)
    draw_arrow(ax, 6.51, 3.28, 6.84, 3.28)
    draw_arrow(ax, 8.59, 3.28, 8.88, 3.28)

    # K-means into Pre-flight
    draw_arrow(ax, 1.18, 2.40, 1.18, 2.82, label="$\\{z_c\\}$", color="#4A148C", lx=0.22)
    # Trust Gate -> Masking -> Simulator
    draw_arrow(ax, 9.54, 2.82, 9.54, 2.40, color="#B71C1C")
    draw_arrow(ax, 7.65, 1.96, 7.10, 1.96, label="$u_{i,m}, y_{i,m}$", color="#880E4F", ly=0.18)
    # Shield CPU/Move into Simulator
    draw_arrow(ax, 5.58, 2.82, 5.58, 2.40, label="$q_{t+1}, f_{j,m}$", color="#1B5E20", lx=0.45)

    # Simulator -> Buffer -> Critic -> PPO Update -> Actor (clean orthogonal routing)
    draw_arrow(ax, 5.20, 1.52, 1.85, 0.86, label="$s(t), r(t)$", color="#B25900", rad=0.05, lx=-0.20, ly=0.05)
    draw_arrow(ax, 3.15, 0.54, 3.70, 0.54, color="#B25900")
    draw_arrow(ax, 6.75, 0.54, 7.30, 0.54, label="$\\hat{A}_t$", color="#B25900", ly=0.15)

    # Clean orthogonal gradient feedback along inter-zone channel y=1.24 up gap x=3.95 to Actor
    ax.plot([7.75, 7.75, 3.95], [0.86, 1.24, 1.24], color="#0D47A1", lw=1.35, ls="--", zorder=2)
    draw_arrow(ax, 3.95, 1.24, 3.95, 2.82, color="#0D47A1", lw=1.35, ls="--")
    ax.text(6.05, 1.24, "$\\nabla_{\\theta} L^{\\mathrm{CLIP}}$ (Policy Update)",
            ha="center", va="center", fontsize=7.4, color="#0D47A1",
            bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="#0D47A1", lw=0.6, alpha=0.96), zorder=5)

    plt.tight_layout(pad=0.2)
    out_png = os.path.join(out_dir, "fig_ctde_workflow.png")
    out_pdf = os.path.join(out_dir, "fig_ctde_workflow.pdf")
    fig.savefig(out_png, dpi=300, bbox_inches="tight")
    fig.savefig(out_pdf, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out_png)


if __name__ == "__main__":
    build_ctde_workflow()
