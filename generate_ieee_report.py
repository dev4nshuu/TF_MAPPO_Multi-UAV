"""
7th Semester Final End-Semester Project Report (IEEE Format, ~10 Pages)
=======================================================================
Authors: Pratik Pansare (IIT2023213), Divya Devanshu (IIT2023505), Agraj Singh (IIT2023075)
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
CHK_SYM = '<font name="DVSans" size="8.4">\u2713</font>'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "results", "logs")
PLOT_DIR = os.path.join(BASE_DIR, "results", "plots")
EQ_DIR = "/tmp/ieee_eqs_render_10p"
os.makedirs(EQ_DIR, exist_ok=True)


def load_json(path):
    with open(path, "r") as f:
        return json.load(f)


# ==============================================================================
# MATPLOTLIB STIX EQUATION RENDERER (Minimal Essential Equations Only)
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


def make_equation(name, tex, eq_num, col_w=252.0, fontsize=10.5):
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
        "IEEETitle", fontName="TNR", fontSize=19.5, leading=23.5,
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
        alignment=TA_CENTER, spaceBefore=7.5, spaceAfter=3.0, keepWithNext=True
    )
    s["Sec2"] = ParagraphStyle(
        "IEEESec2", fontName="TNRI", fontSize=9.7, leading=11.6,
        alignment=TA_LEFT, spaceBefore=5.0, spaceAfter=2.0, keepWithNext=True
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
        "IEEETblHdr", fontName="TNRB", fontSize=7.6, leading=10.5, alignment=TA_CENTER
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


def make_wide_figure(img_path, caption, styles, max_w=510.0, max_h=175.0):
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
        ("TOPPADDING", (0, 1), (-1, -1), 2.0),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 2.0),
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
    # BLOCK 1: ABSTRACT, INTRODUCTION & RELATED WORK
    # ==========================================================================
    b1 = []
    b1.append(Paragraph(
        f'<i><b>Abstract</b></i><b>—Unmanned aerial vehicles (UAVs) carrying mobile edge computing (MEC) servers deliver '
        f'low-latency computation to distributed Internet of Things (IoT) devices that cannot run heavy workloads locally. '
        f'However, practical aerial edge networks face fluctuating wireless links, finite onboard queues, battery limits, '
        f'expiring security certificates, and unexpected hardware faults. This project implements and evaluates Trust- and '
        f'Fault-Aware Action-Masked Multi-Agent Proximal Policy Optimization (TF-MAPPO) to jointly coordinate UAV flight '
        f'paths, task admission, wireless scheduling, and CPU allocation. First, spatial K-means++ partitions <i>N</i>=100 '
        f'IoT devices into fixed navigation regions without locking devices to a single UAV. Second, UAV eligibility '
        f'separates digital certificate validity (\u03c4<sub><i>m</i></sub>) from physical fault status (\u03c6<sub><i>m</i></sub>), '
        f'and binary action masking prevents agents from choosing unavailable or overloaded UAVs before sampling. Under '
        f'identical simulator physics across nine benchmarked methods (TF-MAPPO, Standard MAPPO, IPPO, MADDPG, MATD3, A3C, '
        f'IDDPG, Mobile Greedy-EDF, and Random Feasible), TF-MAPPO achieves the best composite objective score '
        f'(<i>J</i><sub>P1</sub> = {tf_s["j_p1"]["mean"]:.3f}), highest on-time completion ratio '
        f'({tf_s["completion_ratio_pct"]["mean"]:.2f}%), lowest average latency ({tf_s["latency_s"]["mean"]:.3f} s), '
        f'zero invalid offloading attempts, and {ev_s["completion_ratio_pct"]["mean"]:.2f}% stability across 50,000 '
        f'held-out slots with 0.510 ms real-time inference per step.</b>',
        styles["Abstract"]
    ))
    b1.append(Paragraph(
        '<i><b>Index Terms</b></i><b>—Multi-UAV mobile edge computing (MEC), multi-agent reinforcement learning (MAPPO), '
        'task offloading, trajectory optimization, action masking, trust and fault awareness, K-means++ clustering.</b>',
        styles["IndexTerms"]
    ))

    b1.append(Paragraph("I. INTRODUCTION", styles["Sec1"]))
    b1.append(Paragraph(
        'Ground Internet of Things (IoT) sensors used in precision agriculture, industrial monitoring, and smart grids rely '
        'on low-power microcontrollers (250 MHz class) with small batteries. When unexpected events—such as equipment alarms '
        'or anomaly alerts—trigger computation-heavy tasks with tight deadlines (0.8–2.2 s), processing them locally fails '
        'or drains device energy. Deploying a fleet of rotary-wing UAVs equipped with onboard edge servers solves this by '
        'flying closer to active hotspots, establishing strong line-of-sight (LoS) links, and executing offloaded tasks in mid-air [1]–[3].',
        styles["BodyFirst"]
    ))

    b1.append(Paragraph("A. Problem Definition and Motivation", styles["Sec2"]))
    b1.append(Paragraph(
        'Designing a practical multi-UAV edge controller poses three clear real-world challenges addressed by this project:',
        styles["BodyFirst"]
    ))
    b1.append(Paragraph(
        '1) <i>Flexible Navigation vs. Hard Clusters:</i> Dividing ground nodes with spatial K-means++ gives UAVs clear '
        'macro waypoints so they do not wander aimlessly over empty ground. However, forcing a UAV to serve only its '
        'assigned cluster causes congestion when traffic spikes in one zone. We keep clusters strictly as navigation guides: '
        'any UAV can serve any reachable device within radio coverage.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '2) <i>Separating Security Trust from Hardware Faults:</i> Prior works check authentication credentials [4], [5], '
        'while fault-tolerant designs check hardware health. In reality, a trusted UAV may suffer a motor/CPU fault, while a '
        'healthy UAV may have an expired digital certificate (barring new tasks while still safely finishing tasks already in its '
        'queue). We model both flags separately so surviving eligible UAVs immediately absorb new requests without dropping '
        'ongoing onboard work.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '3) <i>Stopping Wasted Invalid Actions in RL:</i> Standard multi-agent PPO (MAPPO) [9] learns cooperative flight and '
        'offloading, but unmasked policies repeatedly try picking faulted UAVs or exceeding per-UAV wireless link caps '
        '(<i>K</i><sub><i>m</i></sub><sup>comm</sup> = 8). Using binary action masking [10] removes infeasible options before '
        'sampling so learning focuses purely on valid coordination.',
        styles["Bullet"]
    ))

    b1.append(Paragraph("B. Main Contributions", styles["Sec2"]))
    b1.append(Paragraph(
        '\u2022 <b>Pre-Deployment Navigation Clustering:</b> Evaluates K-means++ across <i>C</i> ' + IN_SYM + ' {2, 4, 6, 8, 12} '
        'using silhouette quality and a 250 m planning radius, automatically picking <i>C</i><sub>geo</sub> = 6 without locking '
        'user associations.',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Realistic Multi-UAV Simulator &amp; Action-Masked TF-MAPPO:</b> Models fly-then-hover A2G wireless links, '
        'Earliest Deadline First (EDF) scheduling, persistent CPU queues, rotary-wing battery drain [23], certificate expiry, '
        'hardware faults, and binary action masking (reducing blocked attempts from 214.7+ down to 0.0).',
        styles["Bullet"]
    ))
    b1.append(Paragraph(
        '\u2022 <b>Complete Nine-Algorithm SOTA Benchmark &amp; TA Studies:</b> Implemented, trained, and tested 9 methods '
        'under the exact same simulator, plus 100-episode testing, ablations, node/UAV scaling (<i>N</i>=40–100, <i>M</i>=3–6), '
        'channel/arrival/power sensitivity, and payload-size sweeps.',
        styles["Bullet"]
    ))

    b1.append(Paragraph("II. STATE-OF-THE-ART WORK AND RESEARCH GAPS", styles["Sec1"]))
    b1.append(Paragraph("A. Existing UAV-MEC, MARL &amp; Trust Approaches", styles["Sec2"]))
    b1.append(Paragraph(
        'Prior studies established multi-UAV load balancing [1], DRL offloading [2], [3], and joint MARL trajectory control '
        '[6]–[8], [11]–[13]. MAPPO [9], [19] showed that centralized training with decentralized execution (CTDE) improves fleet '
        'coordination over independent learners (IPPO [20]), while K-means clustering [14], [15] guided drone routing in [16]–[18]. '
        'Action masking was demonstrated for UAV farming networks in [10]. On the security side, lightweight authentication [4], '
        'trust-aware offloading (TOFU [5]), and secure MARL [21], [22] verify service identity. However, Table I shows three gaps '
        'remaining: (i) none decouple certificate expiry from live hardware faults inside offloading masks; (ii) many treat '
        'K-means clusters as rigid offloading barriers; and (iii) most compare only against 2–3 weak baselines rather than '
        'matched MADDPG, MATD3, A3C, IDDPG, IPPO, and EDF heuristics.',
        styles["BodyFirst"]
    ))

    story.append(two_col(b1))

    # WIDE TABLE I & FIGURE 1
    t1_headers = ["Reference Study", "Task\nOffload", "MARL", "3D\nTraj.", "K-Means\nClust.", "Action\nMask", "Trust\nCert.", "Fault\nModel", "Lat. &\nEnergy"]
    t1_rows = [
        ["Yang et al. [1] / Seid et al. [2]", CHK_SYM, CHK_SYM, "–", "–", "–", "–", "–", CHK_SYM],
        ["Zhao [6] / Li [7] / Hao [8]", CHK_SYM, CHK_SYM, CHK_SYM, "–", "–", "–", "–", CHK_SYM],
        ["Kang et al. [9] (MAPPO)", CHK_SYM, CHK_SYM, "–", "–", "–", "–", "–", CHK_SYM],
        ["Bao et al. [10]", CHK_SYM, CHK_SYM, CHK_SYM, "–", CHK_SYM, "–", "–", CHK_SYM],
        ["TOFU [5] / Adil [4]", CHK_SYM, "–", "–", "–", "–", CHK_SYM, "–", "–"],
        ["Xu [16] / Tran [17] / Guo [18]", CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, "–", "–", "–", CHK_SYM],
        ["TF-MAPPO (Proposed)", CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM],
    ]
    story.append(build_ieee_table(
        "TABLE I<br/>COMPARISON WITH STATE-OF-THE-ART UAV-ASSISTED MEC STUDIES",
        t1_headers, t1_rows, [148, 46, 42, 42, 48, 48, 46, 46, 56], styles
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_architecture_drawio.png"),
        "Fig. 1. Three-tier trust- and fault-aware multi-UAV MEC architecture (authored cleanly via draw.io vector icons in "
        "[results/plots/system_architecture.drawio]). Ground IoT sensors offload tasks to mobile rotary-wing UAVs gated by "
        "certificates (\u03c4<sub><i>m</i></sub>), fault status (\u03c6<sub><i>m</i></sub>), and binary action masking, with "
        "automatic cross-cluster recovery when a UAV fails.",
        styles, max_w=510.0, max_h=280.0
    ))

    # ==========================================================================
    # BLOCK 2: SECTION III (SIMPLE INTUITIVE SYSTEM MODEL & OBJECTIVE)
    # ==========================================================================
    b2 = []
    b2.append(Paragraph("III. SYSTEM MODEL AND PROBLEM OBJECTIVE", styles["Sec1"]))
    b2.append(Paragraph("A. Spatial Deployment &amp; Fly-Then-Hover Protocol", styles["Sec2"]))
    b2.append(Paragraph(
        'The network covers a 500 m radius monitoring field with <i>N</i> = 100 static IoT devices (70% grouped around hotspots, '
        '30% uniform) and <i>M</i> = 5 heterogeneous rotary-wing UAVs flying at staggered safe altitudes (85–110 m) with CPU '
        'capacities between 1.2 and 3.0 GHz and 10 MHz default uplink bandwidth. Each mission runs for <i>T</i> = 500 discrete '
        '1-second slots. Before takeoff, spatial K-means++ groups IoT devices into <i>C</i> clusters across candidate counts '
        '{2, 4, 6, 8, 12} (20 random restarts each), picking the cleanest compact layout meeting our 250 m planning radius '
        '(<i>C</i><sub>geo</sub> = 6). In every 1 s slot, each UAV first flies toward its chosen waypoint and hovers for the '
        'remaining time to upload nearby IoT data over probabilistic 3GPP LoS channels. Each UAV handles up to '
        '<i>K</i><sub><i>m</i></sub><sup>comm</sup> = 8 simultaneous uploads, splitting bandwidth equally and scheduling '
        'tasks by Earliest Deadline First (EDF). Already uploaded jobs wait in each UAV\'s onboard CPU queue until finished or expired.',
        styles["BodyFirst"]
    ))

    b2.append(Paragraph("B. Decoupled Trust &amp; Fault Eligibility", styles["Sec2"]))
    b2.append(Paragraph(
        'A ground trust controller issues signed digital certificates valid for 400 slots. A UAV can only admit new tasks when '
        'both its certificate is valid (\u03c4<sub><i>m</i></sub> = 1) and its hardware is fault-free (\u03c6<sub><i>m</i></sub> = 1):',
        styles["BodyFirst"]
    ))
    b2.append(make_equation("eq_elig", r"$e_m(t) = \tau_m(t) \cdot \phi_m(t) \in \{0, 1\}$", 1, fontsize=10.2))
    b2.append(Paragraph(
        'If a certificate expires (\u03c4<sub><i>m</i></sub> = 0), new uploads are blocked while existing onboard CPU jobs '
        'still finish normally. If a physical fault occurs (\u03c6<sub><i>m</i></sub> = 0, probability 0.008/slot), the UAV halts '
        'until recovery and nearby healthy UAVs automatically pick up new arriving tasks.',
        styles["Body"]
    ))

    b2.append(Paragraph("C. Clear Performance Metrics &amp; Optimization Goal (P1)", styles["Sec2"]))
    b2.append(Paragraph(
        'To measure service quality honestly without rewarding policies that skip hard tasks to look fast, we track both the '
        'on-time completion ratio \u03b7<sup>task</sup> = <i>N</i><sub>ddl</sub>/<i>N</i><sub>gen</sub> (share of all '
        'generated tasks finished before their 0.8–2.2 s deadlines) and the generation-normalized service latency '
        '<i>T</i><sup>svc</sup> (which adds a 1.0 s miss penalty above deadline to any dropped or expired task). Fleet energy '
        '<i>E</i><sub>UAV</sub><sup>tot</sup> sums rotary-wing flight/hovering propulsion (~93% of energy [23]), onboard CPU '
        'compute, and UAV-to-UAV control signaling. Our composite Problem P1 score combines normalized Energy (40%), Service '
        'Latency (40%), and Missed-Deadline rate (20%):',
        styles["BodyFirst"]
    ))
    b2.append(make_equation("eq_p1", r"$(\mathbf{P1}):\ \min\ J_{\mathrm{P1}} = 0.4\frac{E_{\mathrm{UAV}}^{\mathrm{tot}}}{E_{\mathrm{ref}}} + 0.4\frac{T^{\mathrm{svc}}}{T_{\mathrm{ref}}} + 0.2(1 - \eta^{\mathrm{task}})$", 2, fontsize=10.2))
    b2.append(Paragraph(
        'Every policy must strictly obey five physical rules: (1) maximum 280 m communication range; (2) \u22648 active links '
        'per UAV; (3) minimum 500 J emergency battery reserve; (4) onboard CPU frequency caps; and (5) minimum 10 m safe '
        'collision distance between UAVs at all times.',
        styles["Body"]
    ))

    # ==========================================================================
    # SECTION IV: PROPOSED WORK, WORKFLOW & BASELINES
    # ==========================================================================
    b2.append(Paragraph("IV. PROPOSED METHODOLOGY (TF-MAPPO) AND BASELINES", styles["Sec1"]))
    b2.append(Paragraph("A. Two-Stage Causal Control &amp; Binary Action Masking", styles["Sec2"]))
    b2.append(Paragraph(
        'Our controller uses MAPPO under Centralized Training with Decentralized Execution (CTDE) [9], [19], illustrated in Fig. 2. '
        'During training only, a global 512-unit critic observes fleet-wide state to guide learning. During live flight, each '
        'UAV runs a fast shared 256-unit actor network using only local sensor info in two sequential stages:',
        styles["BodyFirst"]
    ))
    b2.append(Paragraph(
        '\u2022 <b>Stage 1 (Pre-Flight):</b> Using battery level, CPU queue load, trust/fault flags, and cluster centroids, '
        'the actor picks a navigation target cluster, 3D movement velocity (blended with 0.35 cluster-guidance pull toward its '
        'target), and CPU speed, then passes through a collision/battery safety shield.',
        styles["Bullet"]
    ))
    b2.append(Paragraph(
        '\u2022 <b>Stage 2 (Hovering + Masking):</b> After moving, each UAV scans reachable IoT requests and applies a binary '
        'feasibility mask (0 for invalid/faulted/full options, 1 for valid options) before sampling task admission and active '
        'links. Crucially, fixing continuous Gaussian log-probability calculations so masked dimensions contribute exactly zero '
        'eliminated earlier training instability and reduced blocked invalid attempts to zero.',
        styles["Bullet"]
    ))

    b2.append(Paragraph("B. Matched Baselines Implemented", styles["Sec2"]))
    b2.append(Paragraph(
        'Every algorithm runs through our unified factory ([src/agent_factory.py]) with identical simulator constraints: '
        '<b>TF-MAPPO</b> (proposed), <b>Standard MAPPO</b> (no policy mask), <b>IPPO</b> [20] (local critics), '
        '<b>MADDPG</b> [24] &amp; <b>MATD3</b> [25] (centralized off-policy Q-critics with active replay buffers), '
        '<b>A3C</b> (unclipped actor-critic), <b>IDDPG</b> (independent DDPG), <b>Mobile Greedy-EDF</b> (heuristic '
        'earliest-deadline scheduler), and <b>Random Feasible</b>.',
        styles["BodyFirst"]
    ))
    story.append(two_col(b2))

    # WIDE FIGURE 2: CTDE WORKFLOW DIAGRAM
    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ctde_workflow.png"),
        "Fig. 2. Two-stage CTDE workflow of TF-MAPPO: Pre-flight target/flight/CPU selection passes through safety bounds before "
        "hover-stage trust/fault masking and EDF scheduling, trained offline by a centralized 512-unit critic.",
        styles, max_w=508.0, max_h=185.0
    ))

    # WIDE TABLE II (CONDENSED PARAMETERS + CODE MODULES)
    t2_rows = [
        ["Field &amp; Fleet", "500 m radius, <i>N</i>=100 IoT devices (70% clustered), <i>M</i>=5 UAVs (85–110 m alt., 1.2–3.0 GHz CPU)", "<code>config.py</code>, <code>src/env.py</code>"],
        ["Links &amp; Tasks", "10 MHz BW, 20 dBm TX, max 280 m range, <i>K</i><sup>comm</sup>=8; tasks 0.4–1.8 Mb, \u03b4=0.8–2.2 s, \u03bb<sub><i>a</i></sub>=0.35", "<code>src/channel_model.py</code>"],
        ["Trust &amp; Faults", "400-slot signed certificates (\u03c4<sub><i>m</i></sub>), 0.008/slot fault prob (\u03c6<sub><i>m</i></sub>), min 500 J battery, 10 m safe gap", "<code>src/trust_fault_manager.py</code>"],
        ["Learning Setup", "Shared 256-d actor, 512-d critic, lr=5e-4, \u03b3=0.99, \u03b5=0.2; 3 seeds (42–44) + 100-ep test (50k slots)", "<code>src/actor.py</code>, <code>mappo_agent.py</code>"],
    ]
    story.append(build_ieee_table(
        "TABLE II<br/>SIMULATION SETTINGS, TRUST/FAULT PARAMETERS &amp; REPOSITORY MODULE MAPPING",
        ["Category", "Configured Values &amp; Physical Bounds", "Codebase Files"],
        t2_rows, [76, 332, 114], styles
    ))

    # ==========================================================================
    # SECTION V: EXPERIMENTAL RESULTS & SOTA COMPARISON
    # ==========================================================================
    b3 = []
    b3.append(Paragraph("V. EXPERIMENTAL RESULTS AND SOTA COMPARISON", styles["Sec1"]))
    b3.append(Paragraph("A. Spatial Clustering Diagnostics (Section V-C)", styles["Sec2"]))
    b3.append(Paragraph(
        f'Testing candidate cluster counts {IN_SYM} {{2, 4, 6, 8, 12}} (Fig. 3, Table III) shows <i>C</i> = 4 maximizes raw '
        'silhouette (0.470), but its 283.1 m maximum radius exceeds the 250 m planning bound. Thus, <i>C</i><sub>geo</sub> = 6 '
        'is selected geometrically (231.8 m radius, silhouette 0.423).',
        styles["BodyFirst"]
    ))
    story.append(two_col(b3))

    t3_rows = []
    for c in clus["candidates"]:
        t3_rows.append([
            f'{"* " if c["C"]==clus["C_geo"] else ""}C = {c["C"]}',
            f'{c["inertia"]/1e6:.2f} M',
            f'{c["silhouette"]:.3f}',
            f'{c["r_max"]:.1f} m',
            "Yes (\u2264 250 m)" if c["meets_r_plan"] else "No (> 250 m)"
        ])
    story.append(build_ieee_table(
        "TABLE III<br/>PRE-DEPLOYMENT K-MEANS++ CLUSTERING RESULTS (20 RESTARTS, R<sub>plan</sub> = 250 m)",
        ["Cluster Count", "Inertia (m<sup>2</sup>)", "Silhouette Score", "Max Radius", "Meets R<sub>plan</sub>?"],
        t3_rows, [96, 108, 104, 102, 112], styles
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_clustering_analysis.png"),
        "Fig. 3. Pre-deployment clustering diagnostics: (a) Inertia elbow curve, (b) Geometric choice <i>C</i><sub>geo</sub>=6 "
        "within <i>R</i><sub>plan</sub>=250 m, and (c) Static layout of <i>N</i>=100 IoT devices and centroids.",
        styles, max_w=508.0, max_h=150.0
    ))

    # WIDE TABLE IV: 9-ALGORITHM BENCHMARK
    t4_headers = [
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
    t4_rows = []
    for key in order:
        s = all_b[key]["metrics_ci95"]
        t4_rows.append([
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
        "TABLE IV<br/>MATCHED MULTI-SEED SOTA COMPARISON ACROSS ALL NINE ALGORITHMS (MEAN \u00b1 95% CI, <i>N</i>=100, <i>M</i>=5)",
        t4_headers, t4_rows, [98, 58, 64, 50, 50, 56, 48, 50, 48], styles
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_baseline_comparison.png"),
        "Fig. 4. Comparison across all 9 methods: (a) Composite score <i>J</i><sub>P1</sub>, (b) On-time task completion "
        "\u03b7<sup>task</sup>, (c) Completed vs. penalized service latency, and (d) Fleet energy per episode.",
        styles, max_w=508.0, max_h=245.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_convergence_all_baselines.png"),
        "Fig. 5. Multi-seed training curves across all 7 RL models (shaded bands show \u00b11 std across seeds 42–44): "
        "(a) Fleet reward convergence and (b) Realized Problem P1 cost reduction.",
        styles, max_w=508.0, max_h=195.0
    ))

    story.append(make_wide_figure(
        os.path.join(BASE_DIR, "results", "test_results", "paper_100_episodes", "plots", "paper_100_episodes_summary.png"),
        "Fig. 6. Held-out 100-episode evaluation stability (50,000 continuous slots): Consistent task completion latency "
        "(0.889 s), fleet energy (855.0 J/slot), deadline completion ratio (80.2%), and trajectory length (5,123.9 m/ep).",
        styles, max_w=490.0, max_h=225.0
    ))

    b4 = []
    b4.append(Paragraph("B. SOTA Benchmark Insights &amp; 100-Episode Stress Test", styles["Sec2"]))
    b4.append(Paragraph(
        f'Under identical 17,487.6 task arrivals (Table IV, Figs. 4–5), <b>TF-MAPPO</b> leads every metric: lowest '
        f'<i>J</i><sub>P1</sub> (<b>{tf_s["j_p1"]["mean"]:.3f}</b>), highest deadline completion '
        f'(<b>{tf_s["completion_ratio_pct"]["mean"]:.2f}%</b>), and lowest average latency (<b>0.868 s</b>). Removing action '
        'masking in Standard MAPPO triggers 214.7 blocked infeasible proposals and 2,815.6 safety shield overrides, while '
        'unmasked MADDPG/MATD3/A3C/IDDPG suffer 255.7–295.2 blocked requests. Independent PPO (IPPO) avoids invalid proposals '
        'but loses centralized coordination and runs 3\u00d7 slower (1.542 ms vs. 0.510 ms). Mobile Greedy-EDF stays stationary '
        'at centroids (68.09% completion, 1.156 s delay), while Random Feasible wastes 94,988 m of erratic flight. Over a '
        f'50,000-slot held-out evaluation (100 episodes), TF-MAPPO holds <i>J</i><sub>P1</sub> = {ev_s["j_p1"]["mean"]:.4f}, '
        f'{ev_s["completion_ratio_pct"]["mean"]:.2f}% completion, and {ev_s["task_latency_s"]["mean"]:.4f} s latency.',
        styles["BodyFirst"]
    ))
    b4.append(Paragraph("C. Cluster Study, 3D Trajectories, Uplink Compliance &amp; Ablations", styles["Sec2"]))
    b4.append(Paragraph(
        f'Sweeping <i>C</i> {IN_SYM} {{2, 4, 6, 8, 12}} (Fig. 7) shows that coarse landmarks (<i>C</i><sub>val</sub> = 2: '
        '<i>J</i><sub>P1</sub> = 0.728, 84.90% completion) let UAVs cover wider overlapping zones smoothly. Figs. 8 and 9 '
        'confirm collision-free 3D flight paths, strict compliance with <i>K</i><sub><i>m</i></sub><sup>comm</sup> \u2264 8 '
        'concurrent uplinks, fast queue clearing, and resilient recovery when UAV-1\'s certificate expires (<i>t</i>=60..75) '
        'or UAV-2 suffers a fault (<i>t</i>=110..125). Component ablations (Table V, Fig. 10) confirm disabling Trust/Fault '
        'checks hurts most (0.840 P1 score, 5,787 safety overrides), followed by removing Cluster Guidance (0.835) and Action '
        'Masking (0.827, 206.6 blocked attempts).',
        styles["BodyFirst"]
    ))
    story.append(two_col(b4))

    ab_order = ["Full TF-MAPPO", "No Action Mask", "No Cluster Guidance", "Independent Critic (IPPO)", "No Trust/Fault Checks"]
    t5_rows = []
    for k in ab_order:
        a = det["ablations"][k]
        t5_rows.append([
            k, f'{a["j_p1"]["mean"]:.3f} \u00b1 {a["j_p1"]["ci95"]:.3f}',
            f'{a["completion_ratio_pct"]["mean"]:.2f}%', f'{a["latency_s"]["mean"]:.3f} s',
            f'{a["ep_energy_kj"]["mean"]:.1f} kJ', f'{a["safety_interventions"]["mean"]:.0f}',
            f'{a["blocked_infeasible"]["mean"]:.1f}', f'{a["inference_ms_mean"]["mean"]:.3f} ms',
        ])
    story.append(build_ieee_table(
        "TABLE V<br/>COMPONENT ABLATION STUDY ISOLATING EACH TF-MAPPO MODULE",
        ["Architecture Variant", "J<sub>P1</sub> (\u2193)", "Completion \u03b7 (\u2191)", "T<sup>avg</sup> (\u2193)", "Energy", "Safety", "Blocked", "Infer"],
        t5_rows, [126, 68, 60, 50, 56, 54, 52, 56], styles
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_cluster_count_study.png"),
        f"Fig. 7. Cluster-count study across <i>C</i> {IN_SYM} {{2, 4, 6, 8, 12}} (<i>C</i><sub>val</sub>=2 vs. "
        "<i>C</i><sub>geo</sub>=6) and interaction across TF-MAPPO, Standard MAPPO, and Mobile Greedy-EDF.",
        styles, max_w=508.0, max_h=175.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_uav_trajectories.png"),
        "Fig. 8. Executed 2D/3D multi-UAV trajectories over <i>N</i>=100 IoT devices verifying altitude stratification (85–110 m).",
        styles, max_w=508.0, max_h=205.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_uplink_queue_fault_recovery.png"),
        "Fig. 9. Operational trace: (a) Active links capped below <i>K</i><sup>comm</sup>=8, (b) CPU queue backlog, and "
        "(c) Recovery during UAV-1 cert expiry (<i>t</i>=60..75) and UAV-2 hardware fault (<i>t</i>=110..125).",
        styles, max_w=508.0, max_h=160.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_latency_energy_ablation.png"),
        "Fig. 10. Decompositions &amp; ablations: (a) Upload/Queue/Execution latency, (b) Propulsion (~93%)/CPU/U2U energy, "
        "and (c) P1 objective impact across ablated TF-MAPPO modules.",
        styles, max_w=508.0, max_h=165.0
    ))

    # TA PLOTS (FIGURES 11 - 14)
    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_varying_iot_nodes.png"),
        f"Fig. 11. TA Scalability: Mean latency and total energy vs. episode for increasing IoT nodes <i>N</i> {IN_SYM} "
        "{40, 60, 80, 100} (fixed <i>M</i>=5 UAVs).",
        styles, max_w=508.0, max_h=175.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_varying_uavs.png"),
        f"Fig. 12. TA Scalability: Mean latency and total energy vs. episode for increasing UAVs <i>M</i> {IN_SYM} "
        "{3, 4, 5, 6} (fixed <i>N</i>=100 IoT nodes).",
        styles, max_w=508.0, max_h=175.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_3panel_sensitivity.png"),
        "Fig. 13. TA 3-panel sensitivity across all 9 methods vs. (a) Uplink Bandwidth <i>B</i>, (b) Arrival Rate "
        "\u03bb<sub><i>a</i></sub>, and (c) IoT TX Power <i>P</i><sub><i>i</i></sub>.",
        styles, max_w=510.0, max_h=180.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_task_size_bars.png"),
        "Fig. 14. TA End-of-results grouped hatched comparison across task sizes (0.5–2.0 Mb): (a) Average latency and "
        "(b) Total UAV fleet energy.",
        styles, max_w=508.0, max_h=180.0
    ))

    # ==========================================================================
    # BLOCK 5: TA INSIGHTS, CONCLUSION, FUTURE SCOPE & 25 IEEE REFERENCES
    # ==========================================================================
    b5 = []
    b5.append(Paragraph("D. Scalability &amp; Physical Sensitivity Findings (Figs. 11–14)", styles["Sec2"]))
    b5.append(Paragraph(
        '\u2022 <b>Device &amp; Fleet Scaling (Figs. 11–12):</b> Raising IoT density <i>N</i> from 40 to 100 keeps latency '
        'controlled (0.834\u21920.941 s) and energy bounded (~468.5–500.1 kJ). Expanding UAVs <i>M</i> from 3 to 6 reduces '
        'latency from 0.954 s to 0.867 s and raises completion from 75.23% to 80.84%.',
        styles["Bullet"]
    ))
    b5.append(Paragraph(
        '\u2022 <b>Channel, Load, Power &amp; Payload Sweeps (Figs. 13–14):</b> Across bandwidth (5\u219225 MHz), arrival rate '
        '(0.15\u21920.55), TX power (10\u219230 dBm), and payload size (0.5\u21922.0 Mb), TF-MAPPO maintains flat sub-second '
        'latency (0.838\u21920.947 s), whereas Mobile Greedy-EDF degrades sharply under congestion (1.184 s at high load), '
        'weak links (1.659 s at 10 dBm), and 2.0 Mb payloads (1.385 s, dropping to 57.4% completion).',
        styles["Bullet"]
    ))

    b5.append(Paragraph("VI. CONCLUSION AND FUTURE SCOPE", styles["Sec1"]))
    b5.append(Paragraph(
        'This 7th-semester project built and benchmarked TF-MAPPO for trust- and fault-aware multi-UAV edge computing. By '
        'combining non-exclusive K-means++ navigation waypoints, separate certificate/fault gating, and binary action masking, '
        'TF-MAPPO consistently outperformed 8 learning and heuristic baselines with the lowest P1 cost (0.777), highest deadline '
        'completion (80.48%, and 80.23% over 50,000 unseen slots), 0.868 s latency, zero invalid attempts, and 0.510 ms '
        'inference time. Future post-semester directions include: (1) live inter-UAV task migration if an active host fails '
        'mid-queue; (2) full 5-seed multi-million-step GPU training; (3) dynamic mobile IoT user tracking; and (4) PX4/ROS2 '
        'hardware-in-the-loop drone validation.',
        styles["BodyFirst"]
    ))
    b5.append(Paragraph(
        '<b>Team Contribution:</b> Completed collaboratively with balanced responsibilities by <b>Pratik Pansare</b> (IIT2023213), '
        '<b>Divya Devanshu</b> (IIT2023505), and <b>Agraj Singh</b> (IIT2023075), Department of Information Technology.',
        styles["Body"]
    ))

    b5.append(Paragraph("REFERENCES", styles["Sec1"]))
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
        '[14] D. Arthur and S. Vassilvitskii, "K-means++: The advantages of careful seeding," in <i>Proc. ACM-SIAM SODA</i>, 2007, pp. 1027–1035.',
        '[15] P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of cluster analysis," <i>J. Comput. Appl. Math.</i>, vol. 20, pp. 53–65, 1987.',
        '[16] S. Xu et al., "Deep reinforcement learning approach for joint trajectory design in multi-UAV IoT networks," <i>IEEE Trans. Veh. Technol.</i>, vol. 71, no. 3, pp. 3389–3394, Mar. 2022.',
        '[17] T.-N. Tran et al., "Sensor clustering using K-means in combination with optimized UAV trajectory in WSNs," <i>Sensors</i>, vol. 23, no. 4, p. 2345, Feb. 2023.',
        '[18] W. Guo, S. Liu, and D. Guo, "Task offloading optimization in multi-UAV-enabled MEC networks with ground interference," <i>Comput. Commun.</i>, vol. 259, p. 108661, 2026.',
        '[19] C. Yu et al., "The surprising effectiveness of PPO in cooperative multi-agent games," in <i>Proc. NeurIPS</i>, vol. 35, 2022, pp. 24611–24624.',
        '[20] C. S. de Witt et al., "Is independent learning all you need in the StarCraft Multi-Agent Challenge?" <i>arXiv:2011.09533</i>, 2020.',
        '[21] T. Zhao, F. Li, and L. He, "Secure video offloading in multi-UAV MEC networks: A DRL approach," <i>IEEE Internet of Things J.</i>, vol. 11, no. 2, pp. 2950–2963, Jan. 2024.',
        '[22] C. Cui et al., "Robust and secure computation offloading and trajectory optimization for multi-UAV MEC against aerial eavesdropper," <i>IEEE Trans. Veh. Technol.</i>, vol. 75, no. 3, pp. 4987–5000, Mar. 2026.',
        '[23] N. Talukdar et al., "A DDPG method for optimizing task completion time and energy efficiency in UAV-assisted IoT networks," <i>IEEE Internet of Things J.</i>, vol. 12, no. 15, pp. 31907–31917, Aug. 2025.',
        '[24] R. Lowe et al., "Multi-agent actor-critic for mixed cooperative-competitive environments," in <i>Proc. NeurIPS</i>, vol. 30, 2017.',
        '[25] J. Ackermann et al., "Reducing overestimation bias in multi-agent domains using double centralized critics," in <i>NeurIPS Workshop</i>, 2019.',
    ]
    for r in refs:
        b5.append(Paragraph(r, styles["Ref"]))

    story.append(two_col(b5))

    doc.build(story)
    print(f"Successfully built {output_pdf}")


if __name__ == "__main__":
    build_report()
