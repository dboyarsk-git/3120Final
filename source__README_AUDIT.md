# ECGR 3120 — Official Starter Kit Completed (separate copy)

This folder contains the **official supplied starter-kit organization** with 36 formerly empty function bodies implemented in `emlab/`. Provided constants, geometry, plotting, warm-up, and matrix-assembly routines remain unchanged. Original user uploads remain untouched.

Run:

```bash
pip install -r requirements.txt
python check.py
python -m pytest -q tests
python scripts/m0_warmup.py
python scripts/m1_navigation_field.py
python scripts/m2_steering.py
python scripts/m3_coil_budget.py
python scripts/m4_tissue.py
python scripts/m5_system.py
```

Official supplied acceptance results: **29/29 passing**. All six scripts executed. The `report/` folder includes raw stdout, the `10-page` consolidated technical report (PDF and source), `one-page` design recommendation (PDF and source), and a detailed audit Markdown file. The `figures/` folder contains the official baseline figures.

The previous milestone PDFs in other files reflect earlier *illustrative* models. This final copy uses the official starter constants, including 155 turns, 200 A, 25 V electrode voltage, 40 mm domain, and `seating_depth()` provided in geometry.py. No physical hardware or biological lesion validation is claimed.
