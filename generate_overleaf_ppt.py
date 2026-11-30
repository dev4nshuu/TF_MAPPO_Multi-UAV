#!/usr/bin/env python3
"""
Generates an Overleaf-ready, classic White & Blue IEEE-style Beamer presentation
(latex_ppt/main.tex + figures/ + TF_MAPPO_Beamer_PPT_Overleaf.zip) of 16 slides
aligned with the verified End-Semester Project Report.
"""

import json
import os
import shutil
import zipfile

BASE_DIR = "/home/divya/rm_project/TF_MAPPO_Multi-UAV"
OUT_DIR = os.path.join(BASE_DIR, "latex_ppt")
FIG_DIR = os.path.join(OUT_DIR, "figures")
ZIP_PATH = os.path.join(BASE_DIR, "TF_MAPPO_Beamer_PPT_Overleaf.zip")

FIGURE_SOURCES = [
    os.path.join(BASE_DIR, "results/plots/fig_architecture_drawio.png"),
    os.path.join(BASE_DIR, "results/plots/fig_ctde_workflow.png"),
    os.path.join(BASE_DIR, "results/plots/fig_clustering_analysis.png"),
    os.path.join(BASE_DIR, "results/plots/fig_baseline_comparison.png"),
    os.path.join(BASE_DIR, "results/plots/fig_convergence_all_baselines.png"),
    os.path.join(BASE_DIR, "results/test_results/paper_100_episodes/plots/paper_100_episodes_summary.png"),
    os.path.join(BASE_DIR, "results/plots/fig_cluster_count_study.png"),
    os.path.join(BASE_DIR, "results/plots/fig_uav_trajectories.png"),
    os.path.join(BASE_DIR, "results/plots/fig_uplink_queue_fault_recovery.png"),
    os.path.join(BASE_DIR, "results/plots/fig_latency_energy_ablation.png"),
    os.path.join(BASE_DIR, "results/plots/fig_ta_varying_iot_nodes.png"),
    os.path.join(BASE_DIR, "results/plots/fig_ta_varying_uavs.png"),
    os.path.join(BASE_DIR, "results/plots/fig_ta_3panel_sensitivity.png"),
    os.path.join(BASE_DIR, "results/plots/fig_ta_task_size_bars.png"),
]


def load_json(rel_path):
    with open(os.path.join(BASE_DIR, rel_path), "r", encoding="utf-8") as f:
        return json.load(f)


def copy_figures():
    os.makedirs(FIG_DIR, exist_ok=True)
    for src in FIGURE_SOURCES:
        if not os.path.exists(src):
            raise FileNotFoundError(f"Missing expected figure asset: {src}")
        shutil.copy2(src, os.path.join(FIG_DIR, os.path.basename(src)))


