"""
7th Semester Final End-Semester Project Report (IEEE Format, ~13-14 Pages)
==========================================================================
Authors: Pratik Pansare (IIT2023213), Divya Devanshu (IIT2023505), Agraj Singh (IIT2023075)
Department of Information Technology
Project: Joint Task Offloading and Adaptive Trajectory Optimization in
         Trust- and Fault-Aware Multi-UAV Edge IoT Networks
"""

import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BalancedColumns,
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# ==============================================================================
# FONT REGISTRATION (Times New Roman matching IEEEtran / Nimbus Roman)
# ==============================================================================
TNR_DIR = "/usr/share/fonts/truetype/msttcorefonts"
pdfmetrics.registerFont(TTFont("TNR", f"{TNR_DIR}/Times_New_Roman.ttf"))
pdfmetrics.registerFont(TTFont("TNRB", f"{TNR_DIR}/Times_New_Roman_Bold.ttf"))
pdfmetrics.registerFont(TTFont("TNRI", f"{TNR_DIR}/Times_New_Roman_Italic.ttf"))
pdfmetrics.registerFont(TTFont("TNRBI", f"{TNR_DIR}/Times_New_Roman_Bold_Italic.ttf"))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNRB", italic="TNRI", boldItalic="TNRBI")

pdfmetrics.registerFont(TTFont("DVSerif", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("DVSans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVMono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))

IN_SYM = '<font name="DVSerif" size="8.4">\u2208</font>'
NOTIN_SYM = '<font name="DVSerif" size="8.4">\u2209</font>'
NORM_SYM = '<font name="DVSerif" size="8.4">\u2225</font>'
CHK_SYM = '<font name="DVSans" size="8.4">\u2713</font>'

SET_I = "<b><i>I</i></b>"
SET_U = "<b><i>U</i></b>"
SET_K = "<b><i>K</i></b>"
SET_M = "<b><i>M</i></b>"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "results", "logs")
PLOT_DIR = os.path.join(BASE_DIR, "results", "plots")
EQ_DIR = "/tmp/ieee_eqs_render_14p"
os.makedirs(EQ_DIR, exist_ok=True)


def load_json(path):
    with open(path, "r") as f:
        return json.load(f)


# ==============================================================================
# MATPLOTLIB STIX EQUATION RENDERER (5 Clear, Easy-to-Explain Core Equations)
# ==============================================================================
plt.rcParams["font.family"] = "serif"
plt.rcParams["mathtext.fontset"] = "stix"


def render_eq_png(name, tex, fontsize=10.5):
    out_path = os.path.join(EQ_DIR, f"{name}.png")
    fig = plt.figure(figsize=(6.0, 0.9), dpi=300)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    t = ax.text(0.5, 0.5, tex, ha="center", va="center", fontsize=fontsize, color="#000000")
    fig.canvas.draw()
    bbox = t.get_window_extent(fig.canvas.get_renderer()).expanded(1.06, 1.18)
    bbox_in = bbox.transformed(fig.dpi_scale_trans.inverted())
    fig.savefig(out_path, dpi=300, bbox_inches=bbox_in, transparent=True)
    plt.close(fig)

    from PIL import Image as PILImage
    with PILImage.open(out_path) as im:
        px_w, px_h = im.size
    return out_path, px_w * 0.228, px_h * 0.228


def make_equation(name, tex, eq_num, col_w=252.0, fontsize=10.4):
    path, pt_w, pt_h = render_eq_png(name, tex, fontsize=fontsize)
    max_eq_w = col_w - 28.0
    if pt_w > max_eq_w:
        scale = max_eq_w / pt_w
        pt_w *= scale
        pt_h *= scale
    img = Image(path, width=pt_w, height=pt_h)
    num_p = Paragraph(f"({eq_num})", ParagraphStyle(
        "EqNum", fontName="TNR", fontSize=9.4, leading=11, alignment=TA_RIGHT
    ))
    tbl = Table([[img, num_p]], colWidths=[col_w - 26.0, 26.0])
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return tbl


# ==============================================================================
# IEEE STYLES & DOCUMENT TEMPLATE
# ==============================================================================
def get_styles():
    s = {}
    s["Title"] = ParagraphStyle(
        "IEEETitle", fontName="TNR", fontSize=19.8, leading=23.8,
        alignment=TA_CENTER, textColor=colors.black, spaceAfter=4
    )
    s["SubTitle"] = ParagraphStyle(
        "IEEESubTitle", fontName="TNRI", fontSize=10.5, leading=13,
        alignment=TA_CENTER, textColor=colors.HexColor("#1F2937"), spaceAfter=6
    )
    s["AuthorName"] = ParagraphStyle(
        "IEEEAuthor", fontName="TNR", fontSize=10.5, leading=13,
        alignment=TA_CENTER, textColor=colors.black
    )
    s["AuthorAffil"] = ParagraphStyle(
        "IEEEAffil", fontName="TNRI", fontSize=8.6, leading=10.8,
        alignment=TA_CENTER, textColor=colors.HexColor("#374151")
    )
    s["Abstract"] = ParagraphStyle(
        "IEEEAbstract", fontName="TNRB", fontSize=8.7, leading=11.3,
        alignment=TA_JUSTIFY, textColor=colors.black, spaceAfter=4
    )
    s["IndexTerms"] = ParagraphStyle(
        "IEEEIndex", fontName="TNRB", fontSize=8.4, leading=10.8,
        alignment=TA_JUSTIFY, textColor=colors.black, spaceAfter=5
    )
    s["Sec1"] = ParagraphStyle(
        "IEEESec1", fontName="TNR", fontSize=9.8, leading=12.0,
        alignment=TA_CENTER, spaceBefore=8.0, spaceAfter=3.2, keepWithNext=True
    )
    s["Sec2"] = ParagraphStyle(
        "IEEESec2", fontName="TNRI", fontSize=9.7, leading=11.6,
        alignment=TA_LEFT, spaceBefore=5.2, spaceAfter=2.2, keepWithNext=True
    )
    s["BodyFirst"] = ParagraphStyle(
        "IEEEBodyFirst", fontName="TNR", fontSize=9.5, leading=11.8,
        alignment=TA_JUSTIFY, spaceAfter=2.0
    )
    s["Body"] = ParagraphStyle(
        "IEEEBody", fontName="TNR", fontSize=9.5, leading=11.8,
        alignment=TA_JUSTIFY, firstLineIndent=9.5, spaceAfter=2.0
    )
    s["Bullet"] = ParagraphStyle(
        "IEEEBullet", fontName="TNR", fontSize=9.3, leading=11.5,
        alignment=TA_JUSTIFY, leftIndent=11, firstLineIndent=-7, spaceAfter=2.2
    )
    s["FigCap"] = ParagraphStyle(
        "IEEEFigCap", fontName="TNR", fontSize=8.0, leading=9.8,
        alignment=TA_JUSTIFY, textColor=colors.HexColor("#111827"), spaceBefore=2.5, spaceAfter=4.5
    )
    s["TblTitle"] = ParagraphStyle(
        "IEEETblTitle", fontName="TNR", fontSize=8.1, leading=10.0, alignment=TA_CENTER
    )
    s["TblHdr"] = ParagraphStyle(
        "IEEETblHdr", fontName="TNRB", fontSize=7.6, leading=10.6, alignment=TA_CENTER
    )
    s["TblCell"] = ParagraphStyle(
        "IEEETblCell", fontName="TNR", fontSize=7.5, leading=9.2, alignment=TA_CENTER
    )
    s["TblCellB"] = ParagraphStyle(
        "IEEETblCellB", fontName="TNRB", fontSize=7.5, leading=9.2, alignment=TA_CENTER
    )
    s["TblCellL"] = ParagraphStyle(
        "IEEETblCellL", fontName="TNR", fontSize=7.5, leading=9.2, alignment=TA_LEFT
    )
    s["TblCellLB"] = ParagraphStyle(
        "IEEETblCellLB", fontName="TNRB", fontSize=7.5, leading=9.2, alignment=TA_LEFT
    )
    s["TblNote"] = ParagraphStyle(
        "IEEETblNote", fontName="TNR", fontSize=7.2, leading=8.9,
        alignment=TA_JUSTIFY, spaceBefore=2, spaceAfter=3.5
    )
    s["AlgoHdr"] = ParagraphStyle(
        "IEEEAlgoHdr", fontName="TNRB", fontSize=8.3, leading=10.2, alignment=TA_LEFT
    )
    s["AlgoLine"] = ParagraphStyle(
        "IEEEAlgoLine", fontName="TNR", fontSize=8.0, leading=9.9,
        alignment=TA_LEFT, leftIndent=12, firstLineIndent=-12
    )
    s["Ref"] = ParagraphStyle(
        "IEEERef", fontName="TNR", fontSize=7.8, leading=9.5,
        alignment=TA_JUSTIFY, leftIndent=15, firstLineIndent=-15, spaceAfter=2.0
    )
    return s


def draw_page_chrome(canvas, doc):
    canvas.saveState()
    page_num = doc.page
    w, h = letter
    canvas.setFont("TNR", 8.5)
    canvas.setFillColor(colors.black)
    canvas.drawRightString(w - 45, h - 30, f"{page_num}")
    if page_num > 1:
        canvas.setFont("TNRI", 7.8)
        canvas.setFillColor(colors.HexColor("#4B5563"))
        canvas.drawString(45, h - 30, "7th Semester Final End-Semester Project Report — Trust- and Fault-Aware Multi-UAV MEC (TF-MAPPO)")
    canvas.setFont("TNR", 7.6)
    canvas.setFillColor(colors.HexColor("#6B7280"))
    canvas.drawString(45, 28, "Pratik Pansare (IIT2023213), Divya Devanshu (IIT2023505), Agraj Singh (IIT2023075)  |  github.com/dev4nshuu/TF_MAPPO_Multi-UAV")
    canvas.drawRightString(w - 45, 28, f"Page {page_num}")
    canvas.restoreState()


def make_wide_figure(img_path, caption, styles, max_w=510.0, max_h=210.0):
    from PIL import Image as PILImage
    with PILImage.open(img_path) as im:
        pw, ph = im.size
    aspect = pw / float(ph)
    w = max_w
    h = w / aspect
    if h > max_h:
        h = max_h
        w = h * aspect
    img = Image(img_path, width=w, height=h)
    img.hAlign = "CENTER"
    return KeepTogether([
        Spacer(1, 2),
        img,
        Paragraph(caption, styles["FigCap"]),
        Spacer(1, 2),
    ])


def make_algo_box(title, io_lines, steps, styles, col_w=252.0):
    """Readable plain-English IEEE pseudocode algorithm block."""
    rows = [[Paragraph(title, styles["AlgoHdr"])]]
    for line in io_lines:
        rows.append([Paragraph(line, styles["AlgoLine"])])
    for idx, line in enumerate(steps, 1):
        rows.append([Paragraph(f"<b>{idx:2d}</b>&nbsp;&nbsp;{line}", styles["AlgoLine"])])
    tbl = Table(rows, colWidths=[col_w - 4], splitByRow=0)
    tbl.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 1.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F8FAFC")),
    ]))
    return tbl


