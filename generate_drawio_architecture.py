"""
Generate a completely original, self-explanatory, minimalist icon-driven IEEE
Multi-UAV MEC Architecture Diagram (no boxy text cards, no formulas, no cloned
reference layout) showing:
  - Spatial K-means++ ground clusters + IoT sensors + bursty tasks
  - Cooperative UAV-MEC servers with radio coverage cones & mini CPU queues
  - Trusted Ground Controller (Certificates & Fault Monitoring)
  - Offline CTDE Critic + Masked Actor loop
  - Automatic cross-cluster failover when a UAV experiences fault / cert expiry
Exported both as editable .drawio XML and crisp 3x vector SVG/PNG/PDF.
"""

import base64
import html
import os
import subprocess

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "plots")
os.makedirs(OUT_DIR, exist_ok=True)


# ==============================================================================
# CRISP FLAT VECTOR SILHOUETTE ICONS
# ==============================================================================
def icon_uav(color="#1E293B"):
    """Minimalist rotary-wing UAV with onboard edge compute module silhouette."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 110 62">
      <!-- Rotor blades -->
      <ellipse cx="18" cy="14" rx="16" ry="2.4" fill="{color}"/>
      <ellipse cx="92" cy="14" rx="16" ry="2.4" fill="{color}"/>
      <ellipse cx="28" cy="24" rx="11" ry="1.8" fill="{color}" opacity="0.8"/>
      <ellipse cx="82" cy="24" rx="11" ry="1.8" fill="{color}" opacity="0.8"/>
      <rect x="16.2" y="14" width="3.6" height="6" fill="{color}"/>
      <rect x="90.2" y="14" width="3.6" height="6" fill="{color}"/>
      <!-- Frame & arms -->
      <path d="M16 19 L40 23 L70 23 L94 19 L94 22 L70 27 L40 27 L16 22 Z" fill="{color}"/>
      <rect x="39" y="18" width="32" height="11" rx="4" fill="{color}"/>
      <!-- Onboard MEC compute pod -->
      <rect x="44" y="30" width="22" height="10" rx="2.5" fill="{color}"/>
      <line x1="48" y1="35" x2="62" y2="35" stroke="#FFFFFF" stroke-width="1.6" stroke-dasharray="3,2"/>
      <!-- Skids -->
      <path d="M40 29 L31 50 L34 51 L43 29 Z" fill="{color}"/>
      <path d="M70 29 L79 50 L76 51 L67 29 Z" fill="{color}"/>
      <line x1="27" y1="51" x2="39" y2="51" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="71" y1="51" x2="83" y2="51" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>
    </svg>'''


def icon_iot(color="#2563EB"):
    """Minimalist IoT ground sensor silhouette with wireless signal arcs."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 54 60">
      <path d="M17 13 A14 14 0 0 1 37 13" fill="none" stroke="{color}" stroke-width="2.7" stroke-linecap="round"/>
      <path d="M11 7 A22 22 0 0 1 43 7" fill="none" stroke="{color}" stroke-width="2.3" stroke-linecap="round"/>
      <circle cx="27" cy="17" r="2.8" fill="{color}"/>
      <line x1="27" y1="19" x2="27" y2="25" stroke="{color}" stroke-width="2.8"/>
      <rect x="13" y="25" width="28" height="24" rx="4.5" fill="{fill if False else color}"/>
      <rect x="19" y="31" width="16" height="12" rx="2" fill="#FFFFFF"/>
      <rect x="22" y="34" width="10" height="6" rx="1" fill="{color}"/>
      <rect x="17" y="51" width="20" height="3.2" rx="1.5" fill="{color}"/>
    </svg>'''


def icon_ca_tower(color="#B45309"):
    """Ground Trust & Certificate Authority radio tower silhouette."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 70 78">
      <circle cx="35" cy="17" r="4.2" fill="{color}"/>
      <path d="M23 25 A15 15 0 0 1 23 9 M47 9 A15 15 0 0 1 47 25" fill="none" stroke="{color}" stroke-width="2.7" stroke-linecap="round"/>
      <path d="M16 31 A23 23 0 0 1 16 3 M54 3 A23 23 0 0 1 54 31" fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round"/>
      <polygon points="35,22 19,68 51,68" fill="none" stroke="{color}" stroke-width="3.4" stroke-linejoin="round"/>
      <line x1="25" y1="42" x2="45" y2="42" stroke="{color}" stroke-width="2.4"/>
      <line x1="22" y1="55" x2="48" y2="55" stroke="{color}" stroke-width="2.4"/>
      <line x1="26" y1="42" x2="48" y2="55" stroke="{color}" stroke-width="1.8"/>
      <line x1="44" y1="42" x2="22" y2="55" stroke="{color}" stroke-width="1.8"/>
      <line x1="12" y1="68" x2="58" y2="68" stroke="{color}" stroke-width="3.6" stroke-linecap="round"/>
    </svg>'''


