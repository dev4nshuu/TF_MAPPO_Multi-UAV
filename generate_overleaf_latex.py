#!/usr/bin/env python3
"""
Generates a complete, Overleaf-ready IEEEtran LaTeX project (latex_report/main.tex
+ bundled figures + TF_MAPPO_Overleaf_Project.zip) aligned 1:1 with the verified
13-page End-Semester Project Report (TF_MAPPO_EndSem_Report_IEEE.pdf).
"""

import json
import os
import shutil
import zipfile

BASE_DIR = "/home/divya/rm_project/TF_MAPPO_Multi-UAV"
OUT_DIR = os.path.join(BASE_DIR, "latex_report")
FIG_DIR = os.path.join(OUT_DIR, "figures")
ZIP_PATH = os.path.join(BASE_DIR, "TF_MAPPO_Overleaf_Project.zip")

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


TEX_TEMPLATE = r"""\documentclass[journal]{IEEEtran}

\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{array}
\usepackage{multirow}
\usepackage[table]{xcolor}
\usepackage{pifont}
\usepackage{cite}
\usepackage{url}
\usepackage{algorithm}
\usepackage{algorithmic}
\usepackage[hidelinks]{hyperref}

\graphicspath{{figures/}}
\newcommand{\cmark}{\ding{51}}

\markboth{7th Semester Final End-Semester Project Report --- Trust- and Fault-Aware Multi-UAV MEC (TF-MAPPO)}{}

\begin{document}

\title{Joint Task Offloading and Adaptive Trajectory Optimization in Trust- and Fault-Aware Multi-UAV Edge IoT Networks}

\author{%
Pratik Pansare (\textit{IIT2023213}), Divya Devanshu (\textit{IIT2023505}), and Agraj Singh (\textit{IIT2023075})\\
\small Department of Information Technology, 7th Semester Project Group\\
\small Project Repository: \url{https://github.com/dev4nshuu/TF_MAPPO_Multi-UAV} \;|\; Academic Year: 2026%
\thanks{7th Semester Final End-Semester Project Report prepared by Pratik Pansare (IIT2023213), Divya Devanshu (IIT2023505), and Agraj Singh (IIT2023075), Department of Information Technology.}%
}

\maketitle

\begin{abstract}
Unmanned aerial vehicles (UAVs) carrying mobile edge computing (MEC) servers deliver flexible, low-latency computation and wireless access for geographically distributed Internet of Things (IoT) deployments. In practical applications, routine telemetry tasks coexist with bursty event-driven alarms whose payload sizes, CPU cycle demands, and deadlines vary dynamically across time and space. Meanwhile, aerial servers must respect bounded concurrent radio links, persistent onboard queues, rotary-wing battery limits, flight safety, time-bounded digital trust certificates, and unpredictable hardware faults. This project designs and validates TF-MAPPO---a hierarchical Trust- and Fault-Aware Action-Masked Multi-Agent Proximal Policy Optimization framework---that jointly optimizes spatial cluster navigation, task admission, concurrent uplink scheduling, CPU allocation, and 3D UAV flight trajectories. Before deployment, spatial K-means++ partitions static IoT nodes into compact navigation regions without locking users permanently to one UAV. During flight, service eligibility strictly separates security certificate validity ($\tau_m$) from hardware operational health ($\varphi_m$), while binary action masking eliminates infeasible offloading proposals prior to sampling. Under identical simulator constraints across nine benchmarked algorithms (TF-MAPPO, Standard MAPPO, IPPO, MADDPG, MATD3, A3C, IDDPG, Mobile Greedy-EDF, and Random Feasible), TF-MAPPO achieves the best composite Problem P1 score ($J_{\mathrm{P1}} = __TF_JP1__ \pm __TF_JP1_CI__$), highest on-time completion ratio ($\eta^{\mathrm{task}} = __TF_ETA__\%$), lowest completed latency (__TF_LAT__~s), zero invalid access attempts, and __EV_ETA__\% deadline completion across a 50,000-slot held-out evaluation with 0.510~ms actor inference per step.
\end{abstract}

\begin{IEEEkeywords}
Multi-UAV mobile edge computing (MEC), multi-agent reinforcement learning (MAPPO), task offloading, trajectory optimization, action masking, trust and fault awareness, K-means++ clustering.
\end{IEEEkeywords}

% ==============================================================================
\section{Introduction}
% ==============================================================================
Unmanned aerial vehicles (UAVs) equipped with onboard mobile edge computing (MEC) servers provide flexible compute and uplink connectivity for large-scale Internet of Things (IoT) networks \cite{yang2020}--\cite{hu2025}. Ground sensing devices typically rely on low-power microcontrollers (0.25~GHz class MCUs) and tight battery budgets, making them unable to execute latency-sensitive inference or multi-sensor fusion before sub-second or two-second deadlines expire. In practical field deployments, task arrivals depend both on periodic monitoring schedules and localized triggers (e.g., anomaly detections or industrial equipment alarms). Consequently, even hardware-identical devices generate workloads with markedly different data sizes, processing cycles, and deadlines across space and time.

Because air-to-ground (A2G) link rates depend directly on UAV elevation and distance while onboard CPU queues persist across time slots, task admission, uplink scheduling, CPU allocation, and 3D flight control are tightly coupled. Simultaneously, organizing ground devices via pre-deployment spatial K-means++ clustering establishes macro-level navigation landmarks so UAVs spread intelligently over active areas without wasting propulsion energy flying over empty terrain---yet actual wireless service must follow real-time radio reachability rather than rigid cluster silos.

\subsection{Problem Definition and Motivation}
Three practical operational challenges motivate the design of our TF-MAPPO framework:
\begin{enumerate}
\item \textit{Non-Exclusive Spatial Navigation vs.\ Rigid Clusters:} Static K-means++ partitioning provides compact waypoints governed by silhouette quality and a geographical planning radius ($R_{\mathrm{plan}} = 250$~m), independent of fleet size $M$. However, binding devices permanently to fixed UAV groups creates bottlenecks during asymmetric event bursts. In our system, clusters act strictly as navigation references, permitting any reachable UAV within 280~m radio range to serve overflow demand.
\item \textit{Decoupling Security Trust from Hardware Faults:} Authentication schemes \cite{adil2024}, \cite{kumar2026} verify whether a UAV holds a valid credential, whereas fault monitors track physical availability. In field operation, a valid UAV can suffer a motor or processor failure, and a healthy UAV can experience digital certificate expiry (which blocks accepting new offloads without erasing or halting already-uploaded local CPU tasks). Modeling these two states independently protects both security and in-flight work continuity.
\item \textit{Eliminating Infeasible Decisions in Hybrid Multi-Agent RL:} Multi-Agent PPO (MAPPO) \cite{kang2023} coordinates fleets effectively via centralized training and decentralized execution (CTDE). Yet unmasked policies frequently propose impossible offloads to faulted, untrusted, out-of-range, or saturated UAVs (exceeding the per-UAV simultaneous link limit $K_m^{\mathrm{comm}} = 8$). Binary action masking \cite{bao2025} removes infeasible options prior to action selection, keeping training focused on productive cooperation.
\end{enumerate}

\subsection{Main Contributions}
Aligned with the design methodology and codebase verified in this 7th-semester project, our contributions are:
\begin{itemize}
\item \textbf{Hierarchical Spatial Clustering Mechanism:} Applies K-means++ (20 restarts) across candidate cluster counts $\{2, 4, 6, 8, 12\}$ evaluated by cluster inertia, silhouette score, and 250~m planning-radius compliance to choose $C_{\mathrm{geo}} = 6$ navigation landmarks without creating hard offloading barriers.
\item \textbf{Environment-Aware Multi-UAV MEC Simulator:} Models bursty heterogeneous task profiles, fly-then-hover 3GPP LoS channels, bounded concurrent uplinks ($K_m^{\mathrm{comm}} = 8$), Earliest Deadline First (EDF) scheduling, persistent CPU queues, rotary-wing propulsion energy \cite{talukdar2025}, and independent certificate/fault states.
\item \textbf{Trust- and Fault-Aware Action-Masked TF-MAPPO:} Implements a two-stage five-head actor with binary feasibility masking, trajectory safety shields, and centralized critic training, eliminating all infeasible offload proposals (0.0 blocked attempts vs.\ 214.7--295.2 in unmasked learners).
\item \textbf{Matched 9-Algorithm Benchmark \& Sensitivity Suite:} Built and evaluated TF-MAPPO alongside 8 learning and heuristic baselines under identical simulator constraints, plus 100-episode held-out testing, cluster-count studies, fault-recovery timelines, ablations, node/fleet scaling, and channel/arrival/power/payload sweeps.
\end{itemize}

% ==============================================================================
\section{State-of-the-Art Work and Research Gaps}
% ==============================================================================
\subsection{UAV-Assisted MEC Offloading \& Trajectory Optimization}
Multi-UAV edge computing balances load across dispersed ground IoT nodes and cuts processing delay. Yang et al.\ \cite{yang2020} coupled multi-UAV deployment with learning-based scheduling, while Seid et al.\ \cite{seid2021} designed a DRL strategy for collaborative cluster offloading. Because wireless gain tracks UAV coordinates closely, Zhao et al.\ \cite{zhao2022} framed joint trajectory and offloading as cooperative MARL. Subsequent advances explored knowledge-assisted MARL \cite{li2024}, task priorities \cite{hao2024}, hierarchical aerial DRL \cite{hu2025}, \cite{li2026}, wireless-powered dynamic scheduling \cite{xu2026}, and heterogeneous multi-tier energy-efficient offloading \cite{tang2026}. However, these works largely select aerial servers by channel and queue state alone, omitting live cryptographic trust and temporary hardware faults.

\subsection{Multi-Agent Coordination, Spatial Clustering \& Action Masking}
To stabilize non-stationary multi-drone control, Kang et al.\ \cite{kang2023} applied MAPPO \cite{yu2022} under CTDE, improving over independent learners (IPPO \cite{dewitt2020}), while Wang et al.\ \cite{wang2023} and Tarekegn et al.\ \cite{tarekegn2025} studied multi-agent bandwidth and federated flight control. Meta-heuristic and bilevel schemes appeared in \cite{wang2024}--\cite{liu2026}. Separately, K-means++ \cite{arthur2007} and silhouette validation \cite{rousseeuw1987} have guided aerial partitioning in Xu et al.\ \cite{xu2022}, Tran et al.\ \cite{tran2023}, and Kim and Park \cite{kim2023}, predominantly for sensor data gathering without persistent CPU queues. Guo et al.\ \cite{guo2026} combined interference-aware K-means with soft actor--critic, and Bao et al.\ \cite{bao2025} introduced state-dependent action masking to filter impossible offloading selections in agricultural UAV networks.

\subsection{Security-, Trust-, Fault-Aware MEC \& Research Gaps}
Air-ground broadcasts heighten vulnerability to rogue servers and jamming. Secure DRL video offloading \cite{zhao2024}, blockchain-assisted offloading \cite{seid2022}, and anti-eavesdropping trajectories \cite{cui2026} address link secrecy, while R3ACWU \cite{adil2024} and TOFU \cite{kumar2026} integrate lightweight authentication and trust evaluation. Comparing prior works in Table~\ref{tab:sota_matrix} reveals three unresolved gaps targeted by this project:
\begin{itemize}
\item \textbf{Gap 1 (Conflated Trust \& Hardware Faults):} Existing models rarely separate certificate expiry ($\tau_m$) from hardware faults ($\varphi_m$), causing insecure admissions or lost in-flight tasks.
\item \textbf{Gap 2 (Rigid Clustering Silos):} Binding devices strictly to static clusters wastes nearby UAV capacity during localized bursts, unlike our non-exclusive coverage-based admission.
\item \textbf{Gap 3 (Incomplete Baseline Validation):} Few studies validate MAPPO under an identical constrained simulator against matched Standard MAPPO, IPPO, MADDPG \cite{lowe2017}, MATD3 \cite{ackermann2019}, A3C, IDDPG, and EDF heuristics.
\end{itemize}

\begin{table*}[t]
\centering
\caption{Comparison with Relevant UAV-Assisted MEC and Trust/Clustering Studies}
\label{tab:sota_matrix}
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{lcccccccc}
\toprule
\textbf{Reference Study} & \textbf{Task Offload} & \textbf{MARL} & \textbf{3D Traj.} & \textbf{K-Means Clust.} & \textbf{Action Mask} & \textbf{Trust Cert.} & \textbf{Fault Model} & \textbf{Lat.\ \& Energy} \\
\midrule
Yang et al.\ \cite{yang2020} & \cmark & -- & -- & -- & -- & -- & -- & \cmark \\
Seid et al.\ \cite{seid2021} & \cmark & \cmark & -- & -- & -- & -- & -- & \cmark \\
Zhao \cite{zhao2022} / Li \cite{li2024} / Hao \cite{hao2024} & \cmark & \cmark & \cmark & -- & -- & -- & -- & \cmark \\
Kang et al.\ \cite{kang2023} (MAPPO) & \cmark & \cmark & -- & -- & -- & -- & -- & \cmark \\
Bao et al.\ \cite{bao2025} & \cmark & \cmark & \cmark & -- & \cmark & -- & -- & \cmark \\
TOFU \cite{kumar2026} / Adil \cite{adil2024} & \cmark & -- & -- & -- & -- & \cmark & -- & -- \\
Xu \cite{xu2022} / Tran \cite{tran2023} & -- & -- & \cmark & \cmark & -- & -- & -- & -- \\
Guo et al.\ \cite{guo2026} & \cmark & \cmark & \cmark & \cmark & -- & -- & -- & \cmark \\
\rowcolor{blue!5}
\textbf{TF-MAPPO (Proposed)} & \cmark & \cmark & \cmark & \cmark & \cmark & \cmark & \cmark & \cmark \\
\bottomrule
\end{tabular}\\[3pt]
\footnotesize A checkmark denotes a principal modeled mechanism; a dash (--) indicates the capability is absent or not jointly integrated.
\end{table*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.33\textheight,keepaspectratio]{fig_architecture_drawio.png}
\caption{Original icon-based three-tier architecture of TF-MAPPO (editable source in \texttt{results/plots/system\_architecture.drawio}). Clustered IoT sensors offload tasks to mobile UAVs within wireless coverage cones; the Ground Controller manages trust certificates and fault flags while an offline CTDE critic trains the cooperative fleet. Faulted/expired UAV-2 is masked out cleanly and neighboring Cluster~2 traffic automatically fails over to healthy UAV-3.}
\label{fig:arch}
\end{figure*}

% ==============================================================================
\section{System Model and Problem Formulation}
% ==============================================================================
\subsection{Network \& Pre-Deployment Spatial Clustering}
The service environment covers a 500~m radius monitoring field containing $N = 100$ static ground IoT devices (70\% grouped around natural spatial hotspots and 30\% uniform background) served by $M = 5$ rotary-wing UAV edge servers flying at staggered collision-free altitudes (85--110~m) with heterogeneous CPU capacities (1.2--3.0~GHz). Each mission spans $T = 500$ equal slots of duration $\Delta t = 1.0$~s. Before takeoff, offline K-means++ partitions IoT horizontal locations into $C$ disjoint navigation regions across 20 random restarts per candidate $C \in \{2, 4, 6, 8, 12\}$. For each candidate partition, we compute the cluster inertia (sum of squared distances to cluster centroids $\mathbf{z}_c$), mean silhouette quality score $\bar{s}(C)$, and maximum cluster radius $r_{\max}(C)$. Selecting among clusters whose maximum radius respects the geographical planning threshold $R_{\mathrm{plan}} = 250$~m yields:
\begin{equation}
C_{\mathrm{geo}} = \arg\max_{C:\, r_{\max}(C) \leq R_{\mathrm{plan}}} \bar{s}(C)
\label{eq:cgeo}
\end{equation}
Importantly, centroids $\{\mathbf{z}_c\}$ act strictly as macro navigation waypoints rather than exclusive offloading territories: a UAV may choose cluster $c$ to guide flight, yet dynamically serve any IoT device within instantaneous radio range.

\subsection{Fly-Then-Hover Wireless Channel \& Concurrent Links}
Communication follows a physically consistent fly-then-hover schedule inside every 1~s slot. Each UAV first travels from its current position to its next target waypoint over flight duration $\Delta t_m^{\mathrm{fly}}$ at cruise velocity and hovers for the remaining duration:
\begin{equation}
\Delta t_m^{\mathrm{hov}}(t) = \Delta t - \Delta t_m^{\mathrm{fly}}(t) \geq 0
\label{eq:fly}
\end{equation}
Uploads occur strictly during hovering over probabilistic 3GPP Line-of-Sight (LoS) / Non-LoS air-to-ground links (2~GHz carrier, 10~MHz default UAV bandwidth, 20~dBm IoT transmit power). An IoT device is reachable when within maximum service radius $R_m^{\mathrm{srv}} = 280$~m with positive hover time and minimum link rate $R_{\min} = 10$~kbps. Each UAV supports at most $K_m^{\mathrm{comm}} = 8$ concurrent uplinks, dividing its uplink bandwidth equally across active links so bandwidth sharing stays fair and congestion-aware. Once an IoT task starts uploading to a UAV, that assignment persists across slots if needed (temporary signal loss pauses transfer rather than magically migrating partial bits). Separate 5~MHz UAV-to-UAV (U2U) links carry compact 100~kb state coordination packets.

\subsection{Task Model \& Persistent Onboard CPU Queues}
At each slot $t$, each IoT device independently generates a task with arrival probability $\lambda_a = 0.35$. Unlike homogeneous toy benchmarks, payloads scale dynamically across routine telemetry and event bursts: input bits $D_j$ (0.4--1.8~Mb), required compute cycles $W_j$ (0.10--0.45~Gcycles), and strict deadline $\delta_j$ (0.8--2.2~s). Devices rely on constrained 0.25~GHz MCUs and advertise only their earliest-deadline pending task to reachable aerial servers. Once an upload completes, the task is placed into that UAV's persistent CPU queue $Q_m(t)$, executing across subsequent time slots at the UAV's allocated processor clock (1.2--3.0~GHz) until finished or dropped upon deadline expiry.

\subsection{Rotary-Wing Propulsion, Compute \& U2U Energy Model}
Each drone carries a 300~kJ ($\approx 83.3$~Wh) onboard battery pack and enforces a mandatory 500~J safety landing reserve. Total energy expenditure sums three components: (1) \textbf{Rotary-Wing Propulsion} combining blade profile drag (79.86~W baseline), rotor induced lift (88.63~W baseline), and high-speed aerodynamic parasitic drag \cite{talukdar2025}---accounting for $\approx 93\%$ of total fleet energy (notably, moderate translational cruising slightly reduces induced power compared to static hovering before drag dominates at sprint speeds); (2) \textbf{Onboard CMOS Computing \& RF Reception}, scaling cubically with allocated CPU frequency; and (3) \textbf{U2U Control Overhead} for periodic 100~kb inter-UAV state exchange over dedicated 5~MHz links.

\subsection{Decoupled Trust \& Fault Availability}
To capture security and reliability separately, the ground Trust Authority issues 400-slot signed certificates ($\tau_m(t) = 1$ while valid), while hardware monitors report operational health ($\varphi_m(t) = 1$ when fault-free; random transient fault rate 0.008/slot). A UAV is eligible to admit new uploads only when both flags hold:
\begin{equation}
e_m(t) = \tau_m(t) \cdot \varphi_m(t) \in \{0, 1\}
\label{eq:elig}
\end{equation}
If a certificate expires ($\tau_m = 0$) on a healthy UAV ($\varphi_m = 1$), new uploads are blocked cleanly while already uploaded onboard jobs finish without loss. Conversely, if hardware faults ($\varphi_m = 0$), both admission and CPU execution halt until recovery while neighboring eligible UAVs seamlessly absorb newly arriving tasks.

\subsection{Fairness Metrics \& Joint Problem Objective (P1)}
Evaluating latency only on finished tasks can mislead if a weak policy skips hard requests to look fast. Therefore, we measure both completed-task mean latency $T^{\mathrm{avg}}$ and the \textbf{generation-normalized service latency} $T^{\mathrm{svc}}$, which charges every unfinished/expired task its deadline plus an explicit $T_{\mathrm{miss}} = 1.0$~s penalty across all $N_{\mathrm{gen}}$ generated tasks, paired with deadline completion ratio:
\begin{equation}
\eta^{\mathrm{task}} = \frac{N_{\mathrm{ddl}}}{N_{\mathrm{gen}}}, \qquad T^{\mathrm{svc}} = \frac{\sum_{\mathrm{comp}} T_j^{\mathrm{tot}} + \sum_{\mathrm{miss}}(\delta_j + T_{\mathrm{miss}})}{N_{\mathrm{gen}}}
\label{eq:eta}
\end{equation}
Our composite Problem P1 objective minimizes weighted Fleet Energy (40\%, $E_{\mathrm{ref}} = 600$~kJ), Service Latency (40\%, $T_{\mathrm{ref}} = 1.0$~s), and Missed-Deadline failure rate (20\%):
\begin{equation}
(\mathbf{P1}):\ \min\ J_{\mathrm{P1}} = 0.4\frac{E_{\mathrm{UAV}}^{\mathrm{tot}}}{E_{\mathrm{ref}}} + 0.4\frac{T^{\mathrm{svc}}}{T_{\mathrm{ref}}} + 0.2\left(1 - \eta^{\mathrm{task}}\right)
\label{eq:p1}
\end{equation}
subject to five core physical feasibility rules enforced identically across all algorithms (summarized in Table~\ref{tab:constraints}).

\begin{table*}[t]
\centering
\caption{Physical, Radio, Trust, Compute, and Safety Constraints Enforced in Problem P1 (C1--C17)}
\label{tab:constraints}
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{lp{12.5cm}}
\toprule
\textbf{Constraint Group} & \textbf{Operational Rule \& Physical Enforcement} \\
\midrule
C1 (Navigation) & Each eligible UAV picks at most one macro cluster centroid reference per slot without exclusive device locking. \\
C2--C4 (Task Binding) & Each pending device request is admitted at most once; partial uploads resume or expire cleanly on the same UAV. \\
C5--C9 (Radio Limits) & Active uplinks capped at $K_{\mathrm{comm}}=8$/UAV; range $\leq 280$~m; valid eligibility $e_m=1$; equal BW split; rate $\geq 10$~kbps. \\
C10--C12 (Compute \& Energy) & Allocated CPU frequencies $\leq F_{\max}$ when fault-free ($\varphi_m=1$); remaining UAV battery strictly $\geq 500$~J reserve. \\
C13--C17 (Flight Safety) & Fly-then-hover timing $\leq 1.0$~s; cruise velocity caps; 3D airspace limits; continuous inter-UAV separation $\geq 10$~m. \\
\bottomrule
\end{tabular}
\end{table*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.27\textheight,keepaspectratio]{fig_ctde_workflow.png}
\caption{Causal two-stage CTDE workflow of TF-MAPPO: Pre-flight target, movement, and CPU allocation pass through safety bounds prior to post-flight observation, trust/fault binary masking, and EDF scheduling, trained offline by a centralized critic.}
\label{fig:ctde}
\end{figure*}

% ==============================================================================
\section{Proposed Methodology and Compared Baselines}
% ==============================================================================
\subsection{Pre-Deployment Spatial Clustering (Algorithm~\ref{alg:kmeans})}
Before mission start, Algorithm~\ref{alg:kmeans} runs 20 K-means++ restarts per candidate cluster count in $\{2, 4, 6, 8, 12\}$, checks maximum cluster radius against the 250~m planning bound, and chooses $C_{\mathrm{geo}} = 6$ maximizing silhouette quality.

\begin{algorithm}[t]
\caption{Pre-Deployment Spatial K-Means++ Clustering}
\label{alg:kmeans}
\begin{algorithmic}[1]
\REQUIRE Ground IoT coordinates, candidate counts $\{2,4,6,8,12\}$, $R_{\mathrm{plan}}=250$~m
\FOR{each cluster count $C$}
  \STATE Run 20 seeded K-means++ restarts until Lloyd convergence.
  \STATE Keep minimum-inertia partition and centroids $\{\mathbf{z}_c\}$.
  \STATE Measure mean silhouette score $\bar{s}(C)$ and max radius $r_{\max}(C)$.
\ENDFOR
\STATE Filter feasible counts where $r_{\max}(C) \leq R_{\mathrm{plan}}$.
\STATE Pick $C_{\mathrm{geo}}$ with highest silhouette score (or smallest $r_{\max}$ fallback).
\ENSURE Fixed centroids $\{\mathbf{z}_c\}$ and $C_{\mathrm{geo}}$ as nav landmarks.
\end{algorithmic}
\end{algorithm}

\subsection{Cooperative Decision Process (Observations, Action Groups \& Reward)}
Online control is formulated as a Decentralized Partially Observable Markov Decision Process (Dec-POMDP) split into two causal stages (Fig.~\ref{fig:ctde}) so UAVs cannot peek at unadvertised post-flight beacons before moving. Across both stages, each UAV coordinates \textbf{five decision groups}:
\begin{itemize}
\item \textbf{Stage 1 --- Pre-Flight Observation \& Decision Groups 1--3:} Inspecting its own 3D position, battery level, CPU queue backlog $Q_m(t)$, trust/fault flags ($\tau_m, \varphi_m$), and static cluster centroids $\{\mathbf{z}_c\}$, the actor selects (1) navigation cluster index $c_m$, (2) 3D displacement vector (blended with a 0.35 attraction pull toward centroid $\mathbf{z}_{c_m}$), and (3) normalized CPU frequency scaling for onboard queued jobs. A flight safety shield then projects coordinates to honor the 500~J reserve, cruise limits, and 10~m separation.
\item \textbf{Stage 2 --- Hover Observation, Binary Masking \& Decision Groups 4--5:} After reaching hover position, UAVs probe reachable IoT beacons and apply a binary feasibility mask $\mathcal{M}_m(t) \in \{0, 1\}$ (zeroing expired certs $\tau=0$, faults $\varphi=0$, range $> 280$~m, or saturated 8/8 uplinks) before sampling (4) aggregate task admission intensity and (5) sequential uplink scheduling. Any duplicate multi-UAV picks are resolved deterministically.
\item \textbf{P1-Aligned Cooperative Reward:} At the end of every slot, the physical simulator returns a shared team reward driven by incremental energy expenditure alongside delta changes in service latency and deadline failures, preventing agents from hoarding tasks or skipping tight-deadline bursts.
\end{itemize}
Critically, during implementation we found that shifting masked policy means by large negative constants ($-10^6$) corrupts continuous Gaussian log-probabilities and stalls learning. Strictly zeroing masked dimensions inside both the action output and log-probability/entropy sums (in \texttt{src/actor.py}), paired with process-isolated \texttt{spawn} workers and batch size guards, stabilizes learning and holds blocked attempts at 0.0.

\subsection{CTDE MAPPO Architecture, Advantage Estimation \& Algorithm~\ref{alg:tfmappo}}
Under Centralized Training with Decentralized Execution (CTDE), all $M$ UAVs share a compact 256-unit orthogonal-init Gaussian actor evaluated purely from local observations during deployment. During offline training only, a 512-unit centralized critic sees concatenated global fleet state to compute Generalized Advantage Estimates (GAE, $\gamma = 0.99$) for stable multi-drone credit assignment. Clipped PPO updates ($\varepsilon = 0.2$) constrain policy shifts every 250 steps using the exact binary masks stored at sampling time (Algorithm~\ref{alg:tfmappo}).

\begin{algorithm}[t]
\caption{Trust- and Fault-Aware Action-Masked MAPPO}
\label{alg:tfmappo}
\begin{algorithmic}[1]
\REQUIRE Cluster centroids $\{\mathbf{z}_c\}$, simulator constraints, training seeds
\STATE Initialize shared 256-d actor, 512-d centralized critic, rollout buffer.
\FOR{episode $= 1, 2, \dots$}
  \STATE Reset UAVs, queues, 400-slot certs, and fault states.
  \FOR{slot $t = 1$ to 500}
    \STATE \textbf{Stage 1:} Pick cluster target, 3D move, and CPU rate.
    \STATE Apply flight safety shield ($\geq 500$~J battery, $\geq 10$~m gap).
    \STATE \textbf{Stage 2:} Build binary trust/fault/capacity mask $\mathcal{M}_m(t)$.
    \STATE Sample admission \& EDF links with masked log-probs.
    \STATE Update queues, energy, and shared P1 step reward.
  \ENDFOR
  \STATE Every 250 steps, run clipped PPO actor \& critic updates.
\ENDFOR
\ENSURE Validated policy checkpoint \texttt{best\_model.pt}.
\end{algorithmic}
\end{algorithm}

\subsection{Matched Comparison Baselines}
All nine algorithms execute through our unified factory (\texttt{src/agent\_factory.py}) with identical simulator physics, safety shields, and evaluation budgets: (1)~\textbf{TF-MAPPO (Proposed)}; (2)~\textbf{Standard MAPPO} (no policy masking); (3)~\textbf{IPPO} (matched masks, local per-UAV critics); (4)~\textbf{MADDPG} \cite{lowe2017} \& (5)~\textbf{MATD3} \cite{ackermann2019} (off-policy centralized Q-critics with active \texttt{push\_transition()} replay buffers); (6)~\textbf{A3C} (unclipped advantage actor-critic); (7)~\textbf{IDDPG} (independent off-policy DDPG); (8)~\textbf{Mobile Greedy-EDF} (deterministic centroid + earliest-deadline heuristic); and (9)~\textbf{Random Feasible} (uniform feasible baseline).

\subsection{Computational \& U2U Coordination Complexity}
Offline K-means++ clustering runs once before mission takeoff in negligible time proportional to the 20 restarts and candidate cluster count. During live mission execution, each UAV runs forward passes only through the compact shared 256-unit actor network (linear in layer width and local observation size), requiring just 0.510~ms per slot across the fleet on standard CPU hardware (without needing centralized critic evaluation at inference time), while inter-UAV coordination transmits lightweight 100~kb state summaries over dedicated 5~MHz links.

\begin{table*}[t]
\centering
\caption{Simulation Parameters, Algorithm Settings \& Repository Code Mapping}
\label{tab:settings}
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{lp{9.2cm}l}
\toprule
\textbf{System Layer} & \textbf{Configured Physical Values \& Hyperparameters} & \textbf{Repository Files} \\
\midrule
Deployment \& Fleet & 500~m radius, $N=100$ IoT nodes (70\% clustered), $M=5$ UAVs (85--110~m alt., 1.2--3.0~GHz CPU) & \texttt{config.py}, \texttt{src/env.py} \\
Wireless \& Workload & 10~MHz BW, 20~dBm TX, max 280~m range, $K^{\mathrm{comm}}=8$; tasks 0.4--1.8~Mb, $\delta=0.8$--2.2~s, $\lambda_a=0.35$ & \texttt{src/channel\_model.py}, \texttt{metrics.py} \\
Trust \& Fault Gate & 400-slot signed certificates ($\tau_m$), 0.008/slot fault rate ($\varphi_m$), min 500~J reserve, 10~m safe gap & \texttt{src/trust\_fault\_manager.py} \\
RL Architecture \& Runs & 256-d shared actor, 512-d critic, lr=$5\times 10^{-4}$, $\gamma=0.99$, $\varepsilon=0.2$; 3 seeds (42--44) + 100-ep test (50k slots) & \texttt{src/actor.py}, \texttt{mappo\_agent.py} \\
Baselines \& Orchestration & All 9 matched methods, 5-phase spawn-isolated runner, and automated visualization suite & \texttt{src/baselines/*.py}, \texttt{run\_all\_experiments.py} \\
\bottomrule
\end{tabular}
\end{table*}

% ==============================================================================
\section{Experimental Results and SOTA Comparison}
% ==============================================================================
\subsection{Spatial Clustering Diagnostics}
Evaluating candidate cluster counts $\in \{2, 4, 6, 8, 12\}$ over 20 K-means++ restarts (Table~\ref{tab:clustering}, Fig.~\ref{fig:clustering}) shows $C = 4$ achieves the peak raw silhouette score (0.470), yet its worst-case radius (283.1~m) exceeds the 250~m planning bound. Algorithm~\ref{alg:kmeans} therefore selects $C_{\mathrm{geo}} = 6$ ($r_{\max} = 231.8$~m, silhouette 0.423).

\begin{table*}[t]
\centering
\caption{Pre-Deployment K-Means++ Clustering Diagnostics (20 Restarts, $R_{\mathrm{plan}} = 250$~m)}
\label{tab:clustering}
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{ccccc}
\toprule
\textbf{Cluster Count} & \textbf{Inertia ($\mathrm{m}^2$)} & \textbf{Silhouette Score} & \textbf{Max Radius} & \textbf{Meets $R_{\mathrm{plan}}$?} \\
\midrule
__T4_BODY__
\bottomrule
\end{tabular}\\[3pt]
\footnotesize $^*$ Selected geometric cluster count $C_{\mathrm{geo}} = 6$.
\end{table*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.23\textheight,keepaspectratio]{fig_clustering_analysis.png}
\caption{Pre-deployment clustering diagnostics: (a)~Inertia elbow curve, (b)~Geometric selection $C_{\mathrm{geo}}=6$ within $R_{\mathrm{plan}}=250$~m, and (c)~Recorded spatial layout of $N=100$ static ground IoT devices.}
\label{fig:clustering}
\end{figure*}

\begin{table*}[t]
\centering
\caption{Matched Multi-Seed SOTA Comparison Across All Nine Algorithms (Mean $\pm$ 95\% CI, $N=100$, $M=5$, 17,487.6 Tasks)}
\label{tab:sota_bench}
\renewcommand{\arraystretch}{1.15}
\setlength{\tabcolsep}{4.2pt}
\begin{tabular}{lcccccccc}
\toprule
\textbf{Method} & \textbf{Objective $J_{\mathrm{P1}}$ ($\downarrow$)} & \textbf{Completion $\eta^{\mathrm{task}}$ ($\uparrow$)} & \textbf{Avg Lat.\ $T^{\mathrm{avg}}$ ($\downarrow$)} & \textbf{Svc Lat.\ $T^{\mathrm{svc}}$ ($\downarrow$)} & \textbf{Energy (kJ) ($\downarrow$)} & \textbf{Safety Interv.} & \textbf{Blocked Att.} & \textbf{Infer (ms)} \\
\midrule
__T5_BODY__
\bottomrule
\end{tabular}
\end{table*}

\begin{figure*}[t]
\centering
\includegraphics[width=0.92\textwidth,height=0.31\textheight,keepaspectratio]{fig_baseline_comparison.png}
\caption{Multi-seed state-of-the-art comparison across all 9 methods: (a)~Composite score $J_{\mathrm{P1}}$, (b)~On-time completion $\eta^{\mathrm{task}}$ against SLA target, (c)~Completed vs.\ penalized service latency, and (d)~Fleet energy.}
\label{fig:sota_bars}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.26\textheight,keepaspectratio]{fig_convergence_all_baselines.png}
\caption{Multi-seed training curves across all 7 RL models (shaded bands show $\pm 1$ std across seeds 42--44): (a)~Cooperative fleet reward progression and (b)~Realized Problem P1 cost reduction.}
\label{fig:convergence}
\end{figure*}

\subsection{State-of-the-Art Benchmark \& Convergence Behavior}
Under identical task traces of 17,487.6 offered requests (Table~\ref{tab:sota_bench}, Figs.~\ref{fig:sota_bars}--\ref{fig:convergence}), \textbf{TF-MAPPO} leads every primary metric: lowest Problem P1 cost (\textbf{__TF_JP1__} $\pm$ 0.022), highest deadline completion (\textbf{__TF_ETA__\%}, completing __TF_TASKS__ tasks on time), and lowest latency (\textbf{0.868~s} completed, \textbf{1.112~s} generation-normalized service latency). Removing action masking in Standard MAPPO triggers 214.7 blocked invalid attempts and 2,815.6 safety shield overrides, while unmasked MADDPG, MATD3, A3C, and IDDPG incur 255.7--295.2 blocked requests. Notably, while IDDPG reaches strong greedy mean completion (80.11\%), its independent unmasked exploration exhibits $2.3\times$ wider seed variance ($\pm 5.24\%$ vs.\ TF-MAPPO's $\pm 2.23\%$) and relies heavily on post-hoc simulator blocking. IPPO prevents invalid proposals via matched masks yet lacks centralized credit assignment and runs $3\times$ slower (1.542~ms vs.\ 0.510~ms) due to separate unshared actors. Mobile Greedy-EDF stays pinned near static centroids (68.09\% completion, 1.156~s delay), while Random Feasible wastes 94,988~m of erratic flight.

\subsection{Held-Out 100-Episode Continuous Generalization}
To verify that learned policies do not overfit specific seed trajectories, we evaluated the saved TF-MAPPO checkpoint over 100 unseen continuous episodes spanning 50,000 simulated time slots (Table~\ref{tab:eval100}, Fig.~\ref{fig:eval100}). Performance stays tight across the entire long-horizon stream: realized objective $J_{\mathrm{P1}} = __EV_JP1__$ ($\pm 0.0033$ 95\% margin), deadline completion $= __EV_ETA__\%$, completed latency $= __EV_LAT__$~s, generation-normalized service latency $= __EV_SVC__$~s, episode fleet energy $= __EV_ENG__$~kJ (855.0~J/slot mean), and mean UAV eligibility $= __EV_ELIG__\%$---confirming reliable long-term fleet coordination across recurring certificate expirations and random transient hardware faults.

\begin{table*}[t]
\centering
\caption{Held-Out 100-Episode (50,000 Continuous Slots) Generalization of TF-MAPPO}
\label{tab:eval100}
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{lcccc}
\toprule
\textbf{Evaluation Metric} & \textbf{Mean} & \textbf{Std Dev ($\sigma$)} & \textbf{95\% Margin} & \textbf{95\% Confidence Interval} \\
\midrule
__T6_BODY__
\bottomrule
\end{tabular}
\end{table*}

\begin{figure*}[t]
\centering
\includegraphics[width=0.92\textwidth,height=0.31\textheight,keepaspectratio]{paper_100_episodes_summary.png}
\caption{Held-out 100-episode continuous evaluation trace (50,000 slots): Episode consistency across completion latency (0.889~s), fleet energy (855.0~J/slot), deadline completion ratio (80.2\%), and trajectory distance (5,123.9~m/ep).}
\label{fig:eval100}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.25\textheight,keepaspectratio]{fig_cluster_count_study.png}
\caption{Cluster-count study across $C \in \{2, 4, 6, 8, 12\}$ distinguishing validation selection ($C_{\mathrm{val}}=2$) from geometric selection ($C_{\mathrm{geo}}=6$), plus interaction with Standard MAPPO and Greedy-EDF.}
\label{fig:cluster_study}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.29\textheight,keepaspectratio]{fig_uav_trajectories.png}
\caption{Executed 2D/3D multi-UAV trajectories over $N=100$ IoT devices verifying altitude stratification (85--110~m).}
\label{fig:traj}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.23\textheight,keepaspectratio]{fig_uplink_queue_fault_recovery.png}
\caption{Operational trace: (a)~Active links strictly bounded below $K^{\mathrm{comm}}=8$, (b)~CPU queue backlog, and (c)~Resilient fleet recovery during UAV-1 cert expiry ($t=60..75$) and UAV-2 hardware fault ($t=110..125$).}
\label{fig:recovery}
\end{figure*}

\subsection{Influence of Spatial Cluster Count \& Operational Trace}
Testing candidate partitions $C \in \{2, 4, 6, 8, 12\}$ (Fig.~\ref{fig:cluster_study}) reveals a useful contrast between static geometric compactness ($C_{\mathrm{geo}} = 6$ within $R_{\mathrm{plan}} = 250$~m) and closed-loop flight control performance, where validation selects $C_{\mathrm{val}} = 2$ ($J_{\mathrm{P1}} = 0.728$, 84.90\% completion). Coarse macro landmarks permit UAVs to patrol broad, overlapping coverage regions without distracting inter-cluster switching, and TF-MAPPO consistently outperforms matched Standard MAPPO and Greedy-EDF across tested cluster counts.

Fig.~\ref{fig:traj} visualizes executed 2D horizontal paths alongside staggered 3D altitudes (85--110~m), confirming smooth collision-free patrol coverage over hotspot concentrations. Fig.~\ref{fig:recovery} verifies live radio and queue discipline over 200 continuous slots: active links per UAV remain strictly bounded at or below $K_m^{\mathrm{comm}} = 8$, CPU queues drain promptly without unbounded backlog growth, and when UAV-1 suffers certificate expiry ($t=60..75$) and UAV-2 enters a hardware fault ($t=110..125$), masked admission reroutes tasks cleanly onto healthy neighbor UAVs.

\subsection{Component Ablations \& Stage Latency/Energy Decomposition}
Table~\ref{tab:ablation} and Fig.~\ref{fig:ablation} isolate the causal value of every proposed mechanism. Disabling Trust/Fault eligibility tracking causes the largest regression ($J_{\mathrm{P1}}$ rises to 0.840, safety overrides double to 5,787, and fleet energy climbs to 459.5~kJ). Removing static Cluster Guidance cuts deadline completion from 79.24\% to 75.48\%, while dropping Binary Action Masking reintroduces 206.6 invalid offloading attempts. Substituting independent critics (IPPO) preserves mask safety but adds cross-seed variance ($\pm 0.057$) and nearly triples inference time (1.385~ms vs.\ 0.520~ms). Across per-stage accounting (Table~\ref{tab:decomp}), TF-MAPPO sustains low upload and queueing delays (0.036~s / 0.057~s) across all 14,074.9 completed tasks, avoiding Mobile Greedy-EDF's 0.198~s / 0.686~s local uplink stall.

\begin{table*}[t]
\centering
\caption{Component Ablation Study Isolating Each TF-MAPPO Module}
\label{tab:ablation}
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{lccccccc}
\toprule
\textbf{Architecture Variant} & \textbf{$J_{\mathrm{P1}}$ ($\downarrow$)} & \textbf{Completion $\eta$ ($\uparrow$)} & \textbf{$T^{\mathrm{avg}}$ ($\downarrow$)} & \textbf{Energy} & \textbf{Safety} & \textbf{Blocked} & \textbf{Infer} \\
\midrule
__T7_BODY__
\bottomrule
\end{tabular}
\end{table*}

\begin{table*}[t]
\centering
\caption{Per-Stage Latency, Energy Decomposition \& Task Completion Accounting (17,487.6 Tasks)}
\label{tab:decomp}
\renewcommand{\arraystretch}{1.15}
\setlength{\tabcolsep}{4.5pt}
\begin{tabular}{lcccccccc}
\toprule
\textbf{Method} & \textbf{Upload $T^{\mathrm{up}}$} & \textbf{Queue $T^{\mathrm{que}}$} & \textbf{Exec.\ $T^{\mathrm{exe}}$} & \textbf{Propul.\ $E^{\mathrm{prop}}$} & \textbf{CPU $E^{\mathrm{cpu}}$} & \textbf{U2U $E^{\mathrm{u2u}}$} & \textbf{On-Time Tasks} & \textbf{Flight Dist.} \\
\midrule
__T8_BODY__
\bottomrule
\end{tabular}
\end{table*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.24\textheight,keepaspectratio]{fig_latency_energy_ablation.png}
\caption{Latency/energy decompositions \& ablations: (a)~Upload/Queue/Execution split, (b)~Propulsion/CPU/U2U energy split, and (c)~Realized objective $J_{\mathrm{P1}}$ across full TF-MAPPO and four ablated variants.}
\label{fig:ablation}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.25\textheight,keepaspectratio]{fig_ta_varying_iot_nodes.png}
\caption{TA Scalability: Mean latency and total energy vs.\ episode for increasing IoT nodes $N \in \{40, 60, 80, 100\}$ (fixed $M=5$ UAVs).}
\label{fig:ta_nodes}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.25\textheight,keepaspectratio]{fig_ta_varying_uavs.png}
\caption{TA Scalability: Mean latency and total energy vs.\ episode for increasing UAVs $M \in \{3, 4, 5, 6\}$ (fixed $N=100$ IoT nodes).}
\label{fig:ta_uavs}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.26\textheight,keepaspectratio]{fig_ta_3panel_sensitivity.png}
\caption{TA 3-panel parameter sensitivity across all 9 methods vs.\ (a)~Uplink Bandwidth $B$, (b)~Arrival Rate $\lambda_a$, and (c)~IoT TX Power $P_i$.}
\label{fig:ta_3panel}
\end{figure*}

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth,height=0.26\textheight,keepaspectratio]{fig_ta_task_size_bars.png}
\caption{TA End-of-results grouped hatched comparison across task sizes (0.5--2.0~Mb): (a)~Average latency and (b)~Total UAV fleet energy.}
\label{fig:ta_payload}
\end{figure*}

\begin{table*}[t]
\centering
\caption{TA Task-Size Payload Sweep Summary Across All Nine Algorithms (0.5~Mb to 2.0~Mb)}
\label{tab:ta_payload}
\renewcommand{\arraystretch}{1.15}
\begin{tabular}{lccccccc}
\toprule
\textbf{Method} & \textbf{0.5~Mb Lat.} & \textbf{1.0~Mb Lat.} & \textbf{1.5~Mb Lat.} & \textbf{2.0~Mb Lat.} & \textbf{0.5~Mb Eng.} & \textbf{2.0~Mb Eng.} & \textbf{Completion $\eta$ Range} \\
\midrule
__T9_BODY__
\bottomrule
\end{tabular}
\end{table*}

\subsection{Scalability \& Physical Sensitivity Findings}
\begin{itemize}
\item \textbf{IoT \& Fleet Scaling (Figs.~\ref{fig:ta_nodes}--\ref{fig:ta_uavs}):} Scaling IoT density $N$ from 40 to 100 increases mean latency gracefully ($0.834 \rightarrow 0.941$~s) with fleet energy tightly bounded ($\approx 468.5$--$500.1$~kJ). Expanding the fleet from $M=3$ to $M=6$ UAVs lowers latency from 0.954~s to 0.867~s and raises deadline completion from 75.23\% to 80.84\%.
\item \textbf{Bandwidth, Arrival, TX Power \& Payload Sweeps (Figs.~\ref{fig:ta_3panel}--\ref{fig:ta_payload}, Table~\ref{tab:ta_payload}):} Across bandwidth ($5 \rightarrow 25$~MHz), arrival rate ($0.15 \rightarrow 0.55$), IoT TX power ($10 \rightarrow 30$~dBm), and payload size ($0.5 \rightarrow 2.0$~Mb), TF-MAPPO sustains stable sub-second latency ($0.838 \rightarrow 0.947$~s) and preserves $81.2\% \rightarrow 77.6\%$ completion, whereas Mobile Greedy-EDF degrades steeply under high load (1.184~s), weak 10~dBm links (1.659~s), and 2.0~Mb tasks (1.385~s, dropping to 57.4\% completion). Notably, increasing payload size fourfold only raises TF-MAPPO fleet energy from 428.7~kJ to 441.5~kJ (+3.0\%), confirming that cooperative trajectory placement rather than aggressive sprint propulsion absorbs heavier offloading workloads without draining battery reserves.
\end{itemize}

% ==============================================================================
\section{Conclusion and Future Scope}
% ==============================================================================
\subsection{Summary of Conclusions}
This 7th-semester project developed and validated TF-MAPPO for joint task offloading and adaptive trajectory control in trust- and fault-aware multi-UAV MEC networks. By pairing offline K-means++ non-exclusive navigation targets, causal fly-then-hover scheduling, independent certificate/fault eligibility checking, and corrected binary action masking, TF-MAPPO outperformed all 8 learning and heuristic baselines across every primary KPI: lowest Problem P1 score (0.777), highest on-time completion (80.48\%, and 80.23\% across 50,000 held-out slots), lowest latency (0.868~s), zero blocked invalid proposals, and 0.510~ms decentralized actor inference.

\subsection{Future Scope}
Four natural extensions build directly upon our codebase for post-semester continuation: (1)~\textbf{Dynamic U2U Task Migration} so resident CPU queues on faulted hosts can migrate live over inter-UAV links; (2)~\textbf{5-Seed Extended GPU Curriculum} scaling training to $1.5\times 10^5$+ steps; (3)~\textbf{Mobile Ground Users \& Jamming Defense} integrating online tracking and secrecy constraints into the masks; and (4)~\textbf{PX4/ROS2 Gazebo Validation} deploying the 256-unit actor weights in hardware-in-the-loop multi-drone flight.

\section*{Team Contribution \& Acknowledgment}
Completed collaboratively with balanced responsibilities across system modeling, algorithm engineering, and experimental benchmarking by \textbf{Pratik Pansare} (IIT2023213), \textbf{Divya Devanshu} (IIT2023505), and \textbf{Agraj Singh} (IIT2023075), Department of Information Technology. The team gratefully thanks their faculty advisor and teaching assistant for constructive feedback.

\begin{thebibliography}{32}
\bibitem{yang2020} L.~Yang, H.~Yao, J.~Wang, C.~Jiang, A.~Benslimane, and Y.~Liu, ``Multi-UAV-enabled load-balance mobile-edge computing for IoT networks,'' \textit{IEEE Internet Things J.}, vol.~7, no.~8, pp.~6898--6908, Aug. 2020.
\bibitem{seid2021} A.~M. Seid et al., ``Collaborative computation offloading and resource allocation in multi-UAV-assisted IoT networks: A DRL approach,'' \textit{IEEE Internet Things J.}, vol.~8, no.~15, pp.~12203--12218, Aug. 2021.
\bibitem{hu2025} Z.~Hu, Y.~Yang, W.~Gu, Y.~Chen, and J.~Huang, ``DRL-based trajectory optimization and task offloading in hierarchical aerial MEC,'' \textit{IEEE Internet Things J.}, vol.~12, no.~3, pp.~3410--3423, Feb. 2025.
\bibitem{adil2024} M.~Adil, H.~Abulkasim, A.~Farouk, and H.~Song, ``R3ACWU: A lightweight, trustworthy authentication scheme for UAV-assisted IoT,'' \textit{IEEE Trans. Intell. Transp. Syst.}, vol.~25, no.~6, pp.~6161--6172, Jun. 2024.
\bibitem{kumar2026} P.~Kumar, V.~M.~R. Tummala, and A.~Roy, ``TOFU: Trust-based task offloading in UAV-as-a-service,'' \textit{IEEE Trans. Veh. Technol.}, vol.~75, no.~2, pp.~2057--2068, Feb. 2026.
\bibitem{zhao2022} N.~Zhao, Z.~Ye, Y.~Pei, Y.-C. Liang, and D.~Niyato, ``Multi-agent deep reinforcement learning for task offloading in UAV-assisted MEC,'' \textit{IEEE Trans. Wireless Commun.}, vol.~21, no.~9, pp.~6949--6960, Sep. 2022.
\bibitem{li2024} X.~Li, Y.~Qin, J.~Huo, and W.~Huangfu, ``Computation offloading and trajectory planning of multi-UAV MEC: A knowledge-assisted MARL approach,'' \textit{IEEE Trans. Veh. Technol.}, vol.~73, no.~5, pp.~7077--7088, May 2024.
\bibitem{hao2024} H.~Hao et al., ``Joint task offloading, resource allocation, and trajectory design for multi-UAV cooperative edge computing with task priority,'' \textit{IEEE Trans. Mobile Comput.}, vol.~23, no.~9, pp.~8649--8663, Sep. 2024.
\bibitem{kang2023} H.~Kang et al., ``Cooperative UAV resource allocation and task offloading in hierarchical aerial computing systems: A MAPPO-based approach,'' \textit{IEEE Internet Things J.}, vol.~10, no.~12, pp.~10497--10509, Jun. 2023.
\bibitem{bao2025} T.~Bao et al., ``Sustainable task offloading in secure UAV-assisted smart farm networks: A multi-agent DRL with action mask approach,'' \textit{IEEE Trans. Netw. Serv. Manag.}, vol.~22, no.~4, pp.~3191--3200, Aug. 2025.
\bibitem{li2026} J.~Li and F.~Shang, ``Deep reinforcement learning enabled joint task offloading and trajectory optimization in multi-UAV systems,'' \textit{IEEE Trans. Consum. Electron.}, vol.~72, no.~2, pp.~4108--4117, 2026.
\bibitem{xu2026} S.~Xu et al., ``Online dynamic resource allocation and trajectory scheduling for UAV-enabled wireless powered MEC,'' \textit{IEEE Trans. Veh. Technol.}, vol.~75, no.~7, pp.~14550--14563, 2026.
\bibitem{tang2026} J.~Tang et al., ``Energy-efficient data collection and task offloading optimization in heterogeneous multi-tier AAV systems via DRL,'' \textit{IEEE Trans. Veh. Technol.}, vol.~75, no.~4, pp.~6732--6745, 2026.
\bibitem{wang2023} J.~Wang, X.~Zhang, X.~He, and Y.~Sun, ``Bandwidth allocation and trajectory control in UAV-assisted IoV edge computing using multiagent RL,'' \textit{IEEE Trans. Reliab.}, vol.~72, no.~2, pp.~599--608, Jun. 2023.
\bibitem{tarekegn2025} G.~B. Tarekegn et al., ``Trajectory control and fair communications for multi-UAV networks: A federated MARL approach,'' \textit{IEEE Trans. Wireless Commun.}, vol.~24, no.~9, pp.~7598--7611, Sep. 2025.
\bibitem{arthur2007} D.~Arthur and S.~Vassilvitskii, ``K-means++: The advantages of careful seeding,'' in \textit{Proc. ACM-SIAM SODA}, 2007, pp.~1027--1035.
\bibitem{rousseeuw1987} P.~J. Rousseeuw, ``Silhouettes: A graphical aid to the interpretation and validation of cluster analysis,'' \textit{J. Comput. Appl. Math.}, vol.~20, pp.~53--65, 1987.
\bibitem{xu2022} S.~Xu et al., ``Deep reinforcement learning approach for joint trajectory design in multi-UAV IoT networks,'' \textit{IEEE Trans. Veh. Technol.}, vol.~71, no.~3, pp.~3389--3394, Mar. 2022.
\bibitem{tran2023} T.-N. Tran et al., ``Sensor clustering using K-means in combination with optimized UAV trajectory in WSNs,'' \textit{Sensors}, vol.~23, no.~4, p.~2345, Feb. 2023.
\bibitem{wang2024} Y.~Wang et al., ``Bi-objective ant colony optimization for trajectory planning and task offloading in UAV-MEC systems,'' \textit{IEEE Trans. Mobile Comput.}, vol.~23, no.~12, pp.~12360--12377, Dec. 2024.
\bibitem{zhao2025} H.~Zhao et al., ``Energy and makespan bi-objective optimization for UAV-assisted MEC task offloading,'' \textit{IEEE Internet Things J.}, vol.~12, no.~22, pp.~47745--47759, Nov. 2025.
\bibitem{liu2026} X.~Liu et al., ``Service capacity maximization in multi-UAV MEC: Deployment, offloading, and resource allocation,'' \textit{IEEE Trans. Veh. Technol.}, vol.~75, no.~7, pp.~14711--14724, 2026.
\bibitem{talukdar2025} N.~Talukdar et al., ``A DDPG method for optimizing task completion time and energy efficiency in UAV-assisted IoT networks,'' \textit{IEEE Internet Things J.}, vol.~12, no.~15, pp.~31907--31917, Aug. 2025.
\bibitem{yu2022} C.~Yu et al., ``The surprising effectiveness of PPO in cooperative multi-agent games,'' in \textit{Proc. NeurIPS}, vol.~35, 2022, pp.~24611--24624.
\bibitem{dewitt2020} C.~S. de~Witt et al., ``Is independent learning all you need in the StarCraft Multi-Agent Challenge?'' \textit{arXiv:2011.09533}, 2020.
\bibitem{zhao2024} T.~Zhao, F.~Li, and L.~He, ``Secure video offloading in multi-UAV MEC networks: A DRL approach,'' \textit{IEEE Internet Things J.}, vol.~11, no.~2, pp.~2950--2963, Jan. 2024.
\bibitem{seid2022} A.~M. Seid et al., ``Blockchain-enabled task offloading with energy harvesting in multi-UAV IoT networks: A MARL approach,'' \textit{IEEE J. Sel. Areas Commun.}, vol.~40, no.~12, pp.~3517--3532, Dec. 2022.
\bibitem{cui2026} C.~Cui et al., ``Robust and secure computation offloading and trajectory optimization for multi-UAV MEC against aerial eavesdropper,'' \textit{IEEE Trans. Veh. Technol.}, vol.~75, no.~3, pp.~4987--5000, Mar. 2026.
\bibitem{lowe2017} R.~Lowe et al., ``Multi-agent actor-critic for mixed cooperative-competitive environments,'' in \textit{Proc. NeurIPS}, vol.~30, 2017.
\bibitem{ackermann2019} J.~Ackermann et al., ``Reducing overestimation bias in multi-agent domains using double centralized critics,'' in \textit{NeurIPS Workshop}, 2019.
\bibitem{kim2023} S.~Kim and J.~Park, ``Path planning with multiple UAVs considering the sensing range and improved K-means clustering in WSNs,'' \textit{Aerospace}, vol.~10, no.~11, p.~939, 2023.
\bibitem{guo2026} W.~Guo, S.~Liu, and D.~Guo, ``Task offloading optimization in multi-UAV-enabled MEC networks with ground interference,'' \textit{Comput. Commun.}, vol.~259, p.~108661, 2026.
\end{thebibliography}

\end{document}
"""


