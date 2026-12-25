# Test lab
Synthetic plants with a known answer. No real site data.

- `Test1..5.xlsx`: upload in the app (My data), or open them from the Lab tab.
- `answers.json`: planted saving per system, computed by `make_lab.py` independently of the app's engine.
- `Hand_Check.xlsx`: one chiller hour solved with live formulas (Lagrange split).
- Rebuild: `python3 make_lab.py`, `python3 make_check.py`, then `python3 ../src/build.py`. The app matches each test by its data fingerprint (`fp` in `answers.json`), so update `fp` if a test changes.
