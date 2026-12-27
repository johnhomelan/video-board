VideoBeast Acorn cartridge PCB, through-hole parts - UNTESTED
Board 68.1 x 105.6 mm including the 5.5 mm finger area, 2 layers, 1.6 mm.
Parts: DIP-14 sockets for the 74HCT04/08/00, axial resistors, disc capacitors, TO-92 2N7000.
The VideoBeast v1.1 module (castellated, DIP-40 layout: 2 rows of 20 pads, 0.1 in pitch, rows 1.0 in apart,
pin 1 = A0) is soldered over the J2 holes. Pad assignment is from the published pinout drawing (J2_pinout.csv).
The nine pads along the module's top edge (IORQ, SPI, 3V3, RST) are not used on this cartridge.
The flash socket (U4) and the module stand upright side by side.
PCBWay order options: 1.6 mm, hard gold fingers, 45 degree bevel. Gerbers and drill: gerbers/
Gold finger rules: fingers 1 mm from the edge, 10 mm long, one continuous mask opening,
no vias within 1 mm, silkscreen >= 0.15 mm.
KiCad 7, routed with Freerouting 1.9.0. Rebuild: build.py then finish.py (see go steps in the scripts).
