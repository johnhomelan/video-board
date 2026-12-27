VideoBeast Acorn cartridge: logic design
netlist.csv  : ref.pin connections (J1 = edge, J2 = VideoBeast by signal name)
design.py    : netlist source and decode simulation
../firmware  : test ROM source (ca65, vbrom.s; test_rom.py needs py65) and 16K images
               for the first 16K of the flash
../pcb       : KiCad 7 board, Gerbers (gerbers_revC), BOM and J2 pinout