def icon_ctde_brain(color="#4338CA"):
    """Minimalist centralized RL server / neural critic silhouette."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 52">
      <rect x="6" y="4" width="52" height="44" rx="8" fill="#EEF2FF" stroke="{color}" stroke-width="2.5"/>
      <line x1="17" y1="16" x2="32" y2="12" stroke="{color}" stroke-width="1.8"/>
      <line x1="17" y1="16" x2="32" y2="26" stroke="{color}" stroke-width="1.8"/>
      <line x1="17" y1="36" x2="32" y2="26" stroke="{color}" stroke-width="1.8"/>
      <line x1="17" y1="36" x2="32" y2="40" stroke="{color}" stroke-width="1.8"/>
      <line x1="32" y1="12" x2="47" y2="26" stroke="{color}" stroke-width="1.8"/>
      <line x1="32" y1="26" x2="47" y2="26" stroke="{color}" stroke-width="1.8"/>
      <line x1="32" y1="40" x2="47" y2="26" stroke="{color}" stroke-width="1.8"/>
      <circle cx="17" cy="16" r="3.6" fill="#FFFFFF" stroke="{color}" stroke-width="2"/>
      <circle cx="17" cy="36" r="3.6" fill="#FFFFFF" stroke="{color}" stroke-width="2"/>
      <circle cx="32" cy="12" r="3.6" fill="#FFFFFF" stroke="{color}" stroke-width="2"/>
      <circle cx="32" cy="26" r="3.6" fill="#FFFFFF" stroke="{color}" stroke-width="2"/>
      <circle cx="32" cy="40" r="3.6" fill="#FFFFFF" stroke="{color}" stroke-width="2"/>
      <circle cx="47" cy="26" r="4.2" fill="{color}"/>
    </svg>'''


def icon_queue_bars(fill="#0EA5E9"):
    """Compact 3-slot CPU queue icon."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 28">
      <rect x="2" y="2" width="32" height="24" rx="4" fill="#FFFFFF" stroke="#475569" stroke-width="1.8"/>
      <rect x="6" y="7" width="24" height="3.8" rx="1" fill="{fill}"/>
      <rect x="6" y="13" width="18" height="3.8" rx="1" fill="{fill}"/>
      <rect x="6" y="19" width="12" height="3.8" rx="1" fill="#94A3B8"/>
    </svg>'''


def icon_pin_centroid(color="#7C3AED"):
    """K-means++ cluster centroid star-pin icon."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 34">
      <path d="M15 2 C8 2 3 7.5 3 14 C3 22 15 32 15 32 C15 32 27 22 27 14 C27 7.5 22 2 15 2 Z" fill="#F5F3FF" stroke="{color}" stroke-width="2.2"/>
      <circle cx="15" cy="13.5" r="4.2" fill="{color}"/>
    </svg>'''


def badge_shield_ok():
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 34 38">
      <path d="M17 2 L31 7.5 V18.5 C31 27 25 32.5 17 36 C9 32.5 3 27 3 18.5 V7.5 Z" fill="#16A34A" stroke="#14532D" stroke-width="1.4"/>
      <polyline points="10.5,19 15,23.5 24,14" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''


