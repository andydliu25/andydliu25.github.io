---
{
  "title": "Custom STM32 Development Board",
  "date": "2026-12-25",
  "domain": "Embedded & Hardware Systems",
  "summary": "My first complete PCB design, a four-layer STM32 development board for CAN communication, isolated USB and four-channel analog acquisition.",
  "subtitle": "Four-layer PCB for CAN communication, galvanically isolated USB, and precision analog acquisition.",
  "featured": true,
  "layout": "technical",
  "date_label": "July–December 2026",
  "cover": "cover.png",
  "cover_alt": "top-side KiCad PCB editor view",
  "cover_caption": "Final four-layer, 60 × 50 mm PCB layout, showing components and routing in KiCad.",
  "project_meta": {
    "Context": "UCLA SuperMileage (SMV)",
    "Role": "Electrical Engineer — PCB Design",
    "Timeline": "July–December 2026",
    "Tools": "KiCad, PSpice for TI",
    "Status": "Board ordered; assembly and testing next."
  },
  "tags": [
    "STM32",
    "4-layer PCB",
    "CAN / USB",
    "Analog acquisition"
  ]
}
---

## 1. Project overview, motivation and responsibilities

The goal of this project is to create a custom development board based on the STM32F446RE that can safely read and write the car's CAN bus and communicate with a computer through an isolated USB connection. The board also has an analog signal connector, an external ADC, an SWD programming interface and expansion headers, which allow it to be used as a development kit for future SMV projects.

This is my first ever complete PCB design. I had responsibility and autonomy over the entire design pipeline, including the block diagram, most component selections, the schematic and the PCB layout. I had some familiarity with KiCad and basic electronics before starting this project, but these were not enough for the full design process. It also required many other skills, such as reading datasheets, considering signal integrity and becoming familiar with different ICs and modules.

I chose this project because it is a comprehensive one that would expose me to many common PCB modules and components. The board can also serve as a reference for many future SMV boards involving development kits and MCUs. Throughout this project, I built my skills in all stages of the design pipeline and became more aware of engineering trade-offs, especially how to balance optimization, functionality and complexity.

### Requirements and specifications

| Module | Requirements / implementation |
|---|---|
| Power | 12 V nominal low-voltage input; 5 V and 3.3 V rails; power indicators |
| MCU | STM32F446RET6, 8 MHz external high-frequency crystal |
| CAN | Read/write CAN through MCP2562; fixed 120 Ω termination at a bus endpoint |
| Computer interface | USB-C, galvanically isolated USB data |
| Analog acquisition | External 16-bit ADC with four protected analog input channels (0–3.3 V intended signal range) |
| Development kit | Available GPIO on headers, SWD programming/debugging, accessible RESET and BOOT controls |
| PCB | Four layers, 60 × 50 mm |
| Budget | Target budget: approximately $150 |


![Top-side bare PCB CAD render](assets/01_overview-01_top_bare_pcb.png)

*KiCad 3D View*

## 2. System architecture and block diagram

![System block diagram](assets/02_block_diagram-01_block_diagram.png)

I first identified the necessary modules already mentioned in the requirements, such as the MCU, power and CAN. I then inspected each module to figure out its supporting circuitry and peripherals, starting with power.

A 12 V input was a requirement. 5 V is needed for the CAN transceiver and can also be available for sensors and other supporting circuitry, while 3.3 V is needed for the MCU and analog circuitry. I chose a buck converter from 12 V to 5 V because of its high efficiency for a relatively large voltage drop compared to an LDO. I then used an LDO from 5 V to 3.3 V for its simple circuitry and low noise, which can help reduce some of the remaining buck ripple.

The CAN transceiver allows the MCU's CAN controller to communicate with the differential CAN bus. The MCU is also connected to the computer through an isolated USB interface. I used galvanic isolation to separate the USB connector's ground from the board's ground, reducing the possibility of ground loops and disturbances from the automotive environment propagating to the computer through a direct ground connection.

I included an external ADC module for potential sensors connected to the board. The analog signals pass through ESD protection, a precision voltage follower and an RC filter before being converted into digital data and transferred to the MCU through SPI. The development kit features include the external clock, SWD, RESET and BOOT controls and expansion headers.

