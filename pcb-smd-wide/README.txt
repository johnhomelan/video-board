VideoBeast Acorn cartridge PCB, surface mount, wide and short - UNTESTED
Same circuit and J2 pinout as ../pcb (see ../logic/netlist.csv).
Board 84.85 x 68 mm including the 5.5 mm finger area, 2 layers, 1.6 mm.
J2 (VideoBeast header) stands vertically on the right edge with pin 1 at the bottom;
the three logic chips are turned 90 degrees.
Width matches the Acorn ROM cartridge PCB (84.85 mm, connector 56.5 mm wide, centred),
so the board overhangs the connector each side. This variant is 20 mm shorter than
../pcb-smd (88.5 mm) and 47 mm shorter than ../pcb (115.5 mm).
Parts: 0603 resistors, 0805 capacitors, SOIC-14 logic, SOT-23 2N7002.
Still through-hole: flash socket (U4), headers, jumpers, VGA socket.
PCBWay order options: 1.6 mm, hard gold fingers, 45 degree bevel.
Gerbers and drill file: gerbers_smd/
Gold finger rules as in the other boards: fingers 1 mm from the edge, 10 mm long,
one continuous mask opening, no vias within 1 mm, silkscreen >= 0.15 mm.
KiCad 7, routed with Freerouting 1.9.0.
Fit to check: the part of the board that goes into the slot (about the bottom 30 mm) must
clear the slot thickness; keep tall parts above that.
Check the VideoBeast module outline against the right edge before ordering: the module pad
layout is not published, so J2 is a generic 2x20 header.
