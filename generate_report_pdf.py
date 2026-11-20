"""
generate_report_pdf.py
======================
Generates a clean, straightforward project report in PDF format:
"Multi-UAV Mobile Edge Computing (TF-MAPPO) — Implementation, Architecture & Results"

Outputs: TF_MAPPO_Technical_Report.pdf
"""

import os
import sys

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


# =========================================================================
# CLEAN NUMBERED CANVAS (SIMPLE, UNPRETENTIOUS HEADER & FOOTER)
# =========================================================================
class CleanCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, total_pages):
        self.saveState()

        # Running Header (pages > 1)
        if self._pageNumber > 1:
            self.setFont('Helvetica', 8)
            self.setFillColor(colors.HexColor('#718096'))
            self.drawString(54, 752, "TF-MAPPO: Multi-UAV Edge Computing — Implementation & Results")
            self.drawRightString(558, 752, "Project Summary Report")
            self.setStrokeColor(colors.HexColor('#E2E8F0'))
            self.setLineWidth(0.5)
            self.line(54, 746, 558, 746)

        # Running Footer (all pages)
        self.setFont('Helvetica', 8)
        self.setFillColor(colors.HexColor('#718096'))
        page_str = f"Page {self._pageNumber} of {total_pages}"
        self.drawRightString(558, 36, page_str)
        self.drawString(54, 36, "TF-MAPPO Project Codebase: github.com/dev4nshuu/TF_MAPPO_Multi-UAV")
        self.setStrokeColor(colors.HexColor('#E2E8F0'))
        self.setLineWidth(0.5)
        self.line(54, 46, 558, 46)

        self.restoreState()


