VideoBeast Acorn cartridge: logic design
netlist.csv  : ref.pin connections (J1 = edge, J2 = VideoBeast module pads by signal name)
design.py    : netlist source and decode simulation
../firmware  : test ROM source (ca65, vbrom.s; test_rom.py needs py65) and 16K images
               for the first 16K of the flash
../pcb          : through-hole board, 56.5 x 105.5 mm
../pcb-smd      : surface mount board, 56.5 x 82 mm
../pcb-smd-wide : surface mount board, 84.85 x 66.5 mm (full cartridge width)
All three use the same netlist. The J2 pad assignment is a placeholder until the real
VideoBeast pad list is known.