PPT_TEMPLATE = r"""\documentclass[aspectratio=169,10pt]{beamer}

\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage[table]{xcolor}
\usepackage{pifont}
\usepackage{array}

% Standard Academic White & Blue Theme (Clean Madrid Style)
\usetheme{Madrid}
\usecolortheme{default}

\definecolor{IEEEBlue}{RGB}{0, 56, 118}
\definecolor{DeepBlue}{RGB}{15, 76, 129}
\definecolor{SoftBlue}{RGB}{236, 243, 250}
\definecolor{TextDark}{RGB}{25, 32, 42}

\setbeamercolor{structure}{fg=IEEEBlue}
\setbeamercolor{palette primary}{bg=IEEEBlue,fg=white}
\setbeamercolor{palette secondary}{bg=DeepBlue,fg=white}
\setbeamercolor{palette tertiary}{bg=IEEEBlue,fg=white}
\setbeamercolor{palette quaternary}{bg=IEEEBlue,fg=white}
\setbeamercolor{frametitle}{bg=white,fg=IEEEBlue}
\setbeamercolor{title}{bg=IEEEBlue,fg=white}
\setbeamercolor{block title}{bg=IEEEBlue,fg=white}
\setbeamercolor{block body}{bg=SoftBlue,fg=TextDark}
\setbeamercolor{normal text}{bg=white,fg=TextDark}
\setbeamercolor{itemize item}{fg=IEEEBlue}
\setbeamercolor{enumerate item}{fg=IEEEBlue}

\setbeamertemplate{navigation symbols}{}
\setbeamertemplate{frametitle}{%
  \vspace*{0.35em}
  \insertframetitle\par
  \vspace*{0.15em}
  {\color{IEEEBlue}\hrule height 1.2pt}
}
\setbeamertemplate{footline}{%
  \leavevmode%
  \hbox{%
    \begin{beamercolorbox}[wd=.42\paperwidth,ht=2.3ex,dp=1ex,left]{author in head/foot}%
      \hspace*{1.2em}\tiny Pratik, Divya, Agraj \;|\; Dept.\ of IT (7th Sem)
    \end{beamercolorbox}%
    \begin{beamercolorbox}[wd=.43\paperwidth,ht=2.3ex,dp=1ex,center]{title in head/foot}%
      \tiny TF-MAPPO for Trust- \& Fault-Aware Multi-UAV MEC
    \end{beamercolorbox}%
    \begin{beamercolorbox}[wd=.15\paperwidth,ht=2.3ex,dp=1ex,right]{date in head/foot}%
      \tiny \insertframenumber{} / \inserttotalframenumber\hspace*{1.2em}
    \end{beamercolorbox}%
  }%
}

\graphicspath{{figures/}}
\newcommand{\cmark}{\ding{51}}

\title[TF-MAPPO Multi-UAV MEC]{Joint Task Offloading and Adaptive Trajectory Optimization in Trust- and Fault-Aware Multi-UAV Edge IoT Networks}
\subtitle{7th Semester Final End-Semester Project Presentation}
\author[Pansare, Devanshu, Singh]{%
  Pratik Pansare (IIT2023213) \quad\textbullet\quad
  Divya Devanshu (IIT2023505) \quad\textbullet\quad
  Agraj Singh (IIT2023075)%
}
\institute[Dept.\ of IT]{Department of Information Technology\\Project Repo: \texttt{github.com/dev4nshuu/TF\_MAPPO\_Multi-UAV}}
\date{Academic Year 2026}

\begin{document}

% ------------------------------------------------------------------------------
% SLIDE 1: TITLE
% ------------------------------------------------------------------------------
\begin{frame}[plain]
  \titlepage
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 2: PRESENTATION OUTLINE
% ------------------------------------------------------------------------------
\begin{frame}{Presentation Outline (15 Minutes: 5 + 5 + 5 Split)}
  \begin{columns}[T]
    \begin{column}{0.48\textwidth}
      \begin{block}{Part 1: Problem \& Survey (0--5 min)}
        \begin{enumerate}
          \item Problem Definition and Motivation
          \item State-of-the-Art Work and Research Gaps
          \item System Model and Problem P1 Objective
        \end{enumerate}
      \end{block}
      \vspace{0.5em}
      \begin{block}{Part 2: Proposed Method (5--10 min)}
        \begin{enumerate}
          \setcounter{enumi}{3}
          \item Spatial K-Means++ Clustering (Alg.~1)
          \item Two-Stage CTDE TF-MAPPO (Alg.~2) \& Baselines
        \end{enumerate}
      \end{block}
    \end{column}
    \begin{column}{0.48\textwidth}
      \begin{block}{Part 3: Results \& Future Work (10--15 min)}
        \begin{enumerate}
          \setcounter{enumi}{5}
          \item Clustering \& 9-Algorithm SOTA Benchmark
          \item 100-Ep Generalization, Trajectories \& Fault Recovery
          \item Ablations, Scaling \& Physical Sweeps
          \item Conclusion, Future Scope \& IEEE References
        \end{enumerate}
      \end{block}
      \vspace{0.6em}
      \small\textbf{Key Headline Result:} Best $J_{\mathrm{P1}} = __TF_JP1__$, \textbf{__TF_ETA__\%} deadline completion, \textbf{0.868~s} latency, \textbf{0.0} blocked attempts, \textbf{0.510~ms} inference.
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 3: PROBLEM DEFINITION & MOTIVATION
% ------------------------------------------------------------------------------
\begin{frame}{1. Problem Definition and Motivation}
  \begin{columns}[T]
    \begin{column}{0.47\textwidth}
      \small
      \textbf{Operational Context:} $N=100$ ground IoT nodes (0.25~GHz MCUs) generate bursty tasks ($0.4$--$1.8$~Mb, $\delta=0.8$--$2.2$~s) served by $M=5$ aerial UAV-MEC servers.
      \vspace{0.4em}
      \begin{block}{Three Core Challenges}
        \begin{itemize}\setlength\itemsep{0.25em}
          \item \textbf{Rigid Silos vs.\ Radio Flexibility:} Static clusters guide flight landmarks ($R_{\mathrm{plan}}=250$~m), yet any reachable UAV ($\le 280$~m) should serve bursts.
          \item \textbf{Trust vs.\ Fault Coupling:} Expired certs ($\tau_m=0$) must block new offloads while saving onboard jobs; hardware faults ($\varphi_m=0$) halt compute cleanly.
          \item \textbf{Invalid RL Proposals:} Unmasked MARL tries saturated ($K_m^{\mathrm{comm}}>8$) or untrusted UAVs.
        \end{itemize}
      \end{block}
    \end{column}
    \begin{column}{0.51\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.68\textheight,keepaspectratio]{fig_architecture_drawio.png}\\
      {\scriptsize Three-tier TF-MAPPO architecture with non-exclusive navigation, Ground Controller trust/fault gate, offline CTDE critic, and automatic failover.}
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 4: STATE-OF-THE-ART & RESEARCH GAPS
% ------------------------------------------------------------------------------
\begin{frame}{2. State-of-the-Art Work and Research Gaps}
  \scriptsize
  \begin{table}
    \centering
    \renewcommand{\arraystretch}{1.15}
    \begin{tabular}{lcccccccc}
      \toprule
      \textbf{Study} & \textbf{Offload} & \textbf{MARL} & \textbf{3D Traj.} & \textbf{K-Means} & \textbf{Mask} & \textbf{Trust} & \textbf{Fault} & \textbf{Lat./Eng.} \\
      \midrule
      Yang et al.\ \cite{yang2020} / Seid et al.\ \cite{seid2021} & \cmark & \cmark & -- & -- & -- & -- & -- & \cmark \\
      Zhao \cite{zhao2022} / Hao \cite{hao2024} / Hu \cite{hu2025} & \cmark & \cmark & \cmark & -- & -- & -- & -- & \cmark \\
      Kang et al.\ \cite{kang2023} (MAPPO) & \cmark & \cmark & -- & -- & -- & -- & -- & \cmark \\
      Bao et al.\ \cite{bao2025} (Masked DRL) & \cmark & \cmark & \cmark & -- & \cmark & -- & -- & \cmark \\
      TOFU \cite{kumar2026} / R3ACWU \cite{adil2024} & \cmark & -- & -- & -- & -- & \cmark & -- & -- \\
      Xu \cite{xu2022} / Tran \cite{tran2023} / Guo \cite{guo2026} & \cmark & \cmark & \cmark & \cmark & -- & -- & -- & \cmark \\
      \rowcolor{SoftBlue}
      \textbf{TF-MAPPO (Proposed)} & \cmark & \cmark & \cmark & \cmark & \cmark & \cmark & \cmark & \cmark \\
      \bottomrule
    \end{tabular}
  \end{table}
  \vspace{-0.3em}
  \small
  \begin{block}{Identified Research Gaps Addressed}
    \begin{itemize}\setlength\itemsep{0.15em}
      \item \textbf{Gap 1:} Prior works rarely decouple cryptographic trust expiry ($\tau_m$) from physical hardware faults ($\varphi_m$).
      \item \textbf{Gap 2:} Hard cluster assignments create bottlenecks; we use clusters strictly for macro navigation.
      \item \textbf{Gap 3:} Lack of matched validation across MAPPO, IPPO, MADDPG, MATD3, A3C, IDDPG, and EDF under identical constraints.
    \end{itemize}
  \end{block}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 5: SYSTEM MODEL & PROBLEM FORMULATION
% ------------------------------------------------------------------------------
\begin{frame}{3. System Model and Problem P1 Formulation}
  \begin{columns}[T]
    \begin{column}{0.49\textwidth}
      \small
      \begin{block}{Physical, Channel \& Queue Rules}
        \begin{itemize}\setlength\itemsep{0.25em}
          \item \textbf{Area \& Fleet:} 500~m radius, $N=100$ nodes, $M=5$ UAVs at 85--110~m (1.2--3.0~GHz CPU, 300~kJ pack, 500~J reserve).
          \item \textbf{Fly-Then-Hover ($\Delta t=1$~s):} $\Delta t_m^{\mathrm{hov}} = \Delta t - \Delta t_m^{\mathrm{fly}} \ge 0$; 10~MHz A2G LoS/NLoS links, $R_{\max}=280$~m, $K_m^{\mathrm{comm}}=8$ uplinks, 5~MHz U2U packets (100~kb).
          \item \textbf{Propulsion \& Queues:} Blade (79.86~W) + induced (88.63~W) + drag $\approx 93\%$ of fleet draw; persistent queues drain across slots.
        \end{itemize}
      \end{block}
    \end{column}
    \begin{column}{0.49\textwidth}
      \small
      \begin{block}{Decoupled Gate \& Composite Objective}
        \textbf{Eligibility Gate} (400-slot certs, 0.008 fault prob.):
        \[
          e_m(t) = \tau_m(t)\cdot\varphi_m(t) \in \{0,1\}
        \]
        \textbf{Service Latency} (penalizes missed tasks $T_{\mathrm{miss}}=1$~s):
        \[
          T^{\mathrm{svc}} = \frac{\sum_{\mathrm{comp}} T_j^{\mathrm{tot}} + \sum_{\mathrm{miss}}(\delta_j + T_{\mathrm{miss}})}{N_{\mathrm{gen}}}
        \]
        \textbf{Joint Objective (P1)} (40\% Energy, 40\% Delay, 20\% Loss):
        \[
          \min\ J_{\mathrm{P1}} = 0.4\frac{E_{\mathrm{UAV}}^{\mathrm{tot}}}{600\text{ kJ}} + 0.4\frac{T^{\mathrm{svc}}}{1.0\text{ s}} + 0.2(1 - \eta^{\mathrm{task}})
        \]
      \end{block}
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 6: METHODOLOGY I - K-MEANS++ & TWO-STAGE CTDE
% ------------------------------------------------------------------------------
\begin{frame}{4. Proposed Methodology: Clustering \& Two-Stage CTDE}
  \centering
  \includegraphics[width=0.96\textwidth,height=0.45\textheight,keepaspectratio]{fig_ctde_workflow.png}
  \vspace{0.2em}
  \begin{columns}[T]
    \begin{column}{0.49\textwidth}
      \scriptsize
      \begin{block}{Algorithm 1: Pre-Deployment K-Means++}
        Run 20 restarts over $C \in \{2,4,6,8,12\}$; filter clusters with $r_{\max}(C) \le R_{\mathrm{plan}} = 250$~m; select highest silhouette $\Rightarrow$ \textbf{$C_{\mathrm{geo}}=6$} macro landmarks $\{\mathbf{z}_c\}$.
      \end{block}
    \end{column}
    \begin{column}{0.49\textwidth}
      \scriptsize
      \begin{block}{Five Decision Groups in Two Causal Stages}
        \textbf{Stage 1 (Pre-Flight):} Cluster index $c_m$, 3D move (+0.35 pull to $\mathbf{z}_{c_m}$), CPU scale $\rightarrow$ safety shield. \\
        \textbf{Stage 2 (Hover):} Binary mask $\mathcal{M}_m(t)$ filters untrusted/faulted/out-of-range/full UAVs before admission \& EDF uplink scheduling.
      \end{block}
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 7: METHODOLOGY II - TF-MAPPO ARCHITECTURE & COMPLEXITY
% ------------------------------------------------------------------------------
\begin{frame}{5. TF-MAPPO Learning Architecture \& Complexity}
  \begin{columns}[T]
    \begin{column}{0.53\textwidth}
      \small
      \begin{block}{Algorithm 2: Trust- \& Fault-Aware MAPPO}
        \begin{enumerate}\setlength\itemsep{0.18em}
          \item Reset fleet, persistent queues, 400-slot certs \& fault states.
          \item \textbf{Stage 1:} Shared 256-d Gaussian actor selects waypoint, move, and CPU rate; safety shield enforces 500~J reserve \& 10~m gap.
          \item \textbf{Stage 2:} Construct binary mask $\mathcal{M}_m(t)$ and sample masked admission + EDF uplinks cleanly.
          \item Apply step energy/latency reward; every 250 steps run clipped PPO ($\varepsilon=0.2$) using GAE ($\gamma=0.99$) from 512-d centralized critic.
        \end{enumerate}
      \end{block}
    \end{column}
    \begin{column}{0.45\textwidth}
      \small
      \begin{block}{Key Masking Fix (\texttt{src/actor.py})}
        Shifting masked continuous means by $-10^6$ corrupts Gaussian log-probs and stalls learning. \textbf{Fix:} zero masked outputs and masked log-prob/entropy terms directly $\Rightarrow$ zero NaNs, \textbf{0.0 blocked attempts}.
      \end{block}
      \vspace{0.3em}
      \begin{block}{Matched Suite \& Efficiency}
        All \textbf{9 methods} run via \texttt{src/agent\_factory.py} under identical physics; online actor inference takes \textbf{0.510~ms/step} on CPU (critic unused at test time).
      \end{block}
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 8: CLUSTERING DIAGNOSTICS & TESTBED SETUP
% ------------------------------------------------------------------------------
\begin{frame}{6. Experimental Results: Spatial Clustering Diagnostics}
  \centering
  \includegraphics[width=0.95\textwidth,height=0.45\textheight,keepaspectratio]{fig_clustering_analysis.png}
  \vspace{0.15em}
  \scriptsize
  \begin{table}
    \centering
    \begin{tabular}{ccccc}
      \toprule
      \textbf{Cluster Count} & \textbf{Inertia ($\mathrm{m}^2$)} & \textbf{Silhouette} & \textbf{Max Radius} & \textbf{Meets $R_{\mathrm{plan}}$ ($250$~m)?} \\
      \midrule
      $C=2$ / $C=4$ & 4.65~M / 1.80~M & 0.423 / \textbf{0.470} & 426.3~m / 283.1~m & No / No \\
      \rowcolor{SoftBlue}
      \textbf{* $C_{\mathrm{geo}} = 6$} & \textbf{1.22~M} & \textbf{0.423} & \textbf{231.8~m} & \textbf{Yes ($\le 250$~m)} \\
      $C=8$ / $C=12$ & 0.92~M / 0.55~M & 0.414 / 0.411 & 216.1~m / 187.7~m & Yes / Yes \\
      \bottomrule
    \end{tabular}
  \end{table}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 9: COMPARISON WITH SOTA - 9-ALGORITHM TABLE
% ------------------------------------------------------------------------------
\begin{frame}{7. Comparison with SOTA: 9-Algorithm Benchmark}
  \scriptsize
  \begin{table}
    \centering
    \renewcommand{\arraystretch}{1.22}
    \setlength{\tabcolsep}{4pt}
    \begin{tabular}{lccccccc}
      \toprule
      \textbf{Method} & \textbf{Obj.\ $J_{\mathrm{P1}}$ ($\downarrow$)} & \textbf{Compl.\ $\eta^{\mathrm{task}}$ ($\uparrow$)} & \textbf{Avg Lat.\ ($\downarrow$)} & \textbf{Svc Lat.\ ($\downarrow$)} & \textbf{Energy (kJ)} & \textbf{Blocked} & \textbf{Infer (ms)} \\
      \midrule
      __PPT_SOTA_ROWS__
      \bottomrule
    \end{tabular}
  \end{table}
  \vspace{0.3em}
  \small
  \begin{block}{Key Takeaways (3 Seeds 42--44, 17,487.6 Offered Tasks)}
    \begin{itemize}\setlength\itemsep{0.15em}
      \item \textbf{TF-MAPPO leads every KPI:} lowest $J_{\mathrm{P1}}$ (__TF_JP1__), highest completion (__TF_ETA__\%), lowest latency (__TF_LAT__~s), zero blocked attempts.
      \item Unmasked learners (Std MAPPO, MADDPG, MATD3, A3C, IDDPG) trigger \textbf{214.7--295.2 blocked requests}; IPPO lacks global critic coordination and runs $3\times$ slower (1.542~ms).
    \end{itemize}
  \end{block}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 10: SOTA BARS & MULTI-SEED CONVERGENCE
% ------------------------------------------------------------------------------
\begin{frame}{8. SOTA Performance Comparison \& Training Convergence}
  \begin{columns}[T]
    \begin{column}{0.49\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.64\textheight,keepaspectratio]{fig_baseline_comparison.png}\\
      \scriptsize \textbf{(a) 9-Method Metrics:} TF-MAPPO achieves lowest cost $J_{\mathrm{P1}}$ and highest deadline ratio near the 85\% SLA line.
    \end{column}
    \begin{column}{0.49\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.64\textheight,keepaspectratio]{fig_convergence_all_baselines.png}\\
      \scriptsize \textbf{(b) Multi-Seed Training Curves:} Steady cooperative reward gain and smooth Problem P1 cost reduction over off-policy baselines.
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 11: 100-EPISODE GENERALIZATION & CLUSTER-COUNT STUDY
% ------------------------------------------------------------------------------
\begin{frame}{9. 100-Episode Generalization \& Cluster-Count Study}
  \begin{columns}[T]
    \begin{column}{0.49\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.58\textheight,keepaspectratio]{paper_100_episodes_summary.png}\\
      \scriptsize \textbf{Held-Out 50,000-Slot Test:} $J_{\mathrm{P1}}=__EV_JP1__ \pm 0.0033$, $\eta^{\mathrm{task}}=__EV_ETA__\%$, $T^{\mathrm{avg}}=__EV_LAT__$~s, Eligibility $e^{\mathrm{avg}}=__EV_ELIG__\%$.
    \end{column}
    \begin{column}{0.49\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.58\textheight,keepaspectratio]{fig_cluster_count_study.png}\\
      \scriptsize \textbf{Cluster Study ($C \in \{2,4,6,8,12\}$):} Coarse landmarks ($C_{\mathrm{val}}=2$, $J_{\mathrm{P1}}=0.728$, 84.90\%) let UAVs sweep wide coverage vs.\ compact $C_{\mathrm{geo}}=6$.
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 12: TRAJECTORIES & LIVE TRUST/FAULT RECOVERY
% ------------------------------------------------------------------------------
\begin{frame}{10. 3D Flight Trajectories \& Trust/Fault Recovery Trace}
  \begin{columns}[T]
    \begin{column}{0.49\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.60\textheight,keepaspectratio]{fig_uav_trajectories.png}\\
      \scriptsize \textbf{2D/3D Trajectories:} Staggered altitudes (85--110~m) keep $\ge 10$~m separation while patrolling IoT hotspots.
    \end{column}
    \begin{column}{0.49\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.60\textheight,keepaspectratio]{fig_uplink_queue_fault_recovery.png}\\
      \scriptsize \textbf{Failover Trace:} Uplinks obey $K_m^{\mathrm{comm}}\le 8$; healthy neighbors absorb traffic during UAV-1 cert expiry ($t=60..75$) and UAV-2 fault ($t=110..125$).
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 13: ABLATIONS, STAGE SPLIT & NODE/UAV SCALING
% ------------------------------------------------------------------------------
\begin{frame}{11. Component Ablations \& Fleet/IoT Scalability}
  \centering
  \includegraphics[width=0.94\textwidth,height=0.33\textheight,keepaspectratio]{fig_latency_energy_ablation.png}
  \vspace{0.15em}
  \begin{columns}[T]
    \begin{column}{0.48\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.30\textheight,keepaspectratio]{fig_ta_varying_iot_nodes.png}\\
      {\scriptsize \textbf{IoT Scaling ($N=40 \rightarrow 100$):} Mean delay scales smoothly ($0.834 \rightarrow 0.941$~s); energy $\approx 468.5$--$500.1$~kJ.}
    \end{column}
    \begin{column}{0.48\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.30\textheight,keepaspectratio]{fig_ta_varying_uavs.png}\\
      {\scriptsize \textbf{UAV Scaling ($M=3 \rightarrow 6$):} Delay drops $0.954 \rightarrow 0.867$~s; completion climbs $75.23\% \rightarrow 80.84\%$.}
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 14: SENSITIVITY SWEEPS & PAYLOAD STUDY
% ------------------------------------------------------------------------------
\begin{frame}{12. Channel, Arrival, TX Power \& Task-Size Sensitivity}
  \begin{columns}[T]
    \begin{column}{0.53\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.58\textheight,keepaspectratio]{fig_ta_3panel_sensitivity.png}\\
      \scriptsize \textbf{3-Panel Physical Sensitivity:} Stable sub-second delay across bandwidth ($5\rightarrow 25$~MHz), arrival rate ($\lambda_a: 0.15\rightarrow 0.55$), and TX power ($10\rightarrow 30$~dBm), whereas Greedy-EDF spikes to 1.659~s at 10~dBm.
    \end{column}
    \begin{column}{0.45\textwidth}
      \centering
      \includegraphics[width=\textwidth,height=0.58\textheight,keepaspectratio]{fig_ta_task_size_bars.png}\\
      \scriptsize \textbf{Task Payload Sweep ($0.5\rightarrow 2.0$~Mb):} TF-MAPPO holds $0.838 \rightarrow 0.947$~s and $+3.0\%$ energy ($428.7 \rightarrow 441.5$~kJ) while Greedy-EDF stalls at 1.385~s (57.4\% completion).
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 15: CONCLUSION & FUTURE SCOPE
% ------------------------------------------------------------------------------
\begin{frame}{13. Conclusion and Future Scope}
  \begin{columns}[T]
    \begin{column}{0.49\textwidth}
      \small
      \begin{block}{Summary of Conclusions}
        \begin{itemize}\setlength\itemsep{0.3em}
          \item Designed and validated \textbf{TF-MAPPO} uniting non-exclusive K-means++ landmarks, fly-then-hover physics, and decoupled trust/fault gating.
          \item Strictly zeroing masked continuous policy logits in \texttt{src/actor.py} eliminated NaNs and reduced invalid offloads to \textbf{0.0}.
          \item Outperformed \textbf{all 8 baselines} across 3-seed matched evaluation ($J_{\mathrm{P1}}=__TF_JP1__$, $\eta^{\mathrm{task}}=__TF_ETA__\%$, 0.868~s latency) and held steady over 50,000 continuous slots (80.23\% completion, 0.510~ms inference).
        \end{itemize}
      \end{block}
    \end{column}
    \begin{column}{0.49\textwidth}
      \small
      \begin{block}{Future Scope}
        \begin{enumerate}\setlength\itemsep{0.3em}
          \item \textbf{Dynamic U2U Task Migration:} Live offloading of queued jobs over 5~MHz U2U links if a host UAV faults mid-slot.
          \item \textbf{5-Seed Extended GPU Curriculum:} Scaling beyond $1.5\times 10^5$ environment steps.
          \item \textbf{Mobile Users \& Jamming Defense:} Online user tracking and physical-layer secrecy masks.
          \item \textbf{PX4 / ROS2 Gazebo Deployment:} Hardware-in-the-loop flight validation of the 256-d actor weights.
        \end{enumerate}
      \end{block}
    \end{column}
  \end{columns}
\end{frame}

% ------------------------------------------------------------------------------
% SLIDE 16: IEEE REFERENCES
% ------------------------------------------------------------------------------
\begin{frame}[allowframebreaks]{14. References (IEEE Style)}
  \tiny
  \setlength{\itemsep}{1pt}
  \begin{thebibliography}{18}
    \bibitem{yang2020} L.~Yang et al., ``Multi-UAV-enabled load-balance mobile-edge computing for IoT networks,'' \textit{IEEE Internet Things J.}, vol.~7, no.~8, pp.~6898--6908, Aug. 2020.
    \bibitem{seid2021} A.~M. Seid et al., ``Collaborative computation offloading and resource allocation in multi-UAV-assisted IoT networks: A DRL approach,'' \textit{IEEE Internet Things J.}, vol.~8, no.~15, pp.~12203--12218, Aug. 2021.
    \bibitem{hu2025} Z.~Hu et al., ``DRL-based trajectory optimization and task offloading in hierarchical aerial MEC,'' \textit{IEEE Internet Things J.}, vol.~12, no.~3, pp.~3410--3423, Feb. 2025.
    \bibitem{adil2024} M.~Adil et al., ``R3ACWU: Lightweight trustworthy authentication for UAV-assisted IoT,'' \textit{IEEE Trans. Intell. Transp. Syst.}, vol.~25, no.~6, pp.~6161--6172, Jun. 2024.
    \bibitem{kumar2026} P.~Kumar, V.~M.~R. Tummala, and A.~Roy, ``TOFU: Trust-based task offloading in UAV-as-a-service,'' \textit{IEEE Trans. Veh. Technol.}, vol.~75, no.~2, pp.~2057--2068, Feb. 2026.
    \bibitem{zhao2022} N.~Zhao et al., ``Multi-agent DRL for task offloading in UAV-assisted MEC,'' \textit{IEEE Trans. Wireless Commun.}, vol.~21, no.~9, pp.~6949--6960, Sep. 2022.
    \bibitem{hao2024} H.~Hao et al., ``Joint offloading, resource allocation, and trajectory design with task priority,'' \textit{IEEE Trans. Mobile Comput.}, vol.~23, no.~9, pp.~8649--8663, Sep. 2024.
    \bibitem{kang2023} H.~Kang et al., ``Cooperative UAV resource allocation and offloading: A MAPPO approach,'' \textit{IEEE Internet Things J.}, vol.~10, no.~12, pp.~10497--10509, Jun. 2023.
    \bibitem{bao2025} T.~Bao et al., ``Sustainable offloading in UAV smart farms: Multi-agent DRL with action mask,'' \textit{IEEE Trans. Netw. Serv. Manag.}, vol.~22, no.~4, pp.~3191--3200, Aug. 2025.
    \bibitem{arthur2007} D.~Arthur and S.~Vassilvitskii, ``K-means++: The advantages of careful seeding,'' in \textit{Proc. ACM-SIAM SODA}, 2007, pp.~1027--1035.
    \bibitem{rousseeuw1987} P.~J. Rousseeuw, ``Silhouettes: Interpretation and validation of cluster analysis,'' \textit{J. Comput. Appl. Math.}, vol.~20, pp.~53--65, 1987.
    \bibitem{xu2022} S.~Xu et al., ``DRL approach for joint trajectory design in multi-UAV IoT networks,'' \textit{IEEE Trans. Veh. Technol.}, vol.~71, no.~3, pp.~3389--3394, Mar. 2022.
    \bibitem{tran2023} T.-N. Tran et al., ``Sensor clustering using K-means with optimized UAV trajectory,'' \textit{Sensors}, vol.~23, no.~4, p.~2345, Feb. 2023.
    \bibitem{kim2023} S.~Kim and J.~Park, ``Path planning with multiple UAVs considering sensing range and improved K-means,'' \textit{Aerospace}, vol.~10, no.~11, p.~939, 2023.
    \bibitem{guo2026} W.~Guo, S.~Liu, and D.~Guo, ``Task offloading optimization in multi-UAV MEC with ground interference,'' \textit{Comput. Commun.}, vol.~259, p.~108661, 2026.
    \bibitem{talukdar2025} N.~Talukdar et al., ``DDPG for optimizing completion time and energy in UAV-IoT networks,'' \textit{IEEE Internet Things J.}, vol.~12, no.~15, pp.~31907--31917, Aug. 2025.
    \bibitem{yu2022} C.~Yu et al., ``The surprising effectiveness of PPO in cooperative multi-agent games,'' in \textit{Proc. NeurIPS}, vol.~35, 2022, pp.~24611--24624.
    \bibitem{lowe2017} R.~Lowe et al., ``Multi-agent actor-critic for mixed cooperative-competitive environments,'' in \textit{Proc. NeurIPS}, vol.~30, 2017.
  \end{thebibliography}
\end{frame}

\end{document}
"""


