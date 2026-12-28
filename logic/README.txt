VideoBeast Acorn cartridge: logic design
netlist.csv  : ref.pin connections (J1 = edge, J2 = VideoBeast module pads by signal name)
design.py    : netlist source and decode simulation
../firmware  : test ROM source (ca65, vbrom.s; test_rom.py needs py65) and 16K images
               for the first 16K of the flash
../pcb          : through-hole board, 68.1 x 105.6 mm
../pcb-smd      : surface mount board, 68.1 x 82.6 mm
../pcb-smd-wide : surface mount board, 84.95 x 69.6 mm (full cartridge width)
All three use the same netlist. The J2 pad assignment follows the published VideoBeast v1.1 pinout drawing.
