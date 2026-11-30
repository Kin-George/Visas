"""Visa-R / 41: documento Word que explica la metodología de los gráficos de consumo (pr24a, pr24b, pr25).
Salida: Docs/Metodologia_graficos_consumo_Visa_R.docx"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "Outputs" / "Figures"
OUT = ROOT / "Docs" / "Metodologia_graficos_consumo_Visa_R.docx"
FONT, NAVY, BLUE = "Times New Roman", RGBColor(0x1F, 0x3B, 0x5C), RGBColor(0x2A, 0x79, 0xD6)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Inches(1))

st = doc.styles["Normal"]
st.font.name, st.font.size = FONT, Pt(11.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_after, st.paragraph_format.line_spacing = Pt(6), 1.12
for name, size, color, before, after in [("Title", 18, NAVY, 0, 8), ("Heading 1", 14, NAVY, 15, 6), ("Heading 2", 12, BLUE, 10, 4)]:
    s = doc.styles[name]
    s.font.name, s.font.size, s.font.bold, s.font.color.rgb = FONT, Pt(size), True, color
    s.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = s.element.rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); s.element.rPr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    s.paragraph_format.space_before, s.paragraph_format.space_after, s.paragraph_format.keep_with_next = Pt(before), Pt(after), True
doc.styles["Title"].element.pPr.find(qn("w:pBdr")) is not None and doc.styles["Title"].element.pPr.remove(doc.styles["Title"].element.pPr.find(qn("w:pBdr")))


def P(*parts, style=None, align=None):
    """parts: str (normal) o (texto, 'b'|'i')."""
    p = doc.add_paragraph(style=style)
    for x in parts:
        t, f = (x, "") if isinstance(x, str) else x
        r = p.add_run(t); r.bold, r.italic = "b" in f, "i" in f
    if align:
        p.alignment = align
    return p


def BUL(*parts, level=0):
    p = P(*parts, style="List Bullet" if level == 0 else "List Bullet 2")
    p.paragraph_format.space_after = Pt(3)
    return p


def NUM(*parts):
    p = P(*parts, style="List Number"); p.paragraph_format.space_after = Pt(3)
    return p


def shade(el, fill):
    pr = el.get_or_add_pPr() if hasattr(el, "get_or_add_pPr") else el.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill)
    pr.append(sh)


def FORM(text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); r.italic = True; r.font.name = "Cambria Math"
    shade(p._p, "EEF3F9"); p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(8)


def NOTE(*parts):
    p = P(*parts)
    pPr = p._p.get_or_add_pPr(); bdr = OxmlElement("w:pBdr"); l = OxmlElement("w:left")
    for k, v in {"w:val": "single", "w:sz": "18", "w:space": "8", "w:color": "2A79D6"}.items():
        l.set(qn(k), v)
    bdr.append(l); pPr.append(bdr)
    p.paragraph_format.left_indent = Inches(0.15); p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(8)


def TABLE(header, rows, widths, numeros=True):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row_cells, vals, head in [(t.rows[0].cells, header, True)] + [(None, r, False) for r in rows]:
        cells = row_cells if row_cells is not None else t.add_row().cells
        for k, (c, v) in enumerate(zip(cells, vals)):
            c.width = Inches(widths[k])
            c.paragraphs[0].text = ""
            r = c.paragraphs[0].add_run(v); r.font.size = Pt(10); r.bold = head
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT if (k == 0 or not numeros) else WD_ALIGN_PARAGRAPH.RIGHT
            if head:
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); shade(c._tc, "1F3B5C")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def IMG(file, width, caption):
    doc.add_picture(str(FIG / file), width=Inches(width)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = P((caption, "i"), align=WD_ALIGN_PARAGRAPH.CENTER); c.runs[0].font.size = Pt(9.5); c.runs[0].font.color.rgb = RGBColor(0x55, 0x55, 0x55)


H1 = lambda t: doc.add_heading(t, level=1)
H2 = lambda t: doc.add_heading(t, level=2)

# =================================================================== contenido
doc.add_heading("Cómo se calcularon los gráficos de consumo de la Visa R", level=0)
P(("Nota de trabajo para explicar los gráficos de escenarios (pr24a, pr24b) y el gráfico de recaudo frente a beneficio (pr25). Noviembre de 2026.", "i"))

H1("1. La idea en una frase")
P("Comparamos dos mundos que solo se diferencian en una cosa: si la Visa R cuesta USD 464 o cuesta cero. Todo lo demás (población, ingresos, "
  "precios, el resto de la economía) se deja igual que en 2025. Así, la diferencia entre los dos mundos es solo el efecto de la tarifa sobre el ",
  ("consumo de los hogares venezolanos", "b"), ".")
P("Medimos el efecto con el consumo y no con el PIB para no contar dos veces lo mismo: el consumo ya es una parte del PIB por el lado del gasto.")

H1("2. El punto de partida: cuánto consumen hoy los venezolanos")
P("Todo arranca del consumo de los hogares de 2025 en las cuentas nacionales del DANE: ", ("1.356,9 billones de pesos", "b"), ".")
NUM("Los venezolanos reciben el ", ("2,63 %", "b"), " de todo el ingreso laboral del país (GEIH 2025: 13,8 de 525,1 billones).")
NUM("Envían una parte de su ingreso como remesas, así que su participación en el consumo es algo menor: ", ("2,37 %", "b"),
    ". Eso da ", ("32,2 billones de pesos al año", "b"), ".")
NUM("Ese consumo se reparte entre regulares e irregulares. El 66 % tiene permiso (EPM VIII-2025) y, según Ibáñez et al. (2025, ",
    ("Journal of the European Economic Association", "i"), "), quien tiene permiso consume 48 % más. Resultado: ",
    ("regulares 23,9 billones; irregulares 8,3 billones", "b"), ".")
NOTE(("Para explicarlo: ", "b"), "la GEIH capta 1,76 millones de venezolanos, menos de los que registra Migración Colombia. "
     "Por eso este punto de partida es conservador: el consumo real probablemente es mayor.")

H1("3. Supuestos que usan todos los gráficos")
TABLE(["Supuesto", "Valor", "De dónde sale"], [
    ["Todo lo demás constante", "Nivel de 2025", "Para aislar el efecto de la tarifa"],
    ["Un irregular consume", "1/1,48 de un regular (32 % menos)", "Ibáñez et al. (2025), JEEA"],
    ["Extra por residencia permanente", "+8,8 % de consumo", "Menos ahorro precautorio (De Arcangelis y Joxhe, 2015) y menos remesas (Dustmann y Mestres, 2010)"],
    ["Vencimiento del PPT", "30 de mayo de 2031", "Todos los PPT vencen ese día; en 2031 cuentan 7 de 12 meses"],
    ["Requisito para la Visa R", "5 años con PPT", "Ya lo cumplen: 81 % (2027), 96 % (2028), 99,6 % (2029), 100 % (2030)"],
    ["Ya tienen cédula de extranjería", "14.444 personas", "Siguen regulares en todos los escenarios"],
], [1.8, 1.8, 2.9], numeros=False)
P(("Sobre el +8,8 %. ", "b"), "Es una hipótesis: quien sabe que puede quedarse indefinidamente ahorra menos “por si acaso” y envía menos remesas, "
  "así que gasta más en Colombia. El rango razonable va de 2,6 % a 15,4 %; usamos el valor central.")

H1("4. Los dos escenarios (gráficos pr24a y pr24b)")
H2("4.1 Cuántos obtienen la Visa R en cada escenario")
BUL(("Escenario 1, con tarifa de USD 464: ", "b"), "las 8.440 visas que hay hoy más la tendencia de Cancillería (5.984, 7.450, 8.916, 10.382 y 11.848 "
    "visas nuevas entre 2027 y 2031). Total: ", ("unas 53 mil", "b"), " en 2031.")
BUL(("Escenario 2, tarifa cero desde 2027: ", "b"), "de los 1.975.752 titulares de PPT, el 89,6 % quiere quedarse (EPM) y de esos el 80 % tramita la visa. "
    "Total: ", ("1,42 millones", "b"), ", que la obtienen a medida que cumplen 5 años con PPT.")
P(("¿Por qué 80 %? ", "b"), "Es la afiliación a salud de los venezolanos con 5 años o más en el país (GEIH): una señal de cuántos completan un trámite formal "
  "cuando está a su alcance. ", ("¿Por qué se queda fijo en 1,42 millones? ", "b"), "Porque desde 2030 todos ya cumplen los 5 años, el registro del PPT "
  "está cerrado y no llegan migrantes nuevos (todo lo demás constante).")

H2("4.2 Cómo se calcula el consumo de cada año")
P("Cada año, los que hoy son regulares quedan en uno de tres grupos, y cada grupo consume distinto:")
BUL(("Con Visa R: ", "b"), "consumen como regulares más el 8,8 %.")
BUL(("Con PPT: ", "b"), "consumen como regulares mientras el PPT esté vigente; después de mayo de 2031 consumen como irregulares.")
BUL(("Con cédula de extranjería: ", "b"), "siguen consumiendo como regulares.")
P("Los irregulares de hoy siguen igual (8,3 billones) en los dos escenarios. En fórmula, con s = proporción de los regulares en cada grupo y "
  "f = fracción del año con PPT vigente (1 hasta 2030, 7/12 en 2031, 0 después):")
FORM("Consumo = 23,9 × [ s_visa × 1,088 + s_cédula + s_PPT × ( f + (1 − f) / 1,48 ) ] + 8,3")

H2("4.3 Resultados (billones de pesos de 2025 al año)")
TABLE(["Año", "Con tarifa", "Tarifa cero", "Diferencia"], [
    ["2025 (hoy)", "32,2", "32,2", "0"], ["2027", "32,2", "33,4", "+1,2"], ["2030", "32,2", "33,7", "+1,5"],
    ["2031 (vence el PPT en mayo)", "29,1", "32,8", "+3,7"], ["2032 en adelante", "24,8", "31,5", "+6,7"],
], [2.6, 1.3, 1.3, 1.3])
P(("Cómo leerlo. ", "b"), "Con la tarifa casi nadie obtiene la visa, así que hasta 2030 nada cambia; en 2031 el 97 % de los regulares queda irregular "
  "y el consumo cae 7,4 billones al año. Sin tarifa, el consumo sube desde 2027 por el efecto de la residencia y en 2031 solo cae un poco, "
  "porque solo el 28 % de los regulares queda sin visa.")

H2("4.4 La tabla de personas debajo de los gráficos")
BUL(("Regulares: ", "b"), "cifras de Migración Colombia (1.975.752 con PPT + 14.444 con cédula = 1.990.196). Cuadran con el 1,42 millones de visas.")
BUL(("Irregulares: ", "b"), "no hay cifra oficial actualizada; se estiman con la proporción de la EPM (34 % irregulares frente a 66 % regulares): "
    "1.990.196 × 34/66 ≈ 1,03 millones hoy. Después de 2031 se suman quienes pierden el PPT sin obtener la visa.")
NOTE(("Si alguien suma: ", "b"), "las personas de la tabla (unos 3 millones) son más que los 1,76 millones de la GEIH. Las líneas de consumo no cambian, "
     "porque usan proporciones; la diferencia confirma que la GEIH subestima a los migrantes y que el consumo calculado es conservador.")
IMG("pr24a_escenario_con_tarifa.png", 5.8, "Gráfico pr24a: escenario con tarifa de USD 464")
IMG("pr24b_escenario_tarifa_cero.png", 5.8, "Gráfico pr24b: escenario con tarifa cero")

H1("5. El gráfico de Cancillería frente al país (pr25)")
P("Responde a la pregunta: ", ("¿cuánto dejaría de recibir Cancillería y cuánto perdería el país?", "i"),
  " Todo está en millones de dólares de 2025 (TRM 4.052,86), acumulado desde 2027.")
H2("5.1 Panel 1: lo que está en juego (dato observado, sin el 8,8 %)")
P("Es todo lo que hoy gastan en Colombia los titulares de PPT por ser regulares: el consumo de los regulares (23,9 billones) × la parte que son "
  "titulares de PPT (1.975.752 / 1.990.196) ÷ TRM = ", ("USD 5.848 millones al año", "b"), ". Acumulado a 2036: ", ("USD 58.477 millones", "b"), ".")
H2("5.2 Panel 2: recaudo máximo frente a lo que se pierde")
BUL(("Línea naranja, lo máximo que recibiría Cancillería: ", "b"), "supone que los 1.975.752 titulares de PPT pagan USD 464 = ", ("USD 917 millones", "b"),
    ", una sola vez, cuando cumplen los 5 años (USD 744 M en 2027 y el resto hasta 2030). Es el techo: el caso más favorable para Cancillería.")
BUL(("Línea azul, lo que el país pierde si la tarifa los deja irregulares: ", "b"), "suma dos partes:")
BUL("hasta 2030, el extra por residencia: 8,8 % de USD 5.848 M ≈ ", ("USD 516 M al año", "b"), " (algo menos en 2027-2029, porque no todos cumplen aún los 5 años);", level=1)
BUL("desde mayo de 2031, el consumo que se conserva por seguir regulares: 32 % de USD 5.848 M ≈ ", ("USD 1.897 M al año", "b"), ".", level=1)
P("Desde 2032 son unos ", ("USD 2.413 millones al año", "b"), ". Acumulado a 2036: ", ("USD 15.318 millones", "b"), ".")
FORM("Por cada dólar que dejaría de recibir Cancillería: 15.318 / 917 ≈ 16,7  →  “16 veces más”")
TABLE(["Año", "Recaudo máximo", "Lo que se pierde", "Aporte total"], [
    ["2027", "744", "419", "5.848"], ["2028", "883", "917", "11.695"], ["2030", "917", "1.947", "23.391"],
    ["2031", "917", "3.254", "29.238"], ["2033", "917", "8.079", "40.934"], ["2036", "917", "15.318", "58.477"],
], [1.2, 1.75, 1.75, 1.75])
c = P(("Millones de USD de 2025, acumulados desde 2027.", "i")); c.runs[0].font.size = Pt(9.5)
IMG("pr25_recaudo_maximo_vs_beneficio.png", 6.4, "Gráfico pr25: lo que está en juego y lo que recibiría Cancillería frente a lo que pierde el país")

H1("6. Preguntas que pueden hacer")
P(("“Si todos pagaran, igual conservarían el beneficio. ¿Por qué no cobrar?” ", "b"),
  "Porque con la tarifa casi nadie paga: la tendencia da 53 mil visas a 2031, no 2 millones. El recaudo real sería de unos USD 21 millones y el beneficio "
  "se perdería para la gran mayoría. El “si todos pagaran” es solo el techo para mostrar que ni así compensa. Además, la tarifa es una transferencia "
  "del bolsillo de los migrantes a Cancillería, no actividad económica nueva.")
P(("“¿Por qué la línea azul arranca por debajo de la naranja?” ", "b"),
  "Porque hasta 2031 los titulares de PPT son regulares con o sin visa; su aporte de hoy no se le puede atribuir a la visa. Lo que la visa agrega antes "
  "de 2031 es solo el 8,8 %. El aporte total, que sí está muy por encima desde el primer año, está en el panel 1.")
P(("“¿Y si se usa lo que realmente recaudaría Cancillería?” ", "b"),
  "Con la tendencia, Cancillería recibiría unos USD 21 millones en 2027-2031, y la diferencia de consumo entre los escenarios suma unos USD 10.600 "
  "millones a 2036: alrededor de 500 dólares por cada dólar. Los 16 dólares son la cifra conservadora.")
P(("“¿Qué significa todo lo demás constante?” ", "b"),
  "Que no hay migrantes nuevos, ni inflación, ni crecimiento, ni efectos multiplicadores. Por eso las cifras son conservadoras: dejan fuera, por ejemplo, "
  "que el gasto de los migrantes se vuelve ingreso de negocios colombianos.")

H1("7. Limitaciones")
BUL("El 8,8 % por residencia es una hipótesis apoyada en literatura internacional, no un dato medido en Colombia.")
BUL("El 80 % de conversión con tarifa cero se aproxima con la afiliación a salud; no hay un dato directo de cuántos tramitarían la visa.")
BUL("Las proporciones de la EPM (66 % con permiso, 89,6 % quiere quedarse) se refieren a mayores de 15 años y se extienden a todos los titulares de PPT.")
BUL("La GEIH subestima la población migrante; el consumo calculado es un piso.")
BUL("No se modela que quienes quedan irregulares tramiten la visa tarde ni otras vías de regularización: ambas subirían la línea de tarifa cero.")

H1("8. Dónde está cada cálculo")
TABLE(["Archivo", "Qué hace"], [
    ["Code/34_consumo_venezolanos.py", "Consumo de los venezolanos en 2025 (32,2 billones) y división regulares / irregulares"],
    ["Code/35_consumo_residencia.py", "Extra de consumo por residencia permanente (2,6 % / 8,8 % / 15,4 %)"],
    ["Code/39_grafico_dos_escenarios_consumo.py", "Gráficos pr24, pr24a y pr24b; tabla t39"],
    ["Code/40_grafico_recaudo_maximo_vs_beneficio.py", "Gráfico pr25; tabla t40"],
], [3.0, 3.5], numeros=False)

# número de página en el pie
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for tag, txt in [("begin", None), (None, "PAGE"), ("end", None)]:
    r = fp.add_run()
    if tag:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
    r._r.append(e)
doc.core_properties.title = "Metodología de los gráficos de consumo de la Visa R"
doc.save(OUT)
print("ok", OUT)
