"""
Generate a minimalist, icon-centric IEEE Multi-UAV MEC Architecture Diagram
matching classic IEEE network diagrams (clean white canvas, silhouette icons,
dashed clusters & links, compact legend, zero cluttered text boxes/formulas),
exported both as editable .drawio XML and high-DPI SVG/PNG/PDF.
"""

import base64
import html
import os
import subprocess

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "plots")
os.makedirs(OUT_DIR, exist_ok=True)


# ==============================================================================
# DETAILED SILHOUETTE VECTOR ICONS (Matching IEEE Paper Network Diagrams)
# ==============================================================================
def icon_quadcopter_silhouette(fill="#1E293B"):
    """Crisp silhouette quadcopter with rotor blades, angled legs & payload pod."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60">
      <!-- Rotors -->
      <ellipse cx="18" cy="14" rx="16" ry="2.3" fill="{fill}"/>
      <ellipse cx="82" cy="14" rx="16" ry="2.3" fill="{fill}"/>
      <ellipse cx="26" cy="24" rx="11" ry="1.8" fill="{fill}" opacity="0.85"/>
      <ellipse cx="74" cy="24" rx="11" ry="1.8" fill="{fill}" opacity="0.85"/>
      <!-- Motor posts -->
      <rect x="16" y="14" width="4" height="6" fill="{fill}"/>
      <rect x="80" y="14" width="4" height="6" fill="{fill}"/>
      <!-- Main crossbar & body -->
      <path d="M16 19 L38 22 L62 22 L84 19 L84 22 L63 26 L37 26 L16 22 Z" fill="{fill}"/>
      <rect x="37" y="19" width="26" height="9" rx="3" fill="{fill}"/>
      <!-- Edge server / gimbal payload -->
      <circle cx="50" cy="33" r="5" fill="{fill}"/>
      <rect x="46" y="27" width="8" height="4" fill="{fill}"/>
      <!-- Landing skids -->
      <path d="M39 28 L31 48 L34 49 L42 28 Z" fill="{fill}"/>
      <path d="M61 28 L69 48 L66 49 L58 28 Z" fill="{fill}"/>
      <line x1="27" y1="49" x2="38" y2="49" stroke="{fill}" stroke-width="2.4" stroke-linecap="round"/>
      <line x1="62" y1="49" x2="73" y2="49" stroke="{fill}" stroke-width="2.4" stroke-linecap="round"/>
    </svg>'''


def icon_iot_device(fill="#2563EB"):
    """Clean IoT sensor node icon with antenna and microchip silhouette."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 56 64">
      <!-- Signal arcs -->
      <path d="M18 14 A14 14 0 0 1 38 14" fill="none" stroke="{fill}" stroke-width="2.8" stroke-linecap="round"/>
      <path d="M12 8 A22 22 0 0 1 44 8" fill="none" stroke="{fill}" stroke-width="2.5" stroke-linecap="round"/>
      <circle cx="28" cy="18" r="3" fill="{fill}"/>
      <line x1="28" y1="20" x2="28" y2="27" stroke="{fill}" stroke-width="3"/>
      <!-- Sensor housing -->
      <rect x="13" y="27" width="30" height="26" rx="5" fill="{fill}"/>
      <rect x="20" y="34" width="16" height="12" rx="2" fill="#FFFFFF"/>
      <rect x="23" y="37" width="10" height="6" rx="1" fill="{fill}"/>
      <!-- Base stand -->
      <rect x="18" y="55" width="20" height="3.5" rx="1.5" fill="{fill}"/>
    </svg>'''


def icon_ground_station(fill="#374151"):
    """Radio tower / Ground Control Station icon matching standard IEEE style."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 72">
      <circle cx="32" cy="16" r="4.2" fill="{fill}"/>
      <path d="M21 24 A14 14 0 0 1 21 8 M43 8 A14 14 0 0 1 43 24" fill="none" stroke="{fill}" stroke-width="2.8" stroke-linecap="round"/>
      <path d="M14 29 A22 22 0 0 1 14 3 M50 3 A22 22 0 0 1 50 29" fill="none" stroke="{fill}" stroke-width="2.6" stroke-linecap="round"/>
      <polygon points="32,21 17,64 47,64" fill="none" stroke="{fill}" stroke-width="3.6" stroke-linejoin="round"/>
      <line x1="23" y1="40" x2="41" y2="40" stroke="{fill}" stroke-width="2.6"/>
      <line x1="20" y1="52" x2="44" y2="52" stroke="{fill}" stroke-width="2.6"/>
      <line x1="24" y1="40" x2="44" y2="52" stroke="{fill}" stroke-width="2.0"/>
      <line x1="40" y1="40" x2="20" y2="52" stroke="{fill}" stroke-width="2.0"/>
      <line x1="11" y1="64" x2="53" y2="64" stroke="{fill}" stroke-width="3.8" stroke-linecap="round"/>
    </svg>'''


