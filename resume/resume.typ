#import "template.typ": resume, header, section, row, bullet, entry-gap
#show: resume

// This is the only file you normally need to edit.
// Text between square brackets is editable; *bold* and _italic_ are markup.
#header([ANDY D LIU], [andydliu25\@outlook.com])

#section("EDUCATION", first: true)
#row([*University of California, Los Angeles (UCLA)*], right: [Los Angeles, CA])
#row([_B.S. Electrical Engineering_])
#row([*GPA:* 4.00/4.00 | *Dean’s Honors List:* All completed quarters], right: [Expected June 2029])
#row([*Relevant Coursework:* Circuits, Data Structures, Digital Logic, Computer Organization])

#section("RESEARCH EXPERIENCE")
#row([*Di Carlo Research Lab, UCLA*], right: [Sept 2026 – Present])
#row([_Undergraduate Researcher / PCB Designer_])
#bullet[Contributing to eBot Bio’s Miniature AI Robot Scientist (MARS), a benchtop system that automates bioassay workflows using compact, lower-cost hardware.]
#bullet[Designing a 40 × 40 mm ESP32-S3 wireless motion-control PCB integrating a TMC2209 stepper driver, servo control, 24 V power conversion, USB-C programming, and limit-switch interfacing for compact biological automation hardware.]
#row([*Zhu Research Lab, UCLA*], right: [Jan 2026 – Present])
#row([_Air Quality Research Assistant, Electrical Engineer_])
#bullet[Investigated VOC retention and off-gassing across 250+ household items from 20 homes impacted by the 2025 Los Angeles fires, contributing data to research that supported a proposal selected for funding by UL Research Institutes.]
#bullet[Designed a modular air-sampling system built from commercially available components for environmental research, selecting sensors and verifying power, I²C, wiring, and connector compatibility.]

#section("ENGINEERING EXPERIENCE")
#row([*UCLA Bruin Racing — Supermileage Vehicle (SMV)*])
#row([_Low Voltage Team_], right: [June 2026 – Present])
#bullet[Designed a custom STM32F446 development/data-acquisition board to replace bulky MCU development kits and provide a reusable STM32 reference for future SMV electronics.]
#bullet[Integrated CAN, isolated USB, SWD programming, ADC signal conditioning, and 12 V/5 V/3.3 V regulation with separate analog/digital rails; simulated ripple, load transients, ferrite-bead damping, and analog linearity in PSpice.]

#section("WORK EXPERIENCE")
#row([*UCLA Herb Alpert School of Music — Piano Accompanist*], right: [Sept 2026 – Present])
#bullet[Accompany students in weekly voice lessons and instrumental instruction as assigned by faculty.]
#bullet[Prepare and perform repertoire across vocal and instrumental settings while coordinating with students and instructors.]

#section("SELECTED PROJECTS")
#row([*MiniLang Compiler | C++, Compiler Design, x86-64 Assembly*], right: [July 2026])
#bullet[Built a compiler in C++ for a custom 64-bit integer language, implementing lexical analysis, recursive-descent parsing, AST construction, and semantic validation using a symbol table.]
#bullet[Implemented optimization passes for constant folding, algebraic simplification, and constant-condition control-flow simplification while preserving program behavior.]
#bullet[Designed three-address intermediate representation and an x86-64 backend that generates GNU AT&T assembly with stack-frame management, control flow, arithmetic, and the System V AMD64 calling convention.]
#entry-gap()
#row([*Custom 8-bit ASIC CPU | IEEE Digital Tapeout Capstone*], right: [Oct 2026 – Present])
#bullet[Designing a custom 8-bit CPU for a 161 × 111.5 µm Tiny Tapeout tile, optimizing ISA and microarchitecture for silicon area and timing constraints.]
#bullet[Developing a 15-instruction, two-address ISA with four 8-bit registers, arithmetic/logic operations, memory access, and conditional branching; exploring lightweight pipelining to improve timing.]
#bullet[Working toward SystemVerilog RTL implementation and SPI-based instruction loading, with planned testbench verification, synthesis, place-and-route, and static timing analysis targeting 50 MHz.]

#section("TECHNICAL SKILLS")
#row([*Programming / RTL:* C, C++, Verilog/SystemVerilog])
#row([*Hardware:* STM32, ESP32, CAN, ADCs, op-amps, power regulation, schematic capture, PCB design])
#row([*Tools:* Altium Designer, KiCad, PSpice/LTspice, Visual Studio, VS Code])