## 3. Component selection

I mainly used DigiKey to find components and tried to use TI components where possible because of their detailed datasheets and supporting design resources. I first considered the electrical parameters, such as input/output voltages and currents, and then more specific parameters depending on the component, such as the precision of an op-amp. I then considered the cost; generally, an IC under $10 was acceptable. Package size was less of a priority, but I leaned toward moderately small packages to balance soldering difficulty and PCB size constraints.

I also tended to pick components that required simpler supporting circuitry. For example, I chose a synchronous buck converter, which does not require a separate freewheeling diode, and multi-channel ESD protection and op-amps, which reduce the number of components.

| Component | Part | Selection considerations |
|---|---|---|
| Buck converter | TPS54202DDCR | 12 V input within its 4.5–28 V operating range, adjustable feedback, synchronous design, rated up to 2 A |
| LDO | TLV75733PDYDR | Fixed 3.3 V output, simple circuit, up to 1 A rated output subject to thermal limits, exposed thermal pad |
| MCU | STM32F446RET6 | Required MCU; built-in CAN controller, USB, SPI and GPIO interfaces |
| CAN transceiver | MCP2562-E/SN | Required transceiver; 5 V bus-side supply with separate logic-level supply matching the 3.3 V MCU |
| USB isolator | ISOUSB111DWR | Isolated USB data while keeping the two ground domains separate |
| External ADC | ADS1118IDGST | 16-bit conversion, four multiplexed single-ended inputs or differential configurations, SPI interface |
| Precision buffer | OPA4388IPWR | Four channels in one IC; low offset and drift for DC-accurate measurements; buffers the input signals |
| Analog ESD array | TPD4E001QDBVRQ1 | Four-channel transient protection with relatively simple supporting circuitry |

The 2 A buck rating provided a reasonable starting point for the expected load of the MCU and peripherals.

The CAN transceiver converts differential bus signals into digital signals compatible with the MCU's CAN controller, and vice versa. The transceiver needs 5 V to power its internal circuitry facing the bus, while its VIO pin is supplied with 3.3 V to match the MCU.

I chose the ISOUSB111 because of its flexible power supply configurations, allowing the USB side and MCU side to be powered independently using the available voltage rails.

The ADS1118 has 16-bit resolution, which is useful for sensor measurements and is higher than the MCU's built-in ADC. However, the input signals themselves must also be protected from loading and noise. Hence, I used the OPA4388 precision op-amp as a voltage follower to buffer the sensor signals, with an ESD protection array for all analog signal channels.

![TPS54202 datasheet reference circuit](assets/03_component_choices-buck_reference.png)

*Manufacturer reference circuit used to help develop the buck schematic.*

![ADS1118 switched-capacitor input model](assets/03_component_choices-ads1118_input.png)

*Manufacturer input model illustrating why source impedance and buffering matter.*

## 4. Schematic design

The schematic is divided into power, MCU, analog acquisition and USB/CAN sheets. I used datasheet reference circuits as a starting point and adapted them to the system requirements, supported by calculations and PSpice simulations.

### 4.1 Power circuitry

![buck circuit](assets/04_schematic-01_buck.png)

The buck converter uses two internal MOSFETs that switch on and off, producing a switching-node waveform that is approximately rectangular. The inductor limits changes in current and the output capacitors limit changes in voltage. Together, they form a low-pass filter that reduces the high-frequency switching ripple.

The output voltage is regulated through a feedback resistor network. When the sensed voltage falls below its reference value, the converter adjusts its switching behavior to increase the energy delivered to the output, and vice versa. The duty cycle controls the output voltage, and its ideal value at 12 V input and 5 V output is approximately 42%.

![Buck feedback and duty cycle calculations](assets/04_schematic-20_buck_calculations.png)

The feedback equation gives a nominal setpoint of about 5.08 V using the feedback resistor values and a typical 0.596 V reference. The input protection helps clamp transient voltage spikes.

I simulated the buck converter using PSpice. The steady-state simulation produced approximately 2.28 mV peak-to-peak output ripple at a load of about 2.04 A.

![Buck converter PSpice simulation](assets/04_schematic-13_buck_pspice.png)

