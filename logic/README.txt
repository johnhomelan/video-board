VideoBeast Acorn cartridge: logic design
netlist.csv  : ref.pin connections (J1 = edge, J2 = VideoBeast by signal name)
design.py    : netlist source and decode simulation
../firmware  : test ROM source (ca65, vbrom.s; test_rom.py needs py65) and 16K images
               for the first 16K of the flash
../pcb       : through-hole variant. KiCad 7 board, Gerbers (gerbers_revC), BOM and J2 pinout
../pcb-smd   : surface mount variant, 56.5 x 88.5 mm (0603/0805, SOIC-14, SOT-23)
../pcb-smd-wide: surface mount, 84.85 x 68 mm (full cartridge width, J2 on the side, shortest)
