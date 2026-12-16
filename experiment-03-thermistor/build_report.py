"""Build the practical PDF from the verified data and regenerated vector figures."""
from pathlib import Path
from io import BytesIO
import fitz
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether)
from analysis import analyze

ROOT=Path(__file__).resolve().parent
df,results,summary,alpha,span=analyze()
INK=colors.HexColor("#213C49"); ACCENT=colors.HexColor("#087E78")
FONT_DIR=Path("/usr/share/fonts/truetype/dejavu")
# Register a font with Greek mathematical symbols; fall back to bundled Vera where supported.
if (FONT_DIR/"DejaVuSans.ttf").exists():
    pdfmetrics.registerFont(TTFont("Body",str(FONT_DIR/"DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("BodyBold",str(FONT_DIR/"DejaVuSans-Bold.ttf")))
else:
    from reportlab import __file__ as rlfile
    bundled = Path(rlfile).parent/"fonts"
    pdfmetrics.registerFont(TTFont("Body",str(bundled/"Vera.ttf")))
    pdfmetrics.registerFont(TTFont("BodyBold",str(bundled/"VeraBd.ttf")))
pdfmetrics.registerFontFamily("Body",normal="Body",bold="BodyBold",italic="Body",boldItalic="BodyBold")
styles={
 "title":ParagraphStyle("Title",fontName="BodyBold",fontSize=22,leading=27,textColor=INK,spaceAfter=9),
 "kicker":ParagraphStyle("Kicker",fontName="BodyBold",fontSize=10,leading=14,textColor=ACCENT,spaceAfter=6),
 "h":ParagraphStyle("H",fontName="BodyBold",fontSize=15,leading=20,textColor=INK,spaceBefore=10,spaceAfter=5),
 "sub":ParagraphStyle("Sub",fontName="BodyBold",fontSize=12,leading=16,textColor=INK,spaceBefore=8,spaceAfter=4),
 "p":ParagraphStyle("P",fontName="Body",fontSize=10,leading=14.2,textColor=INK,spaceAfter=6),
 "small":ParagraphStyle("Small",fontName="Body",fontSize=8.2,leading=11.4,textColor=INK,spaceAfter=6),
 "eq":ParagraphStyle("Eq",fontName="BodyBold",fontSize=11,leading=15,textColor=ACCENT,alignment=TA_CENTER,spaceBefore=4,spaceAfter=6),
 "cap":ParagraphStyle("Cap",fontName="Body",fontSize=8.5,leading=11.5,textColor=INK,alignment=TA_CENTER,spaceAfter=7),
}
story=[]
def p(t,style="p"): story.append(Paragraph(t,styles[style]))
def h(t): p(t,"h")
def sub(t): p(t,"sub")
def page(): story.append(PageBreak())
def bullets(items):
    for a in items: p("• "+a)
def table(rows,widths=None,fontsize=8.3):
    t=Table(rows,colWidths=widths,repeatRows=1,hAlign="CENTER")
    t.setStyle(TableStyle([
       ("FONTNAME",(0,0),(-1,-1),"Body"),("FONTNAME",(0,0),(-1,0),"BodyBold"),
       ("FONTSIZE",(0,0),(-1,-1),fontsize),("LEADING",(0,0),(-1,-1),fontsize+3),
       ("BACKGROUND",(0,0),(-1,0),INK),("TEXTCOLOR",(0,0),(-1,0),colors.white),
       ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F0F5F5")]),
       ("TEXTCOLOR",(0,1),(-1,-1),INK),("ALIGN",(0,0),(-1,-1),"RIGHT"),
       ("ALIGN",(0,0),(0,-1),"LEFT"),("TOPPADDING",(0,0),(-1,-1),3),
       ("BOTTOMPADDING",(0,0),(-1,-1),3),("LINEBELOW",(0,-1),(-1,-1),.5,ACCENT)
    ]))
    story.append(t);story.append(Spacer(1,6))
def fig(name,caption,width=165*mm,max_height=105*mm):
    path=ROOT/"figures"/f"{name}.pdf"
    with fitz.open(path) as doc:
        pg=doc[0]; pix=pg.get_pixmap(matrix=fitz.Matrix(1.8,1.8),alpha=False)
        ratio=pg.rect.height/pg.rect.width
    w=min(width,max_height/ratio)
    story.append(Image(BytesIO(pix.tobytes("png")),width=w,height=w*ratio,hAlign="CENTER"))
    p(caption,"cap")
def header(canvas,doc):
    w,h=A4
    canvas.setStrokeColor(ACCENT);canvas.setLineWidth(.7)
    canvas.line(18*mm,h-15*mm,w-18*mm,h-15*mm)
    canvas.setFont("BodyBold",8);canvas.setFillColor(INK)
    canvas.drawString(18*mm,h-12*mm,"B.Sc. PHYSICS  |  FOURTH YEAR")
    canvas.drawRightString(w-18*mm,h-12*mm,"EXPERIMENT 03")
    canvas.setFont("Body",8);canvas.drawString(18*mm,11*mm,"Tri-Chandra Multiple Campus")
    canvas.drawRightString(w-18*mm,11*mm,str(doc.page))

p("PHYSICS PRACTICAL REPORT","kicker")
p("Temperature dependence of resistance of a semiconductor","title")
p("Best-fit method and error analysis","sub")
p("<b>Nabin Pandey</b>  |  B.Sc. Fourth Year Physics<br/>Tri-Chandra Multiple Campus, Tribhuvan University")
p("Computational analysis of observations from the supplied Experiment 03 report.","small")
h("Objective")
p("To study how the resistance of a given semiconductor changes with temperature, determine its effective energy gap using the best-fit method, and estimate uncertainty in the result.")
h("Apparatus")
p("Semiconductor (NTC thermistor), heating oven or bath, thermometer, digital multimeter (resistance mode), and connecting wires.")
h("Theory")
p("A thermistor is a resistor whose resistance is very sensitive to temperature. Ordinary metals generally have a positive temperature coefficient. In an NTC thermistor, resistance decreases when temperature increases. Thermal energy can increase the number of mobile charge carriers in a semiconductor, causing the conductivity to increase.")
p("For the simplified activated-conduction model used in this practical,")
p("R = R₀ exp(ΔE<sub>g</sub> / 2k<sub>B</sub>T)","eq")
p("Here T is absolute temperature, R₀ is a fitted prefactor and k<sub>B</sub> = 8.617 × 10<super>−5</super> eV K<super>−1</super>. Taking the natural logarithm of reciprocal resistance relative to 1 Ω:")
p("y = ln(1 Ω/R) = ln(1 Ω/R₀) − (ΔE<sub>g</sub> / 2k<sub>B</sub>)(1/T)","eq")
p("This has the form y = mx + c, with x = 1/T, slope m = −ΔE<sub>g</sub>/(2k<sub>B</sub>) and intercept c = ln(1 Ω/R₀). Therefore,")
p("ΔE<sub>g</sub> = −2k<sub>B</sub>m","eq")
p("The slope is measured in kelvin. A negative slope gives a positive effective gap. For a commercial thermistor this is a model-dependent activation parameter, not necessarily the material's intrinsic optical band gap.")
page()
h("Procedure")
for i,t in enumerate([
    "Place the thermistor and thermometer close together in the heated region; connect the thermistor to the multimeter in resistance mode.",
    "Note the starting temperature and resistance. During heating, record the resistance at every 3°C increment.",
    "Switch off the heater and take resistance readings at the same temperatures during cooling.",
    "Match the two cycles by temperature; calculate their arithmetic mean R<sub>m</sub> = (R<sub>h</sub> + R<sub>c</sub>)/2.",
    "Convert temperature to kelvin using T = t + 273.15. Calculate x = 1/T and y = ln(1 Ω/R).",
    "Fit the three data sets separately and propagate the error in the slope to the effective energy gap."
],1):p(f"{i}. {t}","small")
h("Observations")
rows=[["No.","t (°C)","T (K)","R heating (Ω)","R cooling (Ω)","R mean (Ω)"]]
for a in df.itertuples():rows.append([str(a.reading),str(a.temperature_C),f"{a.temperature_K:.2f}",f"{a.resistance_heating_ohm:.1f}",f"{a.resistance_cooling_ohm:.1f}",f"{a.resistance_mean_ohm:.2f}"])
table(rows,[15*mm,23*mm,24*mm,37*mm,37*mm,37*mm],8.3)
p("Table 1. All 24 pairs of observed resistance values. Temperature in kelvin and mean resistance are derived. The supplied practical states that heating continued to 96°C; no resistances were recorded at 93°C or 96°C, so they are not included. Resistance units (Ω) are retained as reported.","small")
page()
h("Experimental setup")
fig("00_setup","Figure 1. Schematic of the supplied heating and resistance-measurement arrangement (redrawn).",width=137*mm,max_height=66*mm)
h("Best-fit method")
p("The least-squares line minimizes Σe², where e<sub>i</sub> = y<sub>i</sub> − (mx<sub>i</sub> + c). Its slope and intercept are:")
p("m = (nΣxy − ΣxΣy) / [nΣx² − (Σx)²]","eq")
p("c = (Σy − mΣx) / n","eq")
p("S<sub>xx</sub> = Σ(x<sub>i</sub> − x̄)²;   s² = Σe²/(n − 2)","eq")
p("SE<sub>m</sub> = √(s²/S<sub>xx</sub>);  SE<sub>c</sub> = √[s²(1/n + x̄²/S<sub>xx</sub>)]","eq")
p("SE<sub>ΔEg</sub> = 2k<sub>B</sub> SE<sub>m</sub>","eq")
p("For example, at 21°C during heating: T = 294.15 K, R = 59.9 Ω; x = 1/294.15 = 3.3996 × 10<super>−3</super> K<super>−1</super>; y = −ln(59.9) = −4.0927. All calculations use unrounded values; the tables show rounded values for readability.")
def calc(label):
    tab,s=results[label]
    h(f"{label} cycle" if label!="Mean" else "Mean of heating and cooling")
    rows=[["No.","T (K)","R (Ω)","10³x","y","10⁶x²","10³xy","Fitted y","Residual"]]
    for a in tab.itertuples(): rows.append([str(a.reading),f"{a.temperature_K:.2f}",f"{a.resistance_ohm:.2f}",f"{a.x_inv_K*1e3:.4f}",f"{a.y_log_inverse_R:.4f}",f"{a.x_squared*1e6:.4f}",f"{a.xy*1e3:.4f}",f"{a.fitted_y:.4f}",f"{a.residual:.4f}"])
    table(rows,[11*mm,20*mm,18*mm,19*mm,19*mm,21*mm,23*mm,21*mm,22*mm],7.6)
    p("x = 1/T (K⁻¹); y = ln(1 Ω/R); residual = observed y − fitted y.","small")
    p(f"n = {s['n']}; Σx = {s['sum_x']:.8f} K⁻¹; Σy = {s['sum_y']:.6f}; Σx² = {s['sum_x2']:.9f} K⁻²; Σxy = {s['sum_xy']:.8f} K⁻¹.","small")
    p(f"S<sub>xx</sub> = {s['sxx']:.6e} K⁻²; Σe² = {s['sse']:.6f}; s² = {s['residual_variance']:.6f}; m = {s['slope_K']:.2f} K; c = {s['intercept']:.5f}; SE<sub>m</sub> = {s['slope_SE_K']:.2f} K; SE<sub>c</sub> = {s['intercept_SE']:.5f}; R² = {s['r_squared']:.4f}.","small")
    p(f"ΔE<sub>g</sub> = −2 × (8.617 × 10<super>−5</super>) × ({s['slope_K']:.2f}) = {s['effective_gap_eV']:.4f} eV","eq")
    p(f"ΔE<sub>g</sub> = {s['effective_gap_eV']:.4f} ± {s['fit_SE_eV']:.4f} eV (fit SE)","eq")
page();calc("Heating")
page();calc("Cooling")
page();calc("Mean")
sub("Temperature coefficient of resistance")
p("Using the 21°C and 90°C endpoints of the mean resistance curve:")
p("α = (R₂ − R₁) / [R₁(t₂ − t₁)] = (9.50 − 57.60) / [57.60 × 69]","small")
p("α = −0.01210 per °C","eq")
p("This is an endpoint-average coefficient, not the local temperature coefficient at every temperature.","small")
page()
h("Graphs: resistance and heating fit")
fig("01_resistance_temperature","Figure 2. Resistance during heating, cooling and their mean.",width=157*mm,max_height=90*mm)
fig("02_heating_fit","Figure 3. Heating-cycle transformed readings, best-fit line and residuals.",width=163*mm,max_height=116*mm)
page()
h("Graphs: cooling and mean fits")
fig("03_cooling_fit","Figure 4. Cooling-cycle transformed readings, best-fit line and residuals.",width=163*mm,max_height=113*mm)
fig("04_mean_fit","Figure 5. Mean of paired resistances: transformed observations, best-fit line and residuals.",width=163*mm,max_height=113*mm)
page()
h("Results and interpretation")
rows=[["Dataset","Slope ± SE (K)","Intercept","R²","Effective gap ± SE (eV)"]]
for s in summary.itertuples():rows.append([s.dataset,f"{s.slope_K:.1f} ± {s.slope_SE_K:.1f}",f"{s.intercept:.3f}",f"{s.r_squared:.4f}",f"{s.effective_gap_eV:.4f} ± {s.fit_SE_eV:.4f}"])
table(rows,[27*mm,42*mm,25*mm,20*mm,59*mm],8)
p("Main result (mean fit):  ΔE<sub>g</sub> = 0.4903 ± 0.0068 eV","eq")
p("The uncertainty shown is one regression standard error only. The nominal 95% OLS interval is [0.4762, 0.5044] eV (22 degrees of freedom), assuming independent transformed-response errors and negligible temperature error. Instrument precision, calibration and repeated cycles were not supplied.")
fig("05_cycle_difference","Figure 6. Difference of the paired heating and cooling readings.",width=147*mm,max_height=71*mm)
p("Mean resistance falls from 57.60 Ω at 21°C to 9.50 Ω at 90°C (about 83.5%). This confirms NTC behavior. The maximum difference between cycles is 17.0 Ω at 33°C, whereas the separation is at most 0.8 Ω from 63°C upward.")
p("Thermal lag is one plausible reason: the thermistor may be cooler than the thermometer during heating and warmer during cooling. The data alone do not establish this mechanism. Averaging the resistances improves R² to 0.9958, but does not guarantee equilibrium or remove systematic bias. The residuals still show a pattern.")
p("Heating and cooling gap estimates differ by 0.1007 eV. Half the difference (0.0504 eV) is a useful sensitivity measure and is much larger than the fit SE. It is not a calibrated measurement uncertainty and should be reported separately.")
h("Conclusion")
p("The given data show a negative temperature coefficient and approximately activated temperature dependence. The effective gap is 0.5367 eV (heating), 0.4359 eV (cooling) and 0.4903 eV (mean). Repeated, slowly equilibrated cycles and verified instrument precision would be needed for a more reliable gap estimate.")
page()
h("Precautions and sources of error")
bullets([
    "Allow thermal equilibrium before measuring resistance and temperature simultaneously.",
    "Keep the thermistor and thermometer close together; change temperature gradually and obey the rated sensor temperature.",
    "Use a small measuring current to reduce self-heating.",
    "Check multimeter range, contact/lead resistance, thermometer resolution and calibration.",
    "Minimize heat loss and temperature gradients. Avoid parallax when using an analog thermometer.",
    "Use kelvin, natural logarithms and unrounded transformed values. Retain all recorded observations."
])
h("NTC and PTC thermistors")
rows=[[Paragraph(a,styles["small"]) for a in ["Property","NTC","PTC"]]]
# Use explicit paragraph wrapping and a light header for long descriptions.
for vals in [
 ["Full name","Negative temperature coefficient","Positive temperature coefficient"],
 ["Temperature response","Resistance decreases as temperature increases","Resistance increases in its positive-coefficient range"],
 ["Typical materials","Transition-metal oxide ceramics","Ceramic or polymer PTC materials"],
 ["Typical applications","Temperature sensors, inrush-current limiting","Overcurrent protection, self-regulating heaters"]]:
    rows.append([Paragraph(a,styles["small"]) for a in vals])
t=Table(rows,colWidths=[35*mm,69*mm,69*mm],repeatRows=1)
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#DCEAE9")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F0F5F5")]),("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
story.append(t)
h("Data provenance and reproducibility")
p("All 24 paired resistance readings are transcribed from the supplied Experiment 03 practical PDF (observations on page 3). The original numbers have not been changed. The figures and report are newly generated from the data; the original PDF is not reproduced. Full-precision calculations, raw readings and executable Python code are included in the repository.")
p("The ordinary least-squares calculations were checked against SciPy's linear-regression implementation. The analysis was prepared with AI assistance for Nabin Pandey's fourth-year practical repository. The data source is the supplied report; no claim of personally collecting the observations is made without confirmation.")
out=ROOT/"report"/"thermistor_report.pdf"
out.parent.mkdir(exist_ok=True)
doc=SimpleDocTemplate(str(out),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=20*mm,bottomMargin=18*mm,title="Experiment 03 - Temperature Dependence of Resistance",author="Nabin Pandey - computational reanalysis")
doc.build(story,onFirstPage=header,onLaterPages=header)
print(out)
