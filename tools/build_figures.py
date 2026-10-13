#!/usr/bin/env python3
"""Export the retained TikZ figures as standalone PDF/PNG assets; no data are refit."""
from pathlib import Path
import argparse,json,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
PRE=r'''\documentclass[border=3pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{newtxtext}
\usepackage{amsmath,amssymb}
\usepackage{newtxmath}
\usepackage{tikz,pgfplots,graphicx}
\pgfplotsset{compat=1.15}
\usetikzlibrary{arrows.meta}
\tikzset{box/.style={draw,rounded corners=3pt,line width=0.7pt,align=center,inner sep=5pt,font=\small,text width=4.6cm,minimum height=1.05cm},arr/.style={-{Latex[length=2.2mm]},line width=0.7pt},lab/.style={font=\small\bfseries},note/.style={font=\small\itshape}}
\begin{document}
'''
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.parse_args()
    dest=ROOT/'paper/figures';dest.mkdir(exist_ok=True)
    work=ROOT/'_work/figures';work.mkdir(parents=True,exist_ok=True)
    figures=json.loads((dest/'tikz.json').read_text())
    for filename,tikz in figures.items():
        stem=Path(filename).stem
        (work/(stem+'.tex')).write_text(PRE+tikz+'\n\\end{document}\n')
        with (work/(stem+'.build.txt')).open('w') as log:
            subprocess.run(['pdflatex','-interaction=nonstopmode','-halt-on-error',stem+'.tex'],cwd=work,stdout=log,stderr=subprocess.STDOUT,check=True)
        shutil.copyfile(work/(stem+'.tex'),dest/(stem+'.tex'))
        shutil.copyfile(work/(stem+'.pdf'),dest/(stem+'.pdf'))
        subprocess.run(['pdftoppm','-png','-r','180','-singlefile',str(dest/(stem+'.pdf')),str(dest/stem)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True)
        print(stem,flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