![LDO and analog supply circuit](assets/04_schematic-02_ldo.png)

The fixed-output LDO converts the 5 V rail to 3.3 V. While an LDO is less efficient than a switching converter, the voltage drop here is relatively small, and the simpler circuit and low-noise output are useful for the MCU and analog circuitry. The approximate power dissipation is (5 V − 3.3 V) × load current, so the exposed thermal pad and the PCB copper are important for dissipating heat.

I separated the digital and analog power rails using a ferrite bead. The digital rail tends to be noisier because digital components switch frequently, whereas analog circuitry generally needs a more stable supply. The ferrite bead presents higher impedance at high frequencies, helping reduce noise transmitted from the digital power rail.

![Ferrite bead frequency response (PSpice)](assets/04_schematic-14_bead_ac_pspice.png)

While simulating the filter, I observed ringing during transients. This occurs because the inductive and capacitive elements can repeatedly exchange stored energy, causing resonance. Adding a damping resistor helps dissipate this energy as heat. I tested a 0.68 Ω damping resistor in PSpice and incorporated it into the circuit.

![PSpice comparison of undamped and damped responses](assets/04_schematic-24_damping_comparison.png)

### 4.2 MCU and development kit circuitry

![MCU and supply decoupling](assets/04_schematic-03_mcu.png)

Decoupling capacitors are needed close to the MCU's power pins because the MCU can suddenly draw more current. The decoupling capacitors can supply some of this temporary current when the power distribution network cannot respond quickly enough due to parasitic inductance. The VCAP pins are used with external capacitors to stabilize the MCU's internal core voltage regulator.

![High-frequency crystal circuit](assets/04_schematic-05_hse.png)

I used an external 8 MHz crystal to provide a more accurate and stable frequency reference than the internal RC oscillator for clock generation and timing-sensitive applications, such as USB. I used the standard crystal load-capacitor configuration. With an assumed crystal load capacitance of 10 pF and estimated stray capacitance of 3 pF, equal load capacitors give a calculated value of about 14 pF each. I used 15 pF capacitors. I will evaluate the stray capacitance and oscillator performance on the real board.

![BOOT and reset control circuits](assets/04_schematic-04_boot_reset.png)

The RESET input is normally high, and pressing its button pulls NRST to ground. BOOT0 and BOOT1 are normally pulled low. Different combinations of their logic states select different boot configurations at startup.

| BOOT1 | BOOT0 | Boot mode |
|---|---|---|
| X | 0 | Main Flash memory |
| 0 | 1 | System memory |
| 1 | 1 | Embedded SRAM |

*STM32F446 reference manual, RM0390, Table 2. X = either logic state.*

![SWD programming and debugging connector](assets/04_schematic-06_swd.png)

I included SWD to flash and debug the MCU using a small number of pins. In addition to uploading firmware, SWD allows the programmer/debugger to inspect memory, use breakpoints and step through code. Because the board should resemble a development board, I also exposed unused GPIO through expansion headers so the board can be multipurpose and support other applications.

### 4.3 USB and CAN communication

![USB-C and isolated USB interface](assets/04_schematic-11_usb.png)

The USB-C connector has pull-down resistors on CC1 and CC2, allowing it to identify itself as a USB device/sink in either cable orientation. The power input and data lines have transient protection. The ISOUSB111 transfers USB data across the isolation barrier. Both sides have their own power supply and ground reference: the upstream side is supplied by USB VBUS and referenced to UGND, while the board side is supplied by the board's regulators and referenced to BGND. The two grounds are separate from each other to ensure galvanic isolation.

![CAN transceiver, termination and ESD protection](assets/04_schematic-12_can.png)

The MCP2562 connects the STM32's CAN controller to the car's CAN bus. I used ESD protection on CANH and CANL and a fixed 120 Ω termination resistor because the board is intended to be placed at a terminating end of the CAN bus. Proper termination helps reduce reflections by matching the characteristic impedance of the bus. The STBY input controls the transceiver's operating mode.

### 4.4 Analog acquisition

![Analog input protection and voltage followers](assets/04_schematic-08_analog_frontend.png)