def badge_verified_check():
    """Green scalloped verified checkmark seal matching the reference diagram."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">
      <path d="M20 2 L24.5 5.2 L30 4.5 L31.8 9.8 L36.8 12.2 L35.5 17.6 L38.5 22 L34.5 25.8 L35.5 31.2 L30.2 32.5 L27.5 37.2 L22.2 35.5 L18 38.8 L14.2 34.8 L8.8 35.8 L7.5 30.5 L2.8 27.8 L4.5 22.5 L1.5 18 L5.5 14.2 L4.5 8.8 L9.8 7.5 L12.5 2.8 L17.8 4.5 Z"
            fill="#2E9E5B" stroke="#1E7B43" stroke-width="1"/>
      <polyline points="12.5,20.5 17.5,25.5 28,14.5" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''


def badge_fault_blocked():
    """Red warning octagon/circle with crisp white X indicating fault / blocked link."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">
      <circle cx="20" cy="20" r="16" fill="#C9342D" stroke="#991B1B" stroke-width="1.5"/>
      <line x1="13" y1="13" x2="27" y2="27" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round"/>
      <line x1="27" y1="13" x2="13" y2="27" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round"/>
    </svg>'''


def badge_shield_u2u():
    """Navy/teal small lightning/shield badge for U2U coordination & safety."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 40">
      <path d="M18 3 L32 8.5 V20 C32 29 25.5 34.5 18 38 C10.5 34.5 4 29 4 20 V8.5 Z" fill="#1E3A5F" stroke="#0F172A" stroke-width="1.4"/>
      <polyline points="11.5,20.5 16,25 25,15.5" fill="none" stroke="#38BDF8" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''


def badge_reroute():
    """Teal circular reroute badge showing cross-cluster fallback link."""
    return '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">
      <circle cx="20" cy="20" r="16" fill="#0F766E" stroke="#115E59" stroke-width="1.4"/>
      <path d="M12 24 C12 16 20 14 27 16" fill="none" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round"/>
      <polygon points="29,16.5 22.5,11.5 23.5,20" fill="#FFFFFF"/>
      <circle cx="12" cy="26" r="2.6" fill="#FFFFFF"/>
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
# BUILD MINIMALIST ICON-DRIVEN ARCHITECTURE SVG (920 x 555)
# ==============================================================================
def build_architecture_svg():
    uav_dark = icon_quadcopter_silhouette("#18181B")
    uav_fault = icon_quadcopter_silhouette("#991B1B")
    iot_blue = icon_iot_device("#2563EB")
    iot_teal = icon_iot_device("#0F766E")
    gcs_svg = icon_ground_station("#374151")
    chk_badge = badge_verified_check()
    err_badge = badge_fault_blocked()
    shd_badge = badge_shield_u2u()
    rer_badge = badge_reroute()

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="555" viewBox="0 0 920 555" font-family="Liberation Sans, Arial, sans-serif">
  <defs>
    <marker id="arrGreenS" markerWidth="7" markerHeight="6" refX="1" refY="3" orient="auto">
      <polygon points="7 0, 0 3, 7 6" fill="#5D8736"/>
    </marker>
    <marker id="arrGreenE" markerWidth="7" markerHeight="6" refX="6" refY="3" orient="auto">
      <polygon points="0 0, 7 3, 0 6" fill="#5D8736"/>
    </marker>
    <marker id="arrRedS" markerWidth="7" markerHeight="6" refX="1" refY="3" orient="auto">
      <polygon points="7 0, 0 3, 7 6" fill="#B91C1C"/>
    </marker>
    <marker id="arrRedE" markerWidth="7" markerHeight="6" refX="6" refY="3" orient="auto">
      <polygon points="0 0, 7 3, 0 6" fill="#B91C1C"/>
    </marker>
    <marker id="arrTealE" markerWidth="7" markerHeight="6" refX="6" refY="3" orient="auto">
      <polygon points="0 0, 7 3, 0 6" fill="#0F766E"/>
    </marker>
    <marker id="arrTealS" markerWidth="7" markerHeight="6" refX="1" refY="3" orient="auto">
      <polygon points="7 0, 0 3, 7 6" fill="#0F766E"/>
    </marker>
    <marker id="arrPathTri" markerWidth="11" markerHeight="9" refX="8" refY="4.5" orient="auto">
      <polygon points="0 0, 11 4.5, 0 9" fill="#0284C7"/>
    </marker>
  </defs>

  <!-- Pure White Background -->
  <rect width="920" height="555" fill="#FFFFFF"/>

  <!-- ========================================================= -->
  <!-- TOP-LEFT MINIMALIST ICON LEGEND                           -->
  <!-- ========================================================= -->
  <g>
    <line x1="10" y1="36" x2="62" y2="36" stroke="#5D8736" stroke-width="2.2" stroke-dasharray="5,3"/>
    {inline_icon(chk_badge, 23, 23, 26, 26)}
    <text x="72" y="40" font-size="13.5" font-weight="bold" fill="#4D7C0F">Task Offloading</text>

    <line x1="10" y1="74" x2="62" y2="74" stroke="#B91C1C" stroke-width="2.2" stroke-dasharray="5,3"/>
    {inline_icon(err_badge, 24, 62, 24, 24)}
    <text x="72" y="78" font-size="13.5" font-weight="bold" fill="#B91C1C">Fault / Blocked Link</text>

    <line x1="10" y1="112" x2="62" y2="112" stroke="#1E3A5F" stroke-width="2.2" stroke-dasharray="5,3"/>
    {inline_icon(shd_badge, 26, 98, 22, 25)}
    <text x="72" y="116" font-size="13.5" font-weight="bold" fill="#1E3A5F">U2U Safety Link</text>

    <line x1="10" y1="150" x2="62" y2="150" stroke="#0F766E" stroke-width="2.2" stroke-dasharray="5,3"/>
    {inline_icon(rer_badge, 24, 138, 24, 24)}
    <text x="72" y="154" font-size="13.5" font-weight="bold" fill="#0F766E">Cluster Recovery</text>
  </g>

  <!-- ========================================================= -->
  <!-- PATH OF FLIGHT CURVE (Gray Dotted + Blue Triangle Arrows) -->
  <!-- ========================================================= -->
  <path d="M 845 78 Q 715 44 590 46 Q 435 42 290 36" fill="none" stroke="#9CA3AF" stroke-width="2.5" stroke-dasharray="3,4" marker-end="url(#arrPathTri)"/>
  <polygon points="846,72 831,77 844,86" fill="#0284C7"/>
  <text x="845" y="64" text-anchor="middle" font-size="13" font-weight="bold" fill="#6B7280">Start Point</text>
  <text x="275" y="25" text-anchor="middle" font-size="13" font-weight="bold" fill="#6B7280">End Point</text>
  <text x="435" y="34" text-anchor="middle" font-size="13" font-weight="bold" fill="#6B7280">Path of Flight</text>

  <!-- ========================================================= -->
  <!-- MULTI-UAV MESH DASHED U2U CONNECTIONS                     -->
  <!-- ========================================================= -->
  <!-- 5 UAV centers:
       UAV-1 (top lead):    (575, 58)
       UAV-2 (upper left):  (395, 138)
       UAV-3 (mid right):   (665, 198)
       UAV-4 (lower left):  (350, 248)  [Valid]
       UAV-5 (lower mid):   (515, 258)  [Faulted / Expired]
  -->
  <line x1="540" y1="68" x2="425" y2="128" stroke="#1E3A5F" stroke-width="2.0" stroke-dasharray="5,3"/>
  <line x1="595" y1="78" x2="655" y2="178" stroke="#1E3A5F" stroke-width="2.0" stroke-dasharray="5,3"/>
  <line x1="565" y1="82" x2="520" y2="238" stroke="#1E3A5F" stroke-width="2.0" stroke-dasharray="5,3"/>
  <line x1="418" y1="154" x2="632" y2="196" stroke="#1E3A5F" stroke-width="2.0" stroke-dasharray="5,3"/>
  <line x1="388" y1="162" x2="358" y2="225" stroke="#1E3A5F" stroke-width="2.0" stroke-dasharray="5,3"/>
  <line x1="418" y1="158" x2="495" y2="238" stroke="#1E3A5F" stroke-width="2.0" stroke-dasharray="5,3"/>
  <line x1="388" y1="252" x2="480" y2="260" stroke="#1E3A5F" stroke-width="2.0" stroke-dasharray="5,3"/>
  <line x1="548" y1="252" x2="642" y2="212" stroke="#1E3A5F" stroke-width="2.0" stroke-dasharray="5,3"/>

  <!-- Mesh label centered cleanly inside fleet triangle -->
  <rect x="462" y="138" width="102" height="36" rx="4" fill="#FFFFFF" opacity="0.97"/>
  <text x="513" y="153" text-anchor="middle" font-size="13.5" font-weight="bold" fill="#1E3A5F">Multi-UAV</text>
  <text x="513" y="169" text-anchor="middle" font-size="13.5" font-weight="bold" fill="#1E3A5F">MEC Mesh</text>

  <!-- ========================================================= -->
  <!-- CLUSTER OVAL BOUNDARIES ON GROUND (K-MEANS++ REGIONS)     -->
  <!-- ========================================================= -->
  <!-- Cluster 1 (Left) -->
  <ellipse cx="222" cy="430" rx="188" ry="102" transform="rotate(-8 222 430)" fill="none" stroke="#6D28D9" stroke-width="1.5" stroke-dasharray="3,2.5"/>
  <text x="72" y="452" text-anchor="middle" font-size="13.5" font-weight="bold" fill="#5B21B6">Cluster 1</text>
  <text x="72" y="468" text-anchor="middle" font-size="12" fill="#6D28D9">(Nav Target)</text>

  <!-- Cluster 2 (Middle-Right Fault Zone) -->
  <ellipse cx="672" cy="456" rx="196" ry="82" transform="rotate(3 672 456)" fill="none" stroke="#6D28D9" stroke-width="1.5" stroke-dasharray="3,2.5"/>
  <text x="840" y="445" text-anchor="middle" font-size="13.5" font-weight="bold" fill="#5B21B6">Cluster 2</text>
  <text x="840" y="461" text-anchor="middle" font-size="12" fill="#6D28D9">(Cross-Offload)</text>

  <!-- ========================================================= -->
  <!-- GROUND STATION / TRUST CA & CONTROL LINK                  -->
  <!-- ========================================================= -->
  {inline_icon(gcs_svg, 804, 188, 66, 74)}
  <text x="837" y="278" text-anchor="middle" font-size="13" font-weight="bold" fill="#1E293B">Ground Station</text>
  <text x="837" y="294" text-anchor="middle" font-size="12" font-weight="bold" fill="#B45309">(Trust CA)</text>

  <!-- Link Ground Station <-> Lead UAV -->
  <line x1="616" y1="74" x2="812" y2="194" stroke="#5D8736" stroke-width="2.2" stroke-dasharray="5,3" marker-start="url(#arrGreenS)" marker-end="url(#arrGreenE)"/>
  {inline_icon(chk_badge, 702, 120, 32, 32)}
  <text x="748" y="122" font-size="11.5" font-weight="bold" fill="#4D7C0F">Certs</text>

  <!-- ========================================================= -->
  <!-- A2G WIRELESS LINKS + ICON BADGES (DEVICES <-> UAVs)       -->
  <!-- ========================================================= -->
  <!-- Cluster 1 IoT-1 (155,365) <-> UAV-4 (350,248) [Valid Offload] -->
  <line x1="176" y1="366" x2="322" y2="268" stroke="#5D8736" stroke-width="2.3" stroke-dasharray="5,3" marker-start="url(#arrGreenS)" marker-end="url(#arrGreenE)"/>
  {inline_icon(chk_badge, 232, 300, 32, 32)}

  <!-- Cluster 1 IoT-2 (345,420) <-> UAV-4 (350,248) [Valid Offload] -->
  <line x1="348" y1="398" x2="350" y2="282" stroke="#5D8736" stroke-width="2.3" stroke-dasharray="5,3" marker-start="url(#arrGreenS)" marker-end="url(#arrGreenE)"/>
  {inline_icon(chk_badge, 333, 326, 32, 32)}

  <!-- Cluster 2 IoT-3 (542,425) <-> UAV-5 Faulted (515,258) [Blocked Link] -->
  <line x1="538" y1="402" x2="518" y2="286" stroke="#B91C1C" stroke-width="2.2" stroke-dasharray="5,3" marker-start="url(#arrRedS)" marker-end="url(#arrRedE)"/>
  {inline_icon(err_badge, 513, 334, 30, 30)}

  <!-- Cluster 2 IoT-4 (708,425) <-> UAV-3 Healthy Neighbor (665,198) [Cross-Cluster Recovery] -->
  <line x1="704" y1="398" x2="668" y2="230" stroke="#0F766E" stroke-width="2.3" stroke-dasharray="5,3" marker-start="url(#arrTealS)" marker-end="url(#arrTealE)"/>
  {inline_icon(chk_badge, 670, 302, 32, 32)}

  <!-- Cluster 2 IoT-3 (542,425) -> UAV-3 Neighbor Reroute -->
  <line x1="564" y1="406" x2="650" y2="228" stroke="#0F766E" stroke-width="2.0" stroke-dasharray="5,3" marker-end="url(#arrTealE)"/>
  {inline_icon(rer_badge, 592, 314, 28, 28)}

  <!-- ========================================================= -->
  <!-- SILHOUETTE DRONE ICONS (DRAWN ON TOP OF LINKS)            -->
  <!-- ========================================================= -->
  {inline_icon(uav_dark, 535, 34, 80, 48)}
  {inline_icon(uav_dark, 355, 114, 80, 48)}
  {inline_icon(uav_dark, 625, 174, 80, 48)}
  {inline_icon(uav_dark, 310, 224, 80, 48)}
  {inline_icon(uav_fault, 475, 234, 80, 48)}
  <!-- Alert fault marker above UAV-5 -->
  {inline_icon(err_badge, 538, 226, 24, 24)}
  <rect x="472" y="283" width="84" height="16" rx="3" fill="#FFFFFF" opacity="0.92"/>
  <text x="514" y="295" text-anchor="middle" font-size="11.5" font-weight="bold" fill="#B91C1C">Faulted UAV</text>

  <!-- Safe separation shield icon between UAV-4 and UAV-5 -->
  {inline_icon(shd_badge, 422, 243, 24, 27)}

  <!-- ========================================================= -->
  <!-- GROUND IoT DEVICE SILHOUETTES & LABELS                    -->
  <!-- ========================================================= -->
  <!-- IoT 1 -->
  {inline_icon(iot_blue, 134, 354, 46, 52)}
  <text x="157" y="421" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#1E40AF">IoT Device</text>

  <!-- IoT 2 -->
  {inline_icon(iot_blue, 325, 404, 46, 52)}
  <text x="348" y="471" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#1E40AF">IoT Device</text>

  <!-- IoT 3 (Near faulted UAV -> rerouted) -->
  {inline_icon(iot_teal, 522, 410, 46, 52)}
  <text x="545" y="477" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#0F766E">IoT Device</text>
  <text x="545" y="492" text-anchor="middle" font-size="11" fill="#0F766E">(Rerouted Task)</text>

  <!-- IoT 4 -->
  {inline_icon(iot_blue, 684, 404, 46, 52)}
  <text x="707" y="471" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#1E40AF">IoT Device</text>
</svg>'''

    svg_path = os.path.join(OUT_DIR, "fig_architecture_drawio.svg")
    with open(svg_path, "w") as f:
        f.write(svg)
    return svg_path, {
        "uav_dark": svg_b64_uri(uav_dark),
        "uav_fault": svg_b64_uri(uav_fault),
        "iot_blue": svg_b64_uri(iot_blue),
        "iot_teal": svg_b64_uri(iot_teal),
        "gcs": svg_b64_uri(gcs_svg),
        "chk": svg_b64_uri(chk_badge),
        "err": svg_b64_uri(err_badge),
        "shd": svg_b64_uri(shd_badge),
        "rer": svg_b64_uri(rer_badge),
    }


