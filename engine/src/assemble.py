"""Build the demo app and the example workbooks from source.

Run from anywhere:  python engine/src/assemble.py
1. UDI_Demo.html = ui_template.html + engine.js   (written next to generate_example.py)
2. generate_example.py writes both workbooks and embeds the example JSON in the HTML
3. outputs are moved to app/ and templates/, then the hub (index.html) is rebuilt
"""
import os, shutil, subprocess, sys

SRC = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(SRC)
ROOT = os.path.dirname(ENGINE)

ui = open(os.path.join(SRC, 'ui_template.html'), encoding='utf-8').read()
eng = open(os.path.join(SRC, 'engine.js'), encoding='utf-8').read()
assert '</script' not in eng
html = ui.replace('/*__ENGINE__*/', eng.replace('if (typeof module !== "undefined") module.exports = UDI;\n', ''))
open(os.path.join(ENGINE, 'UDI_Demo.html'), 'w', encoding='utf-8').write(html)
subprocess.run([sys.executable, os.path.join(ENGINE, 'generate_example.py')], check=True, cwd=ENGINE)

shutil.move(os.path.join(ENGINE, 'UDI_Demo.html'), os.path.join(ROOT, 'app', 'UDI_Demo.html'))
for f in ('UDI_Input_Template_EXAMPLE.xlsx', 'UDI_Input_Template_BLANK.xlsx'):
    shutil.move(os.path.join(ENGINE, f), os.path.join(ROOT, 'templates', f))
subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'build_hub.py')], check=True)
print('Done: app/, templates/ and index.html rebuilt.')