def badge_fault_x():
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 34 34">
      <circle cx="17" cy="17" r="14.5" fill="#DC2626" stroke="#7F1D1D" stroke-width="1.4"/>
      <line x1="11" y1="11" x2="23" y2="23" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>
      <line x1="23" y1="11" x2="11" y2="23" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>
    </svg>'''


def icon_task_burst():
    """Small envelope/task packet badge for bursty IoT tasks."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 24">
      <rect x="2" y="2" width="28" height="20" rx="3" fill="#FEF3C7" stroke="#D97706" stroke-width="2"/>
      <polyline points="3,4 16,13.5 29,4" fill="none" stroke="#D97706" stroke-width="2" stroke-linejoin="round"/>
    </svg>'''


def svg_b64_uri(svg_str):
    b64 = base64.b64encode(svg_str.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def inline_icon(svg_str, x, y, w, h):
    vb = svg_str.split('viewBox="')[1].split('"')[0].split()
    vw, vh = float(vb[2]), float(vb[3])
    sx, sy = w / vw, h / vh
    inner = svg_str.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f'<g transform="translate({x},{y}) scale({sx:.4f},{sy:.4f})">{inner}</g>'


# ==============================================================================
# BUILD ORIGINAL SELF-EXPLANATORY ARCHITECTURE SVG (1040 x 560)
# ==============================================================================
def build_architecture_svg():
    uav_ok = icon_uav("#1E3A8A")
    uav_bad = icon_uav("#991B1B")
    iot_b = icon_iot("#2563EB")
    iot_g = icon_iot("#0D9488")
    tower = icon_ca_tower("#B45309")
    brain = icon_ctde_brain("#4338CA")
    q_ok = icon_queue_bars("#0284C7")
    q_bad = icon_queue_bars("#EF4444")
    pin = icon_pin_centroid("#7C3AED")
    sh_ok = badge_shield_ok()
    fl_x = badge_fault_x()
    pkt = icon_task_burst()

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="560" viewBox="0 0 1040 560" font-family="Liberation Sans, Arial, sans-serif">
  <defs>
    <marker id="arrGreen" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#16A34A"/>
    </marker>
    <marker id="arrRed" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#DC2626"/>
    </marker>
    <marker id="arrTeal" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#0D9488"/>
    </marker>
    <marker id="arrPurple" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#7C3AED"/>
    </marker>
    <marker id="arrIndigo" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#4338CA"/>
    </marker>
    <marker id="arrAmber" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#B45309"/>
    </marker>
    <linearGradient id="coneBlue" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#3B82F6" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#3B82F6" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="coneRed" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#EF4444" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#EF4444" stop-opacity="0.01"/>
    </linearGradient>
  </defs>

  <rect width="1040" height="560" fill="#FFFFFF"/>

  <!-- Subtle Horizontal Perspective Horizon Dividing Ground Field -->
  <line x1="25" y1="308" x2="1015" y2="308" stroke="#E2E8F0" stroke-width="1.2" stroke-dasharray="6,6"/>
  <text x="26" y="299" text-anchor="start" font-size="10.0" font-weight="bold" fill="#94A3B8">AERIAL SPACE</text>
  <text x="26" y="322" text-anchor="start" font-size="10.0" font-weight="bold" fill="#94A3B8">GROUND FIELD</text>

  <!-- ========================================================= -->
  <!-- 1. WIRELESS RADIO COVERAGE CONES FROM UAVs TO CLUSTERS    -->
  <!-- ========================================================= -->
  <!-- UAV-1 Coverage Cone (Cluster 1) -->
  <polygon points="210,192 58,426 356,426" fill="url(#coneBlue)" stroke="#93C5FD" stroke-width="1" stroke-dasharray="4,3"/>
  <!-- UAV-2 Coverage Cone (Faulted - Cluster 2) -->
  <polygon points="518,192 385,426 648,426" fill="url(#coneRed)" stroke="#FCA5A5" stroke-width="1" stroke-dasharray="4,3"/>
  <!-- UAV-3 Coverage Cone (Overlapping Cluster 2/3) -->
  <polygon points="815,192 602,426 985,426" fill="url(#coneBlue)" stroke="#93C5FD" stroke-width="1" stroke-dasharray="4,3"/>

  <!-- ========================================================= -->
  <!-- 2. GROUND SPATIAL K-MEANS++ CLUSTERS & IoT SENSORS        -->
  <!-- ========================================================= -->
  <!-- Cluster 1 (Left) -->
  <ellipse cx="205" cy="430" rx="160" ry="68" fill="#F8FAFC" stroke="#7C3AED" stroke-width="1.6" stroke-dasharray="5,3"/>
  {inline_icon(pin, 192, 412, 24, 28)}
  <text x="204" y="452" text-anchor="middle" font-size="11" font-weight="bold" fill="#6D28D9">Cluster 1 Centroid</text>

  <!-- Cluster 2 (Center - Fault Failover Demo) -->
  <ellipse cx="520" cy="432" rx="156" ry="66" fill="#F8FAFC" stroke="#7C3AED" stroke-width="1.6" stroke-dasharray="5,3"/>
  {inline_icon(pin, 508, 412, 24, 28)}
  <text x="520" y="451" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#6D28D9">Cluster 2</text>
  <text x="520" y="464" text-anchor="middle" font-size="10" fill="#6D28D9">(Centroid)</text>

  <!-- Cluster 3 (Right) -->
  <ellipse cx="835" cy="430" rx="154" ry="68" fill="#F8FAFC" stroke="#7C3AED" stroke-width="1.6" stroke-dasharray="5,3"/>
  {inline_icon(pin, 823, 412, 24, 28)}
  <text x="835" y="452" text-anchor="middle" font-size="11" font-weight="bold" fill="#6D28D9">Cluster C Centroid</text>

  <!-- IoT Sensor Icons inside clusters -->
  {inline_icon(iot_b, 86, 405, 38, 42)}
  {inline_icon(pkt, 120, 398, 22, 17)}
  <text x="105" y="459" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E40AF">IoT Sensor</text>

  {inline_icon(iot_b, 272, 405, 38, 42)}
  <text x="291" y="459" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E40AF">IoT Sensor</text>

  {inline_icon(iot_g, 405, 406, 38, 42)}
  {inline_icon(pkt, 439, 398, 22, 17)}
  <text x="424" y="460" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0F766E">IoT Sensor</text>

  {inline_icon(iot_g, 594, 406, 38, 42)}
  <text x="613" y="460" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0F766E">Rerouted Node</text>

  {inline_icon(iot_b, 722, 405, 38, 42)}
  {inline_icon(pkt, 756, 398, 22, 17)}
  <text x="741" y="459" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E40AF">IoT Sensor</text>

  {inline_icon(iot_b, 902, 405, 38, 42)}
  <text x="921" y="459" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E40AF">IoT Sensor</text>

  <!-- ========================================================= -->
  <!-- 3. CONTROL & TRUST ENTITIES (TOP PLANE: NO HEAVY BOXES)   -->
  <!-- ========================================================= -->
  <!-- Top Left: Ground Trust & Fault Authority -->
  {inline_icon(tower, 42, 20, 56, 62)}
  <text x="108" y="38" font-size="12.5" font-weight="bold" fill="#92400E">Ground Controller</text>
  <text x="108" y="54" font-size="11" fill="#B45309">Issues Certs &amp; Checks Faults</text>
  {inline_icon(sh_ok, 108, 60, 22, 24)}
  <text x="135" y="76" font-size="10.5" font-weight="bold" fill="#15803D">Trusted</text>
  {inline_icon(fl_x, 188, 61, 21, 21)}
  <text x="214" y="76" font-size="10.5" font-weight="bold" fill="#DC2626">Faulted</text>

  <!-- Top Center-Right: Centralized CTDE MAPPO Critic -->
  {inline_icon(brain, 486, 18, 64, 52)}
  <text x="560" y="37" font-size="12.5" font-weight="bold" fill="#312E81">Centralized CTDE Critic</text>
  <text x="560" y="53" font-size="11" fill="#4338CA">Trains Cooperative Actor Policies</text>
  <text x="560" y="68" font-size="10.5" font-style="italic" fill="#64748B">(Offline Training Only)</text>

  <!-- Top Far-Right: Offline K-Means++ Waypoint Generator -->
  {inline_icon(pin, 822, 22, 28, 32)}
  <text x="858" y="37" font-size="12.5" font-weight="bold" fill="#5B21B6">K-Means++ Planner</text>
  <text x="858" y="53" font-size="11" fill="#6D28D9">Fixed Non-Exclusive Nav Targets</text>

  <!-- ========================================================= -->
  <!-- 4. INTER-UAV U2U COORDINATION & FLY-THEN-HOVER WAYPOINTS  -->
  <!-- ========================================================= -->
  <!-- U2U Safe Coordination Links between UAVs -->
  <line x1="258" y1="154" x2="468" y2="154" stroke="#1E3A5F" stroke-width="2" stroke-dasharray="5,4"/>
  <rect x="314" y="142" width="98" height="22" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1"/>
  <text x="363" y="157" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E3A5F">U2U Link (d_safe)</text>

  <line x1="568" y1="154" x2="765" y2="154" stroke="#1E3A5F" stroke-width="2" stroke-dasharray="5,4"/>
  <rect x="618" y="142" width="98" height="22" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1"/>
  <text x="667" y="157" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E3A5F">U2U Link (d_safe)</text>

  <!-- Waypoint Navigation Motion Arc on UAV-1 -->
  <path d="M 100 132 Q 150 112 200 136" fill="none" stroke="#7C3AED" stroke-width="1.9" stroke-dasharray="4,3" marker-end="url(#arrPurple)"/>
  <text x="132" y="114" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#6D28D9">Cluster Guidance</text>

  <!-- K-Means++ Planner -> Cluster Centroids -->
  <path d="M 852 60 Q 985 160 985 330 Q 985 370 946 376" fill="none" stroke="#7C3AED" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrPurple)"/>
  <rect x="945" y="242" width="60" height="28" rx="4" fill="#FFFFFF" opacity="0.95"/>
  <text x="975" y="254" text-anchor="middle" font-size="10" font-weight="bold" fill="#6D28D9">Offline</text>
  <text x="975" y="266" text-anchor="middle" font-size="10" font-weight="bold" fill="#6D28D9">Clusters</text>

  <!-- CTDE Training Arrows (Brain -> UAVs) -->
  <path d="M 498 70 Q 330 98 228 134" fill="none" stroke="#4338CA" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrIndigo)"/>
  <line x1="518" y1="70" x2="518" y2="128" stroke="#4338CA" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrIndigo)"/>
  <path d="M 548 70 Q 690 98 796 134" fill="none" stroke="#4338CA" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#arrIndigo)"/>

  <!-- Trust Authority Arrow -> UAVs -->
  <path d="M 98 86 Q 145 108 182 136" fill="none" stroke="#B45309" stroke-width="1.8" marker-end="url(#arrAmber)"/>
  <path d="M 110 86 Q 315 104 494 134" fill="none" stroke="#B45309" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arrAmber)"/>

  <!-- ========================================================= -->
  <!-- 5. A2G OFFLOADING, MASKING & CROSS-CLUSTER RECOVERY LINKS -->
  <!-- ========================================================= -->
  <!-- Cluster 1 -> UAV-1 (Valid Offloads) -->
  <line x1="112" y1="400" x2="190" y2="205" stroke="#16A34A" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arrGreen)"/>
  {inline_icon(sh_ok, 140, 290, 24, 27)}
  <line x1="286" y1="400" x2="228" y2="205" stroke="#16A34A" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arrGreen)"/>
  {inline_icon(sh_ok, 246, 290, 24, 27)}
  <rect x="114" y="334" width="68" height="17" rx="3" fill="#F0FDF4" opacity="0.92"/>
  <text x="148" y="346" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#15803D">Task Offload</text>

  <!-- Cluster 2 -> UAV-2 (Blocked by Binary Action Mask!) -->
  <line x1="432" y1="400" x2="498" y2="208" stroke="#DC2626" stroke-width="2.1" stroke-dasharray="4,4"/>
  {inline_icon(fl_x, 456, 290, 24, 24)}
  <rect x="372" y="324" width="96" height="18" rx="3" fill="#FEF2F2"/>
  <text x="420" y="337" text-anchor="middle" font-size="10.2" font-weight="bold" fill="#DC2626">Masked / Blocked</text>

  <!-- Cross-Cluster Failover: Cluster 2 IoT -> Healthy UAV-3 -->
  <path d="M 615 402 Q 688 312 792 206" fill="none" stroke="#0D9488" stroke-width="2.4" marker-end="url(#arrTeal)"/>
  <rect x="614" y="294" width="136" height="20" rx="4" fill="#F0FDFA" stroke="#5EEAD4" stroke-width="1"/>
  <text x="682" y="308" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#0F766E">Cross-Cluster Recovery</text>

  <!-- Cluster 3 -> UAV-3 (Valid Offloads) -->
  <line x1="748" y1="400" x2="808" y2="205" stroke="#16A34A" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arrGreen)"/>
  {inline_icon(sh_ok, 766, 290, 24, 27)}
  <line x1="914" y1="400" x2="838" y2="205" stroke="#16A34A" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arrGreen)"/>
  {inline_icon(sh_ok, 864, 290, 24, 27)}

  <!-- ========================================================= -->
  <!-- 6. UAV ICONS WITH MICRO-QUEUE & TRUST/FAULT BADGES        -->
  <!-- ========================================================= -->
  <!-- UAV-1 (Active & Eligible) -->
  {inline_icon(uav_ok, 165, 134, 92, 54)}
  {inline_icon(sh_ok, 246, 128, 26, 29)}
  {inline_icon(q_ok, 122, 162, 34, 26)}
  <text x="210" y="204" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#1E3A8A">UAV-1 (Active)</text>
  <text x="139" y="198" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#0284C7">CPU Q</text>

  <!-- UAV-2 (Faulted / Cert Expired) -->
  {inline_icon(uav_bad, 472, 134, 92, 54)}
  {inline_icon(fl_x, 554, 128, 25, 25)}
  {inline_icon(q_bad, 434, 168, 34, 26)}
  <text x="518" y="204" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#DC2626">UAV-2 (Fault / Expired)</text>

  <!-- UAV-3 (Active Neighbor) -->
  {inline_icon(uav_ok, 770, 134, 92, 54)}
  {inline_icon(sh_ok, 852, 128, 26, 29)}
  {inline_icon(q_ok, 874, 162, 34, 26)}
  <text x="815" y="204" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#1E3A8A">UAV-3 (Eligible)</text>
  <text x="891" y="198" text-anchor="middle" font-size="9.5" font-weight="bold" fill="#0284C7">CPU Q</text>

  <!-- ========================================================= -->
  <!-- 7. CLEAN BOTTOM ICON LEGEND BAR                           -->
  <!-- ========================================================= -->
  <rect x="28" y="516" width="984" height="32" rx="6" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>
  {inline_icon(uav_ok, 42, 521, 34, 20)}
  <text x="82" y="536" font-size="10.5" font-weight="bold" fill="#1E293B">UAV-MEC Server</text>

  {inline_icon(iot_b, 188, 521, 18, 20)}
  <text x="212" y="536" font-size="10.5" font-weight="bold" fill="#1E293B">IoT Sensor</text>

  {inline_icon(pin, 286, 521, 16, 20)}
  <text x="308" y="536" font-size="10.5" font-weight="bold" fill="#1E293B">Cluster Target</text>

  {inline_icon(q_ok, 400, 522, 24, 18)}
  <text x="430" y="536" font-size="10.5" font-weight="bold" fill="#1E293B">CPU Queue</text>

  {inline_icon(sh_ok, 506, 521, 18, 20)}
  <text x="530" y="536" font-size="10.5" font-weight="bold" fill="#15803D">Valid Offload</text>

  {inline_icon(fl_x, 620, 522, 18, 18)}
  <text x="644" y="536" font-size="10.5" font-weight="bold" fill="#DC2626">Masked / Fault</text>

  <line x1="742" y1="532" x2="774" y2="532" stroke="#0D9488" stroke-width="2.4" marker-end="url(#arrTeal)"/>
  <text x="782" y="536" font-size="10.5" font-weight="bold" fill="#0F766E">Failover</text>

  <line x1="846" y1="532" x2="878" y2="532" stroke="#4338CA" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#arrIndigo)"/>
  <text x="886" y="536" font-size="10.5" font-weight="bold" fill="#4338CA">CTDE Training</text>
