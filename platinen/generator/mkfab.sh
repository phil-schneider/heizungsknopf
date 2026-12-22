#!/bin/bash
# $1 = design module, $2 = name
set -e
D=/home/claude/pcb/v2
cd $D
rm -rf g_$2 && mkdir g_$2
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --use-drill-file-origin --subtract-soldermask -o g_$2/ $2.kicad_pcb >/dev/null
kicad-cli pcb export drill --drill-origin plot --excellon-separate-th -o g_$2/ $2.kicad_pcb >/dev/null
rm -f $2_Gerber.zip; (cd g_$2 && zip -q ../$2_Gerber.zip *)
DESIGN=$1 OUTD=$D /usr/bin/python3 /home/claude/pcb/fab.py
kicad-cli pcb export svg --layers F.Fab,F.SilkS,Edge.Cuts --exclude-drawing-sheet --page-size-mode 2 --black-and-white -o /tmp/$2_best.svg $2.kicad_pcb >/dev/null
python3 -c "
import cairosvg
cairosvg.svg2pdf(url='/tmp/$2_best.svg', write_to='$2_Bestueckung.pdf', output_width=1400)"
python3 /home/claude/pcb/render.py $2.kicad_pcb vorschau_$2_oben.png 'F.Cu,F.SilkS,F.Mask,Edge.Cuts'
python3 /home/claude/pcb/render.py $2.kicad_pcb vorschau_$2_unten.png 'B.Cu,B.SilkS,Edge.Cuts'
ls g_$2
