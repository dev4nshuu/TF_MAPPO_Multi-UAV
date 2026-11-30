"""
Generate an authentic manual draw.io (.drawio XML) + crisp high-DPI vector SVG/PNG
Three-Tier Trust- and Fault-Aware Multi-UAV MEC Architecture Diagram.
"""

import base64
import html
import os
import subprocess

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "plots")
os.makedirs(OUT_DIR, exist_ok=True)


# ==============================================================================
# CRISP FLAT VECTOR ICONS (Used identically in both SVG render & .drawio XML)
# ==============================================================================
def icon_drone(color="#1D4ED8"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 42">
      <line x1="12" y1="10" x2="52" y2="30" stroke="{color}" stroke-width="3.2" stroke-linecap="round"/>
      <line x1="52" y1="10" x2="12" y2="30" stroke="{color}" stroke-width="3.2" stroke-linecap="round"/>
      <ellipse cx="12" cy="9" rx="10" ry="3.2" fill="none" stroke="{color}" stroke-width="2.2"/>
      <ellipse cx="52" cy="9" rx="10" ry="3.2" fill="none" stroke="{color}" stroke-width="2.2"/>
      <ellipse cx="12" cy="31" rx="10" ry="3.2" fill="none" stroke="{color}" stroke-width="2.2"/>
      <ellipse cx="52" cy="31" rx="10" ry="3.2" fill="none" stroke="{color}" stroke-width="2.2"/>
      <rect x="23" y="13" width="18" height="14" rx="4" fill="{color}"/>
      <circle cx="32" cy="20" r="3" fill="#FFFFFF"/>
    </svg>'''


def icon_tower(color="#B45309"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 56">
      <circle cx="24" cy="11" r="3.5" fill="{color}"/>
      <path d="M16 17 A11 11 0 0 1 16 5 M32 5 A11 11 0 0 1 32 17" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>
      <path d="M11 21 A17 17 0 0 1 11 1 M37 1 A17 17 0 0 1 37 21" fill="none" stroke="{color}" stroke-width="2.0" stroke-linecap="round"/>
      <polygon points="24,15 13,52 35,52" fill="none" stroke="{color}" stroke-width="2.8" stroke-linejoin="round"/>
      <line x1="17" y1="34" x2="31" y2="34" stroke="{color}" stroke-width="2.2"/>
      <line x1="15" y1="43" x2="33" y2="43" stroke="{color}" stroke-width="2.2"/>
      <line x1="8" y1="52" x2="40" y2="52" stroke="{color}" stroke-width="2.8" stroke-linecap="round"/>
    </svg>'''


def icon_shield(color="#047857"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 46">
      <path d="M20 3 L35 9 V22 C35 32 28 39 20 43 C12 39 5 32 5 22 V9 Z" fill="#ECFDF5" stroke="{color}" stroke-width="2.6"/>
      <polyline points="13,22 18,27 28,16" fill="none" stroke="{color}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''


def icon_cluster(color="#6D28D9"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
      <circle cx="15" cy="17" r="9.5" fill="#EDE9FE" stroke="{color}" stroke-width="1.8" stroke-dasharray="3,2"/>
      <circle cx="34" cy="18" r="9.5" fill="#EDE9FE" stroke="{color}" stroke-width="1.8" stroke-dasharray="3,2"/>
      <circle cx="24" cy="33" r="9.5" fill="#EDE9FE" stroke="{color}" stroke-width="1.8" stroke-dasharray="3,2"/>
      <circle cx="15" cy="17" r="2.8" fill="{color}"/>
      <circle cx="34" cy="18" r="2.8" fill="{color}"/>
      <circle cx="24" cy="33" r="2.8" fill="{color}"/>
    </svg>'''


def icon_neural(color="#C2410C"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 52 44">
      <line x1="10" y1="10" x2="26" y2="8" stroke="{color}" stroke-width="1.6" opacity="0.65"/>
      <line x1="10" y1="10" x2="26" y2="22" stroke="{color}" stroke-width="1.6" opacity="0.65"/>
      <line x1="10" y1="34" x2="26" y2="22" stroke="{color}" stroke-width="1.6" opacity="0.65"/>
      <line x1="10" y1="34" x2="26" y2="36" stroke="{color}" stroke-width="1.6" opacity="0.65"/>
      <line x1="26" y1="8" x2="42" y2="22" stroke="{color}" stroke-width="1.8" opacity="0.75"/>
      <line x1="26" y1="22" x2="42" y2="22" stroke="{color}" stroke-width="1.8" opacity="0.75"/>
      <line x1="26" y1="36" x2="42" y2="22" stroke="{color}" stroke-width="1.8" opacity="0.75"/>
      <circle cx="10" cy="10" r="4" fill="#FFF7ED" stroke="{color}" stroke-width="2"/>
      <circle cx="10" cy="34" r="4" fill="#FFF7ED" stroke="{color}" stroke-width="2"/>
      <circle cx="26" cy="8" r="4" fill="#FFF7ED" stroke="{color}" stroke-width="2"/>
      <circle cx="26" cy="22" r="4" fill="#FFF7ED" stroke="{color}" stroke-width="2"/>
      <circle cx="26" cy="36" r="4" fill="#FFF7ED" stroke="{color}" stroke-width="2"/>
      <circle cx="42" cy="22" r="4.5" fill="{color}" stroke="{color}" stroke-width="2"/>
    </svg>'''


def icon_iot_sensor(color="#15803D"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36">
      <rect x="10" y="13" width="16" height="16" rx="3" fill="#FFFFFF" stroke="{color}" stroke-width="2.2"/>
      <rect x="14" y="17" width="8" height="8" rx="1" fill="{color}"/>
      <line x1="6" y1="18" x2="10" y2="18" stroke="{color}" stroke-width="2"/>
      <line x1="6" y1="24" x2="10" y2="24" stroke="{color}" stroke-width="2"/>
      <line x1="26" y1="18" x2="30" y2="18" stroke="{color}" stroke-width="2"/>
      <line x1="26" y1="24" x2="30" y2="24" stroke="{color}" stroke-width="2"/>
      <path d="M12 9 A9 9 0 0 1 24 9" fill="none" stroke="{color}" stroke-width="2.0" stroke-linecap="round"/>
      <path d="M9 6 A13 13 0 0 1 27 6" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>
    </svg>'''


def svg_b64_uri(svg_str):
    b64 = base64.b64encode(svg_str.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


# ==============================================================================
# BUILD CLEAN MANUAL TECHNICAL ARCHITECTURE SVG (1140 x 620)
# ==============================================================================
def build_architecture_svg():
    # Embed helper inline icons positioned cleanly with <g transform="...">
    def inline_icon(svg_str, x, y, w, h):
        # Extract viewBox
        vb = svg_str.split('viewBox="')[1].split('"')[0].split()
        vw, vh = float(vb[2]), float(vb[3])
        sx, sy = w / vw, h / vh
        inner = svg_str.split(">", 1)[1].rsplit("</svg>", 1)[0]
        return f'<g transform="translate({x},{y}) scale({sx:.4f},{sy:.4f})">{inner}</g>'

    drone_blue = icon_drone("#1D4ED8")
    drone_red = icon_drone("#B91C1C")
    tower_svg = icon_tower("#B45309")
    shield_svg = icon_shield("#047857")
    cluster_svg = icon_cluster("#6D28D9")
    neural_svg = icon_neural("#C2410C")
    iot_green = icon_iot_sensor("#15803D")
    iot_teal = icon_iot_sensor("#0F766E")

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="625" viewBox="0 0 1140 625" font-family="Liberation Sans, Arial, sans-serif">
  <defs>
    <marker id="arrBlue" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto">
      <polygon points="0 0, 9 3.5, 0 7" fill="#1D4ED8"/>
    </marker>
    <marker id="arrDark" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto">
      <polygon points="0 0, 9 3.5, 0 7" fill="#334155"/>
    </marker>
    <marker id="arrOrange" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto">
      <polygon points="0 0, 9 3.5, 0 7" fill="#C2410C"/>
    </marker>
    <marker id="arrPurple" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto">
      <polygon points="0 0, 9 3.5, 0 7" fill="#6D28D9"/>
    </marker>
    <marker id="arrAmber" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto">
      <polygon points="0 0, 9 3.5, 0 7" fill="#B45309"/>
    </marker>
    <marker id="arrTeal" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto">
      <polygon points="0 0, 9 3.5, 0 7" fill="#0F766E"/>
    </marker>
    <marker id="arrTealBoth" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
      <polygon points="0 0, 8 3, 0 6" fill="#0284C7"/>
    </marker>
  </defs>

  <rect width="1140" height="625" fill="#FFFFFF"/>

  <!-- ========================================================= -->
  <!-- TIER 1: CONTROL, CLUSTERING & TRUST AUTHORITY PLANE       -->
  <!-- ========================================================= -->
  <rect x="18" y="14" width="1104" height="110" rx="8" fill="#FFFBF2" stroke="#D97706" stroke-width="1.6" stroke-dasharray="7,4"/>
  <rect x="30" y="5" width="470" height="20" rx="4" fill="#FEF3C7" stroke="#D97706" stroke-width="1.1"/>
  <text x="40" y="19" font-size="11" font-weight="bold" fill="#92400E">TIER 1 — OFFLINE PLANNING, CTDE TRAINING &amp; TRUST AUTHORITY</text>

  <!-- Box 1A: K-means++ Planner -->
  <rect x="32" y="36" width="326" height="76" rx="6" fill="#F5F3FF" stroke="#6D28D9" stroke-width="1.6"/>
  {inline_icon(cluster_svg, 42, 50, 48, 48)}
  <text x="100" y="56" font-size="12.5" font-weight="bold" fill="#4C1D95">Pre-Deployment K-Means++ Planner</text>
  <text x="100" y="74" font-size="11" fill="#374151">• Partition N=100 IoT nodes (20 restarts)</text>
  <text x="100" y="90" font-size="11" fill="#374151">• Select C_geo = 6 (R_plan = 250 m)</text>
  <text x="100" y="105" font-size="10.5" font-style="italic" fill="#5B21B6">Provides non-exclusive navigation targets {{z_c}}</text>

  <!-- Box 1B: Centralized CTDE Critic -->
  <rect x="394" y="36" width="346" height="76" rx="6" fill="#FFF7ED" stroke="#C2410C" stroke-width="1.6"/>
  {inline_icon(neural_svg, 405, 52, 52, 44)}
  <text x="466" y="56" font-size="12.5" font-weight="bold" fill="#9A3412">Centralized Critic &amp; CTDE Trainer</text>
  <text x="466" y="74" font-size="11" fill="#374151">• Global State s(t) → 512-d Critic V_φ(s)</text>
  <text x="466" y="90" font-size="11" fill="#374151">• Computes GAE &amp; Clipped PPO updates</text>
  <text x="466" y="105" font-size="10.5" font-style="italic" fill="#9A3412">(Used during training only; disabled in flight)</text>

  <!-- Box 1C: Trusted Ground Controller -->
  <rect x="776" y="36" width="332" height="76" rx="6" fill="#FEF3C7" stroke="#B45309" stroke-width="1.6"/>
  {inline_icon(tower_svg, 788, 48, 46, 52)}
  <text x="844" y="56" font-size="12.5" font-weight="bold" fill="#78350F">Trusted Ground Controller (CA)</text>
  <text x="844" y="74" font-size="11" fill="#374151">• Signed Certificates τ_m(t) ∈ {{0, 1}} (400 slots)</text>
  <text x="844" y="90" font-size="11" fill="#374151">• Hardware Fault Status φ_m(t) ∈ {{0, 1}}</text>
  <text x="844" y="105" font-size="11" font-weight="bold" fill="#92400E">• Decoupled Eligibility: e_m(t) = τ_m(t) · φ_m(t)</text>

  <!-- ========================================================= -->
  <!-- TIER 2: AERIAL MEC LAYER (M = 5 ROTARY-WING UAVs)         -->
  <!-- ========================================================= -->
  <rect x="18" y="168" width="1104" height="202" rx="8" fill="#F8FAFC" stroke="#1D4ED8" stroke-width="1.6" stroke-dasharray="7,4"/>

  <!-- UAV-1 Card (Eligible) -->
  <rect x="30" y="196" width="302" height="160" rx="7" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.8"/>
  {inline_icon(drone_blue, 42, 204, 62, 40)}
  {inline_icon(shield_svg, 286, 204, 34, 38)}
  <text x="112" y="219" font-size="13" font-weight="bold" fill="#1E3A8A">UAV-1 (Active &amp; Trusted)</text>
  <text x="112" y="236" font-size="11" font-weight="bold" fill="#047857">τ₁ = 1, φ₁ = 1  ⇒  Eligible (e₁ = 1)</text>
  <rect x="42" y="250" width="278" height="28" rx="4" fill="#FFFFFF" stroke="#93C5FD" stroke-width="1.2"/>
  <text x="181" y="268" text-anchor="middle" font-size="10.5" fill="#1E293B">256-d Shared Actor (Target, Move, CPU, Admit, Link)</text>
  <rect x="42" y="284" width="134" height="30" rx="4" fill="#DBEAFE" stroke="#3B82F6" stroke-width="1.2"/>
  <text x="109" y="303" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E40AF">Action Mask M₁(t)</text>
  <rect x="186" y="284" width="134" height="30" rx="4" fill="#DCFCE7" stroke="#22C55E" stroke-width="1.2"/>
  <text x="253" y="303" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#166534">CPU Queue Q₁(t)</text>
  <text x="181" y="336" text-anchor="middle" font-size="10" fill="#334155">Links ≤ K_comm = 8 | EDF | Batt ≥ 500 J</text>

  <!-- UAV-2 Card (Faulted / Cert Expired) -->
  <rect x="412" y="196" width="308" height="160" rx="7" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.8"/>
  {inline_icon(drone_red, 424, 204, 62, 40)}
  <circle cx="694" cy="222" r="15" fill="#FEE2E2" stroke="#DC2626" stroke-width="2.2"/>
  <line x1="687" y1="215" x2="701" y2="229" stroke="#B91C1C" stroke-width="2.8" stroke-linecap="round"/>
  <line x1="701" y1="215" x2="687" y2="229" stroke="#B91C1C" stroke-width="2.8" stroke-linecap="round"/>
  <text x="494" y="219" font-size="13" font-weight="bold" fill="#991B1B">UAV-2 (Fault / Cert Expiry)</text>
  <text x="494" y="236" font-size="11" font-weight="bold" fill="#B91C1C">τ₂ = 0 or φ₂ = 0  ⇒  e₂ = 0</text>
  <rect x="424" y="250" width="284" height="28" rx="4" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="1.2"/>
  <text x="566" y="268" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#991B1B">Mask Sets Offload Slots to 0 (Blocked = 0)</text>
  <rect x="424" y="284" width="284" height="30" rx="4" fill="#FEE2E2" stroke="#EF4444" stroke-width="1.2"/>
  <text x="566" y="303" text-anchor="middle" font-size="10" fill="#7F1D1D">Queue Q₂ Finishes Only If φ₂=1 (Cert Expiry)</text>
  <text x="566" y="336" text-anchor="middle" font-size="10" fill="#7F1D1D">New IoT Requests Redirected to Neighbors</text>

  <!-- UAV-m Card (Eligible Neighbor) -->
  <rect x="800" y="196" width="310" height="160" rx="7" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.8"/>
  {inline_icon(drone_blue, 812, 204, 62, 40)}
  {inline_icon(shield_svg, 1064, 204, 34, 38)}
  <text x="878" y="219" font-size="13" font-weight="bold" fill="#1E3A8A">UAV-m (Eligible Neighbor)</text>
  <text x="878" y="236" font-size="10.2" font-weight="bold" fill="#047857">τ_m = 1, φ_m = 1 ⇒ Eligible (e_m = 1)</text>
  <rect x="812" y="250" width="286" height="28" rx="4" fill="#FFFFFF" stroke="#93C5FD" stroke-width="1.2"/>
  <text x="955" y="268" text-anchor="middle" font-size="10.5" fill="#1E293B">256-d Shared Actor (Absorbs Rerouted Tasks)</text>
  <rect x="812" y="284" width="138" height="30" rx="4" fill="#DBEAFE" stroke="#3B82F6" stroke-width="1.2"/>
  <text x="881" y="303" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E40AF">Action Mask M_m(t)</text>
  <rect x="960" y="284" width="138" height="30" rx="4" fill="#DCFCE7" stroke="#22C55E" stroke-width="1.2"/>
  <text x="1029" y="303" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#166534">CPU Queue Q_m(t)</text>
  <text x="955" y="336" text-anchor="middle" font-size="10" fill="#334155">Coverage R_srv = 280 m | Cross-Cluster Offloading</text>

  <!-- U2U Coordination Links between UAVs -->
  <line x1="332" y1="278" x2="410" y2="278" stroke="#0284C7" stroke-width="2.0" stroke-dasharray="4,3" marker-end="url(#arrTealBoth)"/>
  <line x1="720" y1="278" x2="798" y2="278" stroke="#0284C7" stroke-width="2.0" stroke-dasharray="4,3" marker-end="url(#arrTealBoth)"/>
  <rect x="339" y="248" width="66" height="20" rx="4" fill="#E0F2FE" stroke="#0284C7" stroke-width="1"/>
  <text x="372" y="262" text-anchor="middle" font-size="9.2" font-weight="bold" fill="#0369A1">U2U / d_safe</text>
  <rect x="727" y="248" width="66" height="20" rx="4" fill="#E0F2FE" stroke="#0284C7" stroke-width="1"/>
  <text x="760" y="262" text-anchor="middle" font-size="9.2" font-weight="bold" fill="#0369A1">U2U / d_safe</text>

  <!-- ========================================================= -->
  <!-- TIER 3: GROUND IoT SENSING LAYER (CLUSTERS & DEVICES)     -->
  <!-- ========================================================= -->
  <rect x="18" y="424" width="1104" height="154" rx="8" fill="#F0FDF4" stroke="#15803D" stroke-width="1.6" stroke-dasharray="7,4"/>

  <!-- Cluster 1 -->
  <rect x="30" y="454" width="302" height="110" rx="44" fill="#FFFFFF" stroke="#16A34A" stroke-width="1.6" stroke-dasharray="5,3"/>
  <text x="181" y="473" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#166534">Cluster 1 (Centroid z₁ ★)</text>
  {inline_icon(iot_green, 62, 484, 34, 34)}
  {inline_icon(iot_green, 132, 492, 34, 34)}
  {inline_icon(iot_green, 202, 484, 34, 34)}
  {inline_icon(iot_green, 266, 490, 34, 34)}
  <text x="181" y="541" text-anchor="middle" font-size="10.2" fill="#374151">IoT Devices (0.25 GHz MCU, 20 dBm TX)</text>
  <text x="181" y="555" text-anchor="middle" font-size="10" fill="#15803D">Routine + Bursty Event Tasks (0.4–1.8 Mb)</text>

  <!-- Cluster 2 -->
  <rect x="412" y="454" width="308" height="110" rx="44" fill="#FFFFFF" stroke="#16A34A" stroke-width="1.6" stroke-dasharray="5,3"/>
  <text x="566" y="473" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#166534">Cluster 2 (Centroid z₂ ★)</text>
  {inline_icon(iot_green, 448, 486, 34, 34)}
  {inline_icon(iot_teal, 516, 492, 34, 34)}
  {inline_icon(iot_teal, 584, 486, 34, 34)}
  {inline_icon(iot_green, 646, 492, 34, 34)}
  <text x="566" y="541" text-anchor="middle" font-size="10.2" fill="#374151">Devices near faulted UAV-2 are NOT trapped</text>
  <text x="566" y="555" text-anchor="middle" font-size="10" font-weight="bold" fill="#0F766E">Reassigned over A2G links to eligible UAV-m</text>

  <!-- Cluster C -->
  <rect x="800" y="454" width="310" height="110" rx="44" fill="#FFFFFF" stroke="#16A34A" stroke-width="1.6" stroke-dasharray="5,3"/>
  <text x="955" y="473" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#166534">Cluster C (Centroid z_C ★)</text>
  {inline_icon(iot_green, 834, 486, 34, 34)}
  {inline_icon(iot_green, 902, 492, 34, 34)}
  {inline_icon(iot_green, 970, 486, 34, 34)}
  {inline_icon(iot_green, 1034, 492, 34, 34)}
  <text x="955" y="541" text-anchor="middle" font-size="10.2" fill="#374151">Deadline Range δ_j = 0.8–2.2 s</text>
  <text x="955" y="555" text-anchor="middle" font-size="10" fill="#15803D">Reachable within R_srv = 280 m</text>

  <!-- ========================================================= -->
  <!-- INTER-TIER ARROWS (Drawn cleanly before Tier 2/3 badges)  -->
  <!-- ========================================================= -->
  <!-- Top-Left K-Means++ -> UAV-1 -->
  <line x1="181" y1="112" x2="181" y2="193" stroke="#6D28D9" stroke-width="1.8" marker-end="url(#arrPurple)"/>
  <rect x="113" y="132" width="136" height="18" rx="4" fill="#FFFFFF" stroke="#DDD6FE" stroke-width="0.9"/>
  <text x="181" y="145" text-anchor="middle" font-size="10" font-weight="bold" fill="#5B21B6">Nav Landmarks {{z_c}}</text>

  <!-- Top-Center Critic <-> UAVs -->
  <line x1="566" y1="112" x2="566" y2="193" stroke="#C2410C" stroke-width="1.8" stroke-dasharray="5,3" marker-end="url(#arrOrange)"/>
  <rect x="465" y="132" width="202" height="18" rx="4" fill="#FFFFFF" stroke="#FED7AA" stroke-width="0.9"/>
  <text x="566" y="145" text-anchor="middle" font-size="10" font-weight="bold" fill="#9A3412">Global State &amp; Policy Gradients</text>

  <!-- Top-Right Trust CA -> UAVs -->
  <line x1="955" y1="112" x2="955" y2="193" stroke="#B45309" stroke-width="1.8" marker-end="url(#arrAmber)"/>
  <rect x="865" y="132" width="180" height="18" rx="4" fill="#FFFFFF" stroke="#FDE68A" stroke-width="0.9"/>
  <text x="955" y="145" text-anchor="middle" font-size="10" font-weight="bold" fill="#92400E">Certs τ_m(t) &amp; Faults φ_m(t)</text>

  <!-- Cluster 1 -> UAV-1 A2G Upload -->
  <line x1="181" y1="454" x2="181" y2="359" stroke="#1D4ED8" stroke-width="2.2" marker-end="url(#arrBlue)"/>
  <rect x="100" y="388" width="162" height="20" rx="4" fill="#FFFFFF" stroke="#BFDBFE" stroke-width="1"/>
  <text x="181" y="402" text-anchor="middle" font-size="10" font-weight="bold" fill="#1D4ED8">A2G LoS Uplinks (≤ K_comm)</text>

  <!-- Cluster 2 -> UAV-2 BLOCKED -->
  <line x1="566" y1="454" x2="566" y2="360" stroke="#DC2626" stroke-width="1.8" stroke-dasharray="4,4"/>
  <rect x="490" y="388" width="152" height="20" rx="4" fill="#FEF2F2" stroke="#FCA5A5" stroke-width="1"/>
  <text x="566" y="402" text-anchor="middle" font-size="10" font-weight="bold" fill="#B91C1C">Offload Blocked (e₂ = 0)</text>

  <!-- Cluster 2 -> UAV-m CROSS-CLUSTER REROUTING -->
  <path d="M 650 454 L 650 398 L 866 398 L 866 359" fill="none" stroke="#0F766E" stroke-width="2.2" marker-end="url(#arrTeal)"/>
  <rect x="668" y="388" width="176" height="20" rx="4" fill="#F0FDFA" stroke="#5EEAD4" stroke-width="1"/>
  <text x="756" y="402" text-anchor="middle" font-size="10" font-weight="bold" fill="#0F766E">Cross-Cluster Recovery Link</text>

  <!-- Cluster C -> UAV-m A2G Upload -->
  <line x1="955" y1="454" x2="955" y2="359" stroke="#1D4ED8" stroke-width="2.2" marker-end="url(#arrBlue)"/>
  <rect x="886" y="388" width="138" height="20" rx="4" fill="#FFFFFF" stroke="#BFDBFE" stroke-width="1"/>
  <text x="955" y="402" text-anchor="middle" font-size="10" font-weight="bold" fill="#1D4ED8">A2G LoS Uplinks</text>

  <!-- Crisp Top-Border Badges on Tier 2 & Tier 3 (Zero arrow crossings!) -->
  <rect x="275" y="158" width="225" height="20" rx="4" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.1"/>
  <text x="387.5" y="172" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#1E3A8A">TIER 2 — AERIAL MEC LAYER (M = 5 UAVs)</text>

  <rect x="275" y="414" width="246" height="20" rx="4" fill="#DCFCE7" stroke="#15803D" stroke-width="1.1"/>
  <text x="398" y="428" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#14532D">TIER 3 — GROUND IoT LAYER (N = 100, C = 6)</text>

  <!-- Bottom Legend Bar -->
  <rect x="18" y="586" width="1104" height="28" rx="5" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>
  <line x1="36" y1="600" x2="64" y2="600" stroke="#1D4ED8" stroke-width="2.4"/>
  <text x="72" y="604" font-size="10.2" fill="#1E293B">A2G Wireless Uplink</text>
  <line x1="205" y1="600" x2="233" y2="600" stroke="#0F766E" stroke-width="2.4"/>
  <text x="241" y="604" font-size="10.2" fill="#1E293B">Cross-Cluster / Fault Rerouting</text>
  <line x1="425" y1="600" x2="453" y2="600" stroke="#0284C7" stroke-width="2.0" stroke-dasharray="4,3"/>
  <text x="461" y="604" font-size="10.2" fill="#1E293B">U2U Control &amp; Safety Link</text>
  <line x1="628" y1="600" x2="656" y2="600" stroke="#C2410C" stroke-width="2.0" stroke-dasharray="5,3"/>
  <text x="664" y="604" font-size="10.2" fill="#1E293B">Offline CTDE Critic Feedback</text>
  <line x1="844" y1="600" x2="872" y2="600" stroke="#B45309" stroke-width="2.0"/>
  <text x="880" y="604" font-size="10.2" fill="#1E293B">Cert τ_m(t) &amp; Fault φ_m(t) Signals</text>
</svg>'''

    svg_path = os.path.join(OUT_DIR, "fig_architecture_drawio.svg")
    with open(svg_path, "w") as f:
        f.write(svg)
    return svg_path, {
        "drone_blue": svg_b64_uri(drone_blue),
        "drone_red": svg_b64_uri(drone_red),
        "tower": svg_b64_uri(tower_svg),
        "shield": svg_b64_uri(shield_svg),
        "cluster": svg_b64_uri(cluster_svg),
        "neural": svg_b64_uri(neural_svg),
        "iot_green": svg_b64_uri(iot_green),
        "iot_teal": svg_b64_uri(iot_teal),
    }


def render_svg_to_png_and_pdf(svg_path):
    html_tmp = "/tmp/arch_drawio_render.html"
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

    # Render cleanly at 3x scale (3420 x 1875) using Chrome headless
    cmd = [
        "/usr/bin/google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
        "--force-device-scale-factor=3", "--window-size=1140,625",
        f"--screenshot={png_path}", html_tmp
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(html_tmp)

    # Also save matching PDF copy via Pillow
    from PIL import Image
    with Image.open(png_path) as im:
        im.convert("RGB").save(pdf_path, "PDF", resolution=300.0)
    print(f"Rendered: {png_path} and {pdf_path}")


def build_drawio_xml(icons):
    """Export an editable .drawio (mxGraphModel) XML file openable in app.diagrams.net."""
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
    # Tier containers
    cells.append(cell("t1", "TIER 1 — OFFLINE PLANNING, CENTRALIZED TRAINING & TRUST AUTHORITY PLANE",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFBF2;strokeColor=#D97706;dashed=1;verticalAlign=top;align=left;spacingLeft=12;spacingTop=6;fontStyle=1;fontColor=#92400E;fontSize=11;", 18, 14, 1104, 114))
    cells.append(cell("t2", "TIER 2 — AERIAL MEC LAYER (M = 5 Rotary-Wing UAVs, Safe Gap d_safe >= 10 m)",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#F8FAFC;strokeColor=#1D4ED8;dashed=1;verticalAlign=top;align=left;spacingLeft=12;spacingTop=6;fontStyle=1;fontColor=#1E3A8A;fontSize=11;", 18, 164, 1104, 206))
    cells.append(cell("t3", "TIER 3 — GROUND IoT SENSING LAYER (500 m Field, N = 100 Devices, C_geo = 6 Clusters)",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#F0FDF4;strokeColor=#15803D;dashed=1;verticalAlign=top;align=left;spacingLeft=12;spacingTop=6;fontStyle=1;fontColor=#14532D;fontSize=11;", 18, 422, 1104, 156))

    # Tier 1 boxes + icons
    cells.append(cell("b_km", "<b>Pre-Deployment K-Means++ Planner</b><br>• N=100 IoT nodes (20 restarts)<br>• C_geo=6 (R_plan=250 m)<br><i>Non-exclusive centroids {z_c}</i>",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#F5F3FF;strokeColor=#6D28D9;strokeWidth=1.5;align=left;spacingLeft=58;fontSize=10.5;", 32, 42, 326, 74))
    cells.append(cell("ic_km", "", f"shape=image;image={icons['cluster']};", 42, 54, 46, 46))

    cells.append(cell("b_cr", "<b>Centralized Critic &amp; CTDE Trainer</b><br>• Global State s(t) -> 512-d V_phi(s)<br>• Clipped PPO &amp; GAE Updates<br><i>(Training only; disabled in flight)</i>",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#FFF7ED;strokeColor=#C2410C;strokeWidth=1.5;align=left;spacingLeft=62;fontSize=10.5;", 394, 42, 346, 74))
    cells.append(cell("ic_cr", "", f"shape=image;image={icons['neural']};", 404, 56, 50, 44))

    cells.append(cell("b_ca", "<b>Trusted Ground Controller (CA)</b><br>• Signed Certs tau_m(t) (400 slots)<br>• Fault Status phi_m(t) in {0,1}<br><b>Eligibility: e_m(t) = tau_m(t)*phi_m(t)</b>",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF3C7;strokeColor=#B45309;strokeWidth=1.5;align=left;spacingLeft=56;fontSize=10.5;", 776, 42, 332, 74))
    cells.append(cell("ic_ca", "", f"shape=image;image={icons['tower']};", 786, 52, 44, 52))

    # Tier 2 UAV nodes + icons
    cells.append(cell("u1", "<b>UAV-1 (Active &amp; Trusted)</b><br><font color='#047857'>tau1=1, phi1=1 -> e1=1</font><br>256-d Actor | Mask M1(t) | Queue Q1<br>Links <= K_comm=8 | Batt >= 500 J",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#1D4ED8;strokeWidth=1.8;align=center;spacingTop=38;fontSize=10.5;", 34, 196, 310, 158))
    cells.append(cell("ic_u1", "", f"shape=image;image={icons['drone_blue']};", 54, 204, 60, 38))
    cells.append(cell("ic_s1", "", f"shape=image;image={icons['shield']};", 296, 204, 34, 38))

    cells.append(cell("u2", "<b>UAV-2 (Fault / Cert Expiry)</b><br><font color='#B91C1C'>tau2=0 or phi2=0 -> e2=0</font><br>Mask Blocks Offloads (Blocked = 0)<br>Traffic Redirected to Neighbors",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#FEF2F2;strokeColor=#DC2626;strokeWidth=1.8;align=center;spacingTop=38;fontSize=10.5;", 406, 196, 316, 158))
    cells.append(cell("ic_u2", "", f"shape=image;image={icons['drone_red']};", 426, 204, 60, 38))

    cells.append(cell("um", "<b>UAV-m (Eligible Neighbor)</b><br><font color='#047857'>tau_m=1, phi_m=1 -> e_m=1</font><br>256-d Actor | Mask M_m(t) | Queue Q_m<br>Coverage R_srv = 280 m | Reroute Host",
                      "rounded=1;whiteSpace=wrap;html=1;fillColor=#EFF6FF;strokeColor=#1D4ED8;strokeWidth=1.8;align=center;spacingTop=38;fontSize=10.5;", 784, 196, 322, 158))
    cells.append(cell("ic_um", "", f"shape=image;image={icons['drone_blue']};", 804, 204, 60, 38))
    cells.append(cell("ic_sm", "", f"shape=image;image={icons['shield']};", 1056, 204, 34, 38))

    # Tier 3 Clusters + IoT icons
    cells.append(cell("c1", "<b>Cluster 1 (z1)</b><br><br>IoT Nodes (0.25 GHz MCU, 20 dBm)",
                      "ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;dashed=1;strokeWidth=1.5;fontSize=10.5;", 40, 454, 300, 110))
    cells.append(cell("ic_i1", "", f"shape=image;image={icons['iot_green']};", 172, 488, 34, 34))

    cells.append(cell("c2", "<b>Cluster 2 (z2)</b><br><br>Non-Exclusive Redirect to UAV-m",
                      "ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;dashed=1;strokeWidth=1.5;fontSize=10.5;", 406, 454, 316, 110))
    cells.append(cell("ic_i2", "", f"shape=image;image={icons['iot_teal']};", 547, 488, 34, 34))

    cells.append(cell("cm", "<b>Cluster C (z_C)</b><br><br>Bursty Tasks (0.4-1.8 Mb, 0.8-2.2 s)",
                      "ellipse;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#16A34A;dashed=1;strokeWidth=1.5;fontSize=10.5;", 784, 454, 322, 110))
    cells.append(cell("ic_im", "", f"shape=image;image={icons['iot_green']};", 928, 488, 34, 34))

    # Edges
    cells.append(edge("e_km", "Nav Targets {z_c}", "edgeStyle=orthogonalEdgeStyle;strokeColor=#6D28D9;strokeWidth=1.6;endArrow=block;fontSize=9.5;fontColor=#5B21B6;", "b_km", "u1"))
    cells.append(edge("e_cr", "CTDE Gradients", "edgeStyle=orthogonalEdgeStyle;strokeColor=#C2410C;dashed=1;strokeWidth=1.6;endArrow=block;fontSize=9.5;fontColor=#9A3412;", "b_cr", "u2"))
    cells.append(edge("e_ca", "Cert tau_m & Fault phi_m", "edgeStyle=orthogonalEdgeStyle;strokeColor=#B45309;strokeWidth=1.6;endArrow=block;fontSize=9.5;fontColor=#92400E;", "b_ca", "um"))
    cells.append(edge("e_u12", "U2U / d_safe", "strokeColor=#0284C7;dashed=1;strokeWidth=1.8;endArrow=block;fontSize=9.5;fontColor=#0369A1;", "u1", "u2"))
    cells.append(edge("e_u2m", "U2U / d_safe", "strokeColor=#0284C7;dashed=1;strokeWidth=1.8;endArrow=block;fontSize=9.5;fontColor=#0369A1;", "u2", "um"))
    cells.append(edge("e_c1u1", "A2G LoS Uplinks", "strokeColor=#1D4ED8;strokeWidth=2.0;endArrow=block;fontSize=9.5;fontColor=#1D4ED8;", "c1", "u1"))
    cells.append(edge("e_c2u2", "Blocked (e2=0)", "strokeColor=#DC2626;dashed=1;strokeWidth=1.6;endArrow=none;fontSize=9.5;fontColor=#B91C1C;", "c2", "u2"))
    cells.append(edge("e_c2um", "Cross-Cluster Recovery", "edgeStyle=orthogonalEdgeStyle;strokeColor=#0F766E;strokeWidth=2.0;endArrow=block;fontSize=9.5;fontColor=#0F766E;", "c2", "um"))
    cells.append(edge("e_cmum", "A2G LoS Uplinks", "strokeColor=#1D4ED8;strokeWidth=2.0;endArrow=block;fontSize=9.5;fontColor=#1D4ED8;", "cm", "um"))

    drawio_xml = f'''<mxfile host="app.diagrams.net" modified="2026-11-30T09:30:00.000Z" agent="TF-MAPPO" version="24.0.0">
  <diagram id="tf-mappo-arch" name="TF-MAPPO System Architecture">
    <mxGraphModel dx="1200" dy="700" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1169" pageHeight="660" math="0" shadow="0">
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
    print(f"Saved editable draw.io file: {drawio_path}")
    return drawio_path


if __name__ == "__main__":
    svg_path, icons = build_architecture_svg()
    render_svg_to_png_and_pdf(svg_path)
    build_drawio_xml(icons)