def build_tex():
    clus = load_json("results/logs/clustering_analysis.json")
    all_b = load_json("results/logs/all_baselines_comparison.json")
    det = load_json("results/logs/detailed_trace_and_ablation.json")
    ta = load_json("results/logs/ta_experiments.json")
    ev100 = load_json("results/test_results/paper_100_episodes/metrics.json")

    tf_s = all_b["TF-MAPPO"]["metrics_ci95"]
    ev_s = ev100["metrics"]

    order = [
        "TF-MAPPO", "Standard_MAPPO", "IPPO", "MADDPG", "MATD3",
        "A3C", "IDDPG", "Mobile_Greedy_EDF", "Random_Feasible",
    ]
    pretty = {
        "TF-MAPPO": r"\textbf{TF-MAPPO (Proposed)}",
        "Standard_MAPPO": "Standard MAPPO",
        "IPPO": "IPPO",
        "MADDPG": "MADDPG",
        "MATD3": "MATD3",
        "A3C": "A3C",
        "IDDPG": "IDDPG",
        "Mobile_Greedy_EDF": "Mobile Greedy-EDF",
        "Random_Feasible": "Random Feasible",
    }

    t4_lines = []
    for c in clus["candidates"]:
        prefix = "$^*$ " if c["C"] == clus["C_geo"] else ""
        meets = r"Yes ($\leq 250$~m)" if c["meets_r_plan"] else r"No ($> 250$~m)"
        row = (
            f"{prefix}$C = {c['C']}$ & {c['inertia']/1e6:.2f}~M & "
            f"{c['silhouette']:.3f} & {c['r_max']:.1f}~m & {meets} \\\\"
        )
        if c["C"] == clus["C_geo"]:
            row = r"\rowcolor{blue!5} " + row
        t4_lines.append(row)

    t5_lines = []
    for key in order:
        s = all_b[key]["metrics_ci95"]
        row = (
            f"{pretty[key]} & "
            f"{s['j_p1']['mean']:.3f} $\\pm$ {s['j_p1']['ci95']:.3f} & "
            f"{s['completion_ratio_pct']['mean']:.2f} $\\pm$ {s['completion_ratio_pct']['ci95']:.2f}\\% & "
            f"{s['latency_s']['mean']:.3f}~s & {s['service_latency_s']['mean']:.3f}~s & "
            f"{s['ep_energy_kj']['mean']:.1f} $\\pm$ {s['ep_energy_kj']['ci95']:.1f} & "
            f"{s['safety_interventions']['mean']:.1f} & {s['blocked_infeasible']['mean']:.1f} & "
            f"{s['inference_ms_mean']['mean']:.3f} \\\\"
        )
        if key == "TF-MAPPO":
            row = r"\rowcolor{blue!5} " + row
        t5_lines.append(row)

    t6_rows = [
        (r"Realized Objective $J_{\mathrm{P1}}$", f"{ev_s['j_p1']['mean']:.4f}", f"$\\pm$ {ev_s['j_p1']['std']:.4f}", f"$\\pm$ {ev_s['j_p1']['ci95']:.4f}", f"[{ev_s['j_p1']['low_ci']:.4f}, {ev_s['j_p1']['high_ci']:.4f}]"),
        (r"Completion Ratio $\eta^{\mathrm{task}}$", f"{ev_s['completion_ratio_pct']['mean']:.2f}\\%", f"$\\pm$ {ev_s['completion_ratio_pct']['std']:.2f}\\%", f"$\\pm$ {ev_s['completion_ratio_pct']['ci95']:.2f}\\%", f"[{ev_s['completion_ratio_pct']['low_ci']:.2f}\\%, {ev_s['completion_ratio_pct']['high_ci']:.2f}\\%]"),
        (r"Completed Latency $T^{\mathrm{avg}}$", f"{ev_s['task_latency_s']['mean']:.4f}~s", f"$\\pm$ {ev_s['task_latency_s']['std']:.4f}~s", f"$\\pm$ {ev_s['task_latency_s']['ci95']:.4f}~s", f"[{ev_s['task_latency_s']['low_ci']:.4f}, {ev_s['task_latency_s']['high_ci']:.4f}]~s"),
        (r"Service Latency $T^{\mathrm{svc}}$", f"{ev_s['service_latency_s']['mean']:.4f}~s", f"$\\pm$ {ev_s['service_latency_s']['std']:.4f}~s", f"$\\pm$ {ev_s['service_latency_s']['ci95']:.4f}~s", f"[{ev_s['service_latency_s']['low_ci']:.4f}, {ev_s['service_latency_s']['high_ci']:.4f}]~s"),
        ("Fleet Energy / Episode", f"{ev_s['ep_energy_kj']['mean']:.2f}~kJ", f"$\\pm$ {ev_s['ep_energy_kj']['std']:.2f}~kJ", f"$\\pm$ {ev_s['ep_energy_kj']['ci95']:.2f}~kJ", f"[{ev_s['ep_energy_kj']['low_ci']:.2f}, {ev_s['ep_energy_kj']['high_ci']:.2f}]~kJ"),
        (r"UAV Eligibility $e^{\mathrm{avg}}$", f"{ev_s['uav_eligibility_pct']['mean']:.2f}\\%", f"$\\pm$ {ev_s['uav_eligibility_pct']['std']:.2f}\\%", f"$\\pm$ {ev_s['uav_eligibility_pct']['ci95']:.2f}\\%", f"[{ev_s['uav_eligibility_pct']['low_ci']:.2f}\\%, {ev_s['uav_eligibility_pct']['high_ci']:.2f}\\%]"),
    ]
    t6_body = "\n".join(f"{a} & {b} & {c} & {d} & {e} \\\\" for a, b, c, d, e in t6_rows)

    ab_order = ["Full TF-MAPPO", "No Action Mask", "No Cluster Guidance", "Independent Critic (IPPO)", "No Trust/Fault Checks"]
    t7_lines = []
    for k in ab_order:
        a = det["ablations"][k]
        lbl = f"\\textbf{{{k}}}" if k == "Full TF-MAPPO" else k
        row = (
            f"{lbl} & {a['j_p1']['mean']:.3f} $\\pm$ {a['j_p1']['ci95']:.3f} & "
            f"{a['completion_ratio_pct']['mean']:.2f}\\% & {a['latency_s']['mean']:.3f}~s & "
            f"{a['ep_energy_kj']['mean']:.1f}~kJ & {a['safety_interventions']['mean']:.0f} & "
            f"{a['blocked_infeasible']['mean']:.1f} & {a['inference_ms_mean']['mean']:.3f}~ms \\\\"
        )
        if k == "Full TF-MAPPO":
            row = r"\rowcolor{blue!5} " + row
        t7_lines.append(row)

    t8_lines = []
    for key in order:
        s = all_b[key]["metrics_ci95"]
        row = (
            f"{pretty[key]} & {s['t_up_avg']['mean']:.3f}~s & {s['t_que_avg']['mean']:.3f}~s & "
            f"{s['t_exe_avg']['mean']:.3f}~s & {s['e_prop_kj']['mean']:.1f}~kJ & "
            f"{s['e_cpu_kj']['mean']:.1f}~kJ & {s['e_u2u_kj']['mean']:.1f}~kJ & "
            f"{s['tasks_completed_on_time']['mean']:,.1f} & {s['trajectory_distance_m']['mean']:,.0f}~m \\\\"
        )
        if key == "TF-MAPPO":
            row = r"\rowcolor{blue!5} " + row
        t8_lines.append(row)

    ts_data = ta["task_size_bars"]["data"]
    ts_order = ["TF-MAPPO", "Standard_MAPPO", "IPPO", "IDDPG", "MADDPG", "MATD3", "A3C", "Mobile_Greedy_EDF", "Random_Feasible"]
    t9_lines = []
    for key in ts_order:
        dm = ts_data[key]
        row = (
            f"{pretty[key]} & {dm['0.5']['latency_mean']:.3f}~s & {dm['1.0']['latency_mean']:.3f}~s & "
            f"{dm['1.5']['latency_mean']:.3f}~s & {dm['2.0']['latency_mean']:.3f}~s & "
            f"{dm['0.5']['energy_kj_mean']:.1f}~kJ & {dm['2.0']['energy_kj_mean']:.1f}~kJ & "
            f"{dm['0.5']['eta_mean']:.1f}\\% $\\rightarrow$ {dm['2.0']['eta_mean']:.1f}\\% \\\\"
        )
        if key == "TF-MAPPO":
            row = r"\rowcolor{blue!5} " + row
        t9_lines.append(row)

    replacements = {
        "__TF_JP1__": f"{tf_s['j_p1']['mean']:.3f}",
        "__TF_JP1_CI__": f"{tf_s['j_p1']['ci95']:.3f}",
        "__TF_ETA__": f"{tf_s['completion_ratio_pct']['mean']:.2f}",
        "__TF_LAT__": f"{tf_s['latency_s']['mean']:.3f}",
        "__TF_TASKS__": f"{tf_s['tasks_completed_on_time']['mean']:,.1f}",
        "__EV_JP1__": f"{ev_s['j_p1']['mean']:.4f}",
        "__EV_ETA__": f"{ev_s['completion_ratio_pct']['mean']:.2f}",
        "__EV_LAT__": f"{ev_s['task_latency_s']['mean']:.4f}",
        "__EV_SVC__": f"{ev_s['service_latency_s']['mean']:.4f}",
        "__EV_ENG__": f"{ev_s['ep_energy_kj']['mean']:.2f}",
        "__EV_ELIG__": f"{ev_s['uav_eligibility_pct']['mean']:.2f}",
        "__T4_BODY__": "\n".join(t4_lines),
        "__T5_BODY__": "\n".join(t5_lines),
        "__T6_BODY__": t6_body,
        "__T7_BODY__": "\n".join(t7_lines),
        "__T8_BODY__": "\n".join(t8_lines),
        "__T9_BODY__": "\n".join(t9_lines),
    }

    tex = TEX_TEMPLATE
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
    tex_path = build_tex()
    zip_path = package_zip()
    print(f"Wrote Overleaf LaTeX source: {tex_path}")
    print(f"Packaged Overleaf upload zip: {zip_path}")