def build_ppt():
    all_b = load_json("results/logs/all_baselines_comparison.json")
    ev100 = load_json("results/test_results/paper_100_episodes/metrics.json")

    tf_s = all_b["TF-MAPPO"]["metrics_ci95"]
    ev_s = ev100["metrics"]

    order = [
        "TF-MAPPO", "Standard_MAPPO", "IPPO", "MADDPG", "MATD3",
        "A3C", "IDDPG", "Mobile_Greedy_EDF", "Random_Feasible",
    ]
    pretty = {
        "TF-MAPPO": r"\textbf{TF-MAPPO (Prop.)}",
        "Standard_MAPPO": "Standard MAPPO",
        "IPPO": "IPPO",
        "MADDPG": "MADDPG",
        "MATD3": "MATD3",
        "A3C": "A3C",
        "IDDPG": "IDDPG",
        "Mobile_Greedy_EDF": "Mobile Greedy-EDF",
        "Random_Feasible": "Random Feasible",
    }

    sota_lines = []
    for key in order:
        s = all_b[key]["metrics_ci95"]
        line = (
            f"{pretty[key]} & {s['j_p1']['mean']:.3f} $\\pm$ {s['j_p1']['ci95']:.3f} & "
            f"{s['completion_ratio_pct']['mean']:.2f}\\% & {s['latency_s']['mean']:.3f}~s & "
            f"{s['service_latency_s']['mean']:.3f}~s & {s['ep_energy_kj']['mean']:.1f} & "
            f"{s['blocked_infeasible']['mean']:.1f} & {s['inference_ms_mean']['mean']:.3f} \\\\"
        )
        if key == "TF-MAPPO":
            line = r"\rowcolor{SoftBlue} " + line
        sota_lines.append(line)

    replacements = {
        "__TF_JP1__": f"{tf_s['j_p1']['mean']:.3f}",
        "__TF_ETA__": f"{tf_s['completion_ratio_pct']['mean']:.2f}",
        "__TF_LAT__": f"{tf_s['latency_s']['mean']:.3f}",
        "__EV_JP1__": f"{ev_s['j_p1']['mean']:.4f}",
        "__EV_ETA__": f"{ev_s['completion_ratio_pct']['mean']:.2f}",
        "__EV_LAT__": f"{ev_s['task_latency_s']['mean']:.4f}",
        "__EV_ELIG__": f"{ev_s['uav_eligibility_pct']['mean']:.2f}",
        "__PPT_SOTA_ROWS__": "\n      ".join(sota_lines),
    }

    tex = PPT_TEMPLATE
    for k, v in replacements.items():
        tex = tex.replace(k, v)

    os.makedirs(OUT_DIR, exist_ok=True)
    tex_path = os.path.join(OUT_DIR, "main.tex")
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex)
    return tex_path


def package_zip():
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(OUT_DIR):
            for fname in sorted(files):
                fpath = os.path.join(root, fname)
                rel = os.path.relpath(fpath, OUT_DIR)
                zf.write(fpath, rel)
    return ZIP_PATH


if __name__ == "__main__":
    copy_figures()
    tex_path = build_ppt()
    zip_path = package_zip()
    print(f"Wrote Overleaf Beamer PPT: {tex_path}")
    print(f"Packaged Overleaf PPT zip: {zip_path}")