The analog connector is intended to accommodate four sensor signals. I included a multi-channel ESD protection device to protect the circuit from transient events when connecting external sensors. The specified signal range is 0–3.3 V because both the op-amp and ADC are powered by 3.3 V, which limits their operating voltage ranges. Therefore, analog signals with expected values above 3.3 V will need to be conditioned before entering the board.

The op-amp buffers act as voltage followers. Without buffering, the sensor's source resistance and the ADC's dynamic input loading can affect the voltage being measured. The voltage followers provide high input impedance and a lower output impedance, reducing this loading. A precise op-amp complements a high-resolution ADC to provide accurate data.

![Four analog RC filters](assets/04_schematic-09_rc_filters.png)

The 560 Ω and 33 nF RC filters reduce high-frequency noise upstream of the ADC and help isolate the buffer from the ADC's switched input. The ideal cutoff frequency is approximately 8.61 kHz, calculated from 1/(2πRC). The ADS1118 datasheet (Section 10.1.3) recommends a first-order RC filter with a cutoff frequency around the output data rate or ten times higher as a starting point. The 8.61 kHz cutoff is approximately ten times the ADC's maximum output data rate of 860 SPS.

![ADS1118 datasheet recommendation for the RC filter](assets/04_schematic-25_adc_filter_recommendation.png)

![RC cutoff calculation](assets/04_schematic-23_analog_filter.png)

![External ADC and SPI interface](assets/04_schematic-10_adc_spi.png)

The ADS1118 sends the conversion results to the MCU through SPI. SCLK provides the clock, MOSI and MISO transfer information in the two directions, and CS selects the ADC. The ADC shares its data output with the data-ready indication. An internal multiplexer selects one of the four analog signal channels for conversion, and the resulting digital data is passed to the MCU through SPI.

I performed a DC sweep using the OPAx197 model to evaluate the behavior of the voltage follower. The output closely follows the input, with a voltage difference of approximately 18 µV across the simulated range.

![PSpice voltage follower DC sweep](assets/04_schematic-18_buffer_lower_pspice.png)

![PSpice voltage follower upper-range DC sweep](assets/04_schematic-19_buffer_upper_pspice.png)

## 5. PCB design

### 5.1 Layer stackup and component placement

![Four-layer stackup](assets/05_pcb-01_stackup.png)

I used a four-layer PCB to make it easier to distribute ground and power, reduce the resistance of these connections and provide a relatively continuous reference plane for signals. The top layer contains the components, most of the signal routing and local ground pours. Layer 2 is primarily the ground reference plane, located directly below the top layer so that return currents have a short path. Layer 3 distributes the power rails, while layer 4 contains additional signal routing and local ground pours.

![Annotated functional placement](assets/05_pcb-annotations-01_placement.jpg)

I placed the circuit modules in separate regions. In particular, I kept the analog circuitry away from the buck switching circuitry, since the analog signals are sensitive to noise and the converter is a source of electromagnetic interference. The connectors are placed around the edges of the board to make the different interfaces accessible.

One of the most challenging parts at the beginning was figuring out how to place the first component. It is easy to overthink the fact that the first placement may influence all future placements. I also needed to accept that repeatedly changing placements and rerouting components is a common practice when a more optimized placement strategy becomes apparent. The components eventually fit well within the 60 × 50 mm board.

### 5.2 Switching regulator layout

![Annotated buck layout](assets/05_pcb-annotations-02_buck.jpg)

The input hot loop carries quickly changing current. A larger loop area increases its parasitic inductance and magnetic coupling to nearby circuitry, so I tried to make the loop as compact as possible. The switching node, on the other hand, has a rapidly changing voltage. I kept its copper area small to reduce unwanted capacitive coupling and radiation.

I placed the input, bootstrap and output components close to the corresponding IC pins to reduce loop area and parasitics. I also routed the feedback trace away from the switching node and inductor so that noise from the switching circuitry would be less likely to affect the voltage sensed by the IC.

### 5.3 Analog, digital and differential signal routing

![Annotated analog routing](assets/05_pcb-annotations-03_analog.jpg)

I routed the sensitive analog signals on the top layer and tried to avoid unnecessary vias. Vias introduce additional parasitic inductance and can make the signal return path less direct when the signal changes its reference layer. Keeping these analog routes on a single layer also helped make the layout more organized.