def build_ieee_table(title, headers, data_rows, col_widths, styles, note=None, left_col0=True):
    n_cols = len(headers)
    title_row = [Paragraph(title, styles["TblTitle"])] + [""] * (n_cols - 1)
    hdr_row = [Paragraph(h, styles["TblHdr"]) for h in headers]
    rows = [title_row, hdr_row]

    bold_indices = []
    for ri, r in enumerate(data_rows, start=2):
        is_bold = False
        if r and isinstance(r[0], str) and ("Proposed" in r[0] or "TF-MAPPO" in r[0] or "Full " in r[0]):
            is_bold = True
            bold_indices.append(ri)
        row_cells = []
        for ci, val in enumerate(r):
            if ci == 0 and left_col0:
                st = styles["TblCellLB"] if is_bold else styles["TblCellL"]
            else:
                st = styles["TblCellB"] if is_bold else styles["TblCell"]
            row_cells.append(Paragraph(str(val), st))
        rows.append(row_cells)

    tbl = Table(rows, colWidths=col_widths, repeatRows=2, splitByRow=0)
    ts = [
        ("SPAN", (0, 0), (-1, 0)),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 3),
        ("TOPPADDING", (0, 0), (-1, 0), 1.5),
        ("LINEABOVE", (0, 1), (-1, 1), 1.0, colors.black),
        ("LINEBELOW", (0, 1), (-1, 1), 0.7, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, colors.black),
        ("VALIGN", (0, 1), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 1), (-1, -1), 2.1),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 2.1),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]
    for ri in bold_indices:
        ts.append(("BACKGROUND", (0, ri), (-1, ri), colors.HexColor("#EFF6FF")))
    tbl.setStyle(TableStyle(ts))
    tbl.hAlign = "CENTER"

    items = [Spacer(1, 2), tbl]
    if note:
        items.append(Paragraph(note, styles["TblNote"]))
    else:
        items.append(Spacer(1, 3))
    return KeepTogether(items)


def two_col(flowables):
    return BalancedColumns(
        flowables,
        nCols=2,
        needed=36,
        spaceBefore=0,
        spaceAfter=2,
        leftPadding=0,
        rightPadding=0,
        innerPadding=14,
    )


