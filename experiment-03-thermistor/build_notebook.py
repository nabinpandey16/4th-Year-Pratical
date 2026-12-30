"""Regenerate the notebook and real outputs via sequential execution in one fresh Python process."""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import json, base64, os, sys, platform
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT/"notebooks")
cells=[]
def md(s):cells.append({"cell_type":"markdown","metadata":{},"source":s.splitlines(keepends=True)})
def code(s):cells.append({"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":s.splitlines(keepends=True)})
md("""# Experiment 03 — Temperature dependence of resistance of a semiconductor
**Nabin Pandey | B.Sc. Fourth Year Physics, Tri-Chandra Multiple Campus, Tribhuvan University**

The purpose is to study how resistance varies with temperature and estimate an effective energy gap using the best-fit method. This notebook reanalyzes the 24 paired readings in the original practical report (page 3). The recorded values are unchanged. The original report uses ohms.

The 93°C and 96°C readings are not available, so they are not included. The arithmetic mean of the two cycles is calculated, not separately measured.""")
code("""from pathlib import Path
import sys
ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p/'analysis.py').is_file())
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
from analysis import analyze, plot_setup, plot_results, main
from IPython.display import display, Image
import fitz
df, results, summary, alpha, span = analyze()
display(df.round(4))
print(f"Paired observations: {len(df)}; no observations dropped.")""")
md("""## Physics and best fit
For the simplified activated-conduction model,

$$R=R_0\\exp(\\Delta E_g/(2k_BT)),\\qquad y=\\ln(1\\,\\Omega/R),\\qquad x=1/T.$$
Then $y=mx+c$, and $\\Delta E_g=-2k_Bm$. The slope is in kelvin, and the gap is in eV using $k_B=8.617\\times10^{-5}$ eV/K.

The physical model applies approximately to this thermistor. Its fitted gap is an **effective activation parameter**, not an independently verified intrinsic band gap. We calculate the slope and intercept by minimizing the residual sum of squares and propagate the fit standard error:
$$s^2=\\frac{\\sum_i e_i^2}{n-2},\\quad SE_m=\\sqrt{\\frac{s^2}{\\sum_i(x_i-\\bar x)^2}},\\quad SE_{E_g}=2k_B SE_m.$$
Temperature is converted to kelvin and all fitting uses unrounded values.""")
code("""# All 24 rows of transformations for each cycle
for label, (table, fit) in results.items():
    print(label)
    display(table.round(7))
    print(f"sum(x)={fit['sum_x']:.8f}; sum(y)={fit['sum_y']:.6f}; "
          f"sum(x²)={fit['sum_x2']:.9f}; sum(xy)={fit['sum_xy']:.8f}")
    print(f"SSE={fit['sse']:.6f}; variance={fit['residual_variance']:.6f}")
    print(f"m={fit['slope_K']:.2f} ± {fit['slope_SE_K']:.2f} K; c={fit['intercept']:.5f}")
    print(f"Gap={fit['effective_gap_eV']:.4f} ± {fit['fit_SE_eV']:.4f} eV (fit SE)")""")
md("## Regenerate derived tables and all figures")
code("""main()
def show_figure(name):
    with fitz.open(ROOT/'figures'/f'{name}.pdf') as f:
        pix = f[0].get_pixmap(matrix=fitz.Matrix(1.45,1.45), alpha=False)
        display(Image(data=pix.tobytes('png'), format='png'))
show_figure('00_setup')
show_figure('01_resistance_temperature')
for key in ['02_heating_fit','03_cooling_fit','04_mean_fit','05_cycle_difference']:
    show_figure(key)""")
md("## Results and uncertainty")
code("""display(summary[['dataset','n','slope_K','slope_SE_K','intercept','intercept_SE','r_squared','effective_gap_eV',
                 'fit_SE_eV','nominal_95CI_low_eV','nominal_95CI_high_eV']].round(5))
j = df.heating_minus_cooling_ohm.idxmax()
print(f"Maximum heating-cooling difference: {df.heating_minus_cooling_ohm[j]:.1f} Ω at {df.temperature_C[j]} °C")
print(f"Endpoint temperature coefficient: {alpha:.5f} per °C")
print(f"Resistance reduction: {100*(1-df.resistance_mean_ohm.iloc[-1]/df.resistance_mean_ohm.iloc[0]):.2f}%")
print(f"Half cycle-to-cycle gap difference: {span:.4f} eV")""")
md("""### Interpretation
- The mean resistance decreases from 57.60 Ω at 21°C to 9.50 Ω at 90°C (83.5% reduction), showing NTC behavior.
- The heating and cooling curves differ by up to 17.0 Ω at 33°C. Thermal lag is a plausible explanation, but it was not independently measured.
- The mean-resistance fit gives **0.4903 ± 0.0068 eV**, one fit standard error. Heating gives 0.5367 ± 0.0143 eV; cooling gives 0.4359 ± 0.0107 eV.
- The high mean-fit R² (0.9958) does not establish thermal equilibrium. Residuals have structure; the nominal 95% interval assumes independent response errors and negligible temperature error.
- Half the difference between cycle estimates, 0.0504 eV, illustrates systematic sensitivity. It is not a calibrated uncertainty, and should not be combined in quadrature with the fit standard error without an error model.
- The endpoint temperature coefficient is −0.01210 per °C. The local coefficient need not be constant.

### Conclusion
The data confirm a negative temperature coefficient and approximately activated resistance. A better experiment would record instrument precision and multiple slowly equilibrated cycles. No externally expected gap was used to calibrate this result.

**Data source:** all observed values come from the Experiment 03 practical report. This notebook reanalyzes those readings, with ChatGPT assistance in coding and documentation. No new measurements were collected for this notebook.""")
# Execute code cells in order, collecting actual stream and rich display output.
from IPython import display as display_module
from IPython.display import Image
outlist=[]
def capture(obj):
    if hasattr(obj,"_repr_html_") and callable(obj._repr_html_):
        html=obj._repr_html_()
        if html:
            outlist.append({"output_type":"display_data","metadata":{},"data":{"text/html":html,"text/plain":str(obj)}});return
    if isinstance(obj,Image):
        data=obj._repr_png_()
        if isinstance(data,tuple):data=data[0]
        outlist.append({"output_type":"display_data","metadata":{},"data":{"image/png":base64.b64encode(data).decode("ascii") if isinstance(data,bytes) else data,"text/plain":"<IPython.display.Image object>"}});return
    outlist.append({"output_type":"display_data","metadata":{},"data":{"text/plain":repr(obj)}})
display_module.display=capture
env={"__name__":"__main__"}
n=0
for cell in cells:
    if cell["cell_type"]=="code":
        n+=1;outlist=cell["outputs"];buff=StringIO()
        with redirect_stdout(buff):exec(compile("".join(cell["source"]),f"cell {n}","exec"),env,env)
        # Text outputs are real; keep at end of cell in this lightweight runner.
        if buff.getvalue():outlist.append({"output_type":"stream","name":"stdout","text":buff.getvalue()})
        cell["execution_count"]=n
nb={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python","version":platform.python_version()}},"nbformat":4,"nbformat_minor":4}
path=ROOT/"notebooks"/"experiment_03_thermistor.ipynb"
path.write_text(json.dumps(nb,ensure_ascii=False,indent=1),encoding="utf-8")
print(f"Executed {n} code cells in one Python {platform.python_version()} process; saved {path.name}.")
