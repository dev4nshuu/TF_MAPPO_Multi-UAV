"""
7th Semester Final End-Semester Project Report (IEEE Format, ~15 Pages)
=======================================================================
Authors: Prateik Pansare, Divya Devanshu, Agraj Singh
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

# Verified glyph wrappers for symbols absent in Times_New_Roman.ttf
IN_SYM = '<font name="DVSerif" size="8.4">\u2208</font>'
NOTIN_SYM = '<font name="DVSerif" size="8.4">\u2209</font>'
NORM_SYM = '<font name="DVSerif" size="8.4">\u2225</font>'
CHK_SYM = '<font name="DVSans" size="8.4">\u2713</font>'

# Calligraphic-style set symbols rendered safely using Times Bold Italic
SET_I = "<b><i>I</i></b>"
SET_U = "<b><i>U</i></b>"
SET_K = "<b><i>K</i></b>"
SET_M = "<b><i>M</i></b>"
SET_C = "<b><i>C</i></b>"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "results", "logs")
PLOT_DIR = os.path.join(BASE_DIR, "results", "plots")
EQ_DIR = "/tmp/ieee_eqs_render"
os.makedirs(EQ_DIR, exist_ok=True)


def load_json(path):
    with open(path, "r") as f:
        return json.load(f)


# ==============================================================================
# MATPLOTLIB STIX EQUATION RENDERER (Publication-Grade Math Formulas)
# ==============================================================================
plt.rcParams["font.family"] = "serif"
plt.rcParams["mathtext.fontset"] = "stix"


def render_eq_png(name, tex, fontsize=10.8):
    """Render a LaTeX math string cleanly using STIX mathtext and return PNG path + size."""
    out_path = os.path.join(EQ_DIR, f"{name}.png")
    fig = plt.figure(figsize=(6.4, 1.0), dpi=300)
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
    pt_w = px_w * 0.228
    pt_h = px_h * 0.228
    return out_path, pt_w, pt_h


def make_equation(name, tex, eq_num, col_w=252.0, fontsize=10.6):
    """Create a borderless IEEE numbered equation row fitting inside a single column."""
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
        "IEEETitle", fontName="TNR", fontSize=20.0, leading=24.0,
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
        "IEEEAffil", fontName="TNRI", fontSize=8.8, leading=11,
        alignment=TA_CENTER, textColor=colors.HexColor("#374151")
    )
    s["Abstract"] = ParagraphStyle(
        "IEEEAbstract", fontName="TNRB", fontSize=8.7, leading=11.4,
        alignment=TA_JUSTIFY, textColor=colors.black, spaceAfter=4
    )
    s["IndexTerms"] = ParagraphStyle(
        "IEEEIndex", fontName="TNRB", fontSize=8.4, leading=10.8,
        alignment=TA_JUSTIFY, textColor=colors.black, spaceAfter=5
    )
    s["Sec1"] = ParagraphStyle(
        "IEEESec1", fontName="TNR", fontSize=9.8, leading=12.0,
        alignment=TA_CENTER, spaceBefore=8, spaceAfter=3.5, keepWithNext=True
    )
    s["Sec2"] = ParagraphStyle(
        "IEEESec2", fontName="TNRI", fontSize=9.8, leading=11.8,
        alignment=TA_LEFT, spaceBefore=5.5, spaceAfter=2.5, keepWithNext=True
    )
    s["BodyFirst"] = ParagraphStyle(
        "IEEEBodyFirst", fontName="TNR", fontSize=9.5, leading=12.0,
        alignment=TA_JUSTIFY, spaceAfter=2.2
    )
    s["Body"] = ParagraphStyle(
        "IEEEBody", fontName="TNR", fontSize=9.5, leading=12.0,
        alignment=TA_JUSTIFY, firstLineIndent=9.5, spaceAfter=2.2
    )
    s["Bullet"] = ParagraphStyle(
        "IEEEBullet", fontName="TNR", fontSize=9.3, leading=11.6,
        alignment=TA_JUSTIFY, leftIndent=11, firstLineIndent=-7, spaceAfter=2.5
    )
    s["FigCap"] = ParagraphStyle(
        "IEEEFigCap", fontName="TNR", fontSize=8.1, leading=10.0,
        alignment=TA_JUSTIFY, textColor=colors.HexColor("#111827"), spaceBefore=3, spaceAfter=5
    )
    s["TblTitle"] = ParagraphStyle(
        "IEEETblTitle", fontName="TNR", fontSize=8.2, leading=10.2,
        alignment=TA_CENTER
    )
    s["TblHdr"] = ParagraphStyle(
        "IEEETblHdr", fontName="TNRB", fontSize=7.7, leading=10.8, alignment=TA_CENTER
    )
    s["TblCell"] = ParagraphStyle(
        "IEEETblCell", fontName="TNR", fontSize=7.6, leading=9.3, alignment=TA_CENTER
    )
    s["TblCellB"] = ParagraphStyle(
        "IEEETblCellB", fontName="TNRB", fontSize=7.6, leading=9.3, alignment=TA_CENTER
    )
    s["TblCellL"] = ParagraphStyle(
        "IEEETblCellL", fontName="TNR", fontSize=7.6, leading=9.3, alignment=TA_LEFT
    )
    s["TblCellLB"] = ParagraphStyle(
        "IEEETblCellLB", fontName="TNRB", fontSize=7.6, leading=9.3, alignment=TA_LEFT
    )
    s["TblNote"] = ParagraphStyle(
        "IEEETblNote", fontName="TNR", fontSize=7.3, leading=9.1,
        alignment=TA_JUSTIFY, spaceBefore=2, spaceAfter=4
    )
    s["AlgoHdr"] = ParagraphStyle(
        "IEEEAlgoHdr", fontName="TNRB", fontSize=8.3, leading=10.2, alignment=TA_LEFT
    )
    s["AlgoLine"] = ParagraphStyle(
        "IEEEAlgoLine", fontName="TNR", fontSize=8.0, leading=10.0,
        alignment=TA_LEFT, leftIndent=12, firstLineIndent=-12
    )
    s["Ref"] = ParagraphStyle(
        "IEEERef", fontName="TNR", fontSize=7.9, leading=9.6,
        alignment=TA_JUSTIFY, leftIndent=15, firstLineIndent=-15, spaceAfter=2.2
    )
    return s


def draw_page_chrome(canvas, doc):
    """Draw IEEE-style top-right page number and team footer."""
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
    canvas.drawString(45, 28, "Prateik Pansare, Divya Devanshu, Agraj Singh  |  Codebase: github.com/dev4nshuu/TF_MAPPO_Multi-UAV")
    canvas.drawRightString(w - 45, 28, f"Page {page_num}")
    canvas.restoreState()


def make_wide_figure(img_path, caption, styles, max_w=510.0, max_h=205.0):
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
        Spacer(1, 3),
        img,
        Paragraph(caption, styles["FigCap"]),
        Spacer(1, 2),
    ])


def make_algo_box(title, io_lines, steps, styles, col_w=252.0):
    """Build an atomic IEEE double-ruled pseudocode algorithm block."""
    rows = [[Paragraph(title, styles["AlgoHdr"])]]
    for line in io_lines:
        rows.append([Paragraph(line, styles["AlgoLine"])])
    for idx, line in enumerate(steps, 1):
        rows.append([Paragraph(f"<b>{idx:2d}</b>&nbsp;&nbsp;{line}", styles["AlgoLine"])])
    tbl = Table(rows, colWidths=[col_w - 4], splitByRow=0)
    tbl.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.1, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 1.1, colors.black),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 1.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F8FAFC")),
    ]))
    return tbl


def build_ieee_table(title, headers, data_rows, col_widths, styles, note=None, left_col0=True):
    """Build an IEEE booktabs-style table with Row 0 reserved for the centered title so it never detaches."""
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
        ("BOTTOMPADDING", (0, 0), (-1, 0), 4),
        ("TOPPADDING", (0, 0), (-1, 0), 2),
        ("LINEABOVE", (0, 1), (-1, 1), 1.1, colors.black),
        ("LINEBELOW", (0, 1), (-1, 1), 0.7, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 1.1, colors.black),
        ("VALIGN", (0, 1), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 1), (-1, -1), 2.3),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 2.3),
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
        items.append(Spacer(1, 4))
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
        leftMargin=45, rightMargin=45, topMargin=48, bottomMargin=46,
        title="Joint Task Offloading and Adaptive Trajectory Optimization in Trust- and Fault-Aware Multi-UAV Edge IoT Networks",
        author="Prateik Pansare, Divya Devanshu, Agraj Singh"
    )
    frame = Frame(45, 46, 522, 698, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="main")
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
            Paragraph("<b>Prateik Pansare</b>", styles["AuthorName"]),
            Paragraph("<b>Divya Devanshu</b>", styles["AuthorName"]),
            Paragraph("<b>Agraj Singh</b>", styles["AuthorName"]),
        ],
        [
            Paragraph("Department of Computer Science &amp; Engg.<br/>Final Year Project Group (7th Semester)", styles["AuthorAffil"]),
            Paragraph("Department of Computer Science &amp; Engg.<br/>Final Year Project Group (7th Semester)", styles["AuthorAffil"]),
            Paragraph("Department of Computer Science &amp; Engg.<br/>Final Year Project Group (7th Semester)", styles["AuthorAffil"]),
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
        ParagraphStyle("RepoLine", fontName="TNR", fontSize=8.3, leading=11, alignment=TA_CENTER, textColor=colors.HexColor("#374151"), spaceAfter=5)
    ))
    story.append(HRFlowable(width="100%", thickness=0.7, color=colors.HexColor("#9CA3AF"), spaceAfter=5))

    # ==========================================================================
    # TWO-COLUMN BLOCK 1: ABSTRACT, INDEX TERMS, SEC I & SEC II
    # ==========================================================================
    tf_s = all_b["TF-MAPPO"]["metrics_ci95"]
    st_s = all_b["Standard_MAPPO"]["metrics_ci95"]
    ev_s = ev100["metrics"]

    block1 = []
    block1.append(Paragraph(
        f'<i><b>Abstract</b></i><b>—Unmanned aerial vehicles (UAVs) equipped with mobile edge computing (MEC) servers '
        f'deliver flexible low-latency computation and wireless connectivity to distributed Internet of Things (IoT) deployments. '
        f'In practical field scenarios, routine sensing requests coexist with unpredictable event-driven computation alarms '
        f'while aerial servers face fluctuating wireless channels, finite computation queues, strict energy budgets, '
        f'time-bounded cryptographic certificates, and abrupt hardware or propulsion faults. This project presents a complete '
        f'hierarchical reinforcement learning controller—Trust- and Fault-Aware Action-Masked Multi-Agent Proximal Policy '
        f'Optimization (TF-MAPPO)—that jointly optimizes pre-deployment spatial cluster targeting, coverage-based task admission, '
        f'bandwidth-shared concurrent uplink scheduling, continuous onboard CPU allocation, and collision-safe three-dimensional '
        f'(3D) UAV trajectories. The framework maintains fixed K-means++ geographical clusters purely as non-exclusive '
        f'navigation references while enforcing exact physical feasibility and decoupled credential/fault gating '
        f'<i>e</i><sub><i>m</i></sub>(<i>t</i>) = \u03c4<sub><i>m</i></sub>(<i>t</i>)\u03c6<sub><i>m</i></sub>(<i>t</i>) via '
        f'binary action masking before sampling. To establish rigorous comparative validity, we implemented and trained nine '
        f'algorithms across an identical physical simulator: TF-MAPPO, Standard MAPPO, IPPO, MADDPG, MATD3, A3C, IDDPG, '
        f'Mobile Greedy-EDF, and Random Feasible. Across multi-seed experiments (<i>N</i>=100 IoT nodes, <i>M</i>=5 UAVs), '
        f'TF-MAPPO achieves the lowest realized Problem P1 cost (<i>J</i><sub>P1</sub> = {tf_s["j_p1"]["mean"]:.3f} \u00b1 '
        f'{tf_s["j_p1"]["ci95"]:.3f}), highest deadline completion ratio (\u03b7<sub>task</sub> = '
        f'{tf_s["completion_ratio_pct"]["mean"]:.2f}%), lowest completed latency (<i>T</i><sub>avg</sub> = '
        f'{tf_s["latency_s"]["mean"]:.3f} s), and zero blocked infeasible attempts—retaining '
        f'{ev_s["completion_ratio_pct"]["mean"]:.2f}% completion across 50,000 held-out slots with 0.510 ms actor inference.</b>',
        styles["Abstract"]
    ))
    block1.append(Paragraph(
        '<i><b>Index Terms</b></i><b>—Unmanned aerial vehicle (UAV), mobile edge computing (MEC), multi-agent proximal '
        'policy optimization (MAPPO), action masking, trust and fault tolerance, K-means++ clustering, trajectory control.</b>',
        styles["IndexTerms"]
    ))

    # SECTION I
    block1.append(Paragraph("I. INTRODUCTION", styles["Sec1"]))
    block1.append(Paragraph(
        'Unmanned aerial vehicles (UAVs) equipped with mobile edge computing (MEC) payloads provide on-demand '
        'computing and broadband uplink support for geographically dispersed Internet of Things (IoT) infrastructure '
        'such as smart agriculture, industrial telemetry, and disaster monitoring [1]–[3]. Ground IoT microcontrollers '
        'typically possess limited clock rates (e.g., 250 MHz class MCUs) and tight battery envelopes, rendering local '
        'processing of bursty computer-vision alerts or multi-sensor fusion intractable within sub-second or two-second '
        'deadlines. By maneuvering flexibly over service areas, a rotary-wing UAV fleet can actively shorten air-to-ground '
        '(A2G) propagation distances, exploit favorable line-of-sight (LoS) elevation angles, and balance computational '
        'workloads dynamically across spatial hotspots.',
        styles["BodyFirst"]
    ))
    block1.append(Paragraph(
        'In realistic deployments, computation arrivals vary markedly across space and time. Periodic housekeeping '
        'telemetry creates predictable baseline traffic, whereas localized environmental triggers (such as equipment alarms '
        'or anomalous events) generate bursty workloads with distinct data payloads <i>D</i><sub><i>j</i></sub>, CPU cycle '
        'demands <i>W</i><sub><i>j</i></sub>, and rigid deadlines \u03b4<sub><i>j</i></sub>. Because wireless link quality '
        'depends continuously on instantaneous 3D UAV coordinates, and onboard MEC queues persist across slots, joint '
        'optimization of task admission, concurrent uplink scheduling, CPU allocation, and 3D flight control is fundamentally '
        'required to govern the energy–latency tradeoff.',
        styles["Body"]
    ))

    block1.append(Paragraph("A. Problem Definition and Motivation", styles["Sec2"]))
    block1.append(Paragraph(
        'Three practical deployment bottlenecks motivate the design of our controller:',
        styles["BodyFirst"]
    ))
    block1.append(Paragraph(
        '<i>1) Non-Exclusive Navigation vs. Hard Clustering Constraints:</i> Partitioning static ground devices with '
        'spatial K-means++ provides structured regional targets so UAVs avoid wandering inefficiently over sparse empty terrain. '
        'However, binding devices permanently to one UAV cluster creates artificial capacity bottlenecks when neighboring '
        'regions experience asymmetric bursts. In our formulation, pre-deployment spatial clusters guide macro-level '
        'navigation without imposing exclusive offloading ownership: a UAV may serve any covered IoT node regardless of cluster ID.',
        styles["Body"]
    ))
    block1.append(Paragraph(
        '<i>2) Decoupling Cryptographic Trust from Operational Faults:</i> Authentication protocols verify digital '
        'credentials [4], [5], whereas fault-tolerant controllers track hardware health. Yet a cryptographically valid UAV '
        'can suffer sudden propulsion or processor faults (\u03c6<sub><i>m</i></sub>(<i>t</i>)=0), and conversely a '
        'mechanically healthy UAV may hold an expired security certificate (\u03c4<sub><i>m</i></sub>(<i>t</i>)=0) that '
        'revokes authorization for new offloads while still letting already uploaded CPU jobs finish safely. Conflating these '
        'two modes either compromises security or unnecessarily discards completed uploads.',
        styles["Body"]
    ))
    block1.append(Paragraph(
        '<i>3) Sample Inefficiency in Hybrid Constrained MARL:</i> Standard MAPPO [9] excels at centralized training and '
        'decentralized execution (CTDE), yet unmasked policies repeatedly sample infeasible discrete proposals—attempting '
        'uploads to faulted/untrusted UAVs, exceeding per-UAV radio link limits <i>K</i><sub><i>m</i></sub><sup>comm</sup>, '
        'or violating collision bounds. Filtering actions post-hoc without correcting the policy probability distribution '
        'introduces gradient bias. State-dependent binary action masking [10] paired with exact log-probability exclusion '
        'eliminates this inconsistency.',
        styles["Body"]
    ))

    block1.append(Paragraph("B. Main Contributions", styles["Sec2"]))
    block1.append(Paragraph(
        'The primary contributions implemented and verified in this 7th-semester project are:',
        styles["BodyFirst"]
    ))
    block1.append(Paragraph(
        '\u2022 <b>Hierarchical Spatial Organization Without Rigid Silos:</b> Pre-deployment K-means++ clustering (20 restarts) '
        f'evaluates candidate partitions {SET_K} = {{2, 4, 6, 8, 12}} via inertia, silhouette coefficient, and planning-radius '
        'compliance (<i>R</i><sub>plan</sub> = 250 m) to select <i>C</i><sub>geo</sub> = 6 as non-exclusive navigation targets.',
        styles["Bullet"]
    ))
    block1.append(Paragraph(
        '\u2022 <b>High-Fidelity Trust- and Fault-Aware Multi-UAV MEC Simulator:</b> Implemented a continuous-slot fly-then-hover '
        'environment modeling probabilistic 3GPP LoS channels, bounded concurrent uplinks (<i>K</i><sub><i>m</i></sub><sup>comm</sup> = 8), '
        'Earliest Deadline First (EDF) scheduling, persistent CPU queues, rotary-wing propulsion [29], certificate expiry, '
        'hardware faults, and decoupled eligibility.',
        styles["Bullet"]
    ))
    block1.append(Paragraph(
        '\u2022 <b>Action-Masked TF-MAPPO with Log-Prob Correction:</b> Engineered a five-head CTDE actor with strict binary '
        'masks and corrected Gaussian/Bernoulli log-probability masking in [src/actor.py], achieving 0.0 blocked infeasible '
        'attempts versus 214.7–295.2 across unmasked RL baselines.',
        styles["Bullet"]
    ))
    block1.append(Paragraph(
        '\u2022 <b>Comprehensive Nine-Algorithm Benchmark, Ablations &amp; TA Studies:</b> Implemented, trained, and evaluated nine '
        'learning and heuristic methods alongside cluster-count interactions, fault-recovery timelines, scaling sweeps '
        f'(<i>N</i> {IN_SYM} {{40..100}}, <i>M</i> {IN_SYM} {{3..6}}), channel/arrival/power sensitivity curves, and task-size evaluations.',
        styles["Bullet"]
    ))

    # SECTION II
    block1.append(Paragraph("II. STATE-OF-THE-ART WORK AND RESEARCH GAPS", styles["Sec1"]))
    block1.append(Paragraph("A. UAV-Assisted MEC Task Offloading &amp; Trajectory Control", styles["Sec2"]))
    block1.append(Paragraph(
        'Early multi-UAV edge architectures demonstrated that aerial load balancing sharply cuts device energy and task '
        'delay. Yang et al. [1] proposed multi-UAV deployment with learning-based scheduling, while Seid et al. [2] applied '
        'DRL to coordinate clustered offloading and compute allocation. Recognizing tight physical coupling between UAV motion '
        'and channel quality, Zhao et al. [6] formulated cooperative MARL for joint trajectory and offloading control. Subsequent '
        'works incorporated knowledge-assisted MARL [7], task priority queues [8], hierarchical aerial DRL [3], [11], '
        'wireless-powered scheduling [12], and heterogeneous multi-tier offloading [13]. However, those frameworks assume all '
        'deployed UAVs stay mutually trusted and continuously fault-free.',
        styles["BodyFirst"]
    ))

    block1.append(Paragraph("B. Cooperative MARL, Spatial Clustering, and Action Masking", styles["Sec2"]))
    block1.append(Paragraph(
        'To stabilize training in non-stationary wireless networks, Kang et al. [9] brought MAPPO [30] to aerial edge '
        'computing, outperforming independent learners (IPPO [31]). Wang et al. [14] and Tarekegn et al. [15] explored '
        'multi-agent bandwidth control and federated UAV trajectory learning, respectively, while meta-heuristic and bilevel '
        'schemes appeared in [22]–[24]. Separately, K-means++ [16] and silhouette validation [17] guided aerial path planning '
        'in Xu et al. [18], Tran et al. [19], and Kim and Park [20], though primarily for static sensor collection without '
        'persistent MEC compute queues. Guo et al. [21] paired interference-aware K-means with soft actor–critic, and '
        'Bao et al. [10] showed state-dependent discrete action masking sharply reduces invalid offloading choices.',
        styles["BodyFirst"]
    ))

    block1.append(Paragraph("C. Trust-, Security-, and Fault-Aware Offloading &amp; Research Gaps", styles["Sec2"]))
    block1.append(Paragraph(
        'Broadcast A2G links heighten exposure to unauthorized nodes and jamming. Secure DRL video offloading [25], '
        'blockchain-coordinated markets [26], and anti-eavesdropping control [27] strengthen secrecy, while R3ACWU [4], '
        'TOFU [5], and Byzantine-resilient scheduling [28] incorporate authentication and reputation. Comparing these '
        'studies in Table I exposes three primary research gaps addressed by our implementation:',
        styles["BodyFirst"]
    ))
    block1.append(Paragraph(
        '\u2022 <b>Gap 1 (Missing Trust-vs-Fault Decoupling):</b> Existing works rarely model time-bounded cryptographic '
        'certificates \u03c4<sub><i>m</i></sub>(<i>t</i>) independently from hardware availability \u03c6<sub><i>m</i></sub>(<i>t</i>), '
        'conflating credential revocation with physical failure.',
        styles["Bullet"]
    ))
    block1.append(Paragraph(
        '\u2022 <b>Gap 2 (Rigid Clustering vs. Adaptive Coverage):</b> Prior clustering-DRL hybrids either bind users rigidly to '
        'clusters [19], [21] or omit navigation targets, whereas decoupling navigation targets from radio admission boosts load balance.',
        styles["Bullet"]
    ))
    block1.append(Paragraph(
        '\u2022 <b>Gap 3 (Inconsistent Multi-Algorithm Evaluation):</b> Prior papers seldom benchmark MAPPO against matched '
        'off-policy critics (MADDPG [32], MATD3 [33], IDDPG), IPPO, and A3C inside an identical constrained simulator.',
        styles["Bullet"]
    ))

    story.append(two_col(block1))

    # ==========================================================================
    # WIDE TABLE I & FIGURE 1
    # ==========================================================================
    t1_headers = ["Reference Work", "Offload\n(TO)", "MARL", "Traj.\nCtrl", "Spatial\nClust.", "Action\nMask", "Trust /\nCert.", "Fault\nModel", "Lat.\nOpt.", "Eng.\nOpt."]
    t1_rows = [
        ["Yang et al. [1]", CHK_SYM, "–", "–", "–", "–", "–", "–", CHK_SYM, CHK_SYM],
        ["Seid et al. [2]", CHK_SYM, CHK_SYM, "–", "–", "–", "–", "–", CHK_SYM, CHK_SYM],
        ["Zhao et al. [6]", CHK_SYM, CHK_SYM, CHK_SYM, "–", "–", "–", "–", CHK_SYM, CHK_SYM],
        ["Li et al. [7]", CHK_SYM, CHK_SYM, CHK_SYM, "–", "–", "–", "–", CHK_SYM, CHK_SYM],
        ["Hao et al. [8]", CHK_SYM, CHK_SYM, CHK_SYM, "–", "–", "–", "–", CHK_SYM, CHK_SYM],
        ["Kang et al. [9] (MAPPO)", CHK_SYM, CHK_SYM, "–", "–", "–", "–", "–", CHK_SYM, CHK_SYM],
        ["Bao et al. [10]", CHK_SYM, CHK_SYM, CHK_SYM, "–", CHK_SYM, "–", "–", CHK_SYM, CHK_SYM],
        ["TOFU [5] / Guo [28]", CHK_SYM, "–", "–", "–", "–", CHK_SYM, "–", CHK_SYM, "–"],
        ["Xu [18] / Tran [19] / Kim [20]", "–", "–", CHK_SYM, CHK_SYM, "–", "–", "–", "–", "–"],
        ["Guo et al. [21]", CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, "–", "–", "–", "–", CHK_SYM],
        ["TF-MAPPO (Proposed)", CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM, CHK_SYM],
    ]
    story.append(build_ieee_table(
        "TABLE I<br/>STATE-OF-THE-ART COMPARISON ACROSS UAV-ASSISTED MEC AND TRUST/CLUSTERING DIMENSIONS",
        t1_headers, t1_rows, [130, 44, 42, 44, 46, 44, 44, 44, 42, 42], styles,
        note="TO: Task Offloading; Traj. Ctrl: 3D Mobility Control; Clust.: Pre-deployment K-Means++; Mask: Binary Action Masking; "
             "Trust/Cert.: Time-bounded Credential Eligibility; Fault Model: Independent Hardware Availability; A dash (–) denotes absent/non-principal."
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "system_architecture_clean.png"),
        "Fig. 1. Three-tier trust- and fault-aware multi-UAV MEC architecture. Pre-deployment spatial K-means++ clusters provide "
        "non-exclusive navigation targets, while rotary-wing UAVs coordinate over U2U links and accept A2G task offloads gated "
        f"by certificate trust \u03c4<sub><i>m</i></sub>(<i>t</i>), operational availability \u03c6<sub><i>m</i></sub>(<i>t</i>), "
        f"and binary action masking {SET_M}<sub><i>m</i></sub>(<i>t</i>).",
        styles, max_w=508.0, max_h=225.0
    ))

    # ==========================================================================
    # TWO-COLUMN BLOCK 2: SECTION III SYSTEM MODEL & PROBLEM FORMULATION
    # ==========================================================================
    block2 = []
    block2.append(Paragraph("III. SYSTEM MODEL AND PROBLEM FORMULATION", styles["Sec1"]))
    block2.append(Paragraph("A. Network &amp; Pre-Deployment Clustering Model", styles["Sec2"]))
    block2.append(Paragraph(
        f'As illustrated in Fig. 1, the deployment consists of <i>N</i> = 100 static ground IoT devices {SET_I} = {{1, ..., <i>N</i>}} '
        f'distributed across a 500 m circular region (70% clustered around regional hotspots, 30% uniform background) and a fleet '
        f'of <i>M</i> = 5 rotary-wing UAV servers {SET_U} = {{1, ..., <i>M</i>}} flying at stratified altitudes '
        f'<i>h</i><sub><i>m</i></sub> {IN_SYM} [85, 115] m with heterogeneous CPU budgets <i>F</i><sub><i>m</i></sub><sup>max</sup> '
        f'{IN_SYM} [1.2, 3.2] GHz. Device <i>i</i> occupies <b>p</b><sub><i>i</i></sub> = (<i>x</i><sub><i>i</i></sub>, '
        f'<i>y</i><sub><i>i</i></sub>, 0), and UAV <i>m</i> occupies <b>q</b><sub><i>m</i></sub>(<i>t</i>) = '
        '(<i>x</i><sub><i>m</i></sub>(<i>t</i>), <i>y</i><sub><i>m</i></sub>(<i>t</i>), <i>h</i><sub><i>m</i></sub>(<i>t</i>)) '
        'over discrete slots <i>t</i> = 1, ..., <i>T</i> of length \u0394<i>t</i> = 1.0 s (<i>T</i> = 500 slots/episode).',
        styles["BodyFirst"]
    ))
    block2.append(Paragraph(
        'Prior to takeoff, spatial K-means++ initialization with Lloyd updates partitions ground coordinates '
        f'<b>p</b><sub><i>i</i></sub><sup><i>xy</i></sup> into <i>C</i> disjoint regions {{{SET_I}<sub><i>c</i></sub>}}<sub><i>c</i>=1</sub><sup><i>C</i></sup>. '
        f'Across 20 random restarts per candidate <i>C</i> {IN_SYM} {SET_K} = {{2, 4, 6, 8, 12}}, [src/clustering.py] retains '
        'the partition minimizing total within-cluster squared distance:',
        styles["Body"]
    ))
    block2.append(make_equation("eq1_jclu", r"$J_{\mathrm{clu}}(C) = \sum_{c=1}^{C} \sum_{i \in \mathcal{I}_c} \|\mathbf{p}_i^{xy} - \mathbf{z}_c\|_2^2$", 1))
    block2.append(make_equation("eq2_zc", r"$\mathbf{z}_c = \frac{1}{|\mathcal{I}_c|} \sum_{i \in \mathcal{I}_c} \mathbf{p}_i^{xy}, \quad r_{\max}(C) = \max_{c \in \mathcal{C}} \max_{i \in \mathcal{I}_c} \|\mathbf{p}_i^{xy} - \mathbf{z}_c\|_2$", 2))
    block2.append(Paragraph(
        f'Given planning radius <i>R</i><sub>plan</sub> = 250 m, candidates meeting <i>r</i><sub>max</sub>(<i>C</i>) \u2264 '
        f'<i>R</i><sub>plan</sub> form {SET_K}<sub>plan</sub>, and geometrical choice <i>C</i><sub>geo</sub> maximizes mean '
        'silhouette coefficient <i>s</i><sub>mean</sub>(<i>C</i>):',
        styles["Body"]
    ))
    block2.append(make_equation("eq3_cgeo", r"$C_{\mathrm{geo}} = \arg\max_{C \in \mathcal{K}_{\mathrm{plan}}} \bar{s}(C)$", 3))
    block2.append(Paragraph(
        'Centroids {<b>z</b><sub><i>c</i></sub>} serve strictly as high-level navigation targets. Although '
        f'<i>x</i><sub><i>m</i>,<i>c</i></sub>(<i>t</i>) {IN_SYM} {{0, 1}} indicates UAV target selection, task '
        'offloads follow instantaneous wireless coverage rather than fixed cluster ownership.',
        styles["Body"]
    ))

    block2.append(Paragraph("B. Fly-Then-Hover A2G and U2U Communication Model", styles["Sec2"]))
    block2.append(Paragraph(
        'Each slot follows causal fly-then-hover timing ([src/channel_model.py], [src/env.py]): UAV <i>m</i> moves from '
        '<b>q</b><sub><i>m</i></sub>(<i>t</i>) to <b>q</b><sub><i>m</i></sub>(<i>t</i>+1) at cruise speed '
        '<i>V</i><sub><i>m</i></sub><sup>cr</sup> \u2264 <i>V</i><sub><i>m</i></sub><sup>max</sup> and hovers for '
        'the remainder of the slot to receive IoT uploads:',
        styles["BodyFirst"]
    ))
    block2.append(make_equation("eq4_flyhov", r"$\Delta t_m^{\mathrm{fly}}(t) = \frac{\|\mathbf{q}_m(t+1)-\mathbf{q}_m(t)\|_2}{V_m^{\mathrm{cr}}}, \quad \Delta t_m^{\mathrm{hov}}(t) = \Delta t - \Delta t_m^{\mathrm{fly}}(t)$", 4))
    block2.append(Paragraph(
        f'For A2G distance <i>d</i><sub><i>i</i>,<i>m</i></sub>(<i>t</i>) = {NORM_SYM}<b>p</b><sub><i>i</i></sub> \u2212 '
        f'<b>q</b><sub><i>m</i></sub><sup>hov</sup>(<i>t</i>){NORM_SYM}<sub>2</sub> and elevation angle '
        '\u03b8<sub><i>i</i>,<i>m</i></sub>(<i>t</i>) = (180/\u03c0) sin<sup>\u22121</sup>(<i>h</i><sub><i>m</i></sub>(<i>t</i>+1)/<i>d</i><sub><i>i</i>,<i>m</i></sub>(<i>t</i>)), '
        'probabilistic LoS probability (<i>a</i> = 9.6177, <i>b</i> = 0.1581 at <i>f</i><sub><i>c</i></sub> = 2 GHz) '
        'and average path loss yield effective channel power gain <i>g</i><sub><i>i</i>,<i>m</i></sub>(<i>t</i>) = 10<sup>\u2212<i>L</i>/10</sup>:',
        styles["Body"]
    ))
    block2.append(make_equation("eq5_plos", r"$P_{i,m}^{\mathrm{L}}(t) = \frac{1}{1 + a\exp[-b(\theta_{i,m}(t)-a)]}$", 5))
    block2.append(make_equation("eq6_ploss", r"$L_{i,m}(t) = 20\log_{10}\!\left(\frac{4\pi f_c d_{i,m}(t)}{c_0}\right) + P_{i,m}^{\mathrm{L}}(t)\eta_L + [1-P_{i,m}^{\mathrm{L}}(t)]\eta_N$", 6))
    block2.append(Paragraph(
        'Each UAV supports at most <i>K</i><sub><i>m</i></sub><sup>comm</sup> = 8 concurrent IoT uploads, dividing total '
        'bandwidth <i>B</i><sub><i>m</i></sub><sup>tot</sup> (default 10 MHz) equally among active links '
        f'<i>u</i><sub><i>i</i>,<i>m</i></sub>(<i>t</i>) {IN_SYM} {{0, 1}}. Under IoT TX power <i>P</i><sub><i>i</i></sub> = 20 dBm '
        'and noise PSD <i>N</i><sub>0</sub> = \u2212130 dBm/Hz, the uplink Shannon rate is:',
        styles["Body"]
    ))
    block2.append(make_equation("eq7_rate", r"$B_{i,m}(t) = \frac{u_{i,m}(t)B_m^{\mathrm{tot}}}{\max\{1,\sum_k u_{k,m}(t)\}}, \quad R_{i,m}(t) = B_{i,m}(t)\log_2\!\left(1 + \frac{P_i g_{i,m}(t)}{N_0 B_{i,m}(t)}\right)$", 7))
    block2.append(Paragraph(
        'Radio coverage indicator \u03c7<sub><i>i</i>,<i>m</i></sub>(<i>t</i>) requires distance \u2264 <i>R</i><sub><i>m</i></sub><sup>srv</sup> = 280 m, '
        'positive hover duration, and probe rate \u2265 <i>R</i><sub>min</sub> = 10 kbps. Inter-UAV coordination packets '
        '(10<sup>5</sup> bits) travel over dedicated 5 MHz U2U links at 24 dBm purely for state awareness.',
        styles["Body"]
    ))

    block2.append(Paragraph("C. Task Requests, Persistent Queues, and Latency Metrics", styles["Sec2"]))
    block2.append(Paragraph(
        'Under generation probability \u03bb<sub><i>a</i></sub> = 0.35, arriving tasks '
        '\u03a9<sub><i>j</i></sub> = {<i>D</i><sub><i>j</i></sub>, <i>C</i><sub><i>j</i></sub>, \u03b4<sub><i>j</i></sub>} carry input data '
        f'<i>D</i><sub><i>j</i></sub> {IN_SYM} [0.4, 1.8] Mbits, required cycles <i>W</i><sub><i>j</i></sub> {IN_SYM} [0.10, 0.45] Gcycles, '
        f'and deadlines \u03b4<sub><i>j</i></sub> {IN_SYM} [0.8, 2.2] s. Uploaded tasks enter UAV <i>m</i>\'s persistent '
        'CPU queue <i>J</i><sub><i>m</i></sub><sup>cpu</sup>(<i>t</i>), processing \u03bd<sub><i>j</i>,<i>m</i></sub>(<i>t</i>) = '
        'min{<i>w</i><sub><i>j</i></sub><sup>rem</sup>, <i>f</i><sub><i>j</i>,<i>m</i></sub>\u0394<i>t</i>} cycles per slot:',
        styles["BodyFirst"]
    ))
    block2.append(make_equation("eq8_queue", r"$Q_m(t+1) = Q_m(t) - \sum_{j\in J_m^{\mathrm{cpu}}(t)} \nu_{j,m}(t) + \sum_{j\in J_m^{\mathrm{up,done}}(t)} W_j - \sum_{j\in J_m^{\mathrm{exp}}(t)} w_j^{\mathrm{rem}}(t+1^-)$", 8))
    block2.append(Paragraph(
        'Completed-task latency <i>T</i><sup>avg</sup> measures realized completion time across finished jobs, whereas '
        'generation-normalized service latency <i>T</i><sup>svc</sup> penalizes uncompleted requests by '
        '<i>T</i><sub>miss</sub> = 1.0 s beyond their deadlines:',
        styles["Body"]
    ))
    block2.append(make_equation("eq9_lat", r"$\eta^{\mathrm{task}} = \frac{N_{\mathrm{ddl}}}{N_{\mathrm{gen}}}, \quad T^{\mathrm{avg}} = \frac{1}{N_{\mathrm{comp}}}\sum_{j\in\mathcal{J}^{\mathrm{comp}}} T_j^{\mathrm{tot}}$", 9))
    block2.append(make_equation("eq10_tsvc", r"$T^{\mathrm{svc}} = \frac{1}{N_{\mathrm{gen}}}\left[\sum_{j\in\mathcal{J}^{\mathrm{comp}}} T_j^{\mathrm{tot}} + \sum_{j\in\mathcal{J}^{\mathrm{gen}}\setminus\mathcal{J}^{\mathrm{comp}}} (\delta_j + T_{\mathrm{miss}})\right]$", 10))

    block2.append(Paragraph("D. Rotary-Wing Propulsion, Compute, and U2U Energy Model", styles["Sec2"]))
    block2.append(Paragraph(
        'Adopting rotary-wing UAV propulsion physics [29] (<i>P</i><sub>0</sub> = 79.86 W, <i>P</i><sub><i>i</i></sub> = 88.63 W, '
        'tip speed 120 m/s, rotor induced velocity 4.03 m/s, drag ratio 0.6, air density 1.225 kg/m<sup>3</sup>), total fleet '
        'energy aggregates propulsion, CMOS compute switching (\u03ba<sub><i>m</i></sub> = 10<sup>\u221227</sup>) with RX coupling, '
        'and U2U coordination energy:',
        styles["BodyFirst"]
    ))
    block2.append(make_equation("eq11_eng", r"$E_m^{\mathrm{prop}}(t) = P_m^{\mathrm{fly}}(V_m^{\mathrm{cr}})\Delta t_m^{\mathrm{fly}}(t) + P_m^{\mathrm{hov}}\Delta t_m^{\mathrm{hov}}(t)$", 11))
    block2.append(make_equation("eq12_etot", r"$E_{\mathrm{UAV}}^{\mathrm{tot}} = \sum_{m=1}^{M}\sum_{t=1}^{T}\left(E_m^{\mathrm{prop}}(t) + \kappa_m\sum_{j} f_{j,m}^3(t)\vartheta_{j,m}(t) + E_m^{\mathrm{u2u}}(t)\right)$", 12))

    block2.append(Paragraph("E. Decoupled Cryptographic Trust &amp; Operational Fault Model", styles["Sec2"]))
    block2.append(Paragraph(
        'A central trust authority issues signed 400-slot credentials <i>C</i><sub><i>m</i></sub>. At slot start '
        '<i>s</i><sub><i>t</i></sub>, certificate validity \u03c4<sub><i>m</i></sub>(<i>t</i>) and independent operational '
        'availability \u03c6<sub><i>m</i></sub>(<i>t</i>) (fault probability 0.008/slot) determine new-offload eligibility:',
        styles["BodyFirst"]
    ))
    block2.append(make_equation("eq13_elig", r"$e_m(t) = \tau_m(t)\,\phi_m(t) \in \{0, 1\}$", 13))
    block2.append(Paragraph(
        'When <i>e</i><sub><i>m</i></sub>(<i>t</i>) = 0, new offloads are barred; however, certificate expiry alone '
        '(\u03c4<sub><i>m</i></sub> = 0, \u03c6<sub><i>m</i></sub> = 1) permits ongoing resident CPU execution, whereas an '
        'operational fault (\u03c6<sub><i>m</i></sub> = 0) halts compute until recovery while neighbor UAVs absorb arriving tasks.',
        styles["Body"]
    ))

    block2.append(Paragraph("F. Joint Optimization Problem Formulation (P1)", styles["Sec2"]))
    block2.append(Paragraph(
        'Over decisions \u03a8 = {<i>X</i>, <i>Y</i>, <i>U</i>, <i>F</i>, <i>Z</i>}, Problem P1 minimizes weighted '
        'energy, service latency, and missed-deadline penalties (\u03c9<sub><i>E</i></sub> = 0.4, \u03c9<sub><i>T</i></sub> = 0.4, '
        '\u03c9<sub><i>D</i></sub> = 0.2, <i>E</i><sub>ref</sub> = 600 kJ, <i>T</i><sub>ref</sub> = 1.0 s):',
        styles["BodyFirst"]
    ))
    block2.append(make_equation("eq14_p1", r"$(\mathbf{P1}):\ \min_{\Psi}\ J_{\mathrm{P1}} = \mathbb{E}\!\left[\omega_E\frac{E_{\mathrm{UAV}}^{\mathrm{tot}}}{E_{\mathrm{ref}}} + \omega_T\frac{T^{\mathrm{svc}}}{T_{\mathrm{ref}}} + \omega_D(1 - \eta^{\mathrm{task}})\right]$", 14))
    block2.append(Paragraph(
        'subject to non-exclusive targeting (C1), unique task admission &amp; link continuation (C2–C4), per-UAV link limit '
        '\u2211<sub><i>i</i></sub> <i>u</i><sub><i>i</i>,<i>m</i></sub> \u2264 <i>K</i><sub><i>m</i></sub><sup>comm</sup> (C5), '
        'coverage &amp; eligibility <i>u</i><sub><i>i</i>,<i>m</i></sub> \u2264 \u03c7<sub><i>i</i>,<i>m</i></sub><i>e</i><sub><i>m</i></sub> (C6–C7), '
        'equal BW &amp; minimum rate <i>R</i><sub>min</sub> (C8–C9), CPU capacity (C10–C11), battery reserve \u2265 500 J (C12), '
        'fly-then-hover timing &amp; cruise cap (C13–C14), 3D airspace bounds (C15), continuous collision separation '
        '\u2265 10 m (C16), and binary constraints on <i>X</i>, <i>Y</i>, <i>U</i> (C17).',
        styles["Body"]
    ))

    story.append(two_col(block2))

    c_rows = [
        ["C1", "At most 1 non-exclusive target cluster per eligible UAV (\u2211<sub><i>c</i></sub> <i>x</i><sub><i>m</i>,<i>c</i></sub> \u2264 <i>e</i><sub><i>m</i></sub>).",
         "C10–C11", "Onboard CPU frequency bounds: 0 \u2264 \u2211 <i>f</i><sub><i>j</i>,<i>m</i></sub> \u2264 <i>F</i><sub><i>m</i></sub><sup>max</sup>\u03c6<sub><i>m</i></sub>(<i>t</i>)."],
        ["C2–C4", "Unique device task admission and existing partial-upload continuation.",
         "C12", "Remaining battery energy reserve check: <i>E</i><sub><i>m</i></sub>(<i>t</i>+1) \u2265 500 J."],
        ["C5–C6", "Concurrent link limit \u2211<sub><i>i</i></sub> <i>u</i><sub><i>i</i>,<i>m</i></sub> \u2264 <i>K</i><sub><i>m</i></sub><sup>comm</sup>=8 and single UAV/device.",
         "C13–C14", "Fly-then-hover timing \u0394<i>t</i><sup>fly</sup>+\u0394<i>t</i><sup>hov</sup>=\u0394<i>t</i> and cruise velocity cap."],
        ["C7", "Coverage &amp; trust/fault eligibility gate: <i>u</i><sub><i>i</i>,<i>m</i></sub> \u2264 \u03c7<sub><i>i</i>,<i>m</i></sub>(<i>t</i>)<i>e</i><sub><i>m</i></sub>(<i>t</i>).",
         "C15–C16", "3D airspace bounds <b>q</b><sub><i>m</i></sub> \u2208 <b><i>Q</i></b><sub><i>m</i></sub> and collision separation <i>d</i><sub><i>m</i>,<i>n</i></sub><sup>path</sup> \u2265 10 m."],
        ["C8–C9", "Equal active-link bandwidth split and minimum probe rate <i>R</i><sub>min</sub> = 10 kbps.",
         "C17", "Binary integer constraints on <i>x</i><sub><i>m</i>,<i>c</i></sub>, <i>y</i><sub><i>i</i>,<i>m</i></sub>, and <i>u</i><sub><i>i</i>,<i>m</i></sub> \u2208 {0, 1}."],
    ]
    # Replace bare \u2208 with IN_SYM for crisp DVSerif rendering
    c_rows_clean = []
    for row in c_rows:
        c_rows_clean.append([cell.replace("\u2208", IN_SYM) for cell in row])
    story.append(build_ieee_table(
        "TABLE I-B<br/>PHYSICAL, RADIO, COMPUTE, TRUST, AND FLIGHT-SAFETY CONSTRAINTS OF PROBLEM P1 (C1–C17)",
        ["ID", "Radio, Offloading &amp; Navigation Constraints", "ID", "Compute, Energy &amp; Trajectory Safety Constraints"],
        c_rows_clean, [38, 223, 44, 217], styles, left_col0=True
    ))

    # ==========================================================================
    # WIDE FIGURE 2: TWO-STAGE CTDE WORKFLOW
    # ==========================================================================
    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ctde_workflow.png"),
        "Fig. 2. Causal two-stage CTDE execution and training workflow of the proposed TF-MAPPO controller. Stage 1 computes "
        "navigation, motion, and onboard CPU actions from pre-flight observations <i>o<sub>m</sub></i><sup>pre</sup>(<i>t</i>), "
        "followed by safety projection and post-flight discovery (<i>o<sub>m</sub></i><sup>hov</sup>(<i>t</i>)) into trust-, "
        "fault-, and link-capacity-masked admission and sequential uplink scheduling during Stage 2.",
        styles, max_w=510.0, max_h=215.0
    ))

    # ==========================================================================
    # TWO-COLUMN BLOCK 3: SECTION IV METHODOLOGY + ALGORITHMS 1 & 2
    # ==========================================================================
    block3 = []
    block3.append(Paragraph("IV. PROPOSED METHODOLOGY AND BASELINES", styles["Sec1"]))
    block3.append(Paragraph("A. Pre-Deployment Spatial Clustering (Algorithm 1)", styles["Sec2"]))
    block3.append(Paragraph(
        f'Algorithm 1 performs 20 K-means++ restarts per candidate <i>C</i> {IN_SYM} {SET_K} = {{2, 4, 6, 8, 12}}, records '
        'inertia <i>J</i><sub>clu</sub>(<i>C</i>), silhouette <i>s</i><sub>mean</sub>(<i>C</i>), and radius '
        '<i>r</i><sub>max</sub>(<i>C</i>), selecting <i>C</i><sub>geo</sub> = 6 as the partition satisfying '
        '<i>R</i><sub>plan</sub> = 250 m with top silhouette quality.',
        styles["BodyFirst"]
    ))
    block3.append(make_algo_box(
        "Algorithm 1: Pre-Deployment Spatial K-Means++ Selection",
        [f"<b>Input:</b> IoT coords {{<b>p</b><sub><i>i</i></sub><sup><i>xy</i></sup>}}, {SET_K}={{2,4,6,8,12}}, <i>R</i><sub>plan</sub>=250 m, <i>R</i><sub>init</sub>=20"],
        [
            f"<b>foreach</b> <i>C</i> {IN_SYM} {SET_K} <b>do</b>",
            "&nbsp;&nbsp;Run <i>R</i><sub>init</sub>=20 K-means++ restarts + Lloyd convergence.",
            "&nbsp;&nbsp;Retain minimum-inertia partition <i>J</i><sub>clu</sub>(<i>C</i>) and centroids {<b>z</b><sub><i>c</i></sub>}.",
            "&nbsp;&nbsp;Compute silhouette <i>s</i><sub>mean</sub>(<i>C</i>) and radius <i>r</i><sub>max</sub>(<i>C</i>) by (2).",
            f"Form eligible set {SET_K}<sub>plan</sub> = {{<i>C</i> : <i>r</i><sub>max</sub>(<i>C</i>) \u2264 <i>R</i><sub>plan</sub>}}.",
            f"Select <i>C</i><sub>geo</sub> = arg max<sub><i>C</i> {IN_SYM} {SET_K}plan</sub> <i>s</i><sub>mean</sub>(<i>C</i>) (fallback: min <i>r</i><sub>max</sub>).",
            "<b>Output:</b> Fixed centroids {<b>z</b><sub><i>c</i></sub>} and <i>C</i><sub>geo</sub>."
        ],
        styles
    ))

    block3.append(Paragraph("B. Two-Stage Cooperative MDP &amp; Policy Factorization", styles["Sec2"]))
    block3.append(Paragraph(
        'As shown in Fig. 2, each interval splits into pre-flight and hovering decision stages. In Stage 1, UAV <i>m</i> '
        'observes <i>o</i><sub><i>m</i></sub><sup>pre</sup>(<i>t</i>) encoding normalized UAV ID <i>m</i>/max(<i>M</i>\u22121, 1), '
        '3D coordinates, battery level, persistent queue backlog <i>Q</i><sub><i>m</i></sub>(<i>t</i>), certificate state '
        '\u03c4<sub><i>m</i></sub>(<i>t</i>), fault status \u03c6<sub><i>m</i></sub>(<i>t</i>), reachable task '
        'urgency features, and centroids {<b>z</b><sub><i>c</i></sub>}. The shared 256-unit actor outputs target selection '
        '<i>a</i><sub><i>m</i></sub><sup>clu</sup>(<i>t</i>), normalized velocity control '
        f'<b>d</b><sub><i>m</i></sub>(<i>t</i>) {IN_SYM} [\u22121, 1]<sup>3</sup>, and CPU scaling '
        '\u03c1<sub><i>m</i></sub>(<i>t</i>). Cluster guidance shifts movement vector <b>h</b><sub><i>m</i></sub>(<i>t</i>) with '
        '\u03b2<sub>tar</sub> = 0.35 and target index (<i>m</i> + round(<i>a</i><sub>3</sub>\u00b7<i>C</i>/2)) mod <i>C</i>:',
        styles["BodyFirst"]
    ))
    block3.append(make_equation("eq15_guide", r"$\mathbf{h}_m(t) = \mathbf{d}_m(t) + \beta_{\mathrm{tar}}\mathbf{1}[c_m>0]\frac{\mathbf{g}_{m,c_m}(t)}{\max\{\varepsilon_g, \|\mathbf{g}_{m,c_m}(t)\|_2\}}$", 15, fontsize=10.4))
    block3.append(Paragraph(
        'A continuous-path safety shield enforces airspace bounds, battery reserve (\u2265500 J), cruise velocity, and safe '
        'separation (\u226510 m). In Stage 2, hovering observation <i>o</i><sub><i>m</i></sub><sup>hov</sup>(<i>t</i>) '
        'feeds admission and sequential uplink heads, factorizing the actor policy as:',
        styles["Body"]
    ))
    block3.append(make_equation("eq16_fact", r"$\pi_{\theta_m}(a_m|o_m^{\mathrm{pre}},o_m^{\mathrm{hov}}) = \pi_{\theta_m}^{\mathrm{clu}}\pi_{\theta_m}^{\mathrm{cpu}}\pi_{\theta_m}^{\mathrm{mov}}\pi_{\theta_m}^{\mathrm{adm}}\pi_{\theta_m}^{\mathrm{link}}$", 16, fontsize=10.5))

    block3.append(Paragraph("C. Binary Action Masking &amp; Exact Log-Probability Correction", styles["Sec2"]))
    block3.append(Paragraph(
        f'State-dependent binary feasibility masks {SET_M}<sub><i>m</i></sub>(<i>t</i>) {IN_SYM} {{0, 1}}<sup>|<i>a</i>|</sup> '
        'constructed in [src/trust_fault_manager.py] inspect joint service eligibility <i>e</i><sub><i>m</i></sub>(<i>t</i>) = '
        '\u03c4<sub><i>m</i></sub>(<i>t</i>)\u03c6<sub><i>m</i></sub>(<i>t</i>), battery reserve, wireless '
        'reachability \u03c7<sub><i>i</i>,<i>m</i></sub>(<i>t</i>), minimum rate <i>R</i><sub>min</sub>, and open radio slots '
        '<i>K</i><sub><i>m</i></sub><sup>comm</sup>. During development, we diagnosed and eliminated a severe numerical flaw '
        'in naive continuous masking: shifting Gaussian actor means by \u221210<sup>6</sup>\u00b7(1\u2212<i>M</i>) corrupts '
        'Normal(\u03bc, \u03c3) log probabilities to \u2248\u221210<sup>11</sup>, triggering immediate NaN divergence. '
        '[src/actor.py] clamps tanh-squashed pre-actions to [\u22120.9999, 0.9999] before inverse-tanh Jacobian calculation '
        'and zeroes masked dimensions strictly inside the log-probability and entropy sums:',
        styles["BodyFirst"]
    ))
    block3.append(make_equation("eq17_logp", r"$\log\tilde{\pi}_\theta = \sum_{d} \mathcal{M}_{m,d}(t)\!\left[\log\mathcal{N}(u_{m,d};\mu,\sigma) - \log(1-\tanh^2 u_{m,d})\right]$", 17, fontsize=10.2))
    block3.append(Paragraph(
        'Additionally, to safeguard advantage normalization during size-1 mini-batches (when 1000-step rollouts for <i>M</i>=4 '
        'divide across 3 mini-batches), [src/mappo_agent.py] skips size-1 mini-batches and uses <code>unbiased=False</code> std.',
        styles["Body"]
    ))

    block3.append(Paragraph("D. Shared Reward, GAE &amp; Clipped MAPPO Training (Algorithm 2)", styles["Sec2"]))
    block3.append(Paragraph(
        'To align discounted training (\u03b3 = 0.99, \u03bb<sub>GAE</sub> = 0.95) with undiscounted Problem P1, fleet reward '
        'combines incremental energy, incremental service-latency cost \u0394<i>T</i><sub>svc</sub>(<i>t</i>), and deadline failure rate '
        '\u0394\u03b5(<i>t</i>):',
        styles["BodyFirst"]
    ))
    block3.append(make_equation("eq18_rew", r"$r(t) = -\omega_E\frac{E_{\mathrm{UAV}}(t)}{E_{\mathrm{ref}}} - \omega_T\frac{\Delta\hat{T}^{\mathrm{svc}}(t)}{T_{\mathrm{ref}}} - \omega_D\Delta\hat{\epsilon}(t)$", 18, fontsize=10.4))
    block3.append(Paragraph(
        'Centralized critic <i>V</i><sub>\u03c6</sub>(<i>s</i>(<i>t</i>)) (512-unit MLP) processes the global state exclusively '
        'during training to compute GAE advantages <i>A</i><sub><i>t</i></sub> (\u03b5 = 0.2, entropy 0.002, Adam lr = 5\u00d710<sup>\u22124</sup>):',
        styles["Body"]
    ))
    block3.append(make_equation("eq19_ppo", r"$L^{\mathrm{CLIP}}(\theta) = \mathbb{E}_{m,t}\!\left[\min\left(\varrho_{m,t}(\theta)\hat{A}_t,\ \mathrm{clip}(\varrho_{m,t}(\theta),1-\epsilon,1+\epsilon)\hat{A}_t\right)\right]$", 19, fontsize=10.2))
    block3.append(make_algo_box(
        "Algorithm 2: Trust- and Fault-Aware Action-Masked MAPPO",
        ["<b>Input:</b> Clusters {<b>z</b><sub><i>c</i></sub>}, P1 constraints, multi-seed streams"],
        [
            "Initialize shared actor \u03b8, centralized critic \u03c6, rollout buffer.",
            "<b>for</b> episode = 1, 2, ... <b>do</b>",
            "&nbsp;&nbsp;Reset UAV positions, queues <i>Q</i><sub><i>m</i></sub>, certificates \u03c4<sub><i>m</i></sub>, faults \u03c6<sub><i>m</i></sub>.",
            "&nbsp;&nbsp;<b>for</b> <i>t</i> = 1, ..., <i>T</i> <b>do</b>",
            "&nbsp;&nbsp;&nbsp;&nbsp;Observe <i>o</i><sub><i>m</i></sub><sup>pre</sup>(<i>t</i>); sample target <i>c</i><sub><i>m</i></sub>, move <b>d</b><sub><i>m</i></sub>, CPU \u03c1<sub><i>m</i></sub>.",
            "&nbsp;&nbsp;&nbsp;&nbsp;Apply safety shield (<i>d</i><sup>safe</sup>, reserve, speed); move to <b>q</b><sub><i>m</i></sub>(<i>t</i>+1).",
            f"&nbsp;&nbsp;&nbsp;&nbsp;Build mask {SET_M}<sub><i>m</i></sub>(<i>t</i>) from <i>e</i><sub><i>m</i></sub>=\u03c4<sub><i>m</i></sub>\u03c6<sub><i>m</i></sub>, \u03c7<sub><i>i</i>,<i>m</i></sub>, <i>K</i><sup>comm</sup>.",
            "&nbsp;&nbsp;&nbsp;&nbsp;Sample admission &amp; links with masked log-prob (17); run EDF.",
            "&nbsp;&nbsp;&nbsp;&nbsp;Update CPU queues (8), energy (12), and step reward (18).",
            "&nbsp;&nbsp;Every 250 steps, compute GAE and update \u03b8, \u03c6 via (19).",
            '<b>Output:</b> Validation checkpoint <code>best_model.pt</code>.'
        ],
        styles
    ))

    block3.append(Paragraph("E. Matched Comparison Methods Implemented", styles["Sec2"]))
    block3.append(Paragraph(
        'Every baseline executes through [src/agent_factory.py] under identical physics, safety shields, and budgets:',
        styles["BodyFirst"]
    ))
    block3.append(Paragraph(
        '\u2022 <b>Standard MAPPO:</b> Identical CTDE MAPPO [9], [30] and safety shield, with policy-level masks off '
        '(<code>use_action_mask=False</code>).',
        styles["Bullet"]
    ))
    block3.append(Paragraph(
        '\u2022 <b>IPPO ([src/baselines/ippo_agent.py]):</b> Independent PPO [31] retaining matched action masks with '
        'per-agent local value networks.',
        styles["Bullet"]
    ))
    block3.append(Paragraph(
        '\u2022 <b>MADDPG &amp; MATD3 ([maddpg_agent.py], [matd3_agent.py]):</b> Off-policy continuous actor-critics '
        '[32], [33] upgraded with active replay-buffer storage (<code>push_transition()</code>, batch 128, 4 updates/step).',
        styles["Bullet"]
    ))
    block3.append(Paragraph(
        '\u2022 <b>A3C &amp; IDDPG ([a3c_agent.py], [iddpg_agent.py]):</b> Multi-agent Advantage Actor-Critic and '
        'Independent DDPG with local Q-critics.',
        styles["Bullet"]
    ))
    block3.append(Paragraph(
        '\u2022 <b>Mobile Greedy-EDF &amp; Random Feasible ([greedy_agent.py], [random_agent.py]):</b> Non-learning '
        'heuristics scheduling earliest-deadline reachable requests or uniform feasible sampling.',
        styles["Bullet"]
    ))

    block3.append(Paragraph("F. Computational Complexity", styles["Sec2"]))
    block3.append(Paragraph(
        f'Pre-deployment K-means++ costs <i>O</i>(<i>R</i><sub>init</sub> \u2211<sub><i>C</i>{IN_SYM}{SET_K}</sub> '
        f'<i>I</i><sub><i>C</i></sub> <i>N C</i> + |{SET_K}|<i>N</i><sup>2</sup>) offline. Per interval <i>t</i>, link probing '
        'and masking require <i>O</i>(<i>MN</i>), pairwise collision checks cost <i>O</i>(<i>M</i><sup>2</sup>), and shared '
        'actor inference requires <i>O</i>(<i>M D</i><sub>\u03c0</sub>). During decentralized execution, centralized critic '
        'overhead vanishes, achieving 0.510 ms/step mean CPU inference.',
        styles["BodyFirst"]
    ))

    block3.append(Paragraph("G. Software Architecture &amp; Numerical Stability Engineering", styles["Sec2"]))
    block3.append(Paragraph(
        'The framework is modularized cleanly across source modules in the project repository. Crucially, building an '
        'end-to-end verifiable multi-agent benchmark required resolving five subtle numerical and systems bugs: '
        '(1) Populating off-policy replay buffers via <code>push_transition()</code> inside training loops so MADDPG, '
        'MATD3, and IDDPG train genuinely rather than sampling untrained weights; '
        '(2) Eliminating \u221210<sup>6</sup> mean-shifting inside Gaussian actors so masked log-probabilities remain finite; '
        '(3) Using <code>mp.get_context("spawn")</code> worker pools to avoid Linux fork()/OpenMP deadlocks after PyTorch '
        'initialization; '
        '(4) Skipping size-1 PPO mini-batches paired with population standard deviation (<code>unbiased=False</code>) to prevent '
        'NaN advantages when <i>M</i>=4; and '
        '(5) Enforcing deterministic evaluation modes across all parametric policies during held-out validation.',
        styles["BodyFirst"]
    ))

    story.append(two_col(block3))

    mod_rows = [
        ['<code>config.py</code>', 'Central physical constants, A2G/U2U propagation parameters, P1 weights, and PPO hyperparameters.'],
        ['<code>src/clustering.py</code>', 'Pre-deployment K-means++ clustering (20 restarts), inertia/silhouette metrics, and <i>C</i><sub>geo</sub> selector.'],
        ['<code>src/channel_model.py</code>', '3GPP elevation-angle LoS probability, path loss, Shannon uplink rates, and U2U link rates.'],
        ['<code>src/trust_fault_manager.py</code>', 'Decoupled certificate validity \u03c4<sub><i>m</i></sub>(<i>t</i>), fault monitor \u03c6<sub><i>m</i></sub>(<i>t</i>), and binary action masks.'],
        ['<code>src/env.py</code> &amp; <code>src/metrics.py</code>', 'Two-stage fly-then-hover MEC simulator, EDF queues, propulsion physics, and P1/latency/energy trackers.'],
        ['<code>src/actor.py</code> &amp; <code>mappo_agent.py</code>', '256-d shared Gaussian actor with binary masked log-prob, 512-d centralized critic, and clipped GAE updates.'],
        ['<code>src/baselines/*.py</code>', 'Matched implementations of Standard MAPPO, IPPO, MADDPG, MATD3, A3C, IDDPG, Mobile Greedy-EDF, Random Feasible.'],
        ['<code>run_all_experiments.py</code> &amp; <code>plot_all_results.py</code>', 'Spawn-isolated 5-phase multi-seed experiment runner, 100-episode validator, and automated plotting pipeline.'],
    ]
    story.append(build_ieee_table(
        "TABLE II-A<br/>MODULAR SOFTWARE ARCHITECTURE MAPPING MATH MODULES TO REPOSITORY CODE",
        ["Repository File / Module", "Implemented Functionality &amp; Responsibility"],
        mod_rows, [172, 350], styles
    ))

    # ==========================================================================
    # SECTION V: EXPERIMENTAL SETUP, WIDE TABLES II & III + FIG 3
    # ==========================================================================
    block4 = []
    block4.append(Paragraph("V. EXPERIMENTAL SETUP, RESULTS, AND SOTA COMPARISON", styles["Sec1"]))
    block4.append(Paragraph("A. Simulation Setup &amp; Reproducibility Manifest", styles["Sec2"]))
    block4.append(Paragraph(
        'All experiments execute against versioned parameters in [config.py] (Table II) via process-isolated multiprocessing '
        '(<code>mp.get_context("spawn")</code> avoiding Linux fork/OpenMP deadlocks). Multi-seed benchmarks average across '
        'seeds 42, 43, and 44 at 10,000 steps/seed (8,000 steps/seed for cluster sweeps, ablations, and TA scalability runs), '
        'followed by a 100-episode (50,000 continuous slots) held-out validation in [run_100_episodes.py].',
        styles["BodyFirst"]
    ))
    block4.append(Paragraph("B. Pre-Deployment Spatial Clustering (Section V-C)", styles["Sec2"]))
    block4.append(Paragraph(
        f'Table III reports Algorithm 1 over {SET_K} = {{2, 4, 6, 8, 12}}. Although <i>C</i> = 4 maximizes raw silhouette '
        '(0.470), its maximum cluster radius (283.1 m) exceeds the planning radius <i>R</i><sub>plan</sub> = 250 m. '
        'Algorithm 1 therefore selects <i>C</i><sub>geo</sub> = 6 (<i>r</i><sub>max</sub> = 231.8 m, silhouette 0.423).',
        styles["BodyFirst"]
    ))
    story.append(two_col(block4))

    t2_headers = ["Parameter", "Configured Value", "Parameter", "Configured Value"]
    t2_rows = [
        ["Monitoring Area Radius", "500 m (2D/3D airspace)", "IoT Devices (<i>N</i>)", "100 static (70% clustered)"],
        ["UAV Fleet Size (<i>M</i>)", "5 rotary-wing servers", "Slot Duration \u0394<i>t</i>", "1.0 s (<i>T</i> = 500 slots/ep.)"],
        ["UAV Altitudes", "85, 95, 100, 105, 110 m", "UAV CPU <i>F</i><sub><i>m</i></sub><sup>max</sup>", "1.2, 1.8, 2.0, 2.5, 3.0 GHz"],
        ["Uplink BW <i>B</i><sub><i>m</i></sub><sup>tot</sup>", "8–15 MHz (default 10 MHz)", "IoT TX Power <i>P</i><sub><i>i</i></sub>", "20 dBm (100 mW)"],
        ["Max Service Radius", "280 m (A2G LoS/NLoS)", "Concurrent Links <i>K</i><sub><i>m</i></sub><sup>comm</sup>", "8 simultaneous / UAV"],
        ["Task Input Size <i>D</i><sub><i>j</i></sub>", "0.4–1.8 Mbits (avg 1.1 Mb)", "Workload Cycles <i>W</i><sub><i>j</i></sub>", "0.10–0.45 Gcycles"],
        ["Task Deadline \u03b4<sub><i>j</i></sub>", "0.8–2.2 seconds", "Arrival Probability \u03bb<sub><i>a</i></sub>", "0.35 tasks / slot"],
        ["Cert Duration / Fault Prob", "400 slots / 0.008 per slot", "Objective Weights (\u03c9<sub><i>E</i></sub>,\u03c9<sub><i>T</i></sub>,\u03c9<sub><i>D</i></sub>)", "(0.4, 0.4, 0.2), <i>E</i><sub>ref</sub>=600 kJ"],
        ["MAPPO Actor / Critic LR", "5\u00d710<sup>\u22124</sup> / 5\u00d710<sup>\u22124</sup>", "GAE (\u03b3, \u03bb) &amp; Clipping", "\u03b3=0.99, \u03bb=0.95, \u03b5=0.2"],
    ]
    story.append(build_ieee_table(
        "TABLE II<br/>SIMULATION ENVIRONMENT &amp; TRAINING HYPERPARAMETERS ([config.py])",
        t2_headers, t2_rows, [120, 141, 120, 141], styles, left_col0=True
    ))

    t3_rows = []
    for c in clus["candidates"]:
        t3_rows.append([
            f'{"* " if c["C"]==clus["C_geo"] else ""}C = {c["C"]}',
            f'{c["inertia"]:,.1f}',
            f'{c["silhouette"]:.3f}',
            f'{c["r_max"]:.1f} m',
            "Yes (\u2264 250 m)" if c["meets_r_plan"] else "No (> 250 m)"
        ])
    story.append(build_ieee_table(
        "TABLE III<br/>PRE-DEPLOYMENT K-MEANS++ CLUSTERING DIAGNOSTICS (20 RESTARTS PER CANDIDATE, R<sub>plan</sub> = 250 m)",
        ["Cluster Count", "Inertia J<sub>clu</sub>(C) (m<sup>2</sup>)", "Mean Silhouette s<sub>mean</sub>(C)", "Max Radius r<sub>max</sub>(C)", "Planning Radius Feasible?"],
        t3_rows, [85, 118, 108, 100, 111], styles,
        note="* Selected geometric cluster count C<sub>geo</sub> = 6 (smallest candidate C meeting r<sub>max</sub> \u2264 250 m maximizing silhouette)."
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_clustering_analysis.png"),
        "Fig. 3. Pre-deployment K-means++ clustering diagnostics ([results/logs/clustering_analysis.json]): "
        "(a) Within-cluster inertia elbow curve, (b) Silhouette score and maximum cluster radius selecting "
        "<i>C</i><sub>geo</sub> = 6 (\u2264250 m), and (c) Recorded spatial layout of <i>N</i> = 100 static IoT devices.",
        styles, max_w=510.0, max_h=170.0
    ))

    # ==========================================================================
    # WIDE TABLE IV, TABLE V & FIGURES 4 & 5
    # ==========================================================================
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
            f'{s["latency_s"]["mean"]:.3f} \u00b1 {s["latency_s"]["ci95"]:.3f} s',
            f'{s["service_latency_s"]["mean"]:.3f} \u00b1 {s["service_latency_s"]["ci95"]:.3f} s',
            f'{s["ep_energy_kj"]["mean"]:.1f} \u00b1 {s["ep_energy_kj"]["ci95"]:.1f}',
            f'{s["safety_interventions"]["mean"]:.1f}',
            f'{s["blocked_infeasible"]["mean"]:.1f}',
            f'{s["inference_ms_mean"]["mean"]:.3f}',
        ])
    story.append(build_ieee_table(
        "TABLE IV<br/>MATCHED MULTI-SEED COMPARISON ACROSS ALL NINE ALGORITHMS (MEAN \u00b1 95% CI, <i>N</i>=100, <i>M</i>=5, 17,487.6 OFFERED TASKS)",
        t4_headers, t4_rows, [96, 56, 62, 54, 54, 54, 48, 48, 46], styles,
        note="Arrows denote optimal direction. Every method runs over aligned seeds (42, 43, 44), physics, channels, and fault schedules."
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_baseline_comparison.png"),
        "Fig. 4. Multi-seed state-of-the-art comparison across all nine methods (mean \u00b1 95% CI): (a) Problem P1 objective "
        "<i>J</i><sub>P1</sub>, (b) Deadline completion ratio \u03b7<sup>task</sup> against SLA target, (c) Completed latency "
        "<i>T</i><sup>avg</sup> vs. generation-normalized service latency <i>T</i><sup>svc</sup>, and (d) Fleet energy.",
        styles, max_w=508.0, max_h=230.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_convergence_all_baselines.png"),
        "Fig. 5. Multi-seed training convergence curves across all seven parametric MARL methods (shaded bands indicate "
        "\u00b11 std across random seeds 42–44): (a) Cooperative fleet reward progression and (b) Realized Problem P1 cost convergence.",
        styles, max_w=506.0, max_h=205.0
    ))

    block5 = []
    block5.append(Paragraph("C. Comparison with State-of-the-Art &amp; 100-Episode Validation", styles["Sec2"]))
    block5.append(Paragraph(
        'Table IV, Fig. 4, and Fig. 5 establish quantitative superiority across identical 17,487.6 task arrivals:',
        styles["BodyFirst"]
    ))
    block5.append(Paragraph(
        '1) <b>Best Overall Service Quality:</b> Proposed TF-MAPPO achieves the lowest P1 score '
        f'(<b>{tf_s["j_p1"]["mean"]:.3f}</b> vs. {st_s["j_p1"]["mean"]:.3f} Standard MAPPO, {all_b["IPPO"]["metrics_ci95"]["j_p1"]["mean"]:.3f} IPPO, '
        f'{all_b["IDDPG"]["metrics_ci95"]["j_p1"]["mean"]:.3f} IDDPG, {all_b["MADDPG"]["metrics_ci95"]["j_p1"]["mean"]:.3f} MADDPG, '
        f'{all_b["MATD3"]["metrics_ci95"]["j_p1"]["mean"]:.3f} MATD3, {all_b["A3C"]["metrics_ci95"]["j_p1"]["mean"]:.3f} A3C, and '
        f'{all_b["Mobile_Greedy_EDF"]["metrics_ci95"]["j_p1"]["mean"]:.3f} Mobile Greedy-EDF), highest completion ratio '
        f'(<b>{tf_s["completion_ratio_pct"]["mean"]:.2f}%</b>, {tf_s["tasks_completed_on_time"]["mean"]:.1f} on-time tasks), '
        'and lowest completed/service latencies (<b>0.868 s / 1.112 s</b>).',
        styles["Body"]
    ))
    block5.append(Paragraph(
        '2) <b>Zero Infeasible Proposals:</b> Removing binary masks in Standard MAPPO triggers <b>214.7 blocked infeasible '
        'attempts</b> and <b>2,815.6 safety interventions</b> per run, while A3C/MADDPG/MATD3/IDDPG incur <b>255.7–295.2 blocked '
        'attempts</b>. TF-MAPPO holds blocked attempts strictly at <b>0.0</b>.',
        styles["Body"]
    ))
    block5.append(Paragraph(
        '3) <b>Why Off-Policy &amp; Independent Critics Lag:</b> Although IDDPG reaches 80.11% completion, it exhibits wide seed '
        'variance (\u00b15.24% vs. \u00b12.23% CI) and 275.6 blocked requests. IPPO retains matched masking yet sacrifices '
        'centralized global state coordination and consumes 3\u00d7 slower actor inference (1.542 ms vs. 0.510 ms).',
        styles["Body"]
    ))
    block5.append(Paragraph(
        '4) <b>Heuristics &amp; 50,000-Slot Stress Test:</b> Mobile Greedy-EDF stays stationary (0 m path, 68.09% completion, '
        '1.156 s delay), while Random Feasible wastes 94,988 m and 471.7 kJ. Across 100 unseen continuous episodes (50,000 slots, '
        'Table V), <code>TF-MAPPO_seed42/best_model.pt</code> sustains <i>J</i><sub>P1</sub> = 0.7799, 80.23% completion, and 0.8887 s latency.',
        styles["Body"]
    ))
    story.append(two_col(block5))

    t5_rows = [
        ["Realized Objective J<sub>P1</sub>", f'{ev_s["j_p1"]["mean"]:.4f}', f'\u00b1 {ev_s["j_p1"]["std"]:.4f}', f'\u00b1 {ev_s["j_p1"]["ci95"]:.4f}', f'[{ev_s["j_p1"]["low_ci"]:.4f}, {ev_s["j_p1"]["high_ci"]:.4f}]'],
        ["Completion Ratio \u03b7<sup>task</sup>", f'{ev_s["completion_ratio_pct"]["mean"]:.2f}%', f'\u00b1 {ev_s["completion_ratio_pct"]["std"]:.2f}%', f'\u00b1 {ev_s["completion_ratio_pct"]["ci95"]:.2f}%', f'[{ev_s["completion_ratio_pct"]["low_ci"]:.2f}%, {ev_s["completion_ratio_pct"]["high_ci"]:.2f}%]'],
        ["Completed Task Latency T<sup>avg</sup>", f'{ev_s["task_latency_s"]["mean"]:.4f} s', f'\u00b1 {ev_s["task_latency_s"]["std"]:.4f} s', f'\u00b1 {ev_s["task_latency_s"]["ci95"]:.4f} s', f'[{ev_s["task_latency_s"]["low_ci"]:.4f}, {ev_s["task_latency_s"]["high_ci"]:.4f}] s'],
        ["Service-Latency Cost T<sup>svc</sup>", f'{ev_s["service_latency_s"]["mean"]:.4f} s', f'\u00b1 {ev_s["service_latency_s"]["std"]:.4f} s', f'\u00b1 {ev_s["service_latency_s"]["ci95"]:.4f} s', f'[{ev_s["service_latency_s"]["low_ci"]:.4f}, {ev_s["service_latency_s"]["high_ci"]:.4f}] s'],
        ["Fleet Energy (kJ / Episode)", f'{ev_s["ep_energy_kj"]["mean"]:.2f} kJ', f'\u00b1 {ev_s["ep_energy_kj"]["std"]:.2f} kJ', f'\u00b1 {ev_s["ep_energy_kj"]["ci95"]:.2f} kJ', f'[{ev_s["ep_energy_kj"]["low_ci"]:.2f}, {ev_s["ep_energy_kj"]["high_ci"]:.2f}] kJ'],
        ["UAV Service Eligibility e<sup>avg</sup>", f'{ev_s["uav_eligibility_pct"]["mean"]:.2f}%', f'\u00b1 {ev_s["uav_eligibility_pct"]["std"]:.2f}%', f'\u00b1 {ev_s["uav_eligibility_pct"]["ci95"]:.2f}%', f'[{ev_s["uav_eligibility_pct"]["low_ci"]:.2f}%, {ev_s["uav_eligibility_pct"]["high_ci"]:.2f}%]'],
    ]
    story.append(build_ieee_table(
        "TABLE V<br/>HELD-OUT 100-EPISODE (50,000 CONTINUOUS SLOTS) GENERALIZATION OF TF-MAPPO (<code>best_model.pt</code>)",
        ["Evaluation Metric", "Mean Value", "Std Dev (\u03c3)", "95% Margin", "95% Confidence Interval"],
        t5_rows, [152, 82, 82, 82, 124], styles
    ))

    story.append(make_wide_figure(
        os.path.join(BASE_DIR, "results", "test_results", "paper_100_episodes", "plots", "paper_100_episodes_summary.png"),
        "Fig. 6. Held-out 100-episode continuous evaluation trace (50,000 slots, [results/test_results/paper_100_episodes/]): "
        "Episode-by-episode consistency across task completion latency (mean 0.889 s), UAV fleet energy (855.0 J/slot), "
        "deadline completion ratio (80.2%), and executed fleet trajectory distance (5,123.9 m/episode).",
        styles, max_w=490.0, max_h=240.0
    ))

    # ==========================================================================
    # WIDE FIGURES 7, 8, 9 + SECTION V-D & V-E
    # ==========================================================================
    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_cluster_count_study.png"),
        f"Fig. 7. Spatial cluster-count study (Section V-E, [results/logs/cluster_count_study.json]): (a) TF-MAPPO objective "
        f"<i>J</i><sub>P1</sub> and completion ratio \u03b7<sup>task</sup> across <i>C</i> {IN_SYM} {{2, 4, 6, 8, 12}} "
        "distinguishing validation selection (<i>C</i><sub>val</sub>=2) from geometric selection (<i>C</i><sub>geo</sub>=6), "
        "and (b) Interaction comparison across TF-MAPPO, Standard MAPPO, and Mobile Greedy-EDF.",
        styles, max_w=508.0, max_h=190.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_uav_trajectories.png"),
        "Fig. 8. Actual executed multi-UAV trajectories from held-out trace ([results/trajectories/flight_path_final.npz]): "
        "(a) Top-down 2D flight paths over clustered <i>N</i>=100 IoT nodes and (b) 3D stratified altitude flight profiles "
        "(85–115 m) confirming inter-UAV collision separation.",
        styles, max_w=508.0, max_h=210.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_uplink_queue_fault_recovery.png"),
        "Fig. 9. Per-UAV constraint and fault-recovery timeline ([results/logs/detailed_trace_and_ablation.json]): "
        "(a) Instantaneous per-UAV active uplink counts strictly bounded below <i>K</i><sub><i>m</i></sub><sup>comm</sup>=8, "
        "(b) Persistent CPU queue dynamics (Gcycles), and (c) Certificate expiry (UAV-1, <i>t</i>=60..75) vs. operational "
        "fault recovery (UAV-2, <i>t</i>=110..125) preserving >80% fleet completion via eligible neighbors.",
        styles, max_w=508.0, max_h=175.0
    ))

    block6 = []
    block6.append(Paragraph("D. Cluster-Count Influence &amp; Operational Trace Insights", styles["Sec2"]))
    block6.append(Paragraph(
        f'As illustrated in Fig. 7, sweeping <i>C</i> {IN_SYM} {{2, 4, 6, 8, 12}} distinguishes pure geometry '
        '(<i>C</i><sub>geo</sub> = 6) from closed-loop control validation (<i>C</i><sub>val</sub> = 2: '
        '<i>J</i><sub>P1</sub> = 0.728, \u03b7<sup>task</sup> = 84.90%). Fewer macro navigation waypoints (<i>C</i>=2) let '
        'UAVs roam smoothly across broad overlapping radio footprints (<i>R</i><sub><i>m</i></sub><sup>srv</sup> = 280 m) '
        'without centroid-switching oscillations, outperforming Standard MAPPO (0.790) and Greedy-EDF (0.771). Meanwhile, '
        'Figs. 8 and 9 confirm safe 3D stratification, strict <i>K</i><sub><i>m</i></sub><sup>comm</sup> \u2264 8 compliance '
        'on every slot, rapid queue drainage, and resilient traffic absorption during cert expiry (<i>t</i>=60..75) and '
        'hardware faults (<i>t</i>=110..125).',
        styles["BodyFirst"]
    ))

    block6.append(Paragraph("E. Latency/Energy Decomposition &amp; Component Ablation Study", styles["Sec2"]))
    block6.append(Paragraph(
        'Across completed jobs (Table IV), TF-MAPPO spends 0.036 s on A2G upload, 0.057 s queueing, and 0.775 s executing, '
        'whereas Mobile Greedy-EDF stalls with 0.198 s upload and 0.686 s queueing backlog. Fleet energy comprises 408.4 kJ '
        'propulsion (93.0%), 19.4 kJ CPU compute, and 11.5 kJ U2U signaling. Table VI and Fig. 10 isolate each TF-MAPPO pillar: '
        'removing Action Masking introduces 206.6 blocked attempts (\u22123.02% completion); removing Cluster Guidance drops '
        'completion to 75.48% (0.835 P1 cost); and disabling Trust/Fault Checks inflicts the worst degradation (0.840 P1 cost, '
        '5,787 safety interventions, 459.5 kJ energy) as UAVs attempt futile offloads onto unavailable hosts.',
        styles["BodyFirst"]
    ))
    story.append(two_col(block6))

    ab_order = ["Full TF-MAPPO", "No Action Mask", "No Cluster Guidance", "Independent Critic (IPPO)", "No Trust/Fault Checks"]
    t6_rows = []
    for k in ab_order:
        a = det["ablations"][k]
        t6_rows.append([
            k,
            f'{a["j_p1"]["mean"]:.3f} \u00b1 {a["j_p1"]["ci95"]:.3f}',
            f'{a["completion_ratio_pct"]["mean"]:.2f}%',
            f'{a["latency_s"]["mean"]:.3f} s',
            f'{a["service_latency_s"]["mean"]:.3f} s',
            f'{a["ep_energy_kj"]["mean"]:.1f} kJ',
            f'{a["safety_interventions"]["mean"]:.0f}',
            f'{a["blocked_infeasible"]["mean"]:.1f}',
            f'{a["inference_ms_mean"]["mean"]:.3f} ms',
        ])
    story.append(build_ieee_table(
        "TABLE VI<br/>COMPONENT ABLATION STUDY ISOLATING EACH DESIGN PILLAR ([results/logs/detailed_trace_and_ablation.json])",
        ["Architecture Variant", "Objective J<sub>P1</sub>", "Completion \u03b7", "Latency T<sup>avg</sup>", "Svc Lat T<sup>svc</sup>", "Energy", "Safety", "Blocked", "Infer"],
        t6_rows, [118, 66, 52, 52, 52, 50, 42, 42, 48], styles
    ))

    t7_rows = []
    for key in order:
        s = all_b[key]["metrics_ci95"]
        t7_rows.append([
            pretty[key],
            f'{s["t_up_avg"]["mean"]:.3f} s',
            f'{s["t_que_avg"]["mean"]:.3f} s',
            f'{s["t_exe_avg"]["mean"]:.3f} s',
            f'{s["e_prop_kj"]["mean"]:.1f} kJ',
            f'{s["e_cpu_kj"]["mean"]:.1f} kJ',
            f'{s["e_u2u_kj"]["mean"]:.1f} kJ',
            f'{s["tasks_completed_on_time"]["mean"]:,.1f}',
            f'{s["tasks_expired"]["mean"]:,.1f}',
            f'{s["trajectory_distance_m"]["mean"]:,.0f} m',
        ])
    story.append(build_ieee_table(
        "TABLE VII<br/>PER-STAGE LATENCY, ENERGY COMPONENT DECOMPOSITION, AND TASK-STREAM ACCOUNTING (17,487.6 GENERATED TASKS)",
        ["Method", "Upload\nT<sup>up</sup>", "Queue\nT<sup>que</sup>", "Exec.\nT<sup>exe</sup>", "Propul.\nE<sup>prop</sup>", "CPU\nE<sup>cpu</sup>", "U2U\nE<sup>u2u</sup>", "On-Time\nTasks", "Expired\nTasks", "Flight\nDist."],
        t7_rows, [94, 42, 42, 42, 48, 44, 42, 54, 52, 62], styles
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_latency_energy_ablation.png"),
        "Fig. 10. Decompositions and ablation results ([results/logs/detailed_trace_and_ablation.json]): (a) Completed-task "
        "latency split (upload, queue, execution), (b) Fleet energy split (propulsion, CPU compute, U2U control), and "
        "(c) Realized objective <i>J</i><sub>P1</sub> across full TF-MAPPO and four ablated architectures.",
        styles, max_w=510.0, max_h=195.0
    ))

    # ==========================================================================
    # SECTION V-F: TA-REQUESTED SCALABILITY & SENSITIVITY STUDIES (FIGURES 11-14)
    # ==========================================================================
    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_varying_iot_nodes.png"),
        f"Fig. 11. TA-requested scalability study for increasing IoT devices <i>N</i> {IN_SYM} {{40, 60, 80, 100}} under "
        "fixed fleet <i>M</i> = 5 UAVs ([results/logs/ta_experiments.json]): (a) Mean task latency across episodes and "
        "(b) Total UAV fleet energy consumption across episodes.",
        styles, max_w=510.0, max_h=205.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_varying_uavs.png"),
        f"Fig. 12. TA-requested fleet scaling study for increasing UAVs <i>M</i> {IN_SYM} {{3, 4, 5, 6}} under fixed "
        "network load <i>N</i> = 100 IoT devices ([results/logs/ta_experiments.json]): (a) Mean task latency reduction and "
        "(b) Aggregate fleet energy across episodes.",
        styles, max_w=510.0, max_h=205.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_3panel_sensitivity.png"),
        "Fig. 13. TA-requested parameter sensitivity comparing Mean Task Latency across all nine algorithms: (a) Uplink "
        "channel bandwidth <i>B</i> (5–25 MHz), (b) Task arrival rate \u03bb<sub><i>a</i></sub> (0.15–0.55 tasks/slot), "
        "and (c) IoT transmission power <i>P</i><sub><i>i</i></sub> (10–30 dBm).",
        styles, max_w=512.0, max_h=205.0
    ))

    story.append(make_wide_figure(
        os.path.join(PLOT_DIR, "fig_ta_task_size_bars.png"),
        f"Fig. 14. TA-requested end-of-results grouped hatched bar comparison across task data sizes <i>D</i><sub><i>j</i></sub> "
        f"{IN_SYM} {{0.5, 1.0, 1.5, 2.0}} Mb: (a) Average task latency (s) and (b) Total UAV energy (kJ).",
        styles, max_w=510.0, max_h=205.0
    ))

    ta = load_json(os.path.join(LOG_DIR, "ta_experiments.json"))
    ts_data = ta["task_size_bars"]["data"]
    t8_rows = []
    for key in ["TF-MAPPO", "Standard_MAPPO", "IPPO", "IDDPG", "MADDPG", "MATD3", "A3C", "Mobile_Greedy_EDF", "Random_Feasible"]:
        d_m = ts_data[key]
        t8_rows.append([
            pretty[key],
            f'{d_m["0.5"]["latency_mean"]:.3f} s',
            f'{d_m["1.0"]["latency_mean"]:.3f} s',
            f'{d_m["1.5"]["latency_mean"]:.3f} s',
            f'{d_m["2.0"]["latency_mean"]:.3f} s',
            f'{d_m["0.5"]["energy_kj_mean"]:.1f} kJ',
            f'{d_m["2.0"]["energy_kj_mean"]:.1f} kJ',
            f'{d_m["0.5"]["eta_mean"]:.1f}% \u2192 {d_m["2.0"]["eta_mean"]:.1f}%',
        ])
    story.append(build_ieee_table(
        "TABLE VIII<br/>TASK DATA-SIZE PAYLOAD SWEEP ACROSS ALL NINE ALGORITHMS (0.5 Mb TO 2.0 Mb)",
        ["Method", "0.5 Mb Lat.", "1.0 Mb Lat.", "1.5 Mb Lat.", "2.0 Mb Lat.", "0.5 Mb Eng.", "2.0 Mb Eng.", "Completion \u03b7 Range"],
        t8_rows, [96, 54, 54, 54, 54, 58, 58, 94], styles
    ))

    sens_d = ta["sensitivity"]["data"]
    t9_rows = []
    for sk_key, sk_lbl, lo_k, hi_k in [
        ("bw", "Bandwidth B (5 \u2192 25 MHz)", "5.0", "25.0"),
        ("arr", "Arrival \u03bb<sub>a</sub> (0.15 \u2192 0.55)", "0.15", "0.55"),
        ("pwr", "TX Power P<sub>i</sub> (10 \u2192 30 dBm)", "10", "30"),
    ]:
        sd = sens_d[sk_key]
        t9_rows.append([
            sk_lbl,
            f'{sd["TF-MAPPO"][lo_k]["latency_mean"]:.3f} \u2192 {sd["TF-MAPPO"][hi_k]["latency_mean"]:.3f} s',
            f'{sd["Standard_MAPPO"][lo_k]["latency_mean"]:.3f} \u2192 {sd["Standard_MAPPO"][hi_k]["latency_mean"]:.3f} s',
            f'{sd["IPPO"][lo_k]["latency_mean"]:.3f} \u2192 {sd["IPPO"][hi_k]["latency_mean"]:.3f} s',
            f'{sd["Mobile_Greedy_EDF"][lo_k]["latency_mean"]:.3f} \u2192 {sd["Mobile_Greedy_EDF"][hi_k]["latency_mean"]:.3f} s',
            f'{sd["Random_Feasible"][lo_k]["latency_mean"]:.3f} \u2192 {sd["Random_Feasible"][hi_k]["latency_mean"]:.3f} s',
        ])
    story.append(build_ieee_table(
        "TABLE IX<br/>TA PHYSICAL-LAYER SENSITIVITY ENDPOINTS (MEAN TASK LATENCY FROM LOW TO HIGH SETTING)",
        ["Parameter Sweep", "TF-MAPPO (Proposed)", "Standard MAPPO", "IPPO", "Mobile Greedy-EDF", "Random Feasible"],
        t9_rows, [118, 86, 80, 74, 84, 80], styles
    ))

    # ==========================================================================
    # TWO-COLUMN BLOCK 7: SEC V-F ANALYSIS, SEC VI CONCLUSION & REFERENCES
    # ==========================================================================
    block7 = []
    block7.append(Paragraph("F. Scalability &amp; Network Parameter Sensitivity (TA Studies)", styles["Sec2"]))
    block7.append(Paragraph(
        'Figures 11–14 evaluate operational robustness across network densities and channel conditions requested during '
        'project review:',
        styles["BodyFirst"]
    ))
    block7.append(Paragraph(
        '\u2022 <b>IoT Density Scaling (Fig. 11, fixed <i>M</i>=5):</b> Growing <i>N</i> from 40 to 100 raises mean latency '
        'smoothly from 0.834 s to 0.941 s while fleet energy remains regulated within 468.5–500.1 kJ, showing that clustered '
        'navigation absorbs heavy request growth.',
        styles["Bullet"]
    ))
    block7.append(Paragraph(
        '\u2022 <b>UAV Fleet Scaling (Fig. 12, fixed <i>N</i>=100):</b> Expanding the fleet from <i>M</i>=3 to <i>M</i>=6 UAVs '
        'drops mean latency from 0.954 s to 0.867 s and raises deadline completion from 75.23% to 80.84%, while propulsion '
        'energy scales proportionally from 279.0 kJ to 579.9 kJ.',
        styles["Bullet"]
    ))
    block7.append(Paragraph(
        '\u2022 <b>Three-Panel Physical Sensitivity (Fig. 13):</b> Across <i>B</i>=5\u219225 MHz, TF-MAPPO maintains '
        '0.908\u21920.868 s latency vs. Greedy-EDF\'s 1.200\u21921.026 s. As \u03bb<sub><i>a</i></sub> surges from '
        '0.15 to 0.55, Greedy-EDF climbs steeply from 0.704 s to 1.184 s due to queue congestion, while TF-MAPPO holds '
        '0.807\u21920.915 s. At low 10 dBm IoT TX power, Greedy-EDF spikes to 1.659 s whereas TF-MAPPO repositions aerial '
        'relays closer to devices, holding latency at 1.023 s.',
        styles["Bullet"]
    ))
    block7.append(Paragraph(
        '\u2022 <b>Task Payload Sweep (Fig. 14, 0.5\u21922.0 Mb):</b> As task size quadruples, TF-MAPPO holds latency within '
        '0.838\u21920.947 s and energy within 428.7\u2192441.5 kJ (preserving 81.2%\u219277.6% deadlines), substantially '
        'outperforming Greedy-EDF (0.842\u21921.385 s, 57.4% at 2 Mb) and Random Feasible (1.008\u21921.396 s).',
        styles["Bullet"]
    ))

    # SECTION VI
    block7.append(Paragraph("VI. CONCLUSION AND FUTURE SCOPE", styles["Sec1"]))
    block7.append(Paragraph("A. Summary of Conclusions", styles["Sec2"]))
    block7.append(Paragraph(
        'This 7th-semester project implemented and evaluated TF-MAPPO, a trust- and fault-aware action-masked multi-agent '
        'reinforcement learning framework for dynamic multi-UAV IoT mobile edge computing. By uniting offline K-means++ '
        'navigation guidance, fly-then-hover scheduling, explicit decoupling of cryptographic certificates \u03c4<sub><i>m</i></sub> '
        'from hardware faults \u03c6<sub><i>m</i></sub>, and log-probability-corrected binary action masking, TF-MAPPO avoids '
        'both infeasible RL exploration waste and greedy heuristic starvation. Across nine identical benchmarked methods, TF-MAPPO '
        'led in Problem P1 cost (0.777), deadline completion (80.48%, and 80.23% over 50,000 held-out slots), latency (0.868 s), '
        'zero blocked infeasible proposals, and 0.510 ms actor inference.',
        styles["BodyFirst"]
    ))

    block7.append(Paragraph("B. Future Scope", styles["Sec2"]))
    block7.append(Paragraph(
        'Building on our verified open-source repository, five focused directions remain for post-semester continuation:',
        styles["BodyFirst"]
    ))
    block7.append(Paragraph(
        '1) <b>Dynamic U2U Task Migration:</b> Enable live state handoff of partially processed CPU queues over U2U links '
        'whenever an active UAV experiences sudden propulsion failure or certificate revocation.',
        styles["Bullet"]
    ))
    block7.append(Paragraph(
        '2) <b>Large-Scale 5-Seed Million-Step Curriculum:</b> Extend multi-seed runs beyond local 10k-step workstation '
        'budgets toward 5-seed, 1.5\u00d710<sup>5</sup>+ step GPU campaigns for deeper off-policy critic stabilization.',
        styles["Bullet"]
    ))
    block7.append(Paragraph(
        '3) <b>Mobile &amp; Delay-Tolerant Ground Users:</b> Generalize pre-deployment K-means++ using online streaming centroid '
        'tracking for vehicular and pedestrian IoT telemetry.',
        styles["Bullet"]
    ))
    block7.append(Paragraph(
        '4) <b>Adversarial Jamming &amp; Secrecy Masking:</b> Embed active aerial jammers and physical-layer secrecy bounds '
        'directly inside the stage-2 binary feasibility mask.',
        styles["Bullet"]
    ))
    block7.append(Paragraph(
        '5) <b>Hardware-in-the-Loop Validation:</b> Export trained 256-unit actor weights to ONNX/PX4 ROS2 Gazebo simulations '
        'for physical quadrotor flight validation.',
        styles["Bullet"]
    ))

    block7.append(Paragraph("C. Team Contribution &amp; Acknowledgment", styles["Sec2"]))
    block7.append(Paragraph(
        'This 7th-semester final end-semester project was carried out collaboratively with balanced individual ownership across '
        'system formulation, algorithm engineering, and experimental validation by <b>Prateik Pansare</b>, '
        '<b>Divya Devanshu</b>, and <b>Agraj Singh</b>. The authors gratefully thank their faculty advisor and teaching '
        'assistant for detailed guidance on multi-baseline rigor, scalability sweeps, and physical-layer sensitivity analysis.',
        styles["BodyFirst"]
    ))

    # REFERENCES
    block7.append(Paragraph("REFERENCES", styles["Sec1"]))
    refs = [
        '[1] L. Yang, H. Yao, J. Wang, C. Jiang, A. Benslimane, and Y. Liu, "Multi-UAV-enabled load-balance mobile-edge computing for IoT networks," <i>IEEE Internet of Things Journal</i>, vol. 7, no. 8, pp. 6898–6908, Aug. 2020.',
        '[2] A. M. Seid, G. O. Boateng, S. Anokye, T. Kwantwi, G. Sun, and G. Liu, "Collaborative computation offloading and resource allocation in multi-UAV-assisted IoT networks: A deep reinforcement learning approach," <i>IEEE Internet of Things Journal</i>, vol. 8, no. 15, pp. 12203–12218, Aug. 2021.',
        '[3] Z. Hu, Y. Yang, W. Gu, Y. Chen, and J. Huang, "DRL-based trajectory optimization and task offloading in hierarchical aerial MEC," <i>IEEE Internet of Things Journal</i>, vol. 12, no. 3, pp. 3410–3423, Feb. 2025.',
        '[4] M. Adil, H. Abulkasim, A. Farouk, and H. Song, "R3ACWU: A lightweight, trustworthy authentication scheme for UAV-assisted IoT applications," <i>IEEE Trans. Intelligent Transportation Systems</i>, vol. 25, no. 6, pp. 6161–6172, Jun. 2024.',
        '[5] P. Kumar, V. M. R. Tummala, and A. Roy, "TOFU: Trust-based task offloading in UAV-as-a-service," <i>IEEE Trans. Vehicular Technology</i>, vol. 75, no. 2, pp. 2057–2068, Feb. 2026.',
        '[6] N. Zhao, Z. Ye, Y. Pei, Y.-C. Liang, and D. Niyato, "Multi-agent deep reinforcement learning for task offloading in UAV-assisted mobile edge computing," <i>IEEE Trans. Wireless Communications</i>, vol. 21, no. 9, pp. 6949–6960, Sep. 2022.',
        '[7] X. Li, Y. Qin, J. Huo, and W. Huangfu, "Computation offloading and trajectory planning of multi-UAV-enabled MEC: A knowledge-assisted multiagent reinforcement learning approach," <i>IEEE Trans. Vehicular Technology</i>, vol. 73, no. 5, pp. 7077–7088, May 2024.',
        '[8] H. Hao, C. Xu, W. Zhang, S. Yang, and G.-M. Muntean, "Joint task offloading, resource allocation, and trajectory design for multi-UAV cooperative edge computing with task priority," <i>IEEE Trans. Mobile Computing</i>, vol. 23, no. 9, pp. 8649–8663, Sep. 2024.',
        '[9] H. Kang, X. Chang, J. Mi\u0161i\u0107, V. B. Mi\u0161i\u0107, J. Fan, and Y. Liu, "Cooperative UAV resource allocation and task offloading in hierarchical aerial computing systems: A MAPPO-based approach," <i>IEEE Internet of Things Journal</i>, vol. 10, no. 12, pp. 10497–10509, Jun. 2023.',
        '[10] T. Bao, A. Syed, W. Sean Kennedy, and M. Erol-Kantarci, "Sustainable task offloading in secure UAV-assisted smart farm networks: A multi-agent DRL with action mask approach," <i>IEEE Trans. Network and Service Management</i>, vol. 22, no. 4, pp. 3191–3200, Aug. 2025.',
        '[11] J. Li and F. Shang, "Deep reinforcement learning enabled joint task offloading and trajectory optimization in multi-UAV systems," <i>IEEE Trans. Consumer Electronics</i>, vol. 72, no. 2, pp. 4108–4117, 2026.',
        '[12] S. Xu, Q. Lu, Q. Zhang, Q. Liu, and X. Song, "Online dynamic resource allocation and trajectory scheduling for UAV-enabled wireless powered MEC," <i>IEEE Trans. Vehicular Technology</i>, vol. 75, no. 7, pp. 14550–14563, 2026.',
        '[13] J. Tang, X. Duan, J. Zhou, K. Qu, I. W.-H. Ho, and D. Tian, "Energy-efficient data collection and task offloading optimization in heterogeneous multi-tier AAV systems via deep reinforcement learning," <i>IEEE Trans. Vehicular Technology</i>, vol. 75, no. 4, pp. 6732–6745, 2026.',
        '[14] J. Wang, X. Zhang, X. He, and Y. Sun, "Bandwidth allocation and trajectory control in UAV-assisted IoV edge computing using multiagent reinforcement learning," <i>IEEE Trans. Reliability</i>, vol. 72, no. 2, pp. 599–608, Jun. 2023.',
        '[15] G. B. Tarekegn, B. A. Tesfaw, R.-T. Juang, D. Saha, R. B. Tarekegn, H.-P. Lin, and L.-C. Tai, "Trajectory control and fair communications for multi-UAV networks: A federated multi-agent deep reinforcement learning approach," <i>IEEE Trans. Wireless Communications</i>, vol. 24, no. 9, pp. 7598–7611, Sep. 2025.',
        '[16] D. Arthur and S. Vassilvitskii, "K-means++: The advantages of careful seeding," in <i>Proc. 18th Annu. ACM-SIAM Symp. Discrete Algorithms (SODA)</i>, 2007, pp. 1027–1035.',
        '[17] P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of cluster analysis," <i>J. Comput. Appl. Math.</i>, vol. 20, pp. 53–65, 1987.',
        '[18] S. Xu, X. Zhang, C. Li, D. Wang, and L. Yang, "Deep reinforcement learning approach for joint trajectory design in multi-UAV IoT networks," <i>IEEE Trans. Vehicular Technology</i>, vol. 71, no. 3, pp. 3389–3394, Mar. 2022.',
        '[19] T.-N. Tran, T.-L. Nguyen, V. T. Hoang, and M. Voznak, "Sensor clustering using a K-means algorithm in combination with optimized unmanned aerial vehicle trajectory in wireless sensor networks," <i>Sensors</i>, vol. 23, no. 4, p. 2345, Feb. 2023.',
        '[20] S. Kim and J. Park, "Path planning with multiple UAVs considering the sensing range and improved K-means clustering in WSNs," <i>Aerospace</i>, vol. 10, no. 11, p. 939, Nov. 2023.',
        '[21] W. Guo, S. Liu, and D. Guo, "Task offloading optimization in multi-UAV-enabled MEC networks with ground interference," <i>Computer Communications</i>, vol. 259, p. 108661, 2026.',
        '[22] Y. Wang, J. Zhu, H. Huang, and F. Xiao, "Bi-objective ant colony optimization for trajectory planning and task offloading in UAV-assisted MEC systems," <i>IEEE Trans. Mobile Computing</i>, vol. 23, no. 12, pp. 12360–12377, Dec. 2024.',
        '[23] H. Zhao, X. Lu, J. Li, J. Wang, and Q. Wang, "Energy and makespan bi-objective optimization for UAV-assisted MEC task offloading," <i>IEEE Internet of Things Journal</i>, vol. 12, no. 22, pp. 47745–47759, Nov. 2025.',
        '[24] X. Liu, S. Liu, J. Zhu, Y. An, C. Mu, L. Guo, and Y. Li, "Service capacity maximization in multi-UAV MEC: Deployment, offloading, and resource allocation," <i>IEEE Trans. Vehicular Technology</i>, vol. 75, no. 7, pp. 14711–14724, 2026.',
        '[25] T. Zhao, F. Li, and L. He, "Secure video offloading in multi-UAV-enabled MEC networks: A deep reinforcement learning approach," <i>IEEE Internet of Things Journal</i>, vol. 11, no. 2, pp. 2950–2963, Jan. 2024.',
        '[26] A. M. Seid, J. Lu, H. N. Abishu, and T. A. Ayall, "Blockchain-enabled task offloading with energy harvesting in multi-UAV-assisted IoT networks: A multi-agent DRL approach," <i>IEEE J. Selected Areas in Communications</i>, vol. 40, no. 12, pp. 3517–3532, Dec. 2022.',
        '[27] C. Cui, Z. Jia, J. You, C. Dong, Q. Wu, and Z. Han, "Robust and secure computation offloading and trajectory optimization for multi-UAV MEC against aerial eavesdropper," <i>IEEE Trans. Vehicular Technology</i>, vol. 75, no. 3, pp. 4987–5000, Mar. 2026.',
        '[28] W. Guo, Y. Xiao, D. Li, S. Cheng, Y. Li, J. Liu, W. Li, L. Wang, and Q. Wu, "Byzantine-resilient federated learning with trust-aware task scheduling for heterogeneous UAV swarms," <i>IEEE Trans. Consumer Electronics</i>, pp. 1–1, 2026.',
        '[29] N. Talukdar, A. Raghav, A. Hazra, D. C. Barman, and N. Mazumdar, "A deep deterministic policy gradient method for optimizing task completion time and energy efficiency in UAV-assisted IoT networks," <i>IEEE Internet of Things Journal</i>, vol. 12, no. 15, pp. 31907–31917, Aug. 2025.',
        '[30] C. Yu, A. Velu, E. Vinitsky, J. Gao, Y. Wang, A. Bayen, and Y. Wu, "The surprising effectiveness of PPO in cooperative multi-agent games," in <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 35, 2022, pp. 24611–24624.',
        '[31] C. S. de Witt, T. Gupta, D. Makoviichuk, V. Makoviychuk, P. H. S. Torr, M. Sun, and S. Whiteson, "Is independent learning all you need in the StarCraft Multi-Agent Challenge?" <i>arXiv:2011.09533</i>, 2020.',
        '[32] R. Lowe, Y. Wu, A. Tamar, J. Harb, P. Abbeel, and I. Mordatch, "Multi-agent actor-critic for mixed cooperative-competitive environments," in <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 30, 2017.',
        '[33] J. Ackermann, V. Gabler, T. Osa, and M. Sugiyama, "Reducing overestimation bias in multi-agent domains using double centralized critics," in <i>NeurIPS Workshop on Deep Reinforcement Learning</i>, 2019.',
    ]
    for r in refs:
        block7.append(Paragraph(r, styles["Ref"]))

    story.append(two_col(block7))

    doc.build(story)
    print(f"Successfully built {output_pdf}")


if __name__ == "__main__":
    build_report()
