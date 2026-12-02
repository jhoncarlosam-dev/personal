#!/usr/bin/env python3
"""Puntos 4, 5 y 6 de la fase 5, para agregarlos a la entrega del grupo."""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = Path(__file__).resolve().parent / "Fase5_Puntos_4_5_6.docx"
GREEN = "0E6B3C"
INK = "1C2830"


def set_run_font(run, size=12, bold=False, italic=False, color=None):
    run.bold = bold
    run.italic = italic
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), "Times New Roman")


def shade(cell, color):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), color)
    shd.set(qn("w:val"), "clear")


def set_widths(table, widths):
    table.autofit = False
    table.allow_autofit = False
    for row in table.rows:
        for i, width in enumerate(widths):
            row.cells[i].width = Cm(width)
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(int(sum(widths) * 567)))
    tbl_w.set(qn("w:type"), "dxa")


def write_cell(cell, text, bold=False, size=10.5, color="1C2830", fill=None, center=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, color=color)
    if fill:
        shade(cell, fill)


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(table, widths)
    for i, header in enumerate(headers):
        write_cell(table.rows[0].cells[i], header, bold=True, size=10.5, color="FFFFFF", fill=GREEN, center=True)
    for r, row in enumerate(rows):
        fill = "F4F7F5" if r % 2 else "FFFFFF"
        for c, value in enumerate(row):
            write_cell(table.rows[r + 1].cells[c], value, size=10.5, fill=fill)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def para(doc, text, size=12, bold=False, center=False, space_after=8, space_before=0, italic=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color="143024" if bold and size > 12 else INK)
    return p


def heading(doc, text):
    para(doc, text, size=16, bold=True, space_before=14, space_after=6)


def sub(doc, text):
    para(doc, text, size=13, bold=True, space_before=10, space_after=4)


