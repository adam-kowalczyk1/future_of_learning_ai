# Serial-bus-servo driver boards (CH343, 1a86:55d3): circuit design and known faults

Research date: 2026-12-27. Web research only, no hardware touched. The board brand is NOT confirmed. Schematic statements below were read by eye from the vendors' PDFs. "Measured facts" are those given in the assignment.

## 1. Is there a published schematic? How is VBUS isolated from the servo rail, and what powers the CH343?

### Takeaway
Yes, for Waveshare and Seeed. On both, the servo rail and USB 5 V are not directly connected: only ground is common, plus a diode-OR (Waveshare) or no supply link at all in USB mode (Seeed). The CH343 runs from 3.3 V made by an on-board LDO.

### Cited Findings

**Waveshare Bus Servo Adapter (A)** — all from [Waveshare schematic PDF](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)-Sch.pdf)
- DC jack DC1 ("DC005 5.5*2.1mm"): pin 1 goes straight to the servo rail `DC_IN0`; pins 2 and 3 go straight to `GND`. No series diode, fuse, MOSFET or ferrite in the jack path.
- Screw terminal H1: positive goes through P-MOSFET M1 (AO4407, gate zener D1, R1 2K) to `DC_IN0`; negative goes straight to GND.
- Servo connectors H3/H5: pin 3 GND, pin 2 `DC_IN0`, pin 1 `DATA`; marked "MAX:6A". Schottky D2 (B5819WS) sits from GND (anode) to `DC_IN0` (cathode). TVS D5 (SMAJ15CA) sits across `DC_IN0`.
- `DC_IN0` also feeds step-down converter U5 (part number not shown; EN tied to input by 100K; feedback 56K/10K, 0.8 V), output net `5V`.
- Diode-OR: `5V` through D3 (B5819WS) and USB `VDDUSB` through D4 (B5819WS) join at the input of U2 AMS1117-3.3.
- The AMS1117 output (`3V3` = `3V3_OP`) feeds the CH343P's VIO, VDD5 and V3 pins, both data-line buffers and the LED. The CH343P VBUS pin senses `VDDUSB` directly.
- USB connector GND and shell (MTB) are tied directly to board GND. No USB isolation, common-mode choke or ESD array is drawn on D+/D-.
- Data line: `DATA` has a 10K pull-up to 3V3 and connects directly to buffers U3 (74LVC1G126) and U4 (74LVC1G125), with no series resistor or clamp. H4 is the A/B jumper block: it only routes RXD/TXD, not power.