def build_report(output_pdf="TF_MAPPO_EndSem_Report_IEEE.pdf"):
    styles = get_styles()

    clus = load_json(os.path.join(LOG_DIR, "clustering_analysis.json"))
    all_b = load_json(os.path.join(LOG_DIR, "all_baselines_comparison.json"))
    det = load_json(os.path.join(LOG_DIR, "detailed_trace_and_ablation.json"))
    ta = load_json(os.path.join(LOG_DIR, "ta_experiments.json"))
    ev100 = load_json(os.path.join(BASE_DIR, "results", "test_results", "paper_100_episodes", "metrics.json"))

    doc = BaseDocTemplate(
        os.path.join(BASE_DIR, output_pdf),
        pagesize=letter,
        leftMargin=45, rightMargin=45, topMargin=46, bottomMargin=44,
        title="Joint Task Offloading and Adaptive Trajectory Optimization in Trust- and Fault-Aware Multi-UAV Edge IoT Networks",
        author="Pratik Pansare (IIT2023213), Divya Devanshu (IIT2023505), Agraj Singh (IIT2023075)"
    )
    frame = Frame(45, 44, 522, 702, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="main")
    doc.addPageTemplates([PageTemplate(id="IEEE", frames=[frame], onPage=draw_page_chrome)])

    story = []

    # ==========================================================================
    # IEEE TITLE BANNER & 3-AUTHOR TEAM HEADER (Full Width)
    # ==========================================================================
    story.append(Paragraph(
        "Joint Task Offloading and Adaptive Trajectory Optimization in Trust- and Fault-Aware Multi-UAV Edge IoT Networks",
        styles["Title"]
    ))
    story.append(Paragraph(
        "7th Semester Final End-Semester Project Report",
        styles["SubTitle"]
    ))

    author_tbl = Table([
        [
            Paragraph("<b>Pratik Pansare</b>", styles["AuthorName"]),
            Paragraph("<b>Divya Devanshu</b>", styles["AuthorName"]),
            Paragraph("<b>Agraj Singh</b>", styles["AuthorName"]),
        ],
        [
            Paragraph("Enrollment No: IIT2023213<br/>Department of Information Technology<br/>7th Semester Project Group", styles["AuthorAffil"]),
            Paragraph("Enrollment No: IIT2023505<br/>Department of Information Technology<br/>7th Semester Project Group", styles["AuthorAffil"]),
            Paragraph("Enrollment No: IIT2023075<br/>Department of Information Technology<br/>7th Semester Project Group", styles["AuthorAffil"]),
        ],
    ], colWidths=[174, 174, 174])
    author_tbl.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(author_tbl)
    story.append(Paragraph(
        'Project Repository: <font name="DVMono" size="7.8">https://github.com/dev4nshuu/TF_MAPPO_Multi-UAV</font>  |  Academic Year: 2026',
        ParagraphStyle("RepoLine", fontName="TNR", fontSize=8.2, leading=11, alignment=TA_CENTER, textColor=colors.HexColor("#374151"), spaceAfter=4)
    ))
    story.append(HRFlowable(width="100%", thickness=0.7, color=colors.HexColor("#9CA3AF"), spaceAfter=5))

    tf_s = all_b["TF-MAPPO"]["metrics_ci95"]
    ev_s = ev100["metrics"]

    # ==========================================================================
    # BLOCK 1: ABSTRACT, INTRODUCTION (PROBLEM + CONTRIBUTIONS), RELATED WORK
    # ==========================================================================
    b1 = []
    b1.append(Paragraph(
        f'<i><b>Abstract</b></i><b>—Unmanned aerial vehicles (UAVs) carrying mobile edge computing (MEC) servers deliver '
        f'flexible, low-latency computation and wireless access for geographically distributed Internet of Things (IoT) '
        f'deployments. In practical applications, routine telemetry tasks coexist with bursty event-driven alarms whose '
        f'payload sizes, CPU cycle demands, and deadlines vary dynamically across time and space. Meanwhile, aerial servers '
        f'must respect bounded concurrent radio links, persistent onboard queues, rotary-wing battery limits, flight safety, '
        f'time-bounded digital trust certificates, and unpredictable hardware faults. This project designs and validates '
        f'TF-MAPPO—a hierarchical Trust- and Fault-Aware Action-Masked Multi-Agent Proximal Policy Optimization framework—'
        f'that jointly optimizes spatial cluster navigation, task admission, concurrent uplink scheduling, CPU allocation, and '
        f'3D UAV flight trajectories. Before deployment, spatial K-means++ partitions static IoT nodes into compact navigation '
        f'regions without locking users permanently to one UAV. During flight, service eligibility strictly separates security '
        f'certificate validity (\u03c4<sub><i>m</i></sub>) from hardware operational health (\u03c6<sub><i>m</i></sub>), while '
        f'binary action masking eliminates infeasible offloading proposals prior to sampling. Under identical simulator '
        f'constraints across nine benchmarked algorithms (TF-MAPPO, Standard MAPPO, IPPO, MADDPG, MATD3, A3C, IDDPG, '
        f'Mobile Greedy-EDF, and Random Feasible), TF-MAPPO achieves the best composite Problem P1 score '
        f'(<i>J</i><sub>P1</sub> = {tf_s["j_p1"]["mean"]:.3f} \u00b1 {tf_s["j_p1"]["ci95"]:.3f}), highest on-time '
        f'completion ratio (\u03b7<sup>task</sup> = {tf_s["completion_ratio_pct"]["mean"]:.2f}%), lowest completed latency '
        f'({tf_s["latency_s"]["mean"]:.3f} s), zero invalid access attempts, and {ev_s["completion_ratio_pct"]["mean"]:.2f}% '
        f'deadline completion across a 50,000-slot held-out evaluation with 0.510 ms actor inference per step.</b>',
        styles["Abstract"]
    ))
    b1.append(Paragraph(
        '<i><b>Index Terms</b></i><b>—Multi-UAV mobile edge computing (MEC), multi-agent reinforcement learning (MAPPO), '
        'task offloading, trajectory optimization, action masking, trust and fault awareness, K-means++ clustering.</b>',
        styles["IndexTerms"]
    ))

    b1.append(Paragraph("I. INTRODUCTION", styles["Sec1"]))
    b1.append(Paragraph(
        'Unmanned aerial vehicles (UAVs) equipped with onboard mobile edge computing (MEC) servers provide flexible compute '
        'and uplink connectivity for large-scale Internet of Things (IoT) networks [1]–[3]. Ground sensing devices typically '
        'rely on low-power microcontrollers (0.25 GHz class MCUs) and tight battery budgets, making them unable to execute '
        'latency-sensitive inference or multi-sensor fusion before sub-second or two-second deadlines expire. In practical field '
        'deployments, task arrivals depend both on periodic monitoring schedules and localized triggers (e.g., anomaly detections '
        'or industrial equipment alarms). Consequently, even hardware-identical devices generate workloads with markedly '
        'different data sizes, processing cycles, and deadlines across space and time.',
        styles["BodyFirst"]
    ))
    b1.append(Paragraph(
        'Because air-to-ground (A2G) link rates depend directly on UAV elevation and distance while onboard CPU queues persist '
        'across time slots, task admission, uplink scheduling, CPU allocation, and 3D flight control are tightly coupled. '
        'Simultaneously, organizing ground devices via pre-deployment spatial K-means++ clustering establishes macro-level '
        'navigation landmarks so UAVs spread intelligently over active areas without wasting propulsion energy flying over empty '
        'terrain—yet actual wireless service must follow real-time radio reachability rather than rigid cluster silos.',
        styles["Body"]
    ))

    b1.append(Paragraph("A. Problem Definition and Motivation", styles["Sec2"]))
    b1.append(Paragraph(
        'Three practical operational challenges motivate the design of our TF-MAPPO framework:',
        styles["BodyFirst"]
    ))
    b1.append(Paragraph(
        '1) <i>Non-Exclusive Spatial Navigation vs. Rigid Clusters:</i> Static K-means++ partitioning provides compact waypoints '
        'governed by silhouette quality and a geographical planning radius (<i>R</i><sub>plan</sub> = 250 m), independent of '
        'fleet size <i>M</i>. However, binding devices permanently to fixed UAV groups creates bottlenecks during asymmetric '
        'event bursts. In our system, clusters act strictly as navigation references, permitting any reachable UAV within '
        '280 m radio range to serve overflow demand.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '2) <i>Decoupling Security Trust from Hardware Faults:</i> Authentication schemes [4], [5] verify whether a UAV holds '
        'a valid credential, whereas fault monitors track physical availability. In field operation, a valid UAV can suffer a '
        'motor or processor failure, and a healthy UAV can experience digital certificate expiry (which blocks accepting new '
        'offloads without erasing or halting already-uploaded local CPU tasks). Modeling these two states independently protects '
        'both security and in-flight work continuity.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '3) <i>Eliminating Infeasible Decisions in Hybrid Multi-Agent RL:</i> Multi-Agent PPO (MAPPO) [9] coordinates fleets '
        'effectively via centralized training and decentralized execution (CTDE). Yet unmasked policies frequently propose '
        'impossible offloads to faulted, untrusted, out-of-range, or saturated UAVs (exceeding the per-UAV simultaneous link '
        'limit <i>K</i><sub><i>m</i></sub><sup>comm</sup> = 8). Binary action masking [10] removes infeasible options prior '
        'to action selection, keeping training focused on productive cooperation.',
        styles["Bullet"]
    ))

    b1.append(Paragraph("B. Main Contributions", styles["Sec2"]))
    b1.append(Paragraph(
        'Aligned with the design methodology and codebase verified in this 7th-semester project, our contributions are:',
        styles["BodyFirst"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Hierarchical Spatial Clustering Mechanism:</b> Applies K-means++ (20 restarts) across candidate cluster counts '
        '{2, 4, 6, 8, 12} evaluated by cluster inertia, silhouette score, and 250 m planning-radius compliance to choose '
        '<i>C</i><sub>geo</sub> = 6 navigation landmarks without creating hard offloading barriers.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Environment-Aware Multi-UAV MEC Simulator:</b> Models bursty heterogeneous task profiles, fly-then-hover '
        '3GPP LoS channels, bounded concurrent uplinks (<i>K</i><sub><i>m</i></sub><sup>comm</sup> = 8), Earliest Deadline '
        'First (EDF) scheduling, persistent CPU queues, rotary-wing propulsion energy [23], and independent certificate/fault states.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Trust- and Fault-Aware Action-Masked TF-MAPPO:</b> Implements a two-stage five-head actor with binary '
        'feasibility masking, trajectory safety shields, and centralized critic training, eliminating all infeasible offload '
        'proposals (0.0 blocked attempts vs. 214.7–295.2 in unmasked learners).',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Matched 9-Algorithm Benchmark &amp; Sensitivity Suite:</b> Built and evaluated TF-MAPPO alongside 8 learning '
        'and heuristic baselines under identical simulator constraints, plus 100-episode held-out testing, cluster-count studies, '
        'fault-recovery timelines, ablations, node/fleet scaling, and channel/arrival/power/payload sweeps.',
        styles["Bullet"]
    ))

    # SECTION II
    b1.append(Paragraph("II. STATE-OF-THE-ART WORK AND RESEARCH GAPS", styles["Sec1"]))
    b1.append(Paragraph("A. UAV-Assisted MEC Offloading &amp; Trajectory Optimization", styles["Sec2"]))
    b1.append(Paragraph(
        'Multi-UAV edge computing balances load across dispersed ground IoT nodes and cuts processing delay. Yang et al. [1] '
        'coupled multi-UAV deployment with learning-based scheduling, while Seid et al. [2] designed a DRL strategy for '
        'collaborative cluster offloading. Because wireless gain tracks UAV coordinates closely, Zhao et al. [6] framed '
        'joint trajectory and offloading as cooperative MARL. Subsequent advances explored knowledge-assisted MARL [7], task '
        'priorities [8], hierarchical aerial DRL [3], [11], wireless-powered dynamic scheduling [12], and heterogeneous multi-tier '
        'energy-efficient offloading [13]. However, these works largely select aerial servers by channel and queue state alone, '
        'omitting live cryptographic trust and temporary hardware faults.',
        styles["BodyFirst"]
    ))

    b1.append(Paragraph("B. Multi-Agent Coordination, Spatial Clustering &amp; Action Masking", styles["Sec2"]))
    b1.append(Paragraph(
        'To stabilize non-stationary multi-drone control, Kang et al. [9] applied MAPPO [24] under CTDE, improving over '
        'independent learners (IPPO [25]), while Wang et al. [14] and Tarekegn et al. [15] studied multi-agent bandwidth and '
        'federated flight control. Meta-heuristic and bilevel schemes appeared in [20]–[22]. Separately, K-means++ [16] and '
        'silhouette validation [17] have guided aerial partitioning in Xu et al. [18], Tran et al. [19], and Kim and Park [31], '
        'predominantly for sensor data gathering without persistent CPU queues. Guo et al. [32] combined interference-aware '
        'K-means with soft actor–critic, and Bao et al. [10] introduced state-dependent action masking to filter impossible '
        'offloading selections in agricultural UAV networks.',
        styles["BodyFirst"]
    ))

    b1.append(Paragraph("C. Security-, Trust-, Fault-Aware MEC &amp; Research Gaps", styles["Sec2"]))
    b1.append(Paragraph(
        'Air-ground broadcasts heighten vulnerability to rogue servers and jamming. Secure DRL video offloading [26], '
        'blockchain-assisted offloading [27], and anti-eavesdropping trajectories [28] address link secrecy, while R3ACWU [4] '
        'and TOFU [5] integrate lightweight authentication and trust evaluation. Comparing prior works in Table I reveals three '
        'unresolved gaps targeted by this project:',
        styles["BodyFirst"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Gap 1 (Conflated Trust &amp; Hardware Faults):</b> Existing models rarely separate certificate expiry '
        '(\u03c4<sub><i>m</i></sub>) from hardware faults (\u03c6<sub><i>m</i></sub>), causing insecure admissions or lost in-flight tasks.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Gap 2 (Rigid Clustering Silos):</b> Binding devices strictly to static clusters wastes nearby UAV capacity '
        'during localized bursts, unlike our non-exclusive coverage-based admission.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Gap 3 (Incomplete Baseline Validation):</b> Few studies validate MAPPO under an identical constrained simulator '
        'against matched Standard MAPPO, IPPO, MADDPG [29], MATD3 [30], A3C, IDDPG, and EDF heuristics.',
        styles["Bullet"]
    ))

    story.append(two_col(b1))

    # WIDE TABLE I & ORIGINAL MINIMALIST FIG 1
    t1_headers = ["Reference Study", "Task\nOffload", "MARL", "3D\nTraj.", "K-Means\nClust.", "Action\nMask", "Trust\nCert.", "Fault\nModel", "Lat. &\nEnergy"]
    t1_rows = [
        ["Yang et al. [1]", CHK_SYM, "–", "–", "–", "–", "–", "–", CHK_SYM],
        ["Seid et al. [2]", CHK_SYM, CHK_SYM, "–", "–", "–", "–", "–", CHK_SYM],
        ["Zhao [6] / Li [7] / Hao [8]", CHK_SYM, CHK_SYM, CHK_SYM, "–", "–", "–", "–", CHK_SYM],
        ["Kang et al. [9] (MAPPO)", CHK_SYM, CHK_SYM, "–", "–", "–", "–", "–", CHK_SYM],
        ["Bao et al. [10]", CHK_SYM, CHK_SYM, CHK_SYM, "–", CHK_SYM, "–", "–", CHK_SYM],
        ["TOFU [5] / Adil [4]", CHK_SYM, "–", "–", "–", "–", CHK_SYM, "–", "–"],
        ["Xu [18] / Tran [19]", "–", "–", CHK_SYM, CHK_SYM, "–", "–", "–", "–"],
        ["Guo et al. [32]", CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, "–", "–", "–", CHK_SYM],
        ["TF-MAPPO (Proposed)", CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM],
    ]
    story.append(build_ieee_table(
        "TABLE I<br/>COMPARISON WITH RELEVANT UAV-ASSISTED MEC AND TRUST/CLUSTERING STUDIES",
        t1_headers, t1_rows, [148, 46, 42, 42, 48, 48, 46, 46, 56], styles,
        note="A checkmark denotes a principal modeled mechanism; a dash (–) indicates the capability is absent or not jointly integrated."
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_architecture_drawio.png"),
        "Fig. 1. Original icon-based three-tier architecture of TF-MAPPO (editable vector source in [results/plots/system_architecture.drawio]). "
        "Clustered IoT sensors offload tasks to mobile UAVs within wireless coverage cones; the Ground Controller manages trust "
        "certificates and fault flags while an offline CTDE critic trains the cooperative fleet. Faulted/expired UAV-2 is masked "
        "out cleanly and neighboring Cluster 2 traffic automatically fails over to healthy UAV-3.",
        styles, max_w=510.0, max_h=275.0
    ))

    # ==========================================================================
    # BLOCK 2: SECTION III — FUNDAMENTALS & PROBLEM FORMULATION (ACCESSIBLE!)
    # ==========================================================================
    b2 = []
    b2.append(Paragraph("III. SYSTEM MODEL AND PROBLEM FORMULATION", styles["Sec1"]))
    b2.append(Paragraph("A. Network &amp; Pre-Deployment Spatial Clustering", styles["Sec2"]))
    b2.append(Paragraph(
        'The service environment covers a 500 m radius monitoring field containing <i>N</i> = 100 static ground IoT devices '
        '(70% grouped around natural spatial hotspots and 30% uniform background) served by <i>M</i> = 5 rotary-wing UAV edge '
        'servers flying at staggered collision-free altitudes (85–110 m) with heterogeneous CPU capacities (1.2–3.0 GHz). '
        'Each mission spans <i>T</i> = 500 equal slots of duration \u0394<i>t</i> = 1.0 s. Before takeoff, offline K-means++ '
        'partitions IoT horizontal locations into <i>C</i> disjoint navigation regions across 20 random restarts per candidate '
        f'<i>C</i> {IN_SYM} {{2, 4, 6, 8, 12}}. For each candidate partition, we compute the cluster inertia (sum of '
        'squared distances to cluster centroids <b>z</b><sub><i>c</i></sub>), mean silhouette quality score <i>s</i>(<i>C</i>), '
        'and maximum cluster radius <i>r</i><sub>max</sub>(<i>C</i>). Selecting among clusters whose maximum radius respects '
        'the geographical planning threshold <i>R</i><sub>plan</sub> = 250 m yields the geometrical partition:',
        styles["BodyFirst"]
    ))
    b2.append(make_equation("eq_cgeo", r"$C_{\mathrm{geo}} = \arg\max_{C:\, r_{\max}(C) \leq R_{\mathrm{plan}}} \bar{s}(C)$", 1, fontsize=10.3))
    b2.append(Paragraph(
        'Importantly, centroids {<b>z</b><sub><i>c</i></sub>} act strictly as macro navigation waypoints rather than exclusive '
        'offloading territories: a UAV may choose cluster <i>c</i> to guide flight, yet dynamically serve any IoT device within '
        'instantaneous radio range.',
        styles["Body"]
    ))

    b2.append(Paragraph("B. Fly-Then-Hover Wireless Channel &amp; Concurrent Links", styles["Sec2"]))
    b2.append(Paragraph(
        'Communication follows a physically consistent fly-then-hover schedule inside every 1 s slot. Each UAV first travels '
        'from its current position to its next target waypoint over flight duration \u0394<i>t</i><sub><i>m</i></sub><sup>fly</sup> '
        'at cruise velocity and hovers for the remaining duration \u0394<i>t</i><sub><i>m</i></sub><sup>hov</sup> = '
        '\u0394<i>t</i> \u2212 \u0394<i>t</i><sub><i>m</i></sub><sup>fly</sup>:',
        styles["BodyFirst"]
    ))
    b2.append(make_equation("eq_fly", r"$\Delta t_m^{\mathrm{hov}}(t) = \Delta t - \Delta t_m^{\mathrm{fly}}(t) \geq 0$", 2, fontsize=10.2))
    b2.append(Paragraph(
        'Uploads occur strictly during hovering over probabilistic 3GPP Line-of-Sight (LoS) / Non-LoS air-to-ground links '
        '(2 GHz carrier, 10 MHz default UAV bandwidth, 20 dBm IoT transmit power). An IoT device is reachable when within '
        'maximum service radius <i>R</i><sub><i>m</i></sub><sup>srv</sup> = 280 m with positive hover time and minimum link rate '
        '<i>R</i><sub>min</sub> = 10 kbps. Each UAV supports at most <i>K</i><sub><i>m</i></sub><sup>comm</sup> = 8 concurrent '
        'uplinks, dividing its uplink bandwidth equally across active links so bandwidth sharing stays fair and congestion-aware. '
        'Once an IoT task starts uploading to a UAV, that assignment persists across slots if needed (temporary signal loss '
        'pauses transfer rather than magically migrating partial bits). Separate 5 MHz UAV-to-UAV (U2U) links carry compact '
        '100 kb state coordination packets.',
        styles["Body"]
    ))

    b2.append(Paragraph("C. Task Model &amp; Persistent Onboard CPU Queues", styles["Sec2"]))
    b2.append(Paragraph(
        'At each slot <i>t</i>, each IoT device independently generates a task with arrival probability \u03bb<sub><i>a</i></sub> = 0.35. '
        'Unlike homogeneous toy benchmarks, payloads scale dynamically across routine telemetry and event bursts: input bits '
        '<i>D</i><sub><i>j</i></sub> (0.4–1.8 Mb), required compute cycles <i>W</i><sub><i>j</i></sub> (0.10–0.45 Gcycles), and '
        'strict deadline \u03b4<sub><i>j</i></sub> (0.8–2.2 s). Devices rely on constrained 0.25 GHz MCUs and advertise only their '
        'earliest-deadline pending task to reachable aerial servers. Once an upload completes, the task is placed into that UAV\'s '
        'persistent CPU queue <i>Q</i><sub><i>m</i></sub>(<i>t</i>), executing across subsequent time slots at the UAV\'s '
        'allocated processor clock (1.2–3.0 GHz) until finished or dropped upon deadline expiry.',
        styles["BodyFirst"]
    ))

    b2.append(Paragraph("D. Rotary-Wing Propulsion, Compute &amp; U2U Energy Model", styles["Sec2"]))
    b2.append(Paragraph(
        'Each drone carries a 300 kJ (~83.3 Wh) onboard battery pack and enforces a mandatory 500 J safety landing reserve. '
        'Total energy expenditure sums three components: (1) <b>Rotary-Wing Propulsion</b> combining blade profile drag '
        '(79.86 W baseline), rotor induced lift (88.63 W baseline), and high-speed aerodynamic parasitic drag [23]—accounting '
        'for ~93% of total fleet energy (notably, moderate translational cruising slightly reduces induced power compared to static '
        'hovering before drag dominates at sprint speeds); (2) <b>Onboard CMOS Computing &amp; RF Reception</b>, scaling cubically '
        'with allocated CPU frequency; and (3) <b>U2U Control Overhead</b> for periodic 100 kb inter-UAV state exchange over '
        'dedicated 5 MHz links.',
        styles["BodyFirst"]
    ))

    b2.append(Paragraph("E. Decoupled Trust &amp; Fault Availability", styles["Sec2"]))
    b2.append(Paragraph(
        'To capture security and reliability separately, the ground Trust Authority issues 400-slot signed certificates '
        '(\u03c4<sub><i>m</i></sub>(<i>t</i>) = 1 while valid), while hardware monitors report operational health '
        '(\u03c6<sub><i>m</i></sub>(<i>t</i>) = 1 when fault-free; random transient fault rate 0.008/slot). A UAV is eligible to '
        'admit new uploads only when both flags hold:',
        styles["BodyFirst"]
    ))
    b2.append(make_equation("eq_elig", r"$e_m(t) = \tau_m(t) \cdot \phi_m(t) \in \{0, 1\}$", 3, fontsize=10.3))
    b2.append(Paragraph(
        'If a certificate expires (\u03c4<sub><i>m</i></sub> = 0) on a healthy UAV (\u03c6<sub><i>m</i></sub> = 1), new '
        'uploads are blocked cleanly while already uploaded onboard jobs finish without loss. Conversely, if hardware faults '
        '(\u03c6<sub><i>m</i></sub> = 0), both admission and CPU execution halt until recovery while neighboring eligible UAVs '
        'seamlessly absorb newly arriving tasks.',
        styles["Body"]
    ))

    b2.append(Paragraph("F. Fairness Metrics &amp; Joint Problem Objective (P1)", styles["Sec2"]))
    b2.append(Paragraph(
        'Evaluating latency only on finished tasks can mislead if a weak policy skips hard requests to look fast. Therefore, '
        'we measure both completed-task mean latency <i>T</i><sup>avg</sup> and the <b>generation-normalized service latency</b> '
        '<i>T</i><sup>svc</sup>, which charges every unfinished/expired task its deadline plus a explicit <i>T</i><sub>miss</sub> = 1.0 s '
        'penalty across all <i>N</i><sub>gen</sub> generated tasks, paired with deadline completion ratio:',
        styles["BodyFirst"]
    ))
    b2.append(make_equation("eq_eta", r"$\eta^{\mathrm{task}} = \frac{N_{\mathrm{ddl}}}{N_{\mathrm{gen}}}, \quad T^{\mathrm{svc}} = \frac{\sum_{\mathrm{comp}} T_j^{\mathrm{tot}} + \sum_{\mathrm{miss}}(\delta_j + T_{\mathrm{miss}})}{N_{\mathrm{gen}}}$", 4, fontsize=9.8))
    b2.append(Paragraph(
        'Our composite Problem P1 objective minimizes weighted Fleet Energy (40%, <i>E</i><sub>ref</sub> = 600 kJ), Service '
        'Latency (40%, <i>T</i><sub>ref</sub> = 1.0 s), and Missed-Deadline failure rate (20%):',
        styles["Body"]
    ))
    b2.append(make_equation("eq_p1", r"$(\mathbf{P1}):\ \min\ J_{\mathrm{P1}} = 0.4\frac{E_{\mathrm{UAV}}^{\mathrm{tot}}}{E_{\mathrm{ref}}} + 0.4\frac{T^{\mathrm{svc}}}{T_{\mathrm{ref}}} + 0.2(1 - \eta^{\mathrm{task}})$", 5, fontsize=10.2))
    b2.append(Paragraph(
        'subject to five core physical feasibility rules enforced identically across all algorithms (summarized in Table II).',
        styles["Body"]
    ))
    story.append(two_col(b2))

    # WIDE TABLE II: CONSTRAINTS SUMMARY (Accessible Grouping of C1-C17)
    t2_con_rows = [
        ["C1 (Navigation)", "Each eligible UAV picks at most one macro cluster centroid reference per slot without exclusive device locking."],
        ["C2–C4 (Task Binding)", "Each pending device request is admitted at most once; partial uploads resume or expire cleanly on the same UAV."],
        ["C5–C9 (Radio Limits)", "Active uplinks capped at K_comm=8/UAV; range ≤ 280 m; valid eligibility e_m=1; equal BW split; rate ≥ 10 kbps."],
        ["C10–C12 (Compute & Energy)", "Allocated CPU frequencies ≤ F_max when fault-free (φ_m=1); remaining UAV battery strictly ≥ 500 J reserve."],
        ["C13–C17 (Flight Safety)", "Fly-then-hover timing ≤ 1.0 s; cruise velocity caps; 3D airspace limits; continuous inter-UAV separation ≥ 10 m."],
    ]
    story.append(build_ieee_table(
        "TABLE II<br/>PHYSICAL, RADIO, TRUST, COMPUTE, AND SAFETY CONSTRAINTS ENFORCED IN PROBLEM P1 (C1–C17)",
        ["Constraint Group", "Operational Rule &amp; Physical Enforcement"],
        t2_con_rows, [118, 404], styles
    ))

    # ==========================================================================
    # BLOCK 3: SECTION IV — METHODOLOGY, ALGORITHMS 1 & 2, AND BASELINES
    # ==========================================================================
    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ctde_workflow.png"),
        "Fig. 2. Causal two-stage CTDE workflow of TF-MAPPO: Pre-flight target, movement, and CPU allocation pass through "
        "safety bounds prior to post-flight observation, trust/fault binary masking, and EDF scheduling, trained offline by a centralized critic.",
        styles, max_w=510.0, max_h=205.0
    ))

    b3 = []
    b3.append(Paragraph("IV. PROPOSED METHODOLOGY AND COMPARED BASELINES", styles["Sec1"]))
    b3.append(Paragraph("A. Pre-Deployment Spatial Clustering (Algorithm 1)", styles["Sec2"]))
    b3.append(Paragraph(
        'Before mission start, Algorithm 1 runs 20 K-means++ restarts per candidate cluster count in {2, 4, 6, 8, 12}, checks '
        'maximum cluster radius against the 250 m planning bound, and chooses <i>C</i><sub>geo</sub> = 6 maximizing silhouette quality.',
        styles["BodyFirst"]
    ))
    b3.append(make_algo_box(
        "Algorithm 1: Pre-Deployment Spatial K-Means++ Clustering",
        ["<b>Input:</b> Ground IoT coordinates, candidate counts {2,4,6,8,12}, R_plan=250 m"],
        [
            "<b>for each</b> cluster count C <b>do</b>",
            "&nbsp;&nbsp;Run 20 seeded K-means++ restarts until Lloyd convergence.",
            "&nbsp;&nbsp;Keep minimum-inertia partition and centroids {z_c}.",
            "&nbsp;&nbsp;Measure mean silhouette score s(C) and max radius r_max(C).",
            "Filter feasible counts where r_max(C) ≤ R_plan.",
            "Pick C_geo with highest silhouette score (or smallest r_max fallback).",
            "<b>Output:</b> Fixed centroids {z_c} and C_geo as nav landmarks."
        ],
        styles
    ))

    b3.append(Paragraph("B. Cooperative Decision Process (Observations, Action Groups &amp; Reward)", styles["Sec2"]))
    b3.append(Paragraph(
        'Online control is formulated as a Decentralized Partially Observable Markov Decision Process (Dec-POMDP) split into two '
        'causal stages (Fig. 2) so UAVs cannot peek at unadvertised post-flight beacons before moving. Across both stages, each '
        'UAV coordinates <b>five decision groups</b>:',
        styles["BodyFirst"]
    ))
    b3.append(Paragraph(
        '\u2022 <b>Stage 1 — Pre-Flight Observation &amp; Decision Groups 1–3:</b> Inspecting its own 3D position, battery level, '
        'CPU queue backlog <i>Q</i><sub><i>m</i></sub>(<i>t</i>), trust/fault flags (\u03c4<sub><i>m</i></sub>, \u03c6<sub><i>m</i></sub>), '
        'and static cluster centroids {<b>z</b><sub><i>c</i></sub>}, the actor selects (1) navigation cluster index '
        '<i>c</i><sub><i>m</i></sub>, (2) 3D displacement vector (blended with a 0.35 attraction pull toward centroid '
        '<b>z</b><sub><i>c<sub>m</sub></i></sub>), and (3) normalized CPU frequency scaling for onboard queued jobs. '
        'A flight safety shield then projects coordinates to honor the 500 J reserve, cruise limits, and 10 m separation.',
        styles["Bullet"]
    ))
    b3.append(Paragraph(
        '\u2022 <b>Stage 2 — Hover Observation, Binary Masking &amp; Decision Groups 4–5:</b> After reaching hover position, UAVs '
        f'probe reachable IoT beacons and apply a binary feasibility mask <i>M</i><sub><i>m</i></sub>(<i>t</i>) {IN_SYM} {{0, 1}} '
        '(zeroing expired certs \u03c4=0, faults \u03c6=0, range &gt; 280 m, or saturated 8/8 uplinks) before sampling '
        '(4) aggregate task admission intensity and (5) sequential uplink scheduling. Any duplicate multi-UAV picks are resolved '
        'deterministically.',
        styles["Bullet"]
    ))
    b3.append(Paragraph(
        '\u2022 <b>P1-Aligned Cooperative Reward:</b> At the end of every slot, the physical simulator returns a shared team '
        'reward driven by incremental energy expenditure alongside delta changes in service latency and deadline failures, '
        'preventing agents from hoarding tasks or skipping tight-deadline bursts.',
        styles["Bullet"]
    ))
    b3.append(Paragraph(
        'Critically, during implementation we found that shifting masked policy means by large negative constants (\u221210<sup>6</sup>) '
        'corrupts continuous Gaussian log-probabilities and stalls learning. Strictly zeroing masked dimensions inside both the '
        'action output and log-probability/entropy sums (in [src/actor.py]), paired with process-isolated <code>spawn</code> '
        'workers and batch size guards, stabilizes learning and holds blocked attempts at 0.0.',
        styles["Body"]
    ))

    b3.append(Paragraph("C. CTDE MAPPO Architecture, Advantage Estimation &amp; Algorithm 2", styles["Sec2"]))
    b3.append(Paragraph(
        'Under Centralized Training with Decentralized Execution (CTDE), all <i>M</i> UAVs share a compact 256-unit orthogonal-init '
        'Gaussian actor evaluated purely from local observations during deployment. During offline training only, a 512-unit '
        'centralized critic sees concatenated global fleet state to compute Generalized Advantage Estimates (GAE, \u03b3 = 0.99) '
        'for stable multi-drone credit assignment. Clipped PPO updates (\u03b5 = 0.2) constrain policy shifts every 250 steps using '
        'the exact binary masks stored at sampling time (Algorithm 2).',
        styles["BodyFirst"]
    ))
    b3.append(make_algo_box(
        "Algorithm 2: Trust- and Fault-Aware Action-Masked MAPPO",
        ["<b>Input:</b> Cluster centroids {z_c}, simulator constraints, training seeds"],
        [
            "Initialize shared 256-d actor, 512-d centralized critic, rollout buffer.",
            "<b>for</b> episode = 1, 2, ... <b>do</b>",
            "&nbsp;&nbsp;Reset UAVs, queues, 400-slot certs, and fault states.",
            "&nbsp;&nbsp;<b>for</b> slot t = 1 to 500 <b>do</b>",
            "&nbsp;&nbsp;&nbsp;&nbsp;<b>Stage 1:</b> Pick cluster target, 3D move, and CPU rate.",
            "&nbsp;&nbsp;&nbsp;&nbsp;Apply flight safety shield (≥500 J battery, ≥10 m gap).",
            "&nbsp;&nbsp;&nbsp;&nbsp;<b>Stage 2:</b> Build binary trust/fault/capacity mask M_m(t).",
            "&nbsp;&nbsp;&nbsp;&nbsp;Sample admission &amp; EDF links with masked log-probs.",
            "&nbsp;&nbsp;&nbsp;&nbsp;Update queues, energy, and shared P1 step reward.",
            "&nbsp;&nbsp;Every 250 steps, run clipped PPO actor &amp; critic updates.",
            "<b>Output:</b> Validated policy checkpoint best_model.pt."
        ],
        styles
    ))

    b3.append(Paragraph("D. Matched Comparison Baselines", styles["Sec2"]))
    b3.append(Paragraph(
        'All nine algorithms execute through our unified factory ([src/agent_factory.py]) with identical simulator physics, '
        'safety shields, and evaluation budgets: (1) <b>TF-MAPPO (Proposed)</b>; (2) <b>Standard MAPPO</b> (no policy masking); '
        '(3) <b>IPPO</b> (matched masks, local per-UAV critics); (4) <b>MADDPG</b> [29] &amp; (5) <b>MATD3</b> [30] (off-policy '
        'centralized Q-critics with active <code>push_transition()</code> replay buffers); (6) <b>A3C</b> (unclipped advantage '
        'actor-critic); (7) <b>IDDPG</b> (independent off-policy DDPG); (8) <b>Mobile Greedy-EDF</b> (deterministic centroid + '
        'earliest-deadline heuristic); and (9) <b>Random Feasible</b> (uniform feasible baseline).',
        styles["BodyFirst"]
    ))
    b3.append(Paragraph("E. Computational &amp; U2U Coordination Complexity", styles["Sec2"]))
    b3.append(Paragraph(
        'Offline K-means++ clustering runs once before mission takeoff in negligible time proportional to the 20 restarts and '
        'candidate cluster count. During live mission execution, each UAV runs forward passes only through the compact shared '
        '256-unit actor network (linear in layer width and local observation size), requiring just 0.510 ms per slot across the '
        'fleet on standard CPU hardware (without needing centralized critic evaluation at inference time), while inter-UAV '
        'coordination transmits lightweight 100 kb state summaries over dedicated 5 MHz links.',
        styles["BodyFirst"]
    ))
    story.append(two_col(b3))

    # WIDE TABLE III: SIMULATION SETTINGS & CODE MODULE MAPPING
    t3_rows = [
        ["Deployment &amp; Fleet", "500 m radius, <i>N</i>=100 IoT nodes (70% clustered), <i>M</i>=5 UAVs (85–110 m alt., 1.2–3.0 GHz CPU)", "<code>config.py</code>, <code>src/env.py</code>"],
        ["Wireless &amp; Workload", "10 MHz BW, 20 dBm TX, max 280 m range, <i>K</i><sup>comm</sup>=8; tasks 0.4–1.8 Mb, \u03b4=0.8–2.2 s, \u03bb<sub><i>a</i></sub>=0.35", "<code>src/channel_model.py</code>, <code>metrics.py</code>"],
        ["Trust &amp; Fault Gate", "400-slot signed certificates (\u03c4<sub><i>m</i></sub>), 0.008/slot fault rate (\u03c6<sub><i>m</i></sub>), min 500 J reserve, 10 m safe gap", "<code>src/trust_fault_manager.py</code>"],
        ["RL Architecture &amp; Runs", "256-d shared actor, 512-d critic, lr=5e-4, \u03b3=0.99, \u03b5=0.2; 3 seeds (42–44) + 100-ep test (50k slots)", "<code>src/actor.py</code>, <code>mappo_agent.py</code>"],
        ["Baselines &amp; Orchestration", "All 9 matched methods, 5-phase spawn-isolated runner, and automated visualization suite", "<code>src/baselines/*.py</code>, <code>run_all_experiments.py</code>"],
    ]
    story.append(build_ieee_table(
        "TABLE III<br/>SIMULATION PARAMETERS, ALGORITHM SETTINGS &amp; REPOSITORY CODE MAPPING",
        ["System Layer", "Configured Physical Values &amp; Hyperparameters", "Repository Files"],
        t3_rows, [86, 314, 122], styles
    ))

    # ==========================================================================
    # SECTION V: EXPERIMENTAL RESULTS, COMPARISONS & TA STUDIES
    # ==========================================================================
    b4 = []
    b4.append(Paragraph("V. EXPERIMENTAL RESULTS AND SOTA COMPARISON", styles["Sec1"]))
    b4.append(Paragraph("A. Spatial Clustering Diagnostics (Section V-C)", styles["Sec2"]))
    b4.append(Paragraph(
        f'Evaluating candidate cluster counts {IN_SYM} {{2, 4, 6, 8, 12}} over 20 K-means++ restarts (Table IV, Fig. 3) shows '
        '<i>C</i> = 4 achieves the peak raw silhouette score (0.470), yet its worst-case radius (283.1 m) exceeds the 250 m '
        'planning bound. Algorithm 1 therefore selects <i>C</i><sub>geo</sub> = 6 (<i>r</i><sub>max</sub> = 231.8 m, silhouette 0.423).',
        styles["BodyFirst"]
    ))
    story.append(two_col(b4))

    t4_rows = []
    for c in clus["candidates"]:
        t4_rows.append([
            f'{"* " if c["C"]==clus["C_geo"] else ""}C = {c["C"]}',
            f'{c["inertia"]/1e6:.2f} M',
            f'{c["silhouette"]:.3f}',
            f'{c["r_max"]:.1f} m',
            "Yes (\u2264 250 m)" if c["meets_r_plan"] else "No (> 250 m)"
        ])
    story.append(build_ieee_table(
        "TABLE IV<br/>PRE-DEPLOYMENT K-MEANS++ CLUSTERING DIAGNOSTICS (20 RESTARTS, R<sub>plan</sub> = 250 m)",
        ["Cluster Count", "Inertia (m<sup>2</sup>)", "Silhouette Score", "Max Radius", "Meets R<sub>plan</sub>?"],
        t4_rows, [96, 108, 104, 102, 112], styles,
        note="* Selected geometric cluster count C<sub>geo</sub> = 6."
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_clustering_analysis.png"),
        "Fig. 3. Pre-deployment clustering diagnostics: (a) Inertia elbow curve, (b) Geometric selection <i>C</i><sub>geo</sub>=6 "
        "within <i>R</i><sub>plan</sub>=250 m, and (c) Recorded spatial layout of <i>N</i>=100 static ground IoT devices.",
        styles, max_w=508.0, max_h=160.0
    ))

    # WIDE TABLE V: 9-ALGORITHM COMPARISON
    t5_headers = [
        "Method", "Objective\nJ<sub>P1</sub> (\u2193)", "Completion\n\u03b7<sup>task</sup> (\u2191)",
        "Avg Lat.\nT<sup>avg</sup> (\u2193)", "Svc Lat.\nT<sup>svc</sup> (\u2193)",
        "Energy\n(kJ) (\u2193)", "Safety\nInterv.", "Blocked\nAttempts", "Infer\n(ms)"
    ]
    order = ["TF-MAPPO", "Standard_MAPPO", "IPPO", "MADDPG", "MATD3", "A3C", "IDDPG", "Mobile_Greedy_EDF", "Random_Feasible"]
    pretty = {
        "TF-MAPPO": "TF-MAPPO (Proposed)", "Standard_MAPPO": "Standard MAPPO", "IPPO": "IPPO",
        "MADDPG": "MADDPG", "MATD3": "MATD3", "A3C": "A3C", "IDDPG": "IDDPG",
        "Mobile_Greedy_EDF": "Mobile Greedy-EDF", "Random_Feasible": "Random Feasible"
    }
    t5_rows = []
    for key in order:
        s = all_b[key]["metrics_ci95"]
        t5_rows.append([
            pretty[key],
            f'{s["j_p1"]["mean"]:.3f} \u00b1 {s["j_p1"]["ci95"]:.3f}',
            f'{s["completion_ratio_pct"]["mean"]:.2f} \u00b1 {s["completion_ratio_pct"]["ci95"]:.2f}%',
            f'{s["latency_s"]["mean"]:.3f} s',
            f'{s["service_latency_s"]["mean"]:.3f} s',
            f'{s["ep_energy_kj"]["mean"]:.1f} \u00b1 {s["ep_energy_kj"]["ci95"]:.1f}',
            f'{s["safety_interventions"]["mean"]:.1f}',
            f'{s["blocked_infeasible"]["mean"]:.1f}',
            f'{s["inference_ms_mean"]["mean"]:.3f}',
        ])
    story.append(build_ieee_table(
        "TABLE V<br/>MATCHED MULTI-SEED SOTA COMPARISON ACROSS ALL NINE ALGORITHMS (MEAN \u00b1 95% CI, <i>N</i>=100, <i>M</i>=5, 17,487.6 TASKS)",
        t5_headers, t5_rows, [98, 58, 64, 50, 50, 56, 48, 50, 48], styles
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_baseline_comparison.png"),
        "Fig. 4. Multi-seed state-of-the-art comparison across all 9 methods: (a) Composite score <i>J</i><sub>P1</sub>, (b) On-time "
        "completion \u03b7<sup>task</sup> against SLA target, (c) Completed vs. penalized service latency, and (d) Fleet energy.",
        styles, max_w=508.0, max_h=235.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_convergence_all_baselines.png"),
        "Fig. 5. Multi-seed training curves across all 7 RL models (shaded bands show \u00b11 std across seeds 42–44): "
        "(a) Cooperative fleet reward progression and (b) Realized Problem P1 cost reduction.",
        styles, max_w=508.0, max_h=190.0
    ))

    b5 = []
    b5.append(Paragraph("B. State-of-the-Art Benchmark &amp; Convergence Behavior", styles["Sec2"]))
    b5.append(Paragraph(
        f'Under identical task traces of 17,487.6 offered requests (Table V, Figs. 4–5), <b>TF-MAPPO</b> leads every primary '
        f'metric: lowest Problem P1 cost (<b>{tf_s["j_p1"]["mean"]:.3f}</b> \u00b1 0.022), highest deadline completion '
        f'(<b>{tf_s["completion_ratio_pct"]["mean"]:.2f}%</b>, completing {tf_s["tasks_completed_on_time"]["mean"]:,.1f} tasks on '
        f'time), and lowest latency (<b>0.868 s</b> completed, <b>1.112 s</b> generation-normalized service latency). '
        'Removing action masking in Standard MAPPO triggers 214.7 blocked invalid attempts and 2,815.6 safety shield overrides, '
        'while unmasked MADDPG, MATD3, A3C, and IDDPG incur 255.7–295.2 blocked requests. Notably, while IDDPG reaches strong '
        'greedy mean completion (80.11%), its independent unmasked exploration exhibits 2.3\u00d7 wider seed variance '
        '(\u00b15.24% vs. TF-MAPPO\'s \u00b12.23%) and relies heavily on post-hoc simulator blocking. IPPO prevents invalid '
        'proposals via matched masks yet lacks centralized credit assignment and runs 3\u00d7 slower (1.542 ms vs. 0.510 ms) due '
        'to separate unshared actors. Mobile Greedy-EDF stays pinned near static centroids (68.09% completion, 1.156 s delay), '
        'while Random Feasible wastes 94,988 m of erratic flight.',
        styles["BodyFirst"]
    ))
    b5.append(Paragraph("C. Held-Out 100-Episode Continuous Generalization", styles["Sec2"]))
    b5.append(Paragraph(
        f'To verify that learned policies do not overfit specific seed trajectories, we evaluated the saved TF-MAPPO checkpoint '
        f'over 100 unseen continuous episodes spanning 50,000 simulated time slots (Table VI, Fig. 6). Performance stays tight '
        f'across the entire long-horizon stream: realized objective <i>J</i><sub>P1</sub> = {ev_s["j_p1"]["mean"]:.4f} '
        f'(\u00b1 0.0033 95% margin), deadline completion = {ev_s["completion_ratio_pct"]["mean"]:.2f}%, completed latency = '
        f'{ev_s["task_latency_s"]["mean"]:.4f} s, generation-normalized service latency = {ev_s["service_latency_s"]["mean"]:.4f} s, '
        f'episode fleet energy = {ev_s["ep_energy_kj"]["mean"]:.2f} kJ (855.0 J/slot mean), and mean UAV eligibility = '
        f'{ev_s["uav_eligibility_pct"]["mean"]:.2f}%—confirming reliable long-term fleet coordination across recurring '
        f'certificate expirations and random transient hardware faults.',
        styles["BodyFirst"]
    ))
    story.append(two_col(b5))

    t6_rows = [
        ["Realized Objective J<sub>P1</sub>", f'{ev_s["j_p1"]["mean"]:.4f}', f'\u00b1 {ev_s["j_p1"]["std"]:.4f}', f'\u00b1 {ev_s["j_p1"]["ci95"]:.4f}', f'[{ev_s["j_p1"]["low_ci"]:.4f}, {ev_s["j_p1"]["high_ci"]:.4f}]'],
        ["Completion Ratio \u03b7<sup>task</sup>", f'{ev_s["completion_ratio_pct"]["mean"]:.2f}%', f'\u00b1 {ev_s["completion_ratio_pct"]["std"]:.2f}%', f'\u00b1 {ev_s["completion_ratio_pct"]["ci95"]:.2f}%', f'[{ev_s["completion_ratio_pct"]["low_ci"]:.2f}%, {ev_s["completion_ratio_pct"]["high_ci"]:.2f}%]'],
        ["Completed Latency T<sup>avg</sup>", f'{ev_s["task_latency_s"]["mean"]:.4f} s', f'\u00b1 {ev_s["task_latency_s"]["std"]:.4f} s', f'\u00b1 {ev_s["task_latency_s"]["ci95"]:.4f} s', f'[{ev_s["task_latency_s"]["low_ci"]:.4f}, {ev_s["task_latency_s"]["high_ci"]:.4f}] s'],
        ["Service Latency T<sup>svc</sup>", f'{ev_s["service_latency_s"]["mean"]:.4f} s', f'\u00b1 {ev_s["service_latency_s"]["std"]:.4f} s', f'\u00b1 {ev_s["service_latency_s"]["ci95"]:.4f} s', f'[{ev_s["service_latency_s"]["low_ci"]:.4f}, {ev_s["service_latency_s"]["high_ci"]:.4f}] s'],
        ["Fleet Energy / Episode", f'{ev_s["ep_energy_kj"]["mean"]:.2f} kJ', f'\u00b1 {ev_s["ep_energy_kj"]["std"]:.2f} kJ', f'\u00b1 {ev_s["ep_energy_kj"]["ci95"]:.2f} kJ', f'[{ev_s["ep_energy_kj"]["low_ci"]:.2f}, {ev_s["ep_energy_kj"]["high_ci"]:.2f}] kJ'],
        ["UAV Eligibility e<sup>avg</sup>", f'{ev_s["uav_eligibility_pct"]["mean"]:.2f}%', f'\u00b1 {ev_s["uav_eligibility_pct"]["std"]:.2f}%', f'\u00b1 {ev_s["uav_eligibility_pct"]["ci95"]:.2f}%', f'[{ev_s["uav_eligibility_pct"]["low_ci"]:.2f}%, {ev_s["uav_eligibility_pct"]["high_ci"]:.2f}%]'],
    ]
    story.append(build_ieee_table(
        "TABLE VI<br/>HELD-OUT 100-EPISODE (50,000 CONTINUOUS SLOTS) GENERALIZATION OF TF-MAPPO",
        ["Evaluation Metric", "Mean", "Std Dev (\u03c3)", "95% Margin", "95% Confidence Interval"],
        t6_rows, [142, 84, 84, 84, 128], styles
    ))

    story.append(make_wide_figure(
        os.path.join(BASE_DIR, "results", "test_results", "paper_100_episodes", "plots", "paper_100_episodes_summary.png"),
        "Fig. 6. Held-out 100-episode continuous evaluation trace (50,000 slots): Episode consistency across completion latency "
        "(0.889 s), fleet energy (855.0 J/slot), deadline completion ratio (80.2%), and trajectory distance (5,123.9 m/ep).",
        styles, max_w=492.0, max_h=225.0
    ))

    # CLUSTER STUDY, TRAJECTORIES, UPLINK RECOVERY, ABLATIONS & DECOMPOSITION
    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_cluster_count_study.png"),
        f"Fig. 7. Cluster-count study across <i>C</i> {IN_SYM} {{2, 4, 6, 8, 12}} distinguishing validation selection "
        "(<i>C</i><sub>val</sub>=2) from geometric selection (<i>C</i><sub>geo</sub>=6), plus interaction with Standard MAPPO and Greedy-EDF.",
        styles, max_w=508.0, max_h=175.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_uav_trajectories.png"),
        "Fig. 8. Executed 2D/3D multi-UAV trajectories over <i>N</i>=100 IoT devices verifying altitude stratification (85–110 m).",
        styles, max_w=508.0, max_h=205.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_uplink_queue_fault_recovery.png"),
        "Fig. 9. Operational trace: (a) Active links strictly bounded below <i>K</i><sup>comm</sup>=8, (b) CPU queue backlog, "
        "and (c) Resilient fleet recovery during UAV-1 cert expiry (<i>t</i>=60..75) and UAV-2 hardware fault (<i>t</i>=110..125).",
        styles, max_w=508.0, max_h=160.0
    ))

    b6 = []
    b6.append(Paragraph("D. Influence of Spatial Cluster Count &amp; Operational Trace", styles["Sec2"]))
    b6.append(Paragraph(
        f'Testing candidate partitions <i>C</i> {IN_SYM} {{2, 4, 6, 8, 12}} (Fig. 7) reveals a useful contrast between '
        'static geometric compactness (<i>C</i><sub>geo</sub> = 6 within <i>R</i><sub>plan</sub> = 250 m) and closed-loop '
        'flight control performance, where validation selects <i>C</i><sub>val</sub> = 2 (<i>J</i><sub>P1</sub> = 0.728, '
        '84.90% completion). Coarse macro landmarks permit UAVs to patrol broad, overlapping coverage regions without distracting '
        'inter-cluster switching, and TF-MAPPO consistently outperforms matched Standard MAPPO and Greedy-EDF across tested '
        'cluster counts.',
        styles["BodyFirst"]
    ))
    b6.append(Paragraph(
        'Fig. 8 visualizes executed 2D horizontal paths alongside staggered 3D altitudes (85–110 m), confirming smooth collision-free '
        'patrol coverage over hotspot concentrations. Fig. 9 verifies live radio and queue discipline over 200 continuous slots: '
        'active links per UAV remain strictly bounded at or below <i>K</i><sub><i>m</i></sub><sup>comm</sup> = 8, CPU queues drain '
        'promptly without unbounded backlog growth, and when UAV-1 suffers certificate expiry (<i>t</i>=60..75) and UAV-2 enters a '
        'hardware fault (<i>t</i>=110..125), masked admission reroutes tasks cleanly onto healthy neighbor UAVs.',
        styles["Body"]
    ))

    b6.append(Paragraph("E. Component Ablations &amp; Stage Latency/Energy Decomposition", styles["Sec2"]))
    b6.append(Paragraph(
        'Table VII and Fig. 10 isolate the causal value of every proposed mechanism. Disabling Trust/Fault eligibility tracking '
        'causes the largest regression (<i>J</i><sub>P1</sub> rises to 0.840, safety overrides double to 5,787, and fleet energy '
        'climbs to 459.5 kJ). Removing static Cluster Guidance cuts deadline completion from 79.24% to 75.48%, while dropping '
        'Binary Action Masking reintroduces 206.6 invalid offloading attempts. Substituting independent critics (IPPO) preserves '
        'mask safety but adds cross-seed variance (\u00b10.057) and nearly triples inference time (1.385 ms vs. 0.520 ms). Across '
        'per-stage accounting (Table VIII), TF-MAPPO sustains low upload and queueing delays (0.036 s / 0.057 s) across all '
        '14,074.9 completed tasks, avoiding Mobile Greedy-EDF\'s 0.198 s / 0.686 s local uplink stall.',
        styles["BodyFirst"]
    ))
    story.append(two_col(b6))

    ab_order = ["Full TF-MAPPO", "No Action Mask", "No Cluster Guidance", "Independent Critic (IPPO)", "No Trust/Fault Checks"]
    t7_rows = []
    for k in ab_order:
        a = det["ablations"][k]
        t7_rows.append([
            k, f'{a["j_p1"]["mean"]:.3f} \u00b1 {a["j_p1"]["ci95"]:.3f}',
            f'{a["completion_ratio_pct"]["mean"]:.2f}%', f'{a["latency_s"]["mean"]:.3f} s',
            f'{a["ep_energy_kj"]["mean"]:.1f} kJ', f'{a["safety_interventions"]["mean"]:.0f}',
            f'{a["blocked_infeasible"]["mean"]:.1f}', f'{a["inference_ms_mean"]["mean"]:.3f} ms',
        ])
    story.append(build_ieee_table(
        "TABLE VII<br/>COMPONENT ABLATION STUDY ISOLATING EACH TF-MAPPO MODULE",
        ["Architecture Variant", "J<sub>P1</sub> (\u2193)", "Completion \u03b7 (\u2191)", "T<sup>avg</sup> (\u2193)", "Energy", "Safety", "Blocked", "Infer"],
        t7_rows, [126, 68, 60, 50, 56, 54, 52, 56], styles
    ))

    t8_rows = []
    for key in order:
        s = all_b[key]["metrics_ci95"]
        t8_rows.append([
            pretty[key], f'{s["t_up_avg"]["mean"]:.3f} s', f'{s["t_que_avg"]["mean"]:.3f} s',
            f'{s["t_exe_avg"]["mean"]:.3f} s', f'{s["e_prop_kj"]["mean"]:.1f} kJ',
            f'{s["e_cpu_kj"]["mean"]:.1f} kJ', f'{s["e_u2u_kj"]["mean"]:.1f} kJ',
            f'{s["tasks_completed_on_time"]["mean"]:,.1f}', f'{s["trajectory_distance_m"]["mean"]:,.0f} m',
        ])
    story.append(build_ieee_table(
        "TABLE VIII<br/>PER-STAGE LATENCY, ENERGY DECOMPOSITION &amp; TASK COMPLETION ACCOUNTING (17,487.6 TASKS)",
        ["Method", "Upload\nT<sup>up</sup>", "Queue\nT<sup>que</sup>", "Exec.\nT<sup>exe</sup>", "Propul.\nE<sup>prop</sup>", "CPU\nE<sup>cpu</sup>", "U2U\nE<sup>u2u</sup>", "On-Time\nTasks", "Flight\nDist."],
        t8_rows, [98, 46, 46, 46, 52, 48, 44, 68, 74], styles
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_latency_energy_ablation.png"),
        "Fig. 10. Latency/energy decompositions &amp; ablations: (a) Upload/Queue/Execution split, (b) Propulsion/CPU/U2U energy "
        "split, and (c) Realized objective <i>J</i><sub>P1</sub> across full TF-MAPPO and four ablated variants.",
        styles, max_w=508.0, max_h=170.0
    ))

    # TA PLOTS (FIGURES 11 - 14) + SUMMARY TABLE IX
    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_varying_iot_nodes.png"),
        f"Fig. 11. TA Scalability: Mean latency and total energy vs. episode for increasing IoT nodes <i>N</i> {IN_SYM} "
        "{40, 60, 80, 100} (fixed <i>M</i>=5 UAVs).",
        styles, max_w=508.0, max_h=178.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_varying_uavs.png"),
        f"Fig. 12. TA Scalability: Mean latency and total energy vs. episode for increasing UAVs <i>M</i> {IN_SYM} "
        "{3, 4, 5, 6} (fixed <i>N</i>=100 IoT nodes).",
        styles, max_w=508.0, max_h=178.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_3panel_sensitivity.png"),
        "Fig. 13. TA 3-panel parameter sensitivity across all 9 methods vs. (a) Uplink Bandwidth <i>B</i>, (b) Arrival Rate "
        "\u03bb<sub><i>a</i></sub>, and (c) IoT TX Power <i>P</i><sub><i>i</i></sub>.",
        styles, max_w=510.0, max_h=182.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_task_size_bars.png"),
        "Fig. 14. TA End-of-results grouped hatched comparison across task sizes (0.5–2.0 Mb): (a) Average latency and "
        "(b) Total UAV fleet energy.",
        styles, max_w=508.0, max_h=182.0
    ))

    ts_data = ta["task_size_bars"]["data"]
    t9_rows = []
    for key in ["TF-MAPPO", "Standard_MAPPO", "IPPO", "IDDPG", "MADDPG", "MATD3", "A3C", "Mobile_Greedy_EDF", "Random_Feasible"]:
        d_m = ts_data[key]
        t9_rows.append([
            pretty[key], f'{d_m["0.5"]["latency_mean"]:.3f} s', f'{d_m["1.0"]["latency_mean"]:.3f} s',
            f'{d_m["1.5"]["latency_mean"]:.3f} s', f'{d_m["2.0"]["latency_mean"]:.3f} s',
            f'{d_m["0.5"]["energy_kj_mean"]:.1f} kJ', f'{d_m["2.0"]["energy_kj_mean"]:.1f} kJ',
            f'{d_m["0.5"]["eta_mean"]:.1f}% \u2192 {d_m["2.0"]["eta_mean"]:.1f}%',
        ])
    story.append(build_ieee_table(
        "TABLE IX<br/>TA TASK-SIZE PAYLOAD SWEEP SUMMARY ACROSS ALL NINE ALGORITHMS (0.5 Mb TO 2.0 Mb)",
        ["Method", "0.5 Mb Lat.", "1.0 Mb Lat.", "1.5 Mb Lat.", "2.0 Mb Lat.", "0.5 Mb Eng.", "2.0 Mb Eng.", "Completion \u03b7 Range"],
        t9_rows, [96, 54, 54, 54, 54, 58, 58, 94], styles
    ))

    # ==========================================================================
    # BLOCK 7: TA INSIGHTS, CONCLUSION, FUTURE SCOPE & 30 IEEE REFERENCES
    # ==========================================================================
    b7 = []
    b7.append(Paragraph("F. Scalability &amp; Physical Sensitivity Findings (Figs. 11–14, Table IX)", styles["Sec2"]))
    b7.append(Paragraph(
        '\u2022 <b>IoT &amp; Fleet Scaling (Figs. 11–12):</b> Scaling IoT density <i>N</i> from 40 to 100 increases mean latency '
        'gracefully (0.834\u21920.941 s) with fleet energy tightly bounded (~468.5–500.1 kJ). Expanding the fleet from '
        '<i>M</i>=3 to <i>M</i>=6 UAVs lowers latency from 0.954 s to 0.867 s and raises deadline completion from 75.23% to 80.84%.',
        styles["Bullet"]
    ))
    b7.append(Paragraph(
        '\u2022 <b>Bandwidth, Arrival, TX Power &amp; Payload Sweeps (Figs. 13–14):</b> Across bandwidth (5\u219225 MHz), arrival '
        'rate (0.15\u21920.55), IoT TX power (10\u219230 dBm), and payload size (0.5\u21922.0 Mb), TF-MAPPO sustains stable '
        'sub-second latency (0.838\u21920.947 s) and preserves 81.2%\u219277.6% completion, whereas Mobile Greedy-EDF degrades '
        'steeply under high load (1.184 s), weak 10 dBm links (1.659 s), and 2.0 Mb tasks (1.385 s, dropping to 57.4% completion). '
        'Notice also from Table IX and Fig. 14(b) that increasing payload size fourfold only raises TF-MAPPO fleet energy from '
        '428.7 kJ to 441.5 kJ (+3.0%), confirming that cooperative trajectory placement rather than aggressive sprint propulsion '
        'absorbs heavier offloading workloads without draining battery reserves.',
        styles["Bullet"]
    ))

    b7.append(Paragraph("VI. CONCLUSION AND FUTURE SCOPE", styles["Sec1"]))
    b7.append(Paragraph("A. Summary of Conclusions", styles["Sec2"]))
    b7.append(Paragraph(
        'This 7th-semester project developed and validated TF-MAPPO for joint task offloading and adaptive trajectory control '
        'in trust- and fault-aware multi-UAV MEC networks. By pairing offline K-means++ non-exclusive navigation targets, '
        'causal fly-then-hover scheduling, independent certificate/fault eligibility checking, and corrected binary action masking, '
        'TF-MAPPO outperformed all 8 learning and heuristic baselines across every primary KPI: lowest Problem P1 score (0.777), '
        'highest on-time completion (80.48%, and 80.23% across 50,000 held-out slots), lowest latency (0.868 s), zero blocked '
        'invalid proposals, and 0.510 ms decentralized actor inference.',
        styles["BodyFirst"]
    ))

    b7.append(Paragraph("B. Future Scope", styles["Sec2"]))
    b7.append(Paragraph(
        'Four natural extensions build directly upon our codebase for post-semester continuation: '
        '(1) <b>Dynamic U2U Task Migration</b> so resident CPU queues on faulted hosts can migrate live over inter-UAV links; '
        '(2) <b>5-Seed Extended GPU Curriculum</b> scaling training to 1.5\u00d710<sup>5</sup>+ steps; '
        '(3) <b>Mobile Ground Users &amp; Jamming Defense</b> integrating online tracking and secrecy constraints into the masks; and '
        '(4) <b>PX4/ROS2 Gazebo Validation</b> deploying the 256-unit actor weights in hardware-in-the-loop multi-drone flight.',
        styles["BodyFirst"]
    ))
    b7.append(Paragraph(
        '<b>Team Contribution &amp; Acknowledgment:</b> Completed collaboratively with balanced responsibilities across system '
        'modeling, algorithm engineering, and experimental benchmarking by <b>Pratik Pansare</b> (IIT2023213), '
        '<b>Divya Devanshu</b> (IIT2023505), and <b>Agraj Singh</b> (IIT2023075), Department of Information Technology. The team '
        'gratefully thanks their faculty advisor and teaching assistant for constructive feedback.',
        styles["Body"]
    ))

    b7.append(Paragraph("REFERENCES", styles["Sec1"]))
    refs = [
        '[1] L. Yang, H. Yao, J. Wang, C. Jiang, A. Benslimane, and Y. Liu, "Multi-UAV-enabled load-balance mobile-edge computing for IoT networks," <i>IEEE Internet of Things J.</i>, vol. 7, no. 8, pp. 6898–6908, Aug. 2020.',
        '[2] A. M. Seid et al., "Collaborative computation offloading and resource allocation in multi-UAV-assisted IoT networks: A DRL approach," <i>IEEE Internet of Things J.</i>, vol. 8, no. 15, pp. 12203–12218, Aug. 2021.',
        '[3] Z. Hu, Y. Yang, W. Gu, Y. Chen, and J. Huang, "DRL-based trajectory optimization and task offloading in hierarchical aerial MEC," <i>IEEE Internet of Things J.</i>, vol. 12, no. 3, pp. 3410–3423, Feb. 2025.',
        '[4] M. Adil, H. Abulkasim, A. Farouk, and H. Song, "R3ACWU: A lightweight, trustworthy authentication scheme for UAV-assisted IoT," <i>IEEE Trans. Intell. Transp. Syst.</i>, vol. 25, no. 6, pp. 6161–6172, Jun. 2024.',
        '[5] P. Kumar, V. M. R. Tummala, and A. Roy, "TOFU: Trust-based task offloading in UAV-as-a-service," <i>IEEE Trans. Veh. Technol.</i>, vol. 75, no. 2, pp. 2057–2068, Feb. 2026.',
        '[6] N. Zhao, Z. Ye, Y. Pei, Y.-C. Liang, and D. Niyato, "Multi-agent deep reinforcement learning for task offloading in UAV-assisted MEC," <i>IEEE Trans. Wireless Commun.</i>, vol. 21, no. 9, pp. 6949–6960, Sep. 2022.',
        '[7] X. Li, Y. Qin, J. Huo, and W. Huangfu, "Computation offloading and trajectory planning of multi-UAV MEC: A knowledge-assisted MARL approach," <i>IEEE Trans. Veh. Technol.</i>, vol. 73, no. 5, pp. 7077–7088, May 2024.',
        '[8] H. Hao et al., "Joint task offloading, resource allocation, and trajectory design for multi-UAV cooperative edge computing with task priority," <i>IEEE Trans. Mobile Comput.</i>, vol. 23, no. 9, pp. 8649–8663, Sep. 2024.',
        '[9] H. Kang et al., "Cooperative UAV resource allocation and task offloading in hierarchical aerial computing systems: A MAPPO-based approach," <i>IEEE Internet of Things J.</i>, vol. 10, no. 12, pp. 10497–10509, Jun. 2023.',
        '[10] T. Bao et al., "Sustainable task offloading in secure UAV-assisted smart farm networks: A multi-agent DRL with action mask approach," <i>IEEE Trans. Netw. Serv. Manag.</i>, vol. 22, no. 4, pp. 3191–3200, Aug. 2025.',
        '[11] J. Li and F. Shang, "Deep reinforcement learning enabled joint task offloading and trajectory optimization in multi-UAV systems," <i>IEEE Trans. Consum. Electron.</i>, vol. 72, no. 2, pp. 4108–4117, 2026.',
        '[12] S. Xu et al., "Online dynamic resource allocation and trajectory scheduling for UAV-enabled wireless powered MEC," <i>IEEE Trans. Veh. Technol.</i>, vol. 75, no. 7, pp. 14550–14563, 2026.',
        '[13] J. Tang et al., "Energy-efficient data collection and task offloading optimization in heterogeneous multi-tier AAV systems via DRL," <i>IEEE Trans. Veh. Technol.</i>, vol. 75, no. 4, pp. 6732–6745, 2026.',
        '[14] J. Wang, X. Zhang, X. He, and Y. Sun, "Bandwidth allocation and trajectory control in UAV-assisted IoV edge computing using multiagent RL," <i>IEEE Trans. Reliab.</i>, vol. 72, no. 2, pp. 599–608, Jun. 2023.',
        '[15] G. B. Tarekegn et al., "Trajectory control and fair communications for multi-UAV networks: A federated MARL approach," <i>IEEE Trans. Wireless Commun.</i>, vol. 24, no. 9, pp. 7598–7611, Sep. 2025.',
        '[16] D. Arthur and S. Vassilvitskii, "K-means++: The advantages of careful seeding," in <i>Proc. ACM-SIAM SODA</i>, 2007, pp. 1027–1035.',
        '[17] P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of cluster analysis," <i>J. Comput. Appl. Math.</i>, vol. 20, pp. 53–65, 1987.',
        '[18] S. Xu et al., "Deep reinforcement learning approach for joint trajectory design in multi-UAV IoT networks," <i>IEEE Trans. Veh. Technol.</i>, vol. 71, no. 3, pp. 3389–3394, Mar. 2022.',
        '[19] T.-N. Tran et al., "Sensor clustering using K-means in combination with optimized UAV trajectory in WSNs," <i>Sensors</i>, vol. 23, no. 4, p. 2345, Feb. 2023.',
        '[20] Y. Wang et al., "Bi-objective ant colony optimization for trajectory planning and task offloading in UAV-MEC systems," <i>IEEE Trans. Mobile Comput.</i>, vol. 23, no. 12, pp. 12360–12377, Dec. 2024.',
        '[21] H. Zhao et al., "Energy and makespan bi-objective optimization for UAV-assisted MEC task offloading," <i>IEEE Internet of Things J.</i>, vol. 12, no. 22, pp. 47745–47759, Nov. 2025.',
        '[22] X. Liu et al., "Service capacity maximization in multi-UAV MEC: Deployment, offloading, and resource allocation," <i>IEEE Trans. Veh. Technol.</i>, vol. 75, no. 7, pp. 14711–14724, 2026.',
        '[23] N. Talukdar et al., "A DDPG method for optimizing task completion time and energy efficiency in UAV-assisted IoT networks," <i>IEEE Internet of Things J.</i>, vol. 12, no. 15, pp. 31907–31917, Aug. 2025.',
        '[24] C. Yu et al., "The surprising effectiveness of PPO in cooperative multi-agent games," in <i>Proc. NeurIPS</i>, vol. 35, 2022, pp. 24611–24624.',
        '[25] C. S. de Witt et al., "Is independent learning all you need in the StarCraft Multi-Agent Challenge?" <i>arXiv:2011.09533</i>, 2020.',
        '[26] T. Zhao, F. Li, and L. He, "Secure video offloading in multi-UAV MEC networks: A DRL approach," <i>IEEE Internet of Things J.</i>, vol. 11, no. 2, pp. 2950–2963, Jan. 2024.',
        '[27] A. M. Seid et al., "Blockchain-enabled task offloading with energy harvesting in multi-UAV IoT networks: A MARL approach," <i>IEEE J. Sel. Areas Commun.</i>, vol. 40, no. 12, pp. 3517–3532, Dec. 2022.',
        '[28] C. Cui et al., "Robust and secure computation offloading and trajectory optimization for multi-UAV MEC against aerial eavesdropper," <i>IEEE Trans. Veh. Technol.</i>, vol. 75, no. 3, pp. 4987–5000, Mar. 2026.',
        '[29] R. Lowe et al., "Multi-agent actor-critic for mixed cooperative-competitive environments," in <i>Proc. NeurIPS</i>, vol. 30, 2017.',
        '[30] J. Ackermann et al., "Reducing overestimation bias in multi-agent domains using double centralized critics," in <i>NeurIPS Workshop</i>, 2019.',
        '[31] S. Kim and J. Park, "Path planning with multiple UAVs considering the sensing range and improved K-means clustering in WSNs," <i>Aerospace</i>, vol. 10, no. 11, p. 939, 2023.',
        '[32] W. Guo, S. Liu, and D. Guo, "Task offloading optimization in multi-UAV-enabled MEC networks with ground interference," <i>Comput. Commun.</i>, vol. 259, p. 108661, 2026.',
    ]
    for r in refs:
        b7.append(Paragraph(r, styles["Ref"]))

    story.append(two_col(b7))

    doc.build(story)
    print(f"Successfully built {output_pdf}")


if __name__ == "__main__":
    build_report()