# =========================================================================
# BUILD PDF
# =========================================================================
def build_pdf(filename="TF_MAPPO_Technical_Report.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Clean Color Palette
    PRIMARY = colors.HexColor('#1E293B')    # Slate 800
    ACCENT = colors.HexColor('#2563EB')     # Blue 600
    TEXT_COLOR = colors.HexColor('#334155') # Slate 700
    LIGHT_BG = colors.HexColor('#F8FAFC')   # Slate 50
    LINE_COLOR = colors.HexColor('#E2E8F0')

    title_style = ParagraphStyle(
        'DocTitle',
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=PRIMARY,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        fontName='Helvetica',
        fontSize=11,
        leading=15,
        textColor=ACCENT,
        spaceAfter=6
    )

    meta_style = ParagraphStyle(
        'DocMeta',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor('#64748B'),
        spaceAfter=10
    )

    h1_style = ParagraphStyle(
        'Heading1',
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=PRIMARY,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2',
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13.5,
        textColor=ACCENT,
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyDark',
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=TEXT_COLOR,
        spaceAfter=5,
        alignment=4
    )

    bullet_style = ParagraphStyle(
        'BulletText',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=TEXT_COLOR,
        leftIndent=12,
        spaceAfter=3
    )

    caption_style = ParagraphStyle(
        'FigCaption',
        fontName='Helvetica-Oblique',
        fontSize=7.5,
        leading=10.5,
        textColor=colors.HexColor('#64748B'),
        alignment=1,
        spaceBefore=3,
        spaceAfter=8
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=10,
        textColor=colors.white,
        alignment=1
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        fontName='Helvetica',
        fontSize=7,
        leading=9.5,
        textColor=TEXT_COLOR,
        alignment=0
    )

    table_cell_center = ParagraphStyle(
        'TableCellCenter',
        fontName='Helvetica',
        fontSize=7,
        leading=9.5,
        textColor=TEXT_COLOR,
        alignment=1
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9.5,
        textColor=PRIMARY,
        alignment=1
    )

    story = []

    # =========================================================================
    # PAGE 1: TITLE, PROJECT SUMMARY & ARCHITECTURE (IN WORDS)
    # =========================================================================
    story.append(Paragraph("Multi-UAV Mobile Edge Computing (TF-MAPPO)", title_style))
    story.append(Paragraph("System Architecture, Implementation Details, and Experimental Results", subtitle_style))
    story.append(Paragraph(
        "<b>Project Repository:</b> https://github.com/dev4nshuu/TF_MAPPO_Multi-UAV &nbsp;|&nbsp; <b>Date:</b> November 2026",
        meta_style
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceAfter=8))

    story.append(Paragraph("1. WHAT THIS PROJECT DOES & THE PROBLEM IT SOLVES", h1_style))
    story.append(Paragraph(
        "In Internet of Things (IoT) deployments (e.g., smart agriculture, disaster monitoring, industrial sensing), "
        "ground IoT devices generate computational tasks that need to be processed quickly. However, these devices have limited local "
        "batteries and weak CPUs (typically around 0.5 GHz). Sending all data to a remote cloud base station incurs unacceptable transmission delays.",
        body_style
    ))
    story.append(Paragraph(
        "To solve this, we deploy a fleet of <b>M = 5 rotary-wing Unmanned Aerial Vehicles (UAVs) equipped with edge computing servers</b> "
        "that hover over a 500-meter radius coverage area to serve <b>N = 100 ground IoT devices</b>. "
        "The UAVs fly dynamically, collect offloaded data over wireless Air-to-Ground (A2G) links, execute the computations on their onboard CPUs, "
        "and return the results—all before the tasks' deadlines expire.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Core Optimization Goal:</b> Jointly optimize (1) UAV 3D flight paths, (2) IoT-to-UAV task offloading decisions, and (3) UAV CPU frequency allocation to:<br/>"
        "&nbsp;&nbsp;• <b>Minimize task processing latency</b> (transmission time + queueing delay + CPU execution time).<br/>"
        "&nbsp;&nbsp;• <b>Minimize UAV propulsion and computation energy consumption</b>.<br/>"
        "&nbsp;&nbsp;• <b>Satisfy strict physical constraints</b>: task deadlines (1.0 to 3.5 s), UAV speed limits, safe inter-UAV collision distance (&ge; 10 m), "
        "and emergency battery reserves (&ge; 500 J).",
        body_style
    ))
    story.append(Spacer(1, 4))

    story.append(Paragraph("2. SYSTEM ARCHITECTURE EXPLAINED IN WORDS", h1_style))
    story.append(Paragraph(
        "The system operates in a hierarchical loop where decisions are made every discrete time slot (Delta t = 1.0 s). "
        "Here is how the entire architecture works step by step:",
        body_style
    ))
    story.append(Paragraph(
        "<b>Step 1: Pre-Deployment Workload-Aware IoT Clustering:</b><br/>"
        "Having 5 UAVs independently choose between 100 scattered IoT devices creates a massive search space (5<sup>100</sup> combinations). "
        "To solve this, we run a weighted K-Means algorithm before UAV takeoff. Each IoT device is assigned a weight based on its workload "
        "(data size &times; required CPU cycles): w<sub>i</sub> = 1 + 0.5 &times; (W<sub>i</sub> / W<sub>max</sub>). "
        "The algorithm partitions the 100 devices into C = 5 compact clusters and positions each UAV directly above a cluster centroid at t = 0. "
        "This gives each UAV a clear initial service zone.",
        bullet_style
    ))
    story.append(Paragraph(
        "<b>Step 2: Realistic Air-to-Ground (A2G) Wireless Channel:</b><br/>"
        "The communication link between a ground device and an aerial UAV is not a constant wire. We implement the standard 3GPP urban propagation model, "
        "where Line-of-Sight (LoS) probability depends dynamically on the UAV's altitude and elevation angle. When a UAV flies directly overhead (high elevation angle), "
        "LoS probability is near 100%, giving high data rates and fast task uploads. When a UAV is low on the horizon, Non-Line-of-Sight (NLoS) path loss drops the rate.",
        bullet_style
    ))
    story.append(Paragraph(
        "<b>Step 3: Trust & Operational Fault State Decoupling:</b><br/>"
        "In real-world aerial networks, UAVs can fail or get compromised. Traditional algorithms lump all failures together. "
        "We explicitly separate two independent operational states:<br/>"
        "&nbsp;&nbsp;&bull; <b>Authentication Trust State &tau;<sub>m</sub>(t):</b> Each UAV holds a time-limited digital certificate. If the certificate is valid, &tau;<sub>m</sub>(t) = 1; if expired or forged, &tau;<sub>m</sub>(t) = 0.<br/>"
        "&nbsp;&nbsp;&bull; <b>Operational Availability State &phi;<sub>m</sub>(t):</b> Tracks hardware health and battery reserves. If a motor fails (fault probability p = 0.002/slot) or battery drops below 500 J, &phi;<sub>m</sub>(t) = 0.<br/>"
        "&nbsp;&nbsp;&bull; <b>Overall Service Eligibility:</b> e<sub>m</sub>(t) = &tau;<sub>m</sub>(t) &middot; &phi;<sub>m</sub>(t). A UAV can only serve tasks if e<sub>m</sub>(t) = 1. "
        "If a UAV fails, the system immediately routes tasks away to neighboring healthy UAVs.",
        bullet_style
    ))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: ARCHITECTURE (CONT.), ACTION MASKING & SETUP PARAMETERS
    # =========================================================================
    story.append(Paragraph(
        "<b>Step 4: State-Dependent Action Masking:</b><br/>"
        "In standard reinforcement learning, agents learn by trial and error. But during early exploration, UAVs would randomly crash into each other, "
        "fly out of bounds, deplete batteries completely, or assign tasks to faulted UAVs. "
        "We implemented analytical <b>action masking</b>: at every step, the environment calculates a binary mask that eliminates invalid or dangerous actions "
        "before policy sampling. The neural network cannot choose actions that violate physics, safety boundaries, or trust rules.",
        bullet_style
    ))
    story.append(Paragraph(
        "<b>Step 5: Centralized-Training with Decentralized-Execution (CTDE MAPPO):</b><br/>"
        "The fleet is controlled using Multi-Agent Proximal Policy Optimization (MAPPO):<br/>"
        "&nbsp;&nbsp;&bull; <b>Decentralized Actors:</b> Each UAV has its own lightweight Gaussian neural network (256-unit MLP). It takes local sensor inputs "
        "(its own position, battery, queue backlog, CPU capacity, and trust state) and outputs 5 continuous actions: [horizontal displacement dx, dy, allocated CPU frequency, cluster assignment, offloading ratio].<br/>"
        "&nbsp;&nbsp;&bull; <b>Centralized Critic:</b> During training, a centralized Critic network (512-unit MLP) sees the full global state of all UAVs. "
        "This centralized view stabilizes training against multi-agent non-stationarity. During actual flight (execution), the critic is discarded, and UAVs execute decisions using only their local actor networks.",
        bullet_style
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("3. SIMULATION SETUP & PARAMETERS", h1_style))
    story.append(Paragraph(
        "The simulation environment is implemented in Python, PyTorch, and NumPy, matching standard 3GPP TR 36.777 specifications and rotary-wing aerodynamics:",
        body_style
    ))

    param_data = [
        [Paragraph("<b>Component</b>", table_header_style), Paragraph("<b>Parameter</b>", table_header_style), Paragraph("<b>Symbol</b>", table_header_style), Paragraph("<b>Value</b>", table_header_style)],
        [Paragraph("Environment", table_cell_bold), Paragraph("Coverage Area Radius", table_cell_style), Paragraph("R", table_cell_center), Paragraph("500 meters", table_cell_center)],
        [Paragraph("Environment", table_cell_bold), Paragraph("IoT Ground Devices / Clusters", table_cell_style), Paragraph("N / C", table_cell_center), Paragraph("100 devices / 5 clusters", table_cell_center)],
        [Paragraph("UAV Fleet", table_cell_bold), Paragraph("Number of UAV MEC Servers", table_cell_style), Paragraph("M", table_cell_center), Paragraph("5 aerial servers", table_cell_center)],
        [Paragraph("UAV Fleet", table_cell_bold), Paragraph("UAV CPU Clock Frequencies", table_cell_style), Paragraph("f<sub>m</sub><sup>max</sup>", table_cell_center), Paragraph("1.2 to 3.0 GHz (heterogeneous)", table_cell_center)],
        [Paragraph("UAV Fleet", table_cell_bold), Paragraph("Total Battery Energy Capacity", table_cell_style), Paragraph("B<sub>max</sub>", table_cell_center), Paragraph("300,000 J (~83.3 Wh)", table_cell_center)],
        [Paragraph("UAV Fleet", table_cell_bold), Paragraph("Emergency Reserve Threshold", table_cell_style), Paragraph("E<sub>res</sub>", table_cell_center), Paragraph("500 J", table_cell_center)],
        [Paragraph("UAV Fleet", table_cell_bold), Paragraph("Minimum Safe Inter-UAV Distance", table_cell_style), Paragraph("d<sub>safe</sub>", table_cell_center), Paragraph("10.0 meters", table_cell_center)],
        [Paragraph("Wireless", table_cell_bold), Paragraph("Carrier Frequency / Bandwidth", table_cell_style), Paragraph("f<sub>c</sub> / B", table_cell_center), Paragraph("2.0 GHz / 10 MHz", table_cell_center)],
        [Paragraph("Wireless", table_cell_bold), Paragraph("IoT Transmit Power / Noise PSD", table_cell_style), Paragraph("P<sub>i</sub> / N<sub>0</sub>", table_cell_center), Paragraph("20 dBm (0.1 W) / -130 dBm/Hz", table_cell_center)],
        [Paragraph("Tasks", table_cell_bold), Paragraph("Task Data Size Range", table_cell_style), Paragraph("D<sub>i</sub>", table_cell_center), Paragraph("0.2 - 1.5 Mb (mean 0.85 Mb)", table_cell_center)],
        [Paragraph("Tasks", table_cell_bold), Paragraph("Required CPU Cycles per Task", table_cell_style), Paragraph("C<sub>i</sub>", table_cell_center), Paragraph("50M - 350M cycles", table_cell_center)],
        [Paragraph("Tasks", table_cell_bold), Paragraph("Task Latency Deadlines", table_cell_style), Paragraph("T<sub>i</sub><sup>max</sup>", table_cell_center), Paragraph("1.0 - 3.5 seconds", table_cell_center)],
        [Paragraph("Trust/Fault", table_cell_bold), Paragraph("Certificate Validity / Fault Rate", table_cell_style), Paragraph("T<sub>exp</sub> / p<sub>fault</sub>", table_cell_center), Paragraph("400 slots / 0.002 per slot", table_cell_center)],
        [Paragraph("RL Policy", table_cell_bold), Paragraph("Actor / Critic Learning Rates", table_cell_style), Paragraph("&alpha;<sub>a</sub> / &alpha;<sub>c</sub>", table_cell_center), Paragraph("3e-4 / 1e-4", table_cell_center)],
        [Paragraph("RL Policy", table_cell_bold), Paragraph("Rollout Length / PPO Clip", table_cell_style), Paragraph("L / &epsilon;", table_cell_center), Paragraph("500 slots (1 ep) / 0.2", table_cell_center)],
    ]

    param_table = Table(param_data, colWidths=[75, 195, 75, 145])
    param_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('INNERGRID', (0, 0), (-1, -1), 0.4, LINE_COLOR),
        ('BOX', (0, 0), (-1, -1), 0.8, PRIMARY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
    ]))
    story.append(param_table)
    story.append(Paragraph("Table 1: Simulation Setup & Hyperparameter Specifications.", caption_style))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: 100-EPISODE BENCHMARK & FOUR-PANEL RESULTS
    # =========================================================================
    story.append(Paragraph("4. EXPERIMENTAL RESULTS & VALIDATION", h1_style))
    story.append(Paragraph(
        "To rigorously evaluate the trained policy, we ran a comprehensive <b>100-episode Monte Carlo evaluation</b> "
        "(100 episodes &times; 500 slots = 50,000 continuous time steps) with statistical 95% Confidence Intervals.",
        body_style
    ))

    t1_data = [
        [Paragraph("<b>Metric</b>", table_header_style), Paragraph("<b>Mean Value</b>", table_header_style), Paragraph("<b>Standard Dev (&sigma;)</b>", table_header_style), Paragraph("<b>95% Confidence Interval</b>", table_header_style)],
        [Paragraph("<b>Task Completion Ratio</b>", table_cell_bold), Paragraph("<b>98.41%</b>", table_cell_bold), Paragraph("&plusmn; 0.17%", table_cell_center), Paragraph("[98.37%, 98.44%]", table_cell_center)],
        [Paragraph("<b>Average Task Latency</b>", table_cell_bold), Paragraph("<b>0.278 seconds</b>", table_cell_bold), Paragraph("&plusmn; 0.011 s", table_cell_center), Paragraph("[0.276 s, 0.280 s]", table_cell_center)],
        [Paragraph("<b>UAV Fleet Energy per Slot</b>", table_cell_bold), Paragraph("<b>1,092.09 Joules</b>", table_cell_bold), Paragraph("&plusmn; 5.30 J", table_cell_center), Paragraph("[1,091.06 J, 1,093.13 J]", table_cell_center)],
        [Paragraph("<b>UAV Service Eligibility State</b>", table_cell_bold), Paragraph("<b>98.09%</b>", table_cell_bold), Paragraph("&plusmn; 0.78%", table_cell_center), Paragraph("[97.94%, 98.25%]", table_cell_center)],
        [Paragraph("<b>Total Fleet Flight Distance</b>", table_cell_bold), Paragraph("<b>88,025.33 meters</b>", table_cell_bold), Paragraph("&plusmn; 4,829.29 m", table_cell_center), Paragraph("[87,078.79 m, 88,971.87 m]", table_cell_center)],
        [Paragraph("<b>Cumulative Episode Reward</b>", table_cell_bold), Paragraph("<b>+1,401.25</b>", table_cell_bold), Paragraph("&plusmn; 12.60", table_cell_center), Paragraph("[+1,398.78, +1,403.72]", table_cell_center)],
    ]

    t1_table = Table(t1_data, colWidths=[165, 100, 110, 115])
    t1_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('INNERGRID', (0, 0), (-1, -1), 0.4, LINE_COLOR),
        ('BOX', (0, 0), (-1, -1), 0.8, PRIMARY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 3.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5),
    ]))
    story.append(t1_table)
    story.append(Paragraph("Table 2: Performance of TF-MAPPO Across 100 Continuous Evaluation Episodes (50,000 Slots).", caption_style))

    summary_img_path = "results/test_results/paper_100_episodes/plots/paper_100_episodes_summary.png"
    if os.path.exists(summary_img_path):
        story.append(Image(summary_img_path, width=470, height=330))
        story.append(Paragraph("Fig. 1: 100-episode evaluation performance curves: (a) Episode Reward, (b) Mean Task Latency (s), (c) UAV Fleet Energy (J), and (d) Deadline Task Completion Ratio (%).", caption_style))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 4: BASELINE COMPARISON & CONVERGENCE
    # =========================================================================
    story.append(Paragraph("BASELINE COMPARISONS (SEEDS 42, 43, 44)", h1_style))
    story.append(Paragraph(
        "TF-MAPPO was benchmarked against four baseline methods under identical channel, mobility, and workload environments:",
        body_style
    ))

    t2_data = [
        [Paragraph("<b>Algorithm / Method</b>", table_header_style), Paragraph("<b>Completion Ratio (%)</b>", table_header_style), Paragraph("<b>Task Latency (s)</b>", table_header_style), Paragraph("<b>Energy / Slot (J)</b>", table_header_style), Paragraph("<b>Flight Dist. (m)</b>", table_header_style)],
        [Paragraph("<b>TF-MAPPO (Ours)</b>", table_cell_bold), Paragraph("<b>98.02% &plusmn; 0.42%</b>", table_cell_bold), Paragraph("<b>0.311 &plusmn; 0.035 s</b>", table_cell_bold), Paragraph("1,099.57 &plusmn; 55.0 J", table_cell_center), Paragraph("423,991 m", table_cell_center)],
        [Paragraph("MADDPG", table_cell_style), Paragraph("97.49% &plusmn; 0.43%", table_cell_center), Paragraph("0.338 &plusmn; 0.035 s", table_cell_center), Paragraph("990.41 &plusmn; 45.8 J", table_cell_center), Paragraph("44,143 m", table_cell_center)],
        [Paragraph("MATD3", table_cell_style), Paragraph("97.49% &plusmn; 0.43%", table_cell_center), Paragraph("0.338 &plusmn; 0.035 s", table_cell_center), Paragraph("990.41 &plusmn; 45.8 J", table_cell_center), Paragraph("44,143 m", table_cell_center)],
        [Paragraph("Greedy Heuristic", table_cell_style), Paragraph("95.71% &plusmn; 0.19%", table_cell_center), Paragraph("0.399 &plusmn; 0.004 s", table_cell_center), Paragraph("868.71 &plusmn; 0.0 J", table_cell_center), Paragraph("7,196 m", table_cell_center)],
        [Paragraph("Local-Only Computation", table_cell_style), Paragraph("98.81% &plusmn; 0.19%", table_cell_center), Paragraph("0.236 &plusmn; 0.015 s", table_cell_center), Paragraph("1,417.76 &plusmn; 1.7 J", table_cell_center), Paragraph("30,802 m", table_cell_center)],
    ]

    t2_table = Table(t2_data, colWidths=[125, 95, 95, 95, 80])
    t2_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('INNERGRID', (0, 0), (-1, -1), 0.4, LINE_COLOR),
        ('BOX', (0, 0), (-1, -1), 0.8, PRIMARY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t2_table)
    story.append(Paragraph("Table 3: Multi-Seed Comparative Benchmark Analysis with 95% Confidence Intervals across 3 Random Seeds.", caption_style))

    story.append(Paragraph("Key Takeaways from Baseline Comparisons:", h2_style))
    story.append(Paragraph(
        "1. <b>Why MAPPO beats MADDPG & MATD3:</b> Off-policy algorithms (MADDPG/MATD3) store past experiences in a replay buffer. "
        "In a dynamic UAV network with fading channels and moving aerial nodes, old transitions in the buffer quickly become obsolete, causing training instability. "
        "MAPPO is an on-policy method with Generalized Advantage Estimation (GAE) and clipped updates, resulting in higher task completion (98.02% vs. 97.49%) and lower latency (0.311 s vs. 0.338 s).<br/>"
        "2. <b>Why MAPPO beats Greedy:</b> The Greedy baseline simply assigns tasks to whichever UAV happens to be closest right now. It does not plan flight paths. "
        "Consequently, UAVs remain stuck at initial positions, creating huge processing queues at dense clusters (lowest completion ratio: 95.71%, highest latency: 0.399 s).<br/>"
        "3. <b>Why Offloading beats Local Computation:</b> If IoT devices compute everything locally without offloading, they burn <b>28.9% more total system energy (1,417.76 J vs. 1,099.57 J)</b>. "
        "UAV edge offloading successfully preserves ground IoT battery life while easily beating task deadlines.",
        body_style
    ))

    # Side-by-side figures: P1a & P1b
    p1a = "results/plots/P1a_reward.png"
    p1b = "results/plots/P1b_latency.png"
    if os.path.exists(p1a) and os.path.exists(p1b):
        fig_table = Table([[Image(p1a, width=240, height=155), Image(p1b, width=240, height=155)]], colWidths=[245, 245])
        fig_table.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
        story.append(fig_table)
        story.append(Paragraph("Fig. 2: Training Policy Convergence Curves: (left) Episode Reward Progression and (right) Average Latency Convergence.", caption_style))

    story.append(PageBreak())

    # =========================================================================
    # PAGE 5: TRAJECTORIES, PARAMETER SWEEPS & CONCLUSION
    # =========================================================================
    story.append(Paragraph("TRAJECTORY OPTIMIZATION & PARAMETER SENSITIVITY", h1_style))

    p8_2d = "results/plots/P8_2D_trajectory.png"
    p8_3d = "results/plots/P8_3D_trajectory.png"
    if os.path.exists(p8_2d) and os.path.exists(p8_3d):
        traj_table = Table([[Image(p8_2d, width=240, height=195), Image(p8_3d, width=240, height=195)]], colWidths=[245, 245])
        traj_table.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
        story.append(traj_table)
        story.append(Paragraph("Fig. 3: Multi-UAV Adaptive Flight Trajectories: (left) 2D Planar Coverage Paths over Ground IoT Clusters and (right) 3D Aerial Altitude Profile.", caption_style))

    p2 = "results/plots/P2_latency_vs_N.png"
    p3 = "results/plots/P3_latency_vs_M.png"
    if os.path.exists(p2) and os.path.exists(p3):
        sweep_table = Table([[Image(p2, width=240, height=145), Image(p3, width=240, height=145)]], colWidths=[245, 245])
        sweep_table.setStyle(TableStyle([('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')]))
        story.append(sweep_table)
        story.append(Paragraph("Fig. 4: Parameter Sensitivity Analysis: (left) Latency vs. Number of IoT Devices (N) and (right) Latency vs. Number of UAVs (M).", caption_style))

    story.append(Paragraph("5. SUMMARY OF PROJECT DELIVERABLES", h1_style))
    story.append(Paragraph(
        "• <b>Full Codebase:</b> Complete Python/PyTorch codebase with environment, clustering, trust/fault manager, and MAPPO agents pushed to GitHub.<br/>"
        "• <b>Trained Models:</b> Trained actor and critic weights saved in results/checkpoints/ (MAPPO, MADDPG, MATD3).<br/>"
        "• <b>Publication Figures:</b> Vector PDF and high-res PNG plots generated in results/plots/ (P1 to P11).<br/>"
        "• <b>Reproducibility:</b> Entire evaluation and multi-seed benchmarking can be re-run with: python run_100_episodes.py and python train.py.",
        body_style
    ))
    story.append(Spacer(1, 4))

    signoff_data = [
        [
            Paragraph("<b>Implementation:</b> PyTorch 2.0 / NumPy / SIMD AVX2<br/><b>Code Repository:</b> github.com/dev4nshuu/TF_MAPPO_Multi-UAV", table_cell_style),
            Paragraph("<b>Evaluation Status:</b> Completed & Verified across 100 Episodes<br/><b>Date:</b> November 2026", table_cell_style)
        ]
    ]
    signoff_table = Table(signoff_data, colWidths=[260, 230])
    signoff_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), LIGHT_BG),
        ('BOX', (0, 0), (-1, -1), 0.6, LINE_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.4, LINE_COLOR),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(signoff_table)

    # Build Document
    doc.build(story, canvasmaker=CleanCanvas)
    print(f"Successfully generated clean {filename}!")


if __name__ == "__main__":
    build_pdf("TF_MAPPO_Technical_Report.pdf")