</svg>'''

    svg_path = os.path.join(OUT_DIR, "fig_architecture_drawio.svg")
    with open(svg_path, "w") as f:
        f.write(svg)
    return svg_path, {
        "uav_ok": svg_b64_uri(uav_ok),
        "uav_bad": svg_b64_uri(uav_bad),
        "iot_b": svg_b64_uri(iot_b),
        "iot_g": svg_b64_uri(iot_g),
        "tower": svg_b64_uri(tower),
        "brain": svg_b64_uri(brain),
        "q_ok": svg_b64_uri(q_ok),
        "pin": svg_b64_uri(pin),
        "sh_ok": svg_b64_uri(sh_ok),
        "fl_x": svg_b64_uri(fl_x),
    }


def render_svg_to_png_and_pdf(svg_path):
    html_tmp = "/tmp/arch_drawio_orig.html"
    png_path = os.path.join(OUT_DIR, "fig_architecture_drawio.png")
    pdf_path = os.path.join(OUT_DIR, "fig_architecture_drawio.pdf")
    with open(svg_path, "r") as f:
        svg_txt = f.read()
    html_doc = (
        '<!DOCTYPE html><html><body style="margin:0;padding:0;background:#ffffff;overflow:hidden;">'
        f'{svg_txt}</body></html>'
    )
    with open(html_tmp, "w") as f:
        f.write(html_doc)

    cmd = [
        "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
        "--force-device-scale-factor=3", "--window-size=1040,560",
        f"--screenshot={png_path}", html_tmp
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(html_tmp)

    from PIL import Image
    with Image.open(png_path) as im:
        im.convert("RGB").save(pdf_path, "PDF", resolution=300.0)
    print(f"Rendered original architecture diagram: {png_path}")


def build_drawio_xml(icons):
    """Export matching editable .drawio XML file openable in app.diagrams.net."""
    def cell(cid, val, style, x, y, w, h, parent="1"):
        v = html.escape(val, quote=True)
        return (
            f'        <mxCell id="{cid}" value="{v}" style="{html.escape(style, quote=True)}" '
            f'vertex="1" parent="{parent}">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>\n'
            f'        </mxCell>'
        )

    def edge(cid, val, style, src, tgt, parent="1"):
        v = html.escape(val, quote=True)
        return (
            f'        <mxCell id="{cid}" value="{v}" style="{html.escape(style, quote=True)}" '
            f'edge="1" parent="{parent}" source="{src}" target="{tgt}">\n'
            f'          <mxGeometry relative="1" as="geometry"/>\n'
            f'        </mxCell>'
        )

    cells = []
    # Top Control Plane Icons
    cells.append(cell("ca", "Ground Controller (CA)", f"shape=image;image={icons['tower']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#92400E;", 42, 20, 56, 62))
    cells.append(cell("critic", "Centralized CTDE Critic", f"shape=image;image={icons['brain']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#312E81;", 486, 18, 64, 52))
    cells.append(cell("kplan", "K-Means++ Planner", f"shape=image;image={icons['pin']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#5B21B6;", 822, 22, 28, 32))

    # UAV Icons
    cells.append(cell("u1", "UAV-1 (Active)", f"shape=image;image={icons['uav_ok']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E3A8A;", 165, 134, 92, 54))
    cells.append(cell("u2", "UAV-2 (Fault / Expired)", f"shape=image;image={icons['uav_bad']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#DC2626;", 472, 134, 92, 54))
    cells.append(cell("u3", "UAV-3 (Eligible)", f"shape=image;image={icons['uav_ok']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E3A8A;", 770, 134, 92, 54))

    # Clusters + IoT Sensors
    cells.append(cell("cl1", "Cluster 1 Centroid", "ellipse;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#7C3AED;dashed=1;strokeWidth=1.5;verticalAlign=bottom;fontStyle=1;fontColor=#6D28D9;", 45, 362, 320, 136))
    cells.append(cell("cl2", "Cluster 2 Centroid", "ellipse;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#7C3AED;dashed=1;strokeWidth=1.5;verticalAlign=bottom;fontStyle=1;fontColor=#6D28D9;", 375, 366, 290, 132))
    cells.append(cell("cl3", "Cluster C Centroid", "ellipse;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#7C3AED;dashed=1;strokeWidth=1.5;verticalAlign=bottom;fontStyle=1;fontColor=#6D28D9;", 672, 362, 316, 136))

    cells.append(cell("d1", "IoT Sensor", f"shape=image;image={icons['iot_b']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E40AF;", 86, 405, 38, 42))
    cells.append(cell("d2", "IoT Sensor", f"shape=image;image={icons['iot_b']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E40AF;", 272, 405, 38, 42))
    cells.append(cell("d3", "IoT Sensor", f"shape=image;image={icons['iot_g']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#0F766E;", 428, 406, 38, 42))
    cells.append(cell("d4", "Rerouted Node", f"shape=image;image={icons['iot_g']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#0F766E;", 574, 406, 38, 42))
    cells.append(cell("d5", "IoT Sensor", f"shape=image;image={icons['iot_b']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E40AF;", 718, 405, 38, 42))
    cells.append(cell("d6", "IoT Sensor", f"shape=image;image={icons['iot_b']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E40AF;", 898, 405, 38, 42))

    # Edges
    cells.append(edge("e_u12", "U2U (d_safe)", "endArrow=none;dashed=1;strokeColor=#1E3A5F;strokeWidth=2;", "u1", "u2"))
    cells.append(edge("e_u23", "U2U (d_safe)", "endArrow=none;dashed=1;strokeColor=#1E3A5F;strokeWidth=2;", "u2", "u3"))
    cells.append(edge("e_ca1", "Cert/Fault", "endArrow=block;strokeColor=#B45309;strokeWidth=1.8;", "ca", "u1"))
    cells.append(edge("e_cr1", "", "endArrow=block;dashed=1;strokeColor=#4338CA;strokeWidth=1.6;", "critic", "u1"))
    cells.append(edge("e_cr2", "", "endArrow=block;dashed=1;strokeColor=#4338CA;strokeWidth=1.6;", "critic", "u2"))
    cells.append(edge("e_cr3", "", "endArrow=block;dashed=1;strokeColor=#4338CA;strokeWidth=1.6;", "critic", "u3"))
    cells.append(edge("e_o1", "Offload", "endArrow=block;dashed=1;strokeColor=#16A34A;strokeWidth=2;", "d1", "u1"))
    cells.append(edge("e_o2", "", "endArrow=block;dashed=1;strokeColor=#16A34A;strokeWidth=2;", "d2", "u1"))
    cells.append(edge("e_blk", "Blocked", "endArrow=none;dashed=1;strokeColor=#DC2626;strokeWidth=2;fontColor=#DC2626;", "d3", "u2"))
    cells.append(edge("e_rec", "Cross-Cluster Recovery", "endArrow=block;strokeColor=#0D9488;strokeWidth=2.2;fontColor=#0F766E;", "d4", "u3"))
    cells.append(edge("e_o5", "", "endArrow=block;dashed=1;strokeColor=#16A34A;strokeWidth=2;", "d5", "u3"))
    cells.append(edge("e_o6", "", "endArrow=block;dashed=1;strokeColor=#16A34A;strokeWidth=2;", "d6", "u3"))

    drawio_xml = f'''<mxfile host="app.diagrams.net" modified="2026-11-30T10:10:00.000Z" agent="TF-MAPPO" version="24.0.0">
  <diagram id="tf-mappo-arch-orig" name="TF-MAPPO Architecture">
    <mxGraphModel dx="1100" dy="620" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1060" pageHeight="580" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
{chr(10).join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''
    drawio_path = os.path.join(OUT_DIR, "system_architecture.drawio")
    with open(drawio_path, "w") as f:
        f.write(drawio_xml)
    print(f"Saved editable draw.io XML: {drawio_path}")


if __name__ == "__main__":
    svg_path, icons = build_architecture_svg()
    render_svg_to_png_and_pdf(svg_path)
    build_drawio_xml(icons)
