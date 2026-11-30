#!/usr/bin/env python3
"""Entrega de la Fase 5, curso Redes y Comunicaciones 202016898.

Genera el informe en Word, la presentación de sustentación y el diagrama del nodo.
El direccionamiento es el del proyecto de las fases anteriores. No lo modifica.
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn as ppt_qn
from pptx.util import Cm as PptCm
from pptx.util import Emu, Pt as PptPt

ROOT = Path(__file__).resolve().parent
DIAGRAM = ROOT / "diagrama_nodo.png"
DOCX = ROOT / "Fase5_Evaluacion_proyecto_redes.docx"
PPTX = ROOT / "Fase5_Presentacion_sustentacion.pptx"

GREEN = "0E6B3C"
GREEN_DARK = "143024"
INK = "1C2830"
RULE = "D5DDD8"
CREAM = "F7F6F3"
ROW = "F4F7F5"

FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

SUBNETS = [
    ["192.168.134.0/26", "Servidores", "R1 .1, portal .10, correo .20, administración .30"],
    ["192.168.134.64/26", "Usuarios, detrás del cortafuegos", "ASA .65, PC .70 y PC .80"],
    ["192.168.134.128/26", "Inalámbrica de personas", "R1 .129, portátil .150"],
    ["192.168.134.192/26", "DHCP, objetos y televisores", "R1 .193, DHCP .194, gateway .195, TV .200 a .202, pool .210 a .229"],
]

SERVICES = [
    [
        "Portal web institucional y DNS",
        "Página del centro servida por HTTP y nombres del dominio unad.edu.co resueltos en el mismo equipo.",
        "Consulta del aviso institucional desde los puestos, el portátil y las tres pantallas de la sala.",
        "SRV-WEB 192.168.134.10 y 2001:DB8:134:1::10, VLAN 10. www.unad.edu.co apunta a ese equipo.",
    ],
    [
        "Correo institucional",
        "SMTP y POP3 del dominio unad.edu.co, con un buzón por integrante del grupo.",
        "Mensaje asíncrono entre quienes participan en el centro. Es el canal de contacto cuando no hay sesión en vivo.",
        "SRV-CORREO 192.168.134.20 y 2001:DB8:134:1::20, VLAN 10. El nombre mail.unad.edu.co apunta a ese equipo.",
    ],
    [
        "Señalización de la sala",
        "Tres pantallas fijas que abren el mismo portal. No hay un servidor de televisión ni un flujo de video propio.",
        "Muestran el aviso del centro en la sala. La imagen que se ve es la página, así que el video de la sala depende del servicio web.",
        "VLAN 40. Televisores en 192.168.134.200, .201 y .202, puerta de enlace .193. Direcciones fijas, fuera del pool DHCP.",
    ],
    [
        "Acceso inalámbrico",
        "IEEE 802.11 con WPA2 y clave compartida. Un SSID para personas y otro para objetos.",
        "Movilidad del portal y del correo dentro de la cobertura del centro.",
        "VLAN 30, red 192.168.134.128/26, puerta .129, portátil .150, SSID UNAD-TELEMATICA. En IPv6, 2001:DB8:134:2::/64 y SSID UNAD-TELEMATICA-V6.",
    ],
    [
        "Registro de objetos del centro",
        "Lámpara, cámara y sensor asociados a un gateway, con respaldo del registro en el servidor previsto para ello.",
        "Miden el espacio y dejan constancia. Es la escala de una sala de la cadena capturar, transmitir e informar.",
        "Home Gateway 192.168.134.195, VLAN 40, SSID IoT-UNAD. DHCP de esa VLAN en .194, pool .210 a .229.",
    ],
]

ATTACKS = [
    [
        "Punto de acceso suplantado",
        "Un equipo anuncia el mismo nombre de la red de personas. Quien solo reconoce el nombre y la clave compartida puede asociarse a ese equipo, y el portal y el correo quedan en un camino que el cortafuegos no ve.",
        "Acceso inalámbrico, portal y correo.",
        "Autenticación por usuario (802.1X) en la red de personas. La red de objetos ya va en otra VLAN y con otro SSID; no debe reutilizar la clave de los estudiantes.",
    ],
    [
        "Correo que se hace pasar por el dominio",
        "Un mensaje imita a unad.edu.co y pide la clave del buzón. Si esa clave se repite en el portal, el mismo engaño alcanza la administración del sitio.",
        "Correo y, si hay clave reutilizada, portal.",
        "Una clave distinta por servicio. Mientras el correo siga en POP3, no se publica el servidor fuera del centro. El aviso institucional no solicita la contraseña.",
    ],
    [
        "Caída del servidor único",
        "Hay un solo equipo para el portal y otro para el correo, en la misma VLAN y detrás del mismo router. Si uno deja de responder, el servicio desaparece en las cuatro subredes. Las pantallas también se apagan, porque abren ese portal.",
        "Portal, correo y señalización.",
        "Copia de respaldo del sitio y de los buzones. El borde no publica esos servicios; conviene mantenerlos así hasta que exista cifrado y un segundo equipo.",
    ],
    [
        "Agotamiento del pool DHCP",
        "POOL-CONVERGENTE entrega veinte direcciones, de .210 a .229. Los televisores y el gateway tienen dirección fija y siguen encendidos. Un objeto nuevo o un visitante de esa VLAN se queda sin número.",
        "Registro de objetos y clientes nuevos de la VLAN 40.",
        "DHCP snooping y tope de direcciones por puerto en el switch de acceso. Dirección fija para cada objeto que ya se conoce.",
    ],
    [
        "Administración abierta de los objetos",
        "La cámara, la lámpara y el sensor comparten el gateway de la VLAN donde también están el DHCP y las pantallas. Una credencial de ejemplo, igual para el conjunto, deja la cámara como un punto de observación del centro y como un equipo más dentro de la red.",
        "Registro de objetos y, desde ahí, la VLAN 40.",
        "Credencial propia de cada objeto. Administración solo desde el PC 192.168.134.30. Sin acceso desde la subred de usuarios ni desde el borde.",
    ],
]

TOOLS = [
    [
        "Nmap",
        "Puertos y versiones que realmente responden, comparados con la tabla de direccionamiento.",
        "Se ejecuta desde el PC de administración 192.168.134.30, limitado a 192.168.134.0/24. Se espera 80 y 53 en .10, y 25 y 110 en .20. Un puerto que no esté en el diseño se anota antes de tocar reglas. En la fase 4 este método se usó en un segmento de laboratorio con máquina virtual, no sobre el archivo de Packet Tracer.",
    ],
    [
        "OpenVAS (Greenbone)",
        "Servicios sin actualización, administración con credencial predecible y protocolos sin cifrado en los dos servidores.",
        "Se apunta solo a 192.168.134.10 y 192.168.134.20, con autorización del grupo. En Packet Tracer el hallazgo útil es de diseño: HTTP y POP3. En un sistema real, el mismo escáner lee versiones. No se dirige a redes de terceros ni al segmento de casa de la prueba anterior.",
    ],
    [
        "Wireshark",
        "Si el portal y el correo viajan en claro, y si el eco que el ASA niega obtiene respuesta.",
        "La captura se toma en el PC 192.168.134.80, que sí puede abrir el correo, o en el puerto del servidor. Si en la captura aparece una clave, el hallazgo es el protocolo: se cierra el archivo y se deja de usar POP3 y HTTP. No se usa para leer la clave de un compañero. El comando show access-list del ASA complementa la captura: el contador de la línea que niega el eco de .70 hacia .20 debe subir cuando esa prueba se hace.",
    ],
]

MATRIX = [
    ["Contenido para el estudiante", "Portal en www.unad.edu.co, servidor 192.168.134.10, también en IPv6.", "Cumple"],
    ["Comunicación asíncrona", "Correo del dominio unad.edu.co en 192.168.134.20.", "Cumple"],
    ["Movilidad dentro del centro", "SSID UNAD-TELEMATICA, VLAN 30, portátil 192.168.134.150.", "Cumple"],
    ["Acceso desde fuera del centro", "R2 representa el borde. No hay VPN ni publicación de los servicios.", "No cumple"],
    ["Identidad de cada estudiante", "Hay un buzón por integrante. La red inalámbrica usa una clave compartida.", "Cumple parcial"],
    ["Confidencialidad del canal", "El portal va en HTTP y el correo en POP3.", "No cumple"],
    ["Clase en vivo", "No hay voz, ni videoconferencia, ni QoS en el router.", "No cumple"],
    ["Continuidad", "Un solo servidor web y un solo servidor de correo.", "No cumple"],
    ["Contenido sobre IPv6", "El portal responde en 2001:DB8:134:1::10. El cliente de correo del simulador quedó en IPv4.", "Cumple parcial"],
]


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def round_box(draw, xy, fill, outline, radius=16, width=3):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def center_text(draw, xy, text, fnt, fill):
    x1, y1, x2, y2 = xy
    bbox = draw.multiline_textbbox((0, 0), text, font=fnt, spacing=4, align="center")
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.multiline_text(
        (x1 + (x2 - x1 - tw) / 2, y1 + (y2 - y1 - th) / 2),
        text,
        font=fnt,
        fill=fill,
        spacing=4,
        align="center",
    )


def build_diagram(path: Path) -> None:
    w, h = 1800, 1040
    img = Image.new("RGB", (w, h), "#F4F7F5")
    d = ImageDraw.Draw(img)
    ink = "#143024"
    green = "#0E6B3C"
    muted = "#3D4A42"
    d.rectangle((0, 0, w, 14), fill=green)
    title_font = font(34, True)
    d.text((48, 32), "Nodo de servicios de un centro UNAD", font=title_font, fill=ink)
    d.text(
        (48, 82),
        "192.168.134.0/24     ·     sitio IPv6 2001:DB8:134::/48     ·     un solo centro",
        font=font(20),
        fill=muted,
    )

    def box(xy, fill, text, title_size=20):
        round_box(d, xy, fill, green, 18, 3)
        fnt = font(title_size, True)
        bbox = d.multiline_textbbox((0, 0), text, font=fnt, spacing=5, align="center")
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        x1, y1, x2, y2 = xy
        pad = 16
        if tw > (x2 - x1 - pad) or th > (y2 - y1 - pad):
            raise SystemExit(f"El texto no cabe en {xy}: {text!r} ({tw}x{th})")
        center_text(d, xy, text, fnt, ink)

    box((40, 160, 300, 310), "#FFFFFF", "R2-Borde\n172.16.1.6\nSalida del centro", 22)
    box((430, 160, 730, 310), "#E7F3EC", "R1-Núcleo\nOSPF, área 0\nVLAN 10, 30 y 40", 22)
    box((900, 145, 1750, 255), "#E7F3EC", "VLAN 10 · Servidores · 192.168.134.0/26\nportal .10    correo .20    administración .30", 20)
    box((900, 275, 1750, 385), "#E7F0FA", "VLAN 30 · Personas · 192.168.134.128/26\nSSID UNAD-TELEMATICA    portátil .150", 20)
    box((900, 405, 1750, 545), "#F3EAF6", "VLAN 40 · Sala · 192.168.134.192/26\nDHCP .194   objetos .195   TV .200 .201 .202\nSSID IoT-UNAD    pool .210 a .229", 20)
    box((430, 680, 730, 860), "#FFF6E8", "ASA  FW-UNAD\ninterna .65\n172.16.1.2", 22)
    box((900, 680, 1750, 860), "#FFF6E8", "Usuarios · 192.168.134.64/26\nPC .70 y PC .80\nEl eco de .70 hacia el correo .20 queda negado", 20)

    def line(a, b):
        d.line((a, b), fill=green, width=4)

    line((300, 235), (430, 235))
    d.text((314, 196), "172.16.1.4/30", font=font(16), fill=muted)
    line((730, 185), (900, 200))
    line((730, 235), (900, 330))
    line((730, 285), (900, 475))
    line((580, 310), (580, 680))
    d.text((596, 470), "172.16.1.0/30", font=font(16), fill=muted)
    line((730, 770), (900, 770))

    d.text(
        (40, 940),
        "El cortafuegos está delante de los usuarios. Portal, correo, pantallas y objetos comparten R1 y siguen en VLAN distintas.",
        font=font(20),
        fill=muted,
    )
    img.save(path, "PNG")


def set_run_font(run, name="Times New Roman", size=12, bold=False, color=None, italic=False):
    run.font.name = name
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def shade_cell(cell, hex_color):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")


def set_cell_border(cell):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:color"), "C5D0C8")


def prevent_row_split(row):
    tr = row._tr
    tr_pr = tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    tr_pr.append(cant)


def add_page_number(paragraph):
    run = paragraph.add_run()
    set_run_font(run, size=10, color="52605A")
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def add_rich_paragraph(doc, text, size=12, bold=False, center=False, space_after=8, space_before=0, italic=False, color=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = 1.15
    parts = re.split(r"\*\*(.+?)\*\*", text)
    for i, part in enumerate(parts):
        if part == "":
            continue
        run = p.add_run(part)
        set_run_font(run, size=size, bold=bold or i % 2 == 1, italic=italic, color=color)
    return p


def add_heading_para(doc, text, level):
    size = 16 if level == 1 else 13
    before = 16 if level == 1 else 12
    add_rich_paragraph(doc, text, size=size, bold=True, space_before=before, space_after=6, color=GREEN_DARK)


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.35)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run("•  " + item)
        set_run_font(run, size=12)


def set_widths(table, widths):
    table.autofit = False
    table.allow_autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            row.cells[idx].width = Cm(width)
    tbl = table._tbl
    tbl_pr = tbl.tblPr if tbl.tblPr is not None else OxmlElement("w:tblPr")
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    total = int(sum(widths) * 567)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")


def write_cell(cell, text, bold=False, size=10.5, color=None, fill=None, center=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    parts = re.split(r"\*\*(.+?)\*\*", text)
    for i, part in enumerate(parts):
        if part == "":
            continue
        run = p.add_run(part)
        set_run_font(run, size=size, bold=bold or i % 2 == 1, color=color or "1C2830")
    if fill:
        shade_cell(cell, fill)
    set_cell_border(cell)
    cell.vertical_alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_table(doc, headers, rows, widths, fills=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(table, widths)
    for i, header in enumerate(headers):
        write_cell(table.rows[0].cells[i], header, bold=True, size=10.5, color="FFFFFF", fill=GREEN, center=True)
    prevent_row_split(table.rows[0])
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    header_mark = OxmlElement("w:tblHeader")
    header_mark.set(qn("w:val"), "true")
    tr_pr.append(header_mark)
    for r, row in enumerate(rows):
        fill = None
        if fills:
            fill = fills[r]
        elif r % 2 == 1:
            fill = ROW
        for c, value in enumerate(row):
            write_cell(table.rows[r + 1].cells[c], value, size=10.5, fill=fill)
        prevent_row_split(table.rows[r + 1])
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def verdict_fill(label):
    if label == "Cumple":
        return "E5F4EA"
    if label == "Cumple parcial":
        return "FFF4D6"
    return "FDECEC"


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.header_distance = Cm(0.6)
    section.footer_distance = Cm(0.5)
    section.different_first_page_header_footer = False

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor.from_string(INK)
    pf = normal.paragraph_format
    pf.line_spacing = 1.15
    pf.space_after = Pt(8)

    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = hp.add_run("Redes y Comunicaciones  ·  202016898  ·  Fase 5")
    set_run_font(run, size=9, color="52605A")

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run("Evaluación del proyecto de redes y comunicaciones  ·  página ")
    set_run_font(run, size=9, color="52605A")
    add_page_number(fp)


def build_docx(path: Path) -> None:
    doc = Document()
    configure_document(doc)

    add_rich_paragraph(doc, "Universidad Nacional Abierta y a Distancia", size=12, bold=True, center=True, space_after=2, color=GREEN_DARK)
    add_rich_paragraph(doc, "Escuela de Ciencias Básicas, Tecnología e Ingeniería", size=12, center=True, space_after=2)
    add_rich_paragraph(doc, "Ingeniería de Sistemas", size=12, center=True, space_after=10)
    add_rich_paragraph(doc, "Fase 5", size=14, bold=True, center=True, space_after=2, color=GREEN)
    add_rich_paragraph(doc, "Evaluación del proyecto de redes y comunicaciones", size=18, bold=True, center=True, space_after=8, color=GREEN_DARK)
    add_rich_paragraph(doc, "Curso Redes y Comunicaciones  ·  Código 202016898", size=12, center=True, space_after=12)

    cover_rows = [
        ["Estudiante", "Jhon Carlos Acevedo Mendoza"],
        ["Código del estudiante", "[completar]"],
        ["Centro (CEAD o UDR)", "[completar]"],
        ["Grupo colaborativo", "[número de grupo]"],
        ["Integrantes", "Eduar [apellido y código]; [integrante 3]; [integrante 4]"],
        ["Tutor", "Alkigner Cuesta Rodriguez"],
        ["Fecha", "30 de noviembre de 2026"],
    ]
    add_table(doc, ["Dato", "Registro"], cover_rows, [5.2, 10.8])
    add_rich_paragraph(
        doc,
        "Antes de subir el archivo hay que completar código, centro, grupo y nombres, grabar el video con la topología en pantalla y publicar en el foro un aporte escrito con las palabras de quien lo firma. Este documento reúne la evaluación técnica para que el grupo la revise. No reemplaza el mensaje del foro ni la grabación.",
        size=11,
        italic=True,
        space_before=8,
    )

    add_heading_para(doc, "1. Qué se evalúa", 1)
    add_rich_paragraph(
        doc,
        "El resultado de aprendizaje de la fase pide evaluar despliegues de servicios avanzados en redes y comunicaciones, con la seguridad gestionada, y decidir si sirven en un escenario actual de transmisión de datos. El escenario es el nodo de un centro de la Universidad Nacional Abierta y a Distancia construido en las fases anteriores. Esta fase no abre otro direccionamiento ni otro lugar.",
    )
    add_rich_paragraph(
        doc,
        "La evaluación recorre cuatro preguntas. Cuáles servicios convergentes ya están montados sobre esa red y cómo. Qué cinco ataques los pueden afectar y cómo se contiene cada uno. Con qué tres herramientas se detectan las vulnerabilidades del propio nodo. Y, entre teleasistencia, teletrabajo, telemedicina y teleeducación, cuál puede sostener esta red y en qué condiciones técnicas.",
    )
    add_rich_paragraph(
        doc,
        "La lectura de apoyo es Martín (2018), en lo que corresponde a los fundamentos del teletrabajo, y Camargo Ariza, Gómez Rojas y Gasca (2020), sobre la ciudad inteligente y la gestión de las TIC. La convergencia se entiende como en Mejía Fajardo (2009): voz, datos y video, cuando existen, viajan por la misma infraestructura IP y pueden seguir separados en VLAN.",
    )

    add_heading_para(doc, "2. El nodo que se evalúa", 1)
    add_rich_paragraph(
        doc,
        "El diseño es de un solo sitio. R1-Núcleo concentra las VLAN. R2-Borde representa la salida del centro y no tiene detrás un segundo campus. Entre R1 y R2 el enlace es 172.16.1.4/30. El ASA, nombrado FW-UNAD, queda delante de los usuarios: su lado externo es 172.16.1.2 y el de R1 es 172.16.1.1. El enrutamiento interior es OSPF, proceso 1, área 0. Con una sola salida, la ruta por defecto cumple; no se simuló un segundo sistema autónomo.",
    )
    add_rich_paragraph(
        doc,
        "La red del centro es la clase C 192.168.134.0/24, partida en cuatro subredes /26. El sitio IPv6 de documentación es 2001:DB8:134::/48, con tres prefijos /64: :1 para servidores, :2 para la red inalámbrica de personas y :3 para la subred que numera el router por DHCPv6.",
    )
    add_table(
        doc,
        ["Subred", "Uso", "Direcciones que importan para esta fase"],
        SUBNETS,
        [4.2, 4.6, 7.2],
    )
    add_rich_paragraph(
        doc,
        "El cortafuegos hace traducción de direcciones dinámica e inspección ICMP. Niega el eco que sale de 192.168.134.70 hacia el correo 192.168.134.20, y niega el eco que entra desde fuera hacia 192.168.134.64/26. El PC 192.168.134.80 sí puede usar el portal y el correo. La política demuestra una regla concreta. No aísla a los estudiantes de los servicios educativos.",
        space_before=6,
    )
    doc.add_picture(str(DIAGRAM), width=Cm(15.8))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_rich_paragraph(
        doc,
        "Figura 1. Servicios del centro sobre el direccionamiento ya definido. Las VLAN comparten el núcleo y no comparten dominio de difusión.",
        size=10,
        italic=True,
        center=True,
        space_before=2,
    )

    add_heading_para(doc, "3. Servicios basados en redes convergentes", 1)
    add_rich_paragraph(
        doc,
        "Cinco servicios usan la infraestructura IP del nodo. Cuatro transportan datos de personas o de objetos. El tercero transporta la imagen de la sala porque las pantallas abren la página. La voz y la videoconferencia no están en el diseño; se tratan al final de esta sección porque la teleeducación en vivo las necesita y hoy no existen.",
    )

    service_text = [
        (
            "3.1 Portal web institucional y DNS",
            "El portal es el servicio de datos del centro. Vive en SRV-WEB, con dirección 192.168.134.10/26, puerta de enlace 192.168.134.1 y VLAN 10. En IPv6 la dirección es 2001:DB8:134:1::10. El mismo equipo resuelve www.unad.edu.co hacia el portal y mail.unad.edu.co hacia el correo. Lo abren el PC de administración, los dos usuarios que están detrás del ASA, el portátil de la red inalámbrica y los tres televisores.",
            "La característica que define al servicio es la de concentrar el aviso en un solo sitio y entregarlo por la red IP, sin un canal paralelo de datos. La funcionalidad dentro de la red es doble: informa a quien está en el centro y alimenta las pantallas de la sala. El borde no publica el puerto 80. Quien está fuera de la cobertura no llega al portal.",
        ),
        (
            "3.2 Correo institucional",
            "El correo usa el dominio unad.edu.co en SRV-CORREO, 192.168.134.20/26, VLAN 10, con nombre mail.unad.edu.co. Los protocolos del diseño son SMTP para el envío y POP3 para la descarga. Hay un buzón por integrante. La dirección IPv6 de documentación es 2001:DB8:134:1::20. En el simulador, el cliente de correo se probó con la pila IPv4; el ping y el portal sí se probaron en IPv6. Conviene conservar esa diferencia.",
            "El servicio da el contacto asíncrono del centro. Un integrante escribe y otro lee cuando abre el buzón. El ASA deja pasar ese tráfico desde la subred de usuarios y solo niega el eco de 192.168.134.70 hacia este servidor. POP3 entrega el buzón en claro. Esa característica pesa en la evaluación de seguridad y en la de teleeducación.",
        ),
        (
            "3.3 Señalización de la sala",
            "Tres televisores, en 192.168.134.200, .201 y .202, abren el mismo portal. La VLAN es la 40, la puerta de enlace es 192.168.134.193 y las direcciones son fijas. El pool DHCP de esa VLAN empieza en .210, de modo que un fallo del pool no les quita el número.",
            "El servicio converge con el portal: la sala muestra la página, no un canal de televisión. No hay codificador, ni multicast de video, ni guía de programación. La funcionalidad es de aviso local. Sirve para orientar a quien está en la sala y depende por completo de que SRV-WEB responda.",
        ),
        (
            "3.4 Acceso inalámbrico",
            "La red de personas está en la VLAN 30, subred 192.168.134.128/26, puerta 192.168.134.129. El portátil de prueba usa 192.168.134.150. El SSID es UNAD-TELEMATICA, con WPA2 y clave compartida. En IPv6 el prefijo es 2001:DB8:134:2::/64 y el SSID es UNAD-TELEMATICA-V6. Los objetos no entran por este SSID.",
            "La funcionalidad es de movilidad dentro del centro: el mismo portal y el mismo correo, sin cable. La característica de seguridad es la clave compartida. Cualquier persona que la conozca queda en la VLAN de personas. Esa decisión, aceptable para una práctica de conectividad, queda corta cuando el servicio se evalúa como canal de una actividad a distancia.",
        ),
        (
            "3.5 Registro de objetos del centro",
            "La lámpara, la cámara y el sensor se asocian al Home Gateway 192.168.134.195, VLAN 40, SSID IoT-UNAD. El servidor DHCP de la VLAN está en 192.168.134.194 y el pool POOL-CONVERGENTE cubre de .210 a .229. Cuando el objeto lo admite, el direccionamiento IPv6 de apoyo es 2001:DB8:134:3::10.",
            "La funcionalidad es medir y dejar registro del espacio. Camargo Ariza et al. (2020) describen esa operación —capturar, transmitir e informar— como parte del nivel operativo de una ciudad. Aquí ocurre en una sala. La cámara observa el centro; por eso su administración no puede quedar en una credencial de ejemplo compartida por todos los objetos.",
        ),
    ]
    for title, a, b in service_text:
        add_heading_para(doc, title, 2)
        add_rich_paragraph(doc, a)
        add_rich_paragraph(doc, b)

    add_heading_para(doc, "3.6 Síntesis de implementación", 2)
    add_table(
        doc,
        ["Servicio", "Características", "Funcionalidad en la red", "Dónde queda"],
        SERVICES,
        [3.4, 4.2, 4.4, 4.4],
    )

    add_heading_para(doc, "3.7 Voz y videoconferencia", 2)
    add_rich_paragraph(
        doc,
        "Una red convergente, en el sentido de Mejía Fajardo (2009), también puede llevar voz y video de una sesión en vivo. Este nodo no los lleva. No hay servidor de colaboración, ni marcado de prioridad en R1, ni regla del ASA para un servicio que no existe. Reservar 192.168.134.40 y 2001:DB8:134:1::40 en la VLAN de servidores sería el lugar natural de ese equipo, con permiso desde la subred de usuarios y sin publicación en el borde. Mientras esa reserva no esté configurada y probada, la voz no forma parte de los servicios implementados y la evaluación de la teleeducación no la cuenta como disponible.",
    )

    add_heading_para(doc, "4. Cinco ataques que pueden afectar la red", 1)
    add_rich_paragraph(
        doc,
        "Los cinco ataques se eligieron porque cada uno afecta un servicio que el nodo sí tiene. La contención se describe sobre este direccionamiento. No se describe el procedimiento para provocar el ataque.",
    )
    add_table(
        doc,
        ["Ataque", "Descripción", "Servicios que afecta", "Cómo se evita en este nodo"],
        ATTACKS,
        [3.3, 4.6, 3.3, 5.2],
    )
    add_rich_paragraph(
        doc,
        "Hay un orden entre ellos. La clave compartida de la red inalámbrica y el correo en claro facilitan el segundo ataque. El servidor único convierte una falla o una saturación en pérdida del aviso de la sala. El pool corto y la credencial de los objetos afectan la VLAN 40, que es la misma de las pantallas. Separar VLAN, como ya se hizo, reduce el alcance. No cierra la administración ni cifra el contenido.",
        space_before=4,
    )

    add_heading_para(doc, "5. Tres herramientas para detectar vulnerabilidades", 1)
    add_rich_paragraph(
        doc,
        "Las tres herramientas se usan sobre el prefijo del proyecto o sobre los dos servidores, desde un equipo del grupo. PRTG, ya instalado en la prueba de Windows de la fase 4, se conserva como vigilancia de disponibilidad y no cuenta como detector de vulnerabilidades: avisa que un puerto dejó de responder y no dice si el servicio está mal configurado.",
    )
    add_table(
        doc,
        ["Herramienta", "Qué detecta aquí", "Cómo se usa"],
        TOOLS,
        [3.2, 5.4, 7.8],
    )
    add_rich_paragraph(
        doc,
        "El orden de trabajo es inventario, análisis y comprobación. Nmap dice qué puertos hay. OpenVAS dice cuáles de esos servicios están débiles en los dos servidores. Wireshark y el contador del ASA dicen si la regla del eco y el cifrado se comportan como están escritos. Un hallazgo se corrige en el diseño antes de ampliar el servicio hacia fuera del centro.",
        space_before=4,
    )

    add_heading_para(doc, "6. Cuatro servicios a distancia", 1)
    add_rich_paragraph(
        doc,
        "La actividad pide describir los cuatro y evaluar uno. Se describen los cuatro con el rasgo que los distingue. La evaluación, en la sección 7, es la de teleeducación.",
    )
    add_heading_para(doc, "6.1 Teleasistencia", 2)
    add_rich_paragraph(
        doc,
        "La teleasistencia es el acompañamiento a distancia de una persona que necesita apoyo social, administrativo o técnico. El canal tiene que ser estable, la identidad de quien atiende y de quien recibe tiene que estar clara, y los datos del caso no pueden viajar en claro. No es un acto clínico. Un centro universitario podría usarla para orientar un trámite. Este nodo no tiene un servicio de turno, ni un registro de casos, ni un canal cifrado de atención. La teleasistencia no es el servicio que la red puede sostener hoy.",
    )
    add_heading_para(doc, "6.2 Teletrabajo", 2)
    add_rich_paragraph(
        doc,
        "Martín (2018) describe el teletrabajo como una forma flexible de organizar el trabajo: la actividad profesional se realiza sin presencia física en la organización durante una parte importante de la jornada, con procesamiento electrónico de la información y un medio de telecomunicación permanente entre la persona y la organización. El texto distingue modalidades según el lugar: el domicilio, la oficina satélite, el telecentro compartido, el trabajo móvil y los centros rurales de teleservicio. Entre las actividades que pueden hacerse así está la enseñanza.",
    )
    add_rich_paragraph(
        doc,
        "Las ventajas que el mismo texto reparte entre la persona, la organización y la sociedad —flexibilidad, menos desplazamiento, posibilidad de participar desde otro lugar— dependen de ese canal permanente. También enuncia los costos: aislamiento si se corta el contacto con la organización, mezcla del tiempo de la casa con el del trabajo, desconfianza de quien dirige si solo sabe controlar por presencia, y reserva de la información que viaja por la red. La pregunta práctica del texto, antes de adoptar el esquema, es si la infraestructura y las personas están preparadas.",
    )
    add_heading_para(doc, "6.3 Telemedicina", 2)
    add_rich_paragraph(
        doc,
        "La telemedicina es un servicio de salud a distancia: consulta, seguimiento o lectura de imágenes, con datos clínicos que exigen reserva, calidad de audio e imagen, y continuidad. Una cámara de un laboratorio de redes no es un dispositivo clínico. Este nodo no tiene historia clínica, ni un estándar de imagen médica, ni un compromiso de disponibilidad. La telemedicina no aplica al proyecto.",
    )
    add_heading_para(doc, "6.4 Teleeducación", 2)
    add_rich_paragraph(
        doc,
        "La teleeducación es el proceso de enseñanza y aprendizaje mediado por redes. Puede ser asíncrona, cuando el estudiante abre un contenido y escribe por correo, o sincrónica, cuando el grupo coincide en una sesión de audio y video. La UNAD trabaja con ese modelo. Por eso es el servicio que corresponde evaluar sobre un nodo de un centro de la misma universidad: el portal, el correo y la red inalámbrica son piezas de una actividad educativa, no de una consulta médica ni de una tienda.",
    )

    add_heading_para(doc, "7. Cumplimiento técnico de la teleeducación", 1)
    add_rich_paragraph(
        doc,
        "Se compara cada condición técnica de la teleeducación con lo que el nodo tiene hoy. Cumple cuando el servicio ya está direccionado y es usable dentro del diseño. Cumple parcial cuando hay una parte y falta otra que cambia el resultado. No cumple cuando la condición no está construida.",
    )
    matrix_fills = [verdict_fill(row[2]) for row in MATRIX]
    add_table(
        doc,
        ["Condición técnica", "Evidencia en el nodo", "Cumplimiento"],
        MATRIX,
        [4.6, 8.6, 3.2],
        fills=matrix_fills,
    )
    add_rich_paragraph(
        doc,
        "El resultado es acotado. Dentro del centro, un estudiante abre el portal, usa el correo del dominio y se conecta por la red inalámbrica. Eso sostiene una teleeducación asíncrona de sala: aviso, lectura y mensaje. No sostiene la teleeducación a distancia. Quien está en su casa no entra, porque el borde no ofrece acceso remoto. El contenido y el buzón viajan en claro. No hay sesión en vivo. Un solo servidor concentra el aviso, y las pantallas caen con él.",
        space_before=4,
    )
    add_rich_paragraph(
        doc,
        "La respuesta a la pregunta de infraestructura de Martín (2018) queda en el mismo punto. Para los servicios de datos dentro del edificio, la infraestructura está armada y segmentada. Para el teletrabajo de un tutor desde su domicilio, o para el estudio desde la casa del estudiante, falta el tramo que el propio concepto exige: telecomunicación permanente entre quien está lejos y la organización, con la información protegida. La enseñanza figura entre las actividades teletrabajables. La limitación de este proyecto es técnica.",
    )
    add_rich_paragraph(
        doc,
        "Tres cambios, en este orden, acercarían el nodo a la teleeducación a distancia. Primero, cifrar el portal y el correo y reemplazar la clave compartida de las personas por autenticación individual. Segundo, un acceso remoto terminado en el ASA, solo para los buzones y el portal, sin abrir la VLAN de los objetos. Tercero, el servicio de voz y video en la dirección libre 192.168.134.40, con prioridad en R1, después de que los dos anteriores estén probados. Ampliar cobertura sin cifrado reproduciría fuera del centro los ataques de la sección 4.",
    )

    add_heading_para(doc, "8. Teletrabajo, comercio electrónico y ciudad inteligente", 1)
    add_rich_paragraph(
        doc,
        "Martín (2018) pide mirar el teletrabajo en tres planos. En el plano social, la modalidad permite estudiar o trabajar desde otro lugar y, a la vez, puede aislar a la persona si desaparece el contacto con el centro. En el plano económico, el ahorro de desplazamiento aparece cuando el canal remoto existe. En este nodo ese ahorro no se materializa: para usar el portal hay que estar bajo la cobertura de la VLAN 30 o sentado en la subred de usuarios. En el plano tecnológico, las dos condiciones del texto —procesamiento electrónico y telecomunicación permanente— son el portal y el enlace. El enlace permanente hacia fuera del centro no está construido, y la reserva de la información queda abierta mientras el tráfico vaya en claro.",
    )
    add_rich_paragraph(
        doc,
        "El comercio electrónico, tratado en el mismo referente, necesita un canal donde una transacción pueda identificarse, protegerse y completarse. Este nodo no tiene catálogo, registro de pedidos ni pago. El portal puede informar un trámite institucional. Esa función no es una tienda. La implicación tecnológica coincide con la del teletrabajo: sin identidad por usuario y sin cifrado, una transacción no tiene a quién atribuirse. Por eso el comercio electrónico no es el servicio evaluado.",
    )
    add_rich_paragraph(
        doc,
        "Camargo Ariza, Gómez Rojas y Gasca (2020) estudian cómo la gestión de las TIC puede llevar una ciudad hacia un modelo inteligente, con información oportuna para decidir, más participación y más transparencia. Su modelo separa un nivel estratégico de gobierno de la tecnología, un nivel táctico de servicios —economía, gobierno, personas, vida, movilidad y ambiente— y un nivel operativo de captura, transmisión y uso de la información. El nodo toca solo el último, y en una sala: tres sensores y tres pantallas. No hay un plan de ciudad, ni integración con transporte, energía o agua, ni una instancia que decida qué se hace con el dato de la cámara. Llamar ciudad inteligente a este laboratorio excedería la evidencia. El uso ajustado de la lectura es otro: los objetos ya capturan, y la gestión de ese dato —quién lo ve, dónde se guarda, qué pasa si la cámara queda abierta— todavía no está resuelta. Esa gestión es la que el nivel estratégico del modelo exige antes de ampliar el despliegue.",
    )

    add_heading_para(doc, "9. Conclusiones", 1)
    conclusions = [
        "El nodo sigue siendo el de las fases anteriores: 192.168.134.0/24 en cuatro subredes, sitio 2001:DB8:134::/48, un centro, OSPF interior y el ASA delante de los usuarios. Esta fase lo evalúa y no lo rediseña.",
        "Cinco servicios convergentes están implementados sobre esa infraestructura: portal y DNS, correo institucional, señalización en tres televisores, acceso inalámbrico de personas y registro de objetos. Comparten R1 y conservan VLAN distintas. La voz y la videoconferencia no están implementadas.",
        "Los ataques que corresponden a este diseño son la suplantación del SSID, el correo falso contra el dominio, la caída del servidor único, el agotamiento del pool de veinte direcciones y la administración compartida de los objetos. Nmap, OpenVAS y Wireshark, en ese orden y solo sobre el propio prefijo, alcanzan para verlos. PRTG sigue siendo el monitor de disponibilidad.",
        "De los cuatro servicios a distancia, el que aplica es la teleeducación. Dentro del centro cumple para contenido, correo y movilidad. No cumple para el acceso desde fuera, la confidencialidad, la clase en vivo y la continuidad. El teletrabajo, tal como lo define Martín (2018), tropieza con la misma ausencia de canal remoto protegido. La telemedicina y la teleasistencia no tienen servicio que las sostenga. El comercio electrónico no está diseñado.",
        "La lectura de Camargo Ariza et al. (2020) sitúa sensores y pantallas en el nivel operativo. El laboratorio llega hasta ahí. La decisión sobre la cámara y la negativa a presentar la sala como una ciudad forman parte de la evaluación, porque el modelo pide gobierno del dato antes que cantidad de dispositivos.",
    ]
    for item in conclusions:
        add_bullets(doc, [item])

    add_heading_para(doc, "Referencias", 1)
    references = [
        "Camargo Ariza, L. L., Gómez Rojas, J. y Gasca, M. C. (2020). *La ciudad inteligente y la gestión de las TIC*. Editorial Unimagdalena.",
        "Martín, P. (2018). *Teletrabajo y comercio electrónico*. Ministerio de Educación y Formación Profesional.",
        "Mejía Fajardo, Á. M. (2009). *Redes convergentes*. Universidad Militar Nueva Granada.",
    ]
    for ref in references:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.first_line_indent = Cm(-1.25)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        parts = re.split(r"\*(.+?)\*", ref)
        for i, part in enumerate(parts):
            if part == "":
                continue
            run = p.add_run(part)
            set_run_font(run, size=12, italic=(i % 2 == 1))

    add_heading_para(doc, "Apéndice A. Guion del video", 1)
    add_rich_paragraph(
        doc,
        "El video lo graban los integrantes. La topología de la figura 1, o la de Packet Tracer si el grupo ya la tiene, permanece en pantalla. El texto de abajo cabe en cinco minutos si se habla con calma y sin leer las tablas enteras. Si la guía del periodo permite más tiempo, en el tramo final se muestra la matriz de la sección 7 y cada integrante dice la fila que preparó.",
    )
    guion = [
        ("0:00", "Presentación. Nombre, programa, curso 202016898 y fase 5. El escenario es un nodo de un centro UNAD. La red que se evalúa es 192.168.134.0/24 y el sitio IPv6 2001:DB8:134::/48. Se señala R1, el ASA y las cuatro VLAN en la figura."),
        ("0:30", "Criterio de convergencia: portal, correo, pantallas y objetos usan la misma infraestructura IP, cada uno en su VLAN."),
        ("0:45", "Portal y DNS en 192.168.134.10. Correo en .20, dominio unad.edu.co. Tres televisores en .200, .201 y .202, que abren ese portal y no tienen un servidor de video propio."),
        ("1:40", "Red inalámbrica de personas, VLAN 30, SSID UNAD-TELEMATICA, portátil .150. Objetos en otro SSID, gateway .195, VLAN 40. DHCP de .210 a .229."),
        ("2:20", "La voz y la videoconferencia no están en la red. Se dice con la figura a la vista para que no se den por implementadas."),
        ("2:35", "Cinco ataques, uno por frase: SSID suplantado por la clave compartida; correo falso contra el dominio; caída del único servidor web o de correo, que también apaga las pantallas; pool de veinte direcciones agotado; cámara con credencial de ejemplo. De cada uno, la medida: 802.1X, claves distintas, copia de respaldo, DHCP snooping y administración solo desde .30."),
        ("3:40", "Tres herramientas. Nmap desde .30 contra el propio prefijo. OpenVAS solo contra .10 y .20. Wireshark en .80 para ver si el portal y el correo van en claro y si el eco negado a .70 no obtiene respuesta. PRTG vigila si el puerto sigue arriba."),
        ("4:20", "Se nombran teleasistencia, teletrabajo, telemedicina y teleeducación. El servicio evaluado es la teleeducación. Dentro del centro se puede abrir el portal, escribir por correo y entrar por la red inalámbrica. Desde la casa no hay acceso. El canal va en claro y no hay clase en vivo. Martín (2018) exige telecomunicación permanente y procesamiento electrónico; la segunda condición está, la primera solo dentro del edificio. Camargo Ariza et al. (2020) dejan los sensores en el nivel operativo. La sala llega hasta ahí."),
        ("5:00", "Cierre. La red queda apta para los servicios de datos del centro y corta para la educación a distancia mientras no tenga acceso remoto, cifrado e identidad por usuario. Cada integrante que participó dice su nombre."),
    ]
    add_table(doc, ["Minuto", "Qué se dice, con la red en pantalla"], guion, [2.4, 14.0])

    add_heading_para(doc, "Apéndice B. Borradores para el foro", 1)
    add_rich_paragraph(
        doc,
        "La participación se califica por mensajes publicados en el foro de la fase, dentro del plazo, con el nombre de quien escribe. Los textos siguientes son una base técnica para reescribir. Publicarlos tal cual, o pegar una captura de un mensaje que no se envió, no constituye el aporte.",
    )
    add_heading_para(doc, "Presentación", 2)
    add_rich_paragraph(
        doc,
        "Soy Jhon Carlos Acevedo Mendoza, de Ingeniería de Sistemas. Mi correo institucional es [completar] y mi usuario de Teams es [completar]. En esta fase evalúo el nodo del centro que venimos trabajando: servicios sobre el direccionamiento ya hecho, ataques de esa red y la pregunta de si alcanza para teleeducación. No propongo cambiar las direcciones.",
        italic=True,
    )
    add_heading_para(doc, "Servicios sobre la red ya definida", 2)
    add_rich_paragraph(
        doc,
        "Dejo cinco servicios sobre 192.168.134.0/24. Portal y DNS en .10, correo unad.edu.co en .20, televisores fijos en .200, .201 y .202, portátil en .150 por el SSID de personas, y objetos en .195 con el pool de .210 a .229. La voz no la doy por hecha: no hay servidor ni QoS. Si el grupo tiene ya el archivo de Packet Tracer de la fase anterior, el video puede mostrar esos mismos equipos.",
        italic=True,
    )
    add_heading_para(doc, "Seguridad y servicio evaluado", 2)
    add_rich_paragraph(
        doc,
        "Los ataques que veo en nuestra red son el SSID con clave compartida, el correo falso al dominio, la caída del servidor único, el pool de veinte direcciones y la credencial de ejemplo de la cámara. Para verlos usaría Nmap desde .30, OpenVAS solo contra .10 y .20, y Wireshark en .80. El servicio que evalúo es la teleeducación: dentro del centro sí hay portal, correo y red inalámbrica; desde la casa no hay cómo entrar, y el canal va en claro. Telemedicina y comercio electrónico no están en el diseño.",
        italic=True,
    )
    add_heading_para(doc, "Espacio de los demás integrantes", 2)
    add_rich_paragraph(
        doc,
        "Eduar y los demás integrantes escriben su propio mensaje. Un reparto posible, para no repetir el mismo párrafo, es este: una persona resume las cuatro modalidades a distancia con sus palabras; otra explica un ataque y la herramienta con la que lo buscaría; otra cuenta cómo se grabó el video y qué quedó pendiente del Packet Tracer. Cada texto lleva el nombre de quien lo publica.",
    )

    add_heading_para(doc, "Apéndice C. Pendientes antes de entregar", 1)
    pending = [
        ["Código, centro, número de grupo y nombres completos", "Portada de este archivo"],
        ["Revisión del grupo sobre las cinco conclusiones", "Foro y video"],
        ["Video con la topología en pantalla y la voz de los integrantes", "Enlace en el foro, según indique la guía"],
        ["Archivos .pkt de la fase anterior, si el tutor los pide otra vez", "El mismo comprimido, un solo integrante lo sube"],
        ["No publicar la clave de la red inalámbrica en el foro", "Se habla de clave compartida, sin escribirla"],
    ]
    add_table(doc, ["Pendiente", "Dónde se resuelve"], pending, [10.4, 6.0])

    doc.save(path)


def ppt_set_run(run, size, bold, color, font_name="Calibri"):
    run.font.name = font_name
    run.font.size = PptPt(size)
    run.font.bold = bold
    run.font.color.rgb = PptRGB.from_string(color)


def add_textbox(slide, l, t, w, h, text, size, bold, color, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    ppt_set_run(run, size, bold, color)
    return box


def add_bullets_slide(tf, items, size=18):
    tf.clear()
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.level = 0
        p.space_after = PptPt(8)
        run = p.add_run()
        run.text = item
        ppt_set_run(run, size, False, INK)


def style_table(table, header_fill="0E6B3C"):
    for cell in table.rows[0].cells:
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.LEFT
            for run in p.runs:
                ppt_set_run(run, 12, True, "FFFFFF")
        cell.fill.solid()
        cell.fill.fore_color.rgb = PptRGB.from_string(header_fill)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            tc = cell._tc
            tc_pr = tc.get_or_add_tcPr()
            mar = tc_pr.find(ppt_qn("a:mar"))  # not used
            if r == 0:
                continue
            for p in cell.text_frame.paragraphs:
                for run in p.runs:
                    ppt_set_run(run, 11, False, INK)
            cell.fill.solid()
            label = cell.text_frame.text.strip()
            if c == len(row.cells) - 1 and label in ("Cumple", "Cumple parcial", "No cumple"):
                cell.fill.fore_color.rgb = PptRGB.from_string(verdict_fill(label))
            elif r % 2 == 0:
                cell.fill.fore_color.rgb = PptRGB.from_string("F4F7F5")
            else:
                cell.fill.fore_color.rgb = PptRGB.from_string("FFFFFF")
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE


def new_slide(prs, title):
    layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(layout)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PptRGB.from_string("F7F6F3")
    bar = slide.shapes.add_shape(1, Emu(0), Emu(0), prs.slide_width, PptCm(0.28))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PptRGB.from_string(GREEN)
    bar.line.fill.background()
    add_textbox(slide, PptCm(0.9), PptCm(0.45), PptCm(30), PptCm(1.3), title, 28, True, GREEN_DARK)
    return slide


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build_pptx(path: Path) -> None:
    prs = Presentation()
    prs.slide_width = PptCm(33.867)
    prs.slide_height = PptCm(19.05)
    prs.core_properties.title = "Fase 5. Evaluación del proyecto de redes y comunicaciones"
    prs.core_properties.author = "Jhon Carlos Acevedo Mendoza"
    prs.core_properties.subject = "Redes y Comunicaciones 202016898"

    slide = new_slide(prs, "")
    add_textbox(slide, PptCm(1.2), PptCm(3.2), PptCm(30), PptCm(1.2), "UNIVERSIDAD NACIONAL ABIERTA Y A DISTANCIA", 16, True, GREEN)
    add_textbox(slide, PptCm(1.2), PptCm(5.0), PptCm(30), PptCm(3.2), "Evaluación del proyecto\nde redes y comunicaciones", 40, True, GREEN_DARK)
    add_textbox(slide, PptCm(1.2), PptCm(10.2), PptCm(28), PptCm(1.2), "Fase 5  ·  Curso 202016898  ·  Ingeniería de Sistemas", 18, False, INK)
    add_textbox(slide, PptCm(1.2), PptCm(12.4), PptCm(28), PptCm(3.2), "Jhon Carlos Acevedo Mendoza\nGrupo [número]  ·  Tutor: Alkigner Cuesta Rodriguez\n30 de noviembre de 2026", 18, False, INK)
    notes(slide, "Presentación. Nombre, programa y curso. Decir que el escenario es un nodo de un centro UNAD y que la red no se cambia en esta fase.")

    slide = new_slide(prs, "El nodo que se evalúa")
    slide.shapes.add_picture(str(DIAGRAM), PptCm(0.8), PptCm(2.1), PptCm(20.5), PptCm(11.2))
    box = slide.shapes.add_textbox(PptCm(21.6), PptCm(2.3), PptCm(11.2), PptCm(14))
    add_bullets_slide(
        box.text_frame,
        [
            "Un solo centro. R2 es el borde, no otro campus.",
            "Cuatro subredes /26 dentro de 192.168.134.0/24.",
            "IPv6 de documentación: 2001:DB8:134::/48.",
            "OSPF en el interior. Una sola salida.",
            "El ASA está delante de los usuarios.",
            "Niega el eco de .70 hacia el correo .20.",
        ],
        16,
    )
    notes(slide, "Señalar R1, el ASA y las cuatro VLAN. Repetir el prefijo 192.168.134.0/24 y el sitio IPv6. Aclarar que es un solo centro.")

    slide = new_slide(prs, "Cinco servicios sobre la misma red")
    where = [
        "SRV-WEB 192.168.134.10, VLAN 10, www.unad.edu.co",
        "SRV-CORREO 192.168.134.20, VLAN 10, dominio unad.edu.co",
        "Televisores .200, .201 y .202, VLAN 40",
        "VLAN 30, portátil .150, SSID UNAD-TELEMATICA",
        "Gateway .195, VLAN 40, pool .210 a .229",
    ]
    rows = [["Servicio", "Dónde está"]] + [[s[0], place] for s, place in zip(SERVICES, where)]
    table = slide.shapes.add_table(len(rows), 2, PptCm(0.9), PptCm(2.3), PptCm(32), PptCm(12.5)).table
    table.columns[0].width = PptCm(13)
    table.columns[1].width = PptCm(19)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            table.cell(r, c).text = value
    style_table(table)
    notes(slide, "Portal en .10, correo en .20, televisores en .200 a .202, portátil en .150, objetos en .195. Decir que las pantallas abren el portal y no tienen servidor de video.")

    slide = new_slide(prs, "Lo que la red todavía no transporta")
    box = slide.shapes.add_textbox(PptCm(1.2), PptCm(2.6), PptCm(30), PptCm(12))
    add_bullets_slide(
        box.text_frame,
        [
            "No hay servidor de voz ni de videoconferencia.",
            "R1 no marca prioridad para audio o video en vivo.",
            "El ASA no tiene reglas de un servicio que no existe.",
            "La dirección libre para ese equipo, si el grupo lo agrega después, es 192.168.134.40 en la VLAN de servidores.",
            "Mientras no esté probado, la clase en vivo no forma parte de la red evaluada.",
        ],
        22,
    )
    notes(slide, "Decir con claridad que la voz no está implementada. No dejar que se entienda como un olvido de la sustentación.")

    slide = new_slide(prs, "Cinco ataques de esta red")
    short = [
        ["Ataque", "Afecta", "Contención en el nodo"],
        ["SSID suplantado", "Inalámbrica, portal, correo", "802.1X para las personas"],
        ["Correo falso del dominio", "Correo y portal", "Clave distinta por servicio"],
        ["Caída del servidor único", "Portal, correo y pantallas", "Copia de respaldo"],
        ["Pool DHCP agotado", "Objetos nuevos de la VLAN 40", "DHCP snooping y IP fija"],
        ["Credencial de los objetos", "Cámara y VLAN 40", "Administrar solo desde .30"],
    ]
    table = slide.shapes.add_table(len(short), 3, PptCm(0.8), PptCm(2.3), PptCm(32.2), PptCm(13)).table
    table.columns[0].width = PptCm(8)
    table.columns[1].width = PptCm(10)
    table.columns[2].width = PptCm(14.2)
    for r, row in enumerate(short):
        for c, value in enumerate(row):
            table.cell(r, c).text = value
    style_table(table)
    notes(slide, "Un ataque por frase, con su contención. No explicar cómo provocarlos. Cerrar diciendo que separar VLAN reduce el alcance y no cifra el contenido.")

    slide = new_slide(prs, "Tres herramientas, sobre el propio prefijo")
    tools_short = [
        ["Herramienta", "Desde dónde", "Para qué"],
        ["Nmap", "PC .30, red 192.168.134.0/24", "Comparar puertos con el diseño"],
        ["OpenVAS", "Solo .10 y .20", "Cifrado y credenciales débiles"],
        ["Wireshark", "PC .80 o el puerto del servidor", "Ver HTTP, POP3 y el eco negado"],
    ]
    table = slide.shapes.add_table(4, 3, PptCm(0.8), PptCm(2.4), PptCm(32.2), PptCm(8)).table
    for r, row in enumerate(tools_short):
        for c, value in enumerate(row):
            table.cell(r, c).text = value
    style_table(table)
    add_textbox(
        slide,
        PptCm(0.9),
        PptCm(12.2),
        PptCm(31),
        PptCm(3.5),
        "PRTG, de la fase 4, vigila si el puerto 80, 25 o 110 sigue respondiendo. No reemplaza a las tres herramientas de arriba.",
        18,
        False,
        INK,
    )
    notes(slide, "Orden: Nmap inventaría, OpenVAS analiza los dos servidores, Wireshark comprueba el claro y la regla del ASA. Recordar que el escaneo de la fase 4 fue en una máquina virtual, no en Packet Tracer.")

    slide = new_slide(prs, "El servicio que se evalúa es la teleeducación")
    four = [
        ["Modalidad", "Rasgo", "En este nodo"],
        ["Teleasistencia", "Acompañamiento de un caso", "No hay servicio de turno"],
        ["Teletrabajo", "Actividad lejos, con enlace permanente", "Falta el enlace fuera del centro"],
        ["Telemedicina", "Acto clínico a distancia", "No hay datos clínicos"],
        ["Teleeducación", "Estudio mediado por la red", "Es el servicio evaluado"],
    ]
    table = slide.shapes.add_table(5, 3, PptCm(0.8), PptCm(2.3), PptCm(32.2), PptCm(11)).table
    for r, row in enumerate(four):
        for c, value in enumerate(row):
            table.cell(r, c).text = value
    style_table(table)
    notes(slide, "Nombrar las cuatro. Justificar la teleeducación: el proyecto es un centro UNAD y los servicios existentes son portal, correo y acceso de estudiantes.")

    slide = new_slide(prs, "Cumplimiento de la teleeducación")
    show = [["Condición", "Cumplimiento"]] + [[row[0], row[2]] for row in MATRIX]
    table = slide.shapes.add_table(len(show), 2, PptCm(1.5), PptCm(2.2), PptCm(30), PptCm(15.2)).table
    table.columns[0].width = PptCm(20)
    table.columns[1].width = PptCm(10)
    for r, row in enumerate(show):
        for c, value in enumerate(row):
            table.cell(r, c).text = value
    style_table(table)
    notes(slide, "Dentro del centro: portal, correo y red inalámbrica. Desde la casa: no hay acceso, el canal va en claro y no hay clase en vivo. Leer tres filas, no las nueve, si el tiempo aprieta.")

    slide = new_slide(prs, "Lecturas y cierre")
    box = slide.shapes.add_textbox(PptCm(1.1), PptCm(2.4), PptCm(31), PptCm(12))
    add_bullets_slide(
        box.text_frame,
        [
            "Martín (2018): el teletrabajo pide procesamiento electrónico y telecomunicación permanente. Aquí existe la primera. La segunda solo dentro del edificio.",
            "El comercio electrónico no está diseñado: no hay catálogo ni pago.",
            "Camargo Ariza, Gómez Rojas y Gasca (2020): sensores y pantallas pertenecen al nivel operativo. La sala llega hasta ahí. La cámara todavía no tiene gestión.",
            "La red queda apta para los datos del centro. Queda corta para la educación a distancia mientras no tenga acceso remoto, cifrado e identidad por usuario.",
        ],
        20,
    )
    notes(slide, "Cerrar con la frase de aptitud. Cada integrante dice su nombre. No leer la bibliografía completa.")

    prs.save(path)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    build_diagram(DIAGRAM)
    build_docx(DOCX)
    build_pptx(PPTX)
    print(DOCX)
    print(PPTX)
    print(DIAGRAM)


if __name__ == "__main__":
    main()
