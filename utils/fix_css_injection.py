"""
Fix CSS injection in all SIAQ pages.
Problem: <link> tag before <style> causes Streamlit 1.44+ to display CSS as text.
Fix: Remove <link> tag, use @import inside <style> block.
"""
import re

files = [
    'app.py',
    'pages/1_Pipeline.py',
    'pages/2_Prediccion.py',
    'pages/3_Resultados.py',
    'pages/4_Explorador.py',
]

IMPORT = "@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');\n"

link_pat = re.compile(r'<link[^>]*googleapis[^>]*>\n?')

for f in files:
    txt = open(f, encoding='utf-8').read()

    # 1. Remove the <link> tag
    txt = link_pat.sub('', txt)

    # 2. Add @import as the FIRST line inside <style>
    if '@import' not in txt:
        txt = txt.replace('<style>\n', '<style>\n' + IMPORT, 1)

    open(f, 'w', encoding='utf-8').write(txt)
    print(f'Fixed: {f}')

print('Done.')