**Seeed servo driver board for XIAO, v1.0** — all from [Seeed schematic PDF](https://files.seeedstudio.com/wiki/bus_servo_driver_board/202004237_Servo_Driver_Board_for_Seeed_Studio_XIAO_SCH_PDF_250225.pdf)
- DC input (5-12 V) goes through series Schottky D2 (SS54) to the servo rail, then through a TPS54302 buck (5.08 V) and D1 to `+5V`, which feeds only the XIAO socket.
- USB VBUS goes to a separate 3.3 V LDO (TPS7A0533), then through jumper cap J4 to `+3V3`, which feeds the CH343P (VIO, VDD, V3 and VBUS pins) and the buffers.
- This schematic shows a 2-pin 3.5 mm terminal as the DC input, whereas the wiki describes a 5.5 x 2.1 mm barrel jack ([Seeed wiki](https://wiki.seeedstudio.com/bus_servo_driver_board/)). There are at least two board versions, so the schematic may not match every unit.

**Feetech**
- FE-URT-1 uses a CH340 and URT-2 a CH343P, per a search extract of [Feetech's tutorial](https://evelta.com/content/datasheets/Feetech-Quick-Start-tutorial.pdf) and a retailer page ([Switch Science](https://www.switch-science.com/products/11186)). The retailer page returned HTTP 429, so I did not verify it.

### Inferences
- On a healthy Waveshare or Seeed board, the servo supply cannot pull down or back-feed USB 5 V: the diodes block both directions.
- PID 55d3 fits Waveshare, Seeed and probably URT-2, and argues against URT-1. It does not identify the brand.

### Gaps
- No schematic found for URT-2 or for clones. A clone may omit the OR diodes.

## 2. Does the servo rail reach the regulator feeding the USB chip? What if the supply is off, reversed or noisy?

### Takeaway
On Waveshare, yes, through buck + diode + LDO. On Seeed in USB mode, no. In neither design does the schematic give an electrical supply path by which a switched-OFF adapter would reset a healthy board. What does change in both OFF and ON states is the ground/cable connection and mechanical load on the jack.

### Cited Findings
- The CH343 resets itself when V3 falls below 2.5-2.9 V (typ. 2.7) or VIO below 0.8-1.15 V ([CH343 datasheet v1E, distributor copy](https://static.chipdip.ru/lib/163/DOC045163990.pdf)).
- AMS1117 dropout is about 1.1 V typical, 1.3 V maximum at 800 mA, per a search extract ([AMS1117 datasheet](https://files.waveshare.com/upload/b/b8/AMS1117-datasheet.pdf)).
- Waveshare: the servo output voltage equals the input voltage, no regulation ([Waveshare FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ)).
- One article describes USB dropping when a separate 24 V supply was energised, blaming common-mode noise/ground shift, with battery operation as a cure ([Industrial Monitor Direct](https://industrialmonitordirect.com/blogs/knowledgebase/mitsubishi-q02h-usb-connection-lost-on-24v-sensor-input-fix)). Weak source: anonymous, no measurements.

### Inferences
All of this section is my reasoning from the schematics, not documented behaviour.

- **Supply plugged in, OFF.** D3 blocks current from USB into the servo rail, so the adapter's discharged capacitors should not load USB. The jack's switch contact is already tied to GND, so inserting a plug changes no logic. What remains:
  1. Ground path: the adapter's negative lead joins board GND, USB GND and USB shell. If "OFF" still leaves the adapter in the mains socket, or switches only its output, mains-coupled common-mode noise can still enter. No source confirms this for this board.
  2. Mechanical: the plug and cable push on the jack and flex the board, which could open a cracked USB-C or jack joint. This fits OFF = ON and "worked 3 days ago".
  3. Damaged or missing D3 (or a clone without it): USB 5 V would leak via the buck into the servo rail, and the adapter's capacitors would then load USB. Sign: the servo rail shows volts, or servo LEDs light, on USB alone.
- **Supply ON, 6-6.5 V.** The buck output (0.8 x (1 + 56/10) = 5.28 V nominal) should take over the LDO input from USB. That raises the CH343's supply margin, so a simple brownout is unlikely on a healthy Waveshare board.
- **USB-only margin is thin.** USB 5.0 V minus ~0.3 V (assumed Schottky drop) minus ~1.1 V dropout leaves about 3.6 V of capability for 3.3 V. At 4.5 V USB it leaves about 3.1 V, near but above the 2.9 V reset limit. Measured stability on USB alone argues against this being the cause by itself.
- **Reversed polarity.** On the Waveshare jack there is no reverse protection (only the screw terminal has M1). D2 would conduct and short the supply, and D2, U5 or the servos could be damaged. Seeed's series D2 blocks reverse input. A reversed supply that is truly dead would do nothing, so polarity alone does not explain failure while OFF, but past damage from it could.
- **Noisy supply.** Differential noise is filtered by buck and LDO. Common-mode noise is not, since GND is shared and USB has no isolation or choke.
- "Board + servos without DC is stable" was a test with unpowered servos on these designs. It clears the wiring load but not the servos when powered. The failure with the supply OFF makes a powered-servo fault less likely as the main cause.

**Checks that would separate these** (for a person to do):
- Adapter plugged into the board but its mains plug out of the wall. Stops = mains-coupled noise. Continues = mechanical/ground cable/board fault.
- USB only, gently press and wiggle an empty plug in the DC jack. Drops = mechanical.
- USB only, multimeter on the servo rail: should be about 0 V. Several volts = leaking D3/buck or a different design.
- Same voltage through the screw terminal instead of the jack, or a different adapter.

### Gaps
- Whether "OFF" disconnects the adapter from mains is unknown, and it decides how to read the main observation.
- U5's part number and minimum input voltage are not on the schematic.

## 3. Connector, polarity, voltage range and documented warnings

### Takeaway
5.5 x 2.1 mm barrel, centre positive (from the schematic; the docs do not state it). 6-6.5 V is inside Waveshare's extended range and Seeed's range.

### Cited Findings
- Waveshare: "9 ~ 12.6 V voltage input (the input voltage must match the servo voltage); actually 5 ~ 8.4 V can also be input"; 5.5 x 2.1 mm DC ([Waveshare docs](https://docs.waveshare.com/Bus_Servo_Adapter_A)). The older wiki lists only 9-12.6 V ([Waveshare wiki](https://www.waveshare.com/wiki/Bus_Servo_Adapter_(A))).
- Waveshare: maximum board current 5 A; jack and green terminal can both supply power ([FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ)). The schematic says 6 A at the servo connector.
- Jumper A = UART, B = USB ([Waveshare wiki](https://www.waveshare.com/wiki/Bus_Servo_Adapter_(A))). LeRobot: both jumpers on B for Waveshare boards ([LeRobot SO-101](https://huggingface.co/docs/lerobot/so101)).
- Seeed: 5-12 V, 5.5 x 2.1 mm; USB mode needs a solder bridge on the back and the front jumper cap; disconnect power before changing wiring; wrong voltage can damage board or servos ([Seeed wiki](https://wiki.seeedstudio.com/bus_servo_driver_board/)).
- LeRobot warns that the power supply cable may come loose while the board is handled ([LeRobot SO-101](https://huggingface.co/docs/lerobot/so101)).
- A user asked whether the project's 5 V supply is fine given the 9-12.6 V marking; no maintainer answer in the thread ([SO-ARM100 #142](https://github.com/TheRobotStudio/SO-ARM100/issues/142)).

### Inferences
- Centre-positive follows from DC005 pin 1 being the centre pin by usual convention; check with a meter.
- The A/B jumper is not a plausible cause: it does not touch USB data or power.
- A 5.5 x 2.5 mm plug would fit loosely on a 2.1 mm pin and make intermittent contact. Worth checking on an adjustable adapter with swappable tips.

### Gaps
- No vendor page found that states polarity or warns about USB dropping with DC connected.

## 4. CH343 datasheet: supply, reset, sensitivity

### Takeaway
The chip has built-in low-voltage reset and connects directly to D+/D-. The datasheet does not mention sensitivity to ground noise.

### Cited Findings
All from [CH343 datasheet v1E, distributor copy](https://static.chipdip.ru/lib/163/DOC045163990.pdf):
- VDD5 4.0-5.5 V, or 3.0-3.6 V when tied to V3 (the arrangement on both boards). VIO 1.7-5.5 V.
- Absolute maximum: VDD5 and VIO 6.0 V, VBUS 6.5 V, USB lines V3 + 0.5 V.
- Low-voltage reset: V3 2.5/2.7/2.9 V (min/typ/max), VIO 0.8/1.0/1.15 V. Reset delay 9-25 ms.
- VBUS pin: high from 1.7 V; on loss of USB power the chip turns USB off and sleeps.
- ESD 5 kV min, 6 kV typ (HBM). Operating current 3 mA typ, 15 mA max.
- PCB advice: capacitors close to the pins, D+/D- parallel with ground on both sides.

### Inferences
- 50-116 drops/min is one every 0.5-1.2 s. That is much slower than the 9-25 ms reset delay, so it fits "fault, re-enumerate, fault again" and does not by itself separate chip reset from corrupted USB data.
- "Transaction error" and "device descriptor fragment is invalid" point to corrupted or missing USB replies. Both a resetting chip and noisy/intermittent D+/D-/GND can produce them.

### Gaps
- No WCH errata found. Newer datasheet versions were not checked.

## 5. Known defects and reported failures

### Takeaway
I found no public report matching this symptom (USB drops as soon as the DC plug is in, even OFF). That suggests an individual fault (this board, adapter or connection) more than a known design defect, but the search was limited.

### Cited Findings
- LeRobot #3131, "SO-101 follower disconnects during teleoperation": servo-bus read errors ("Incorrect status packet") mostly while moving; swapping cables and board did not help; a maintainer first suspected wiring; no root cause found ([issue #3131](https://github.com/huggingface/lerobot/issues/3131)). A different fault: serial packets, not USB re-enumeration.
- Searches of lerobot and SO-ARM100 issues for USB drops with the power supply returned no matching case.

### Inferences
- Absence of reports is weak evidence: Discord, Reddit and Chinese forums were not searched in depth.

### Gaps
- No failure statistics or vendor defect notices found.
