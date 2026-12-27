VideoBeast Acorn cartridge PCB, through-hole parts - UNTESTED
Board 56.5 x 105.5 mm including the 5.5 mm finger area, 2 layers, 1.6 mm.
Parts: DIP-14 sockets for the 74HCT04/08/00, axial resistors, disc capacitors, TO-92 2N7000.
The VideoBeast module (castellated pads, assumed DIP-40 layout: 2 rows of 20, 0.1 in pitch, 0.6 in row
spacing) is soldered over the J2 holes. The flash socket (U4) and the module stand upright side by side.
Pad-to-signal assignment on J2 is a PLACEHOLDER (J2_pinout.csv): replace it with the real pad list.
PCBWay order options: 1.6 mm, hard gold fingers, 45 degree bevel. Gerbers and drill: gerbers/
Gold finger rules: fingers 1 mm from the edge, 10 mm long, one continuous mask opening,
no vias within 1 mm, silkscreen >= 0.15 mm.
KiCad 7, routed with Freerouting 1.9.0. Rebuild: build.py then finish.py (see go steps in the scripts).