![MCU clock routing annotation](assets/05_pcb-annotations-05_mcu_clock.jpg)

I paid particular attention to the clock circuit and local MCU decoupling. I kept the crystal close to the MCU, routed HSE_IN and HSE_OUT as symmetrically as possible to minimize differences in parasitic capacitance, and placed both load capacitors close to the crystal circuit.

For USB and CAN, I paid close attention to the characteristic impedance of the differential pairs, which describes the relationship between traveling voltage and current waves on a transmission line. Impedance matching helps reduce reflections and signal distortion. I used PCBWay's calculator to determine the trace width and spacing needed to achieve the target differential impedance, using its standard four-layer stackup.

![PCBWay nominal differential impedance calculations](assets/05_pcb-02_impedance_estimates.png)

| Pair | Nominal width | Nominal gap | Target | Estimated impedance |
|---|---:|---:|---:|---:|
| USB D+/D− | 0.22 mm | 0.15 mm | 90 Ω | 90.73 Ω |
| CANH/CANL | 0.15 mm | 0.25 mm | 120 Ω | 119.91 Ω |

![USB routing annotation](assets/05_pcb-annotations-06_usb.jpg)

![CAN routing annotation](assets/05_pcb-annotations-07_can.jpg)

To improve signal integrity, I tried to length-match both traces of each differential pair so that the signals would arrive at approximately the same time. I also maintained consistent trace width and spacing, with a continuous ground reference plane within each ground domain.

When a digital signal moves between the top and bottom layers, its reference plane may change from layer 2 to layer 3. The return current still needs a path between the reference conductors. Nearby decoupling capacitors provide an AC path between ground and power. A longer or less direct return path can increase the loop inductance and EMI, which made me more conscious of where vias and power/ground transitions occur.

### 5.4 Power distribution, isolation and grounding

![L3 power distribution](assets/05_pcb-annotated-07_power_planes.png)

Using a dedicated power layer allowed most components to access power through a nearby via without having to cross complicated traces on the signal layers. The layer distributes 5 V, digital 3.3 V, analog 3.3 V and the separate USB-side supply.

![L2 ground reference and isolation](assets/05_pcb-annotated-08_ground_isolation.png)

The USB-side UGND and board-side BGND copper regions are physically separated to maintain the isolation barrier. I used ground pours on the outer layers to provide easier access to the main layer 2 ground reference and help with shielding and return-path continuity.

![L1 and L4 ground pours and stitching](assets/05_pcb-annotated-10_outer_ground_pours.png)

I placed stitching vias to connect ground copper on the outer layers to layer 2. I also needed to be careful not to puncture the power plane unnecessarily, since each ground via requires clearance in unrelated copper regions. Sometimes, these clearances can cause significant discontinuities in the power plane.

Throughout the PCB design, I tried to keep the components aligned, make the routing clean and organized, and consider signal integrity. This project helped me become much more conscious of parasitics, decoupling capacitor placement, impedance and length matching, return current paths, EMI and via placement.

## 6. Design review and preparation for fabrication

Before sending the board for fabrication, I went through several rounds of design reviews and PCB revisions. Most of the improvements involved cleaner traces, more organized component placement and greater attention to signal integrity. I became more conscious of how seemingly minor layout decisions, such as via placement and return current paths, could influence the overall performance of the board.

I performed a Design Rules Check (DRC) to verify the PCB layout. No unrouted connections or short circuits were reported.

I ordered the four-layer PCB through PCBWay and plan to assemble all the components manually. Given the number of surface-mount components and the relatively small packages used on the board, assembly will be another opportunity for me to develop practical electronics skills.

The simulations and design reviews helped me evaluate many aspects of the design. However, the effects of parasitics and noise are also things I want to investigate on the physical board when it arrives, which is something I really look forward to.

**Current status:** Board ordered. I will update this page after assembling and soldering the board.

![Bottom-side KiCad 3D View](assets/05_pcb-03_bottom_bare_pcb.png)

*KiCad 3D View*

## Supporting material

- [Schematic PDF](assets/Final_schematic.pdf)