def render_svg_to_png_and_pdf(svg_path):
    html_tmp = "/tmp/arch_drawio_min.html"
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
        "--force-device-scale-factor=3", "--window-size=920,555",
        f"--screenshot={png_path}", html_tmp
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(html_tmp)

    from PIL import Image
    with Image.open(png_path) as im:
        im.convert("RGB").save(pdf_path, "PDF", resolution=300.0)
    print(f"Rendered minimalist architecture diagram: {png_path}")


def build_drawio_xml(icons):
    """Export matching clean .drawio XML file openable in app.diagrams.net."""
    def cell(cid, val, style, x, y, w, h, parent="1"):
        v = html.escape(val, quote=True)
        return (
            f'        <mxCell id="{cid}" value="{v}" style="{html.escape(style, quote=True)}" '
            f'vertex="1" parent="{parent}">\n'
            f'          <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>\n'
            f'        </mxCell>'
        )

    def edge(cid, style, src, tgt, parent="1"):
        return (
            f'        <mxCell id="{cid}" value="" style="{html.escape(style, quote=True)}" '
            f'edge="1" parent="{parent}" source="{src}" target="{tgt}">\n'
            f'          <mxGeometry relative="1" as="geometry"/>\n'
            f'        </mxCell>'
        )

    cells = []
    # Clusters
    cells.append(cell("c1", "Cluster 1", "ellipse;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#6D28D9;dashed=1;strokeWidth=1.5;align=left;spacingLeft=18;fontStyle=1;fontColor=#5B21B6;", 35, 330, 370, 200))
    cells.append(cell("c2", "Cluster 2", "ellipse;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#6D28D9;dashed=1;strokeWidth=1.5;align=right;spacingRight=18;fontStyle=1;fontColor=#5B21B6;", 475, 370, 390, 165))

    # Drones
    cells.append(cell("u1", "", f"shape=image;image={icons['uav_dark']};", 535, 34, 80, 48))
    cells.append(cell("u2", "", f"shape=image;image={icons['uav_dark']};", 355, 114, 80, 48))
    cells.append(cell("u3", "", f"shape=image;image={icons['uav_dark']};", 625, 174, 80, 48))
    cells.append(cell("u4", "", f"shape=image;image={icons['uav_dark']};", 310, 224, 80, 48))
    cells.append(cell("u5", "Faulted UAV", f"shape=image;image={icons['uav_fault']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#B91C1C;", 475, 234, 80, 48))

    # Ground Station + IoT Devices
    cells.append(cell("gcs", "Ground Station (CA)", f"shape=image;image={icons['gcs']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;", 804, 188, 66, 74))
    cells.append(cell("d1", "IoT Device", f"shape=image;image={icons['iot_blue']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E40AF;", 134, 354, 46, 52))
    cells.append(cell("d2", "IoT Device", f"shape=image;image={icons['iot_blue']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E40AF;", 327, 438, 46, 52))
    cells.append(cell("d3", "IoT Device", f"shape=image;image={icons['iot_teal']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#0F766E;", 522, 442, 46, 52))
    cells.append(cell("d4", "IoT Device", f"shape=image;image={icons['iot_blue']};verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;fontColor=#1E40AF;", 684, 414, 46, 52))

    # Mesh + Wireless Edges
    m_st = "endArrow=none;dashed=1;strokeColor=#1E3A5F;strokeWidth=2;"
    for i, (s, t) in enumerate([("u1", "u2"), ("u1", "u3"), ("u1", "u5"), ("u2", "u3"), ("u2", "u4"), ("u2", "u5"), ("u4", "u5"), ("u5", "u3")]):
        cells.append(edge(f"m{i}", m_st, s, t))
    cells.append(edge("lg", "startArrow=block;endArrow=block;dashed=1;strokeColor=#5D8736;strokeWidth=2;", "u1", "gcs"))
    cells.append(edge("l1", "startArrow=block;endArrow=block;dashed=1;strokeColor=#5D8736;strokeWidth=2;", "d1", "u4"))
    cells.append(edge("l2", "startArrow=block;endArrow=block;dashed=1;strokeColor=#5D8736;strokeWidth=2;", "d2", "u4"))
    cells.append(edge("l3", "startArrow=block;endArrow=block;dashed=1;strokeColor=#B91C1C;strokeWidth=2;", "d3", "u5"))
    cells.append(edge("l4", "endArrow=block;dashed=1;strokeColor=#0F766E;strokeWidth=2;", "d3", "u3"))
    cells.append(edge("l5", "startArrow=block;endArrow=block;dashed=1;strokeColor=#0F766E;strokeWidth=2;", "d4", "u3"))

    drawio_xml = f'''<mxfile host="app.diagrams.net" modified="2026-11-30T10:00:00.000Z" agent="TF-MAPPO" version="24.0.0">
  <diagram id="tf-mappo-minimal" name="TF-MAPPO Architecture">
    <mxGraphModel dx="1000" dy="620" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="960" pageHeight="580" math="0" shadow="0">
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