def bullet(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run("•  " + text)
    set_run_font(run, size=12)


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    para(doc, "Universidad Nacional Abierta y a Distancia", size=12, bold=True, center=True, space_after=2)
    para(doc, "Redes y Comunicaciones  ·  Código 202016898", size=12, center=True, space_after=2)
    para(doc, "Fase 5. Puntos 4, 5 y 6 para la entrega final", size=16, bold=True, center=True, space_before=8, space_after=8)
    add_table(
        doc,
        ["Dato", "Registro"],
        [
            ["Estudiantes", "Eduar Yofree Muñoz Hernandez\nJhon Carlos Acevedo Mendoza"],
            ["Tutor", "Alkigner Cuesta Rodríguez"],
            ["Centro", "Cúcuta"],
            ["Fecha", "1 de diciembre de 2026"],
            ["Elaboró estos tres puntos", "Jhon Carlos Acevedo Mendoza"],
        ],
        [5.0, 11.4],
    )
    para(
        doc,
        "Estas páginas se agregan al documento del grupo después de la evaluación de telemedicina. Los cinco servicios, los cinco ataques y las tres herramientas quedan como los redactó Eduar. Aquí se desarrollan los puntos 4, 5 y 6 del foro.",
        size=11,
        italic=True,
    )

    heading(doc, "4. Cronograma de mantenimiento preventivo de los activos de red")
    para(
        doc,
        "El mantenimiento preventivo es la revisión que se hace con el servicio todavía funcionando, para encontrar a tiempo una configuración corrida, un puerto de más o una copia de respaldo que no existe. En este proyecto los activos son los de la simulación del centro: el router de núcleo R1, el router de borde R2, el switch de acceso, el switch de usuarios, el cortafuegos ASA, el servidor web 192.168.134.10, el servidor de correo 192.168.134.20, el servidor DHCP 192.168.134.194, el punto de acceso, el gateway IoT 192.168.134.195, los tres televisores 192.168.134.200, .201 y .202, y los equipos de prueba .30, .70, .80 y .150.",
    )
    para(
        doc,
        "La red sigue siendo 192.168.134.0/24, con cuatro subredes: servidores en .0/26, usuarios detrás del ASA en .64/26, inalámbrica en .128/26 y sala en .192/26. El sitio IPv6 de documentación es 2001:DB8:134::/48. El mantenimiento no cambia esas direcciones. Las comprueba.",
    )
    para(
        doc,
        "La revisión de cada semana la hace el integrante que tenga abierto el archivo de Packet Tracer. Jhon guarda las copias de configuración con la fecha en el nombre. Eduar confirma que la prueba de la página y del correo coincide con los servicios que ya quedaron documentados. Si otro integrante entra al grupo, se rota la prueba semanal y se deja el nombre en la bitácora.",
    )

    sub(doc, "4.1 Revisión de cada semana")
    add_table(
        doc,
        ["Activo", "Qué se revisa", "Queda bien cuando"],
        [
            ["Servidor web\n192.168.134.10", "Abrir www.unad.edu.co desde el PC de usuarios .80 y desde el portátil .150.", "La página del centro abre en los dos equipos."],
            ["Servidor de correo\n192.168.134.20", "Enviar un mensaje entre dos cuentas del dominio unad.edu.co y abrirlo en la otra cuenta.", "El mensaje sale y llega. El dominio sigue siendo unad.edu.co."],
            ["Televisores\n.200, .201 y .202", "Encender cada pantalla y comprobar que muestra el mismo portal.", "Las tres pantallas abren la página. Siguen con dirección fija, fuera del pool DHCP."],
            ["Punto de acceso y portátil .150", "Conectar el portátil al SSID UNAD-TELEMATICA y abrir el portal.", "El portátil queda en 192.168.134.150 y entra a la página."],
            ["Gateway IoT\n192.168.134.195", "Desde el panel, encender o apagar la lámpara de la simulación.", "El objeto responde. La prueba se hace desde la administración, no desde un usuario cualquiera."],
            ["Servidor DHCP\n192.168.134.194", "Conectar un cliente de la VLAN 40 y mirar la dirección que recibe.", "Recibe una dirección entre .210 y .229. Los televisores no cambiaron de número."],
            ["R1, R2, switches y ASA", "Guardar la configuración vigente de cada equipo.", "Existe un archivo de copia con la fecha del día. El nombre del archivo dice qué equipo es."],
            ["Cortafuegos ASA", "Desde .80 abrir la página y el correo. Anotar el resultado del eco de .70 hacia el correo .20.", ".80 entra a los servicios. El eco de .70 hacia .20 sigue negado, como quedó en el diseño."],
        ],
        [4.0, 6.4, 6.0],
    )

    sub(doc, "4.2 Revisión de cada mes")
    add_table(
        doc,
        ["Activo", "Qué se revisa", "Queda bien cuando"],
        [
            ["Switches de acceso y de usuarios", "Puertos que nadie usa y VLAN permitidas en el troncal.", "Los puertos libres están apagados. El troncal deja pasar las VLAN del diseño y no queda en modo automático."],
            ["ASA y router de borde R2", "Lista de acceso, traducción de direcciones y qué servicios se ven desde fuera.", "Los usuarios llegan al portal y al correo. R2 no publica los servidores hacia fuera."],
            ["Correo e IoT", "Cuentas vigentes y desde dónde se administra la cámara.", "Cada integrante usa su cuenta. La cámara no se abre desde la subred de usuarios 192.168.134.64/26."],
            ["Toda la red\n192.168.134.0/24", "Nmap desde el PC de administración 192.168.134.30, solo contra este prefijo.", "Los puertos encontrados coinciden con el diseño: 80 y 53 en .10, 25 y 110 en .20. Un puerto de más se anota para cerrarlo."],
            ["Tabla de direcciones", "Comparar IPv4 e IPv6 del archivo de simulación con la tabla del informe.", "No apareció un equipo con una dirección fuera de su subred."],
        ],
        [4.0, 6.4, 6.0],
    )

    sub(doc, "4.3 Revisión de cada tres meses")
    para(
        doc,
        "Se toma la copia de configuración más reciente y se carga en un equipo de prueba, sin borrar el archivo que el grupo está usando. Después se comprueba que la red de usuarios, la inalámbrica y la de servidores sigan separadas, que el portal abra y que un correo de prueba llegue. Si la copia no levanta esos servicios, la copia no sirve y hay que sacar otra con el archivo bueno.",
    )
    para(
        doc,
        "En esa misma revisión el grupo mira la telemedicina. Hoy no hay una plataforma de consulta por video, y el documento de Eduar ya dejó escrito que no se midieron latencia, jitter ni pérdida de paquetes. Mientras eso siga así, la revisión trimestral anota: telemedicina todavía no está en servicio. El día que el grupo agregue audio y video, esta misma revisión incluye una llamada corta de prueba y anota si se cortó, si se retrasó o si se entendió.",
    )

    sub(doc, "4.4 Bitácora")
    para(
        doc,
        "Cada revisión deja una fila. No hace falta un programa especial: sirve una hoja con estas columnas. La copia de configuración se guarda junto a la fila de ese día.",
    )
    add_table(
        doc,
        ["Fecha", "Activo", "Revisión", "Resultado", "Quién la hizo"],
        [
            ["1 dic 2026", "Servidor web .10", "Abrir www.unad.edu.co desde .80 y desde .150", "Bien / novedad", "Nombre"],
            ["1 dic 2026", "R1, R2, ASA y switches", "Guardar la configuración", "Archivo guardado, con la fecha en el nombre", "Jhon Carlos"],
        ],
        [2.6, 3.4, 4.6, 3.6, 2.2],
    )
    para(
        doc,
        "Si el resultado es una novedad, no se deja solo en la bitácora. Pasa al mantenimiento correctivo del punto 5, con el mismo día y el mismo activo.",
    )

    heading(doc, "5. Procedimiento de mantenimiento correctivo")
    para(
        doc,
        "El mantenimiento correctivo empieza cuando algo ya falló: la página no abre, el correo no llega, el portátil no entra al SSID, un televisor se queda en negro o un equipo nuevo de la sala no recibe dirección. El objetivo es devolver ese servicio y dejar escrito qué se cambió. No se aprovecha la falla para rediseñar la red.",
    )

    sub(doc, "5.1 Quién hace cada parte")
    bullet(doc, "Quien nota la falla abre el registro. Escribe la hora, el síntoma y desde qué equipo lo vio.")
    bullet(doc, "Quien tenga el simulador hace el diagnóstico y aplica un solo cambio a la vez.")
    bullet(doc, "Otro integrante prueba desde una VLAN distinta. Quien hizo el cambio no es el único que dice que ya volvió.")
    bullet(doc, "Jhon cierra el registro cuando la prueba pasa, y guarda la configuración nueva.")

    sub(doc, "5.2 Cómo se clasifica la falla")
    add_table(
        doc,
        ["Gravedad", "Ejemplo en esta red", "Qué se hace primero"],
        [
            ["Alta", "No abre el portal o no sale el correo. Los televisores también se apagan si cae el servidor web, porque muestran esa página.", "Se atiende en la misma sesión de trabajo. Se avisa en el foro del grupo."],
            ["Alta", "La cámara o el panel IoT se abren desde la subred de usuarios, o el pool DHCP de .210 a .229 se llena y un objeto nuevo se queda sin número.", "Se corta el acceso de más y se revisa el pool antes de seguir agregando equipos."],
            ["Media", "Un solo portátil no entra al SSID, o un solo PC de usuarios no abre la página y los demás sí.", "Se compara ese equipo con uno que sí funciona, antes de tocar el servidor."],
            ["Baja", "Un texto de la página está desactualizado y el servicio responde.", "Se corrige el contenido y se deja la hora. No se reinicia el router por un texto."],
        ],
        [2.6, 8.0, 5.8],
    )

    sub(doc, "5.3 Pasos")
    pasos = [
        "Anotar la falla. Fecha, hora, quién avisó, qué servicio no responde y desde qué equipo se notó. Ejemplo: 1 de diciembre, 8:30 p.m., el PC 192.168.134.80 no abre www.unad.edu.co.",
        "Ver el alcance. Probar el mismo servicio desde otro equipo y, si se puede, desde otra VLAN. Si el portátil .150 sí abre la página y .80 no, el servidor web está vivo y la falla está en el camino de los usuarios.",
        "No cambiar varias cosas a la vez. Primero se mira, en este orden: si el equipo tiene enlace, si conserva su dirección y su puerta de enlace, si el puerto está en la VLAN que le corresponde, si el ASA deja pasar ese tráfico y si el servidor está encendido.",
        "Comparar con la copia. Si la dirección, la VLAN o una regla del ASA no coinciden con la última copia guardada, se restaura esa parte. Si la copia también está mala, no se usa: se vuelve a la configuración con la que la página y el correo sí abrieron.",
        "Aplicar el cambio y probar otra vez desde el equipo que falló y desde un equipo de otra VLAN. Para la página, la prueba es abrir www.unad.edu.co. Para el correo, enviar y recibir. Para el Wi-Fi, asociar el portátil y abrir el portal. Para el DHCP, obtener una dirección del pool sin mover a los televisores.",
        "Cerrar el registro. Escribir la causa, qué se cambió, la hora en que el servicio volvió y quién hizo la prueba. Guardar la configuración nueva con la fecha. Si la misma falla se repite en el mes, se agrega una fila al cronograma preventivo para mirarla cada semana.",
    ]
    for i, text in enumerate(pasos, start=1):
        bullet(doc, f"{i}. {text}")

    sub(doc, "5.4 Formato del registro")
    add_table(
        doc,
        ["Campo", "Ejemplo con el portal"],
        [
            ["Fecha y hora", "1 de diciembre de 2026, 8:30 p.m."],
            ["Quién avisó", "Jhon Carlos Acevedo Mendoza"],
            ["Síntoma", "El PC 192.168.134.80 no abre www.unad.edu.co."],
            ["Servicio", "Servidor web, 192.168.134.10, VLAN de servidores."],
            ["Prueba de alcance", "El portátil 192.168.134.150 sí abre la página. El servidor está arriba."],
            ["Causa", "El PC .80 había quedado sin puerta de enlace. La puerta de esa subred es el ASA, 192.168.134.65."],
            ["Qué se cambió", "Se devolvió la puerta de enlace 192.168.134.65. No se tocó el servidor web."],
            ["Prueba de cierre", "Desde .80 abrió la página. Desde .150 también. Eduar confirmó la prueba."],
            ["Hora en que volvió", "8:46 p.m."],
            ["Copia nueva", "Se guardó la configuración del PC y se dejó el nombre con la fecha."],
        ],
        [4.4, 12.0],
    )

    sub(doc, "5.5 Otras dos fallas de esta red")
    para(
        doc,
        "Correo. Un integrante envía desde su cuenta de unad.edu.co y el otro no lo ve. Primero se mira si el mensaje salió y si la otra cuenta es del mismo dominio. Después se prueba desde el PC .80, que en el diseño sí puede usar el correo, y desde el PC .30, que está en la VLAN del servidor. Si .30 lo recibe y .80 no, la falla está en el camino del ASA, no en el buzón. Se revisa la lista de acceso y se vuelve a enviar un mensaje de prueba antes de cerrar.",
    )
    para(
        doc,
        "Sala. Un sensor nuevo no recibe dirección y los televisores siguen mostrando el portal. El pool POOL-CONVERGENTE solo tiene de .210 a .229, veinte direcciones. Los televisores están fijos en .200, .201 y .202, por eso no se apagan cuando el pool se llena. La corrección es liberar las direcciones de equipos que ya no están, o dar dirección fija al sensor si ese objeto se queda en la sala. No se agranda el pool para esconder que hay equipos de más. Al terminar, un cliente nuevo debe recibir una dirección del rango y los tres televisores deben seguir en su número.",
    )
    para(
        doc,
        "Wi-Fi. El portátil no entra a UNAD-TELEMATICA y el PC de cable sí abre la página. Se revisa el SSID, que la VLAN de esa red sea la 30 y que el portátil quede en 192.168.134.150, con puerta 192.168.134.129. Los objetos no se pasan a ese SSID: ellos siguen en IoT-UNAD, en la VLAN de la sala. Cuando el portátil abre el portal, la falla queda cerrada.",
    )

    heading(doc, "6. Presentación en línea y video grupal de sustentación")
    para(
        doc,
        "La presentación en línea resume el documento. El video es la sustentación: se ve la red, o las diapositivas, y se escucha a los integrantes. Jhon Carlos Acevedo Mendoza graba y sube el video. Eduar Yofree Muñoz Hernandez presenta la parte que ya redactó: servicios, ataques, herramientas y telemedicina. Si hay más integrantes, cada uno dice su nombre al inicio y puede leer un ataque o una fila del cronograma.",
    )

    sub(doc, "6.1 Presentación en línea")
    para(
        doc,
        "Se arma en PowerPoint o en Google Presentaciones, con el mismo orden del foro. Cada diapositiva lleva poco texto, porque el detalle ya está en el Word. El enlace se pega en el documento final, debajo de la introducción, y también se publica en el foro.",
    )
    slides = [
        ["1. Portada", "Fase 5. Evaluación del proyecto de redes y comunicaciones. Curso 202016898. Nombres de Eduar y de Jhon. Tutor Alkigner Cuesta Rodríguez. Cúcuta. 2026."],
        ["2. La red", "Un centro. Red 192.168.134.0/24 en cuatro subredes. Servidores .0/26, usuarios .64/26, inalámbrica .128/26 y sala .192/26. El ASA está delante de los usuarios. R2 es la salida."],
        ["3. Cinco servicios", "Web en .10, correo unad.edu.co en .20, red inalámbrica con el portátil en .150, IoT en el gateway .195, y telemedicina audiovisual descrita para más adelante. Los cuatro primeros están probados en la simulación."],
        ["4. Cinco ataques", "Denegación de servicio, phishing, hombre en el medio, salto de VLAN, malware y ransomware. En cada uno: qué servicio toca y qué medida quedó escrita."],
        ["5. Tres herramientas", "Nmap, desde .30, solo contra 192.168.134.0/24. OpenVAS contra el web y el correo. Nessus, en un equipo de prueba, sin pruebas invasivas. Las tres comparan el resultado con el diseño."],
        ["6. Telemedicina", "La red tiene segmentación, Wi-Fi, web, correo e IoT. No tiene consulta por video ni medidas de latencia, jitter y pérdida. Sirve como base. No está lista para una atención real."],
        ["7. Mantenimiento preventivo", "Tabla corta: cada semana la página, el correo, las pantallas, el Wi-Fi, el IoT, el DHCP y la copia de configuración. Cada mes los switches, el ASA, las cuentas y Nmap. Cada tres meses, restaurar una copia."],
        ["8. Mantenimiento correctivo", "Los seis pasos: anotar, ver el alcance, diagnosticar en orden, comparar con la copia, probar desde otra VLAN y cerrar el registro. Mostrar el ejemplo del PC .80 sin puerta de enlace."],
        ["9. Cierre", "La red presta página, correo, Wi-Fi e IoT dentro del centro. La telemedicina queda pendiente de video y de cifrado. El mantenimiento cuida lo que ya funciona y deja constancia cuando algo se cae."],
    ]
    add_table(doc, ["Diapositiva", "Contenido que se pone"], slides, [4.2, 12.2])

    sub(doc, "6.2 Guion del video")
    para(
        doc,
        "Duración de referencia: entre seis y ocho minutos. Si la guía del curso fija un máximo menor, se recorta el guion de los ataques y se deja una frase por ataque. En la pantalla va la topología o la diapositiva que corresponde. No se lee el documento completo.",
    )
    guion = [
        ["0:00", "Jhon", "Saludo, nombres, curso 202016898 y fase 5. Se señala la red 192.168.134.0/24 y las cuatro subredes."],
        ["0:40", "Eduar", "Los cinco servicios, con la dirección de cada uno. Dice cuáles se probaron y que la telemedicina todavía no tiene plataforma de video."],
        ["2:10", "Eduar", "Los cinco ataques, uno por frase, y las tres herramientas: Nmap, OpenVAS y Nessus, usadas solo sobre la red del proyecto."],
        ["3:40", "Eduar", "La tabla de telemedicina: qué sí tiene la red y qué faltó medir. Cierra diciendo que no está lista para una consulta real."],
        ["4:40", "Jhon", "El cronograma: semana, mes y tres meses. Menciona la copia de configuración y la bitácora."],
        ["5:40", "Jhon", "El correctivo, con el ejemplo del PC .80 que no abría la página porque había perdido la puerta de enlace .65. El portátil .150 sí abría, así que el servidor estaba bien."],
        ["6:40", "Los dos", "La conclusión y los nombres. Jhon dice que él sube el video y pega el enlace en el foro y en el documento."],
    ]
    add_table(doc, ["Minuto", "Habla", "Qué dice, con la red o la diapositiva en pantalla"], guion, [2.2, 2.4, 11.8])

    sub(doc, "6.3 Qué se entrega")
    bullet(doc, "El archivo de la presentación, o el enlace si queda en línea. Permiso de visualización para el tutor.")
    bullet(doc, "El video subido a una plataforma que el tutor pueda abrir. Jhon lo graba y lo publica.")
    bullet(doc, "En el documento final, debajo de la introducción, estos dos renglones:")
    para(doc, "Presentación en línea: [pegar el enlace cuando esté publicado].", italic=True)
    para(doc, "Video grupal de sustentación: [pegar el enlace cuando Jhon lo suba].", italic=True)
    para(
        doc,
        "Un video en el que solo se ve la cara de una persona, sin la topología ni las diapositivas, no sustenta la red. La grabación muestra el esquema o la diapositiva mientras se habla.",
    )

    heading(doc, "Referencias de estos tres puntos")
    para(
        doc,
        "Camargo Ariza, L. L., Gómez Rojas, J. y Gasca, M. C. (2020). La ciudad inteligente y la gestión de las TIC. Editorial Unimagdalena. Se usa para la revisión trimestral de los objetos y las pantallas: capturan y muestran información de la sala, y esa información necesita una revisión periódica.",
    )
    para(
        doc,
        "Martín, P. (2018). Teletrabajo y comercio electrónico. Ministerio de Educación y Formación Profesional. Se usa en el video para recordar que un servicio a distancia, incluida una atención como la telemedicina, necesita un enlace que siga disponible y un canal cuidado. El cronograma y el correctivo son la forma en que el grupo cuida ese enlace.",
    )

    core = doc.core_properties
    core.author = "Jhon Carlos Acevedo Mendoza"
    core.title = "Fase 5. Puntos 4, 5 y 6"
    core.subject = "Mantenimiento preventivo, mantenimiento correctivo y sustentación"
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
