# Servo power adapter and ground: how a plugged-in adapter can drop the USB link

How to read these notes:
- **Cited findings** carry a link. "Search excerpt" means the page itself did not open for me and I only saw the text quoted by the search engine.
- **Inferences** are my own reasoning or arithmetic, not documented facts.
- The circuit analysis assumes the board is a Waveshare Bus Servo Adapter (A) or a copy of it. Local notes confirm only the USB chip ID (1a86:55d3) and port, not the board model. **Compare the board's printing with the schematic before relying on this.**
- Local notes (`experiments/R1/R0_AUDYT.md`, line 119) say the servo cut-off is a **power strip with a switch**. So "OFF" probably means "strip switched off, adapter still plugged into it".

## Overall ranking of mechanisms

### Takeaway
The best-supported group is "something conducted through the adapter's ground lead" (Y-capacitor plus mains wiring), but simple 50 Hz leakage is far too weak to do it in a healthy cable. It needs fast noise or a poor contact as well. A purely mechanical cause (the DC plug or its cable straining the board or USB socket) fits the data equally well and has not been excluded. One free test separates the two: pull the adapter out of the strip and leave the DC plug in the board.

### Cited Findings
- On the Waveshare schematic, the DC jack feeds only the net DC_IN0 (servo rail and the input of a step-down converter U5). USB 5 V is a separate net, VDDUSB. The two meet only through diodes D3 and D4 at the input of the 3.3 V regulator. Ground is common to the DC jack, USB connector, USB shell and CH343P. — [Waveshare schematic](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)-Sch.pdf)
- Waveshare says the board does not regulate servo voltage (output equals input) and the USB chip is a CH343. — [Waveshare FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ)

### Inferences
| # | Mechanism | Fits OFF? | Fits ON? | Confidence | Main problem with it |
|---|---|---|---|---|---|
| 1 | Fast common-mode noise or micro-sparking entering board ground through the adapter lead and Y-capacitor | Yes, if the strip breaks one wire or noise couples across the open switch | Yes | Medium | The source of continuous noise when OFF is unproven |
| 2 | Mechanical: DC plug or stiff cable shifts the board, straining the USB-C socket, cable or a cracked joint | Yes | Yes | Medium | No direct evidence; nobody has tested it |
| 3 | Marginal or damaged USB part of the board (e.g. earlier ESD), stable alone, failing with either trigger above | Yes | Yes | Low to medium | USB alone was stable for 8 min |
| 4 | Faulty adapter with excessive leakage | Yes | Yes | Low, **but a shock hazard** | No symptom reported beyond USB drops |
| 5 | Plain 50 Hz leakage through a compliant Y-capacitor and a good USB ground | Yes | Yes | Low | Too small by a factor of about 1,000 or more (arithmetic below) |
| 6 | Dead adapter output pulling down USB 5 V (brownout) | Not on this schematic | No | Very low | No path from USB 5 V to the DC jack |
| 7 | Reversed polarity | No | Would be a gross fault | Very low | Harmless when OFF; servos previously read about 6.2 V (local notes), if it is the same supply |
| 8 | Switching noise, motor current, ground bounce | No | Yes | Low as the main cause | Cannot act with the supply dead |

- The key clue is that OFF and ON behave alike. The cause must therefore be something present in both states: the ground connection, the cable, or the plug itself.
- 50-116 drops a minute is one every 0.5-1.2 s. That looks like a link failing again soon after each reconnection, meaning a near-continuous disturbance or bad contact, not rare household spikes.
- 1 and 2 can combine: a loose plug sleeve on an adapter floating at tens of volts AC would keep making and breaking, sending small sharp discharges into board ground.

### Gaps
- I found no published report of this exact symptom (SO-101 or CH343 board, USB drops with the servo adapter plugged in but off).
- It is unclear whether the supply that worked 3 days earlier is the same physical unit. That matters a lot: if it differs, swapping back is the best test.

## Common-mode leakage through the Y-capacitor

### Takeaway
A two-prong adapter's output floats at roughly half mains voltage with a tiny current behind it, usually well below 1 mA. Switching off a strip that breaks one wire need not remove it. Running the laptop on battery removes only one of several return paths. The current is documented; that it breaks USB here is not.

### Cited Findings
- Y-capacitors bridge the isolation barrier, so an unearthed two-prong charger's output floats at roughly half of mains voltage with almost no current behind it. — [EcoFlow](https://www.ecoflow.com/us/blog/usb-c-cable-shock-danger) (search excerpt; vendor blog)
- An engineer on EEVblog measured "100V or more peaks" at mains frequency on unloaded laptop adapters, including a two-core Sony unit without earth. Another participant expected leakage of about 100 µA at most. — [EEVblog](https://www.eevblog.com/forum/testgear/laptop-power-supply-adaptors-mains-on-the-output!/msg416867/)
- Class II adapter leakage must not exceed 0.25 mA under IEC 60950-1. — [Power Electronic Tips](https://www.powerelectronictips.com/coming-new-safety-ratings-for-power-adapters-faq/) (search excerpt; page did not open). Another article gives 0.7 mA for many class II supplies, but attributes it to the medical standard IEC 60601-1. — [Industrial Monitor Direct](https://industrialmonitordirect.com/blogs/knowledgebase/ac-leakage-at-dc-output-y-capacitor-causes-and-testing)
- About 2.2 nF is given as the practical maximum Y-capacitance for a two-wire universal-input supply. — [EEVblog](https://www.eevblog.com/forum/projects/minor-electric-shocks-from-equipment-with-smps/msg704129/) (search excerpt; the search summary did not say clearly which page this came from, so treat the attribution as uncertain)
- A strip's switch can break only one wire. With the strip plugged in the other way round and switched **off**, the author still measured about 230 V between "neutral" and earth. — [jgc.org](https://blog.jgc.org/2026/01/the-european-schuko-socket-bothers-me.html)
- Two-pole strips that isolate both wires also exist. — [TP-Link on single- and double-pole switching](https://www.tp-link.com/ch/support/faq/2647/) (search excerpt)
- Analog Devices simulated a ground loop on USB: two different peripherals consistently lost communication with the hub and laptop when their ground rose more than 1 V rms. An ADuM3160 isolator blocked the ground current that caused the errors. — [Analog Devices MS-2256](https://wcm-cce.cldnet.analog.com/media/en/technical-documentation/tech-articles/ms-2256.pdf) (search excerpt; the PDF timed out, so frequency and source impedance are unknown to me)
- TI says ground potential differences can cause data errors, and that USB equipment sharing ground over a cable can pick up noise from PC supplies or wall power. — [TI SLLA601](https://ti.com/lit/pdf/slla601)

### Inferences
- Arithmetic: 230 V, 50 Hz through 2.2 nF gives about 0.16 mA. Across 1 Ω of USB ground that is 0.16 mV. Reaching the 1 V level from the Analog Devices test at 0.25 mA would need about 4 kΩ in the ground path. A cable that bad would not run the board at all. **So "mains leakage" alone is not a sufficient explanation.**
- The same 2.2 nF is about 72 Ω at 1 MHz and 7 Ω at 10 MHz. The capacitor that blocks 50 Hz well is nearly transparent to fast noise. This is why noise on the house wiring, or sparking at a contact, is a more credible culprit than 50 Hz current.
- One wire switched:
  - **Live left connected (neutral broken):** the whole adapter input can sit at live potential, so OFF leakage can be as large as ON, or larger.
  - **Neutral left connected (live broken):** 50 Hz leakage should fall close to zero, but the adapter still hangs on the house wiring, so fast noise can still enter.
- Laptop on battery: this removes the MacBook charger's path only. Current can still return through an HDMI monitor, a mains-powered hub, wired Ethernet, another charger, or a person touching the arm. Fast noise can also return through plain capacitance to the desk and room. The test already done with the charger unplugged therefore does **not** rule out mechanism 1.
- The stable camera on another hub fits a local problem at the board, but does not tell noise from mechanics.

### Gaps
- No source quantified how much fast noise passes through a **switched-off** adapter, or showed it dropping a full-speed USB link.
- I did not confirm the exact touch-current clause in IEC 62368-1. Search results gave 3.5 mA figures, which appear to concern earthed (class I) equipment.
- The adapter's real Y-capacitor value and whether the strip breaks one or both wires are unknown.

## Can the unpowered adapter load or short a USB-fed 5 V rail?

### Takeaway
Not on the Waveshare schematic: USB 5 V has no path to the DC jack, so a dead adapter cannot drag it down. This explanation revives only if the board is a different design or has a fault.

### Cited Findings
- USB 5 V reaches the 3.3 V regulator through diode D4; the DC side's 5 V reaches it through D3. Each diode blocks current from flowing back into the other supply. The CH343P's VBUS pin is on the USB net and its logic supply is on the 3.3 V net. — [Waveshare schematic](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)-Sch.pdf)
- USB devices are expected to work with VBUS from 4.4 V to 5.5 V. — [TI TPD1S414](https://ti.com/document-viewer/TPD1S414/datasheet/application_and_implementation) (search excerpt)
- A load above 44 Ω in parallel with 10 µF at power-up must limit its inrush current. — [TI TPS2041B family](https://ti.com/document-viewer/TPS2042B/datasheet/GUID-77241889-AAFC-4DDD-8CEB-89C5D6DFC3FB) (search excerpt)

### Inferences
- On a board that did join the two rails, the adapter's output capacitor (often hundreds of µF) would far exceed 10 µF and could cause a brownout. A synchronous rectifier normally blocks when unpowered, and a bleeder draws only milliamps, so the capacitor would be the main suspect.
- Expected brownout pattern: failure immediately on plugging in, clean disconnects, a regular rhythm, possibly a hub over-current message, the board LED dimming or blinking. It should **continue with the adapter pulled from the wall**, and should improve once the supply is ON and holds the rail up. The equal OFF and ON behaviour argues against it.
- With the supply ON, the chip's 3.3 V is fed from both sides, which makes a brownout even less likely.

### Gaps
- Not measured: USB 5 V at the board with the DC plug in and out. A USB power meter in line would settle it.

## Loose or wrong plug, reversed polarity, ground bounce, ESD

### Takeaway
Only contact and mechanical faults fit both OFF and ON. Reversed polarity and ground bounce need a live supply.

### Cited Findings
- The board's jack is 5.5 × 2.1 mm, centre to DC_IN0 and sleeve to ground. The jack goes straight to the servo rail; the reverse-protection transistor M1 sits only between that rail and the green screw terminal. Diode D2 lies across the rail with its cathode at DC_IN0. — [Waveshare schematic](https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)-Sch.pdf)
- Documented input is 9-12.6 V, with a note that 5-8.4 V also works; input must match the servos. — [Waveshare docs](https://docs.waveshare.com/Bus_Servo_Adapter_A) (search excerpt)
- LeRobot's SO-100 guide warns that the power cable may disconnect while the board is being handled. — [LeRobot SO-100](https://huggingface.co/docs/lerobot/en/so100) (search excerpt)
- In an ODrive case, USB dropped when motors drew high current. A single turn through a ferrite ring made no difference; four turns through a larger ring helped. One user saw drops even on batteries. — [ODrive forum](https://discourse.odriverobotics.com/t/usb-comms-going-down-with-48v-power-supply/7465)

### Inferences
| Fault | Expected look | OFF | ON |
|---|---|---|---|
| Loose DC plug, power contact only | Servos vanish; USB should stay up because the chip runs from USB | No | Weak |
| Loose DC plug sleeve with floating adapter | Irregular drops, sensitive to touching the plug | Yes | Yes |
| 2.5 mm plug in 2.1 mm jack | Wobbly fit; as the two rows above | Possible | Possible |
| Plug or cable straining the USB socket | Drops change when the cable is supported; same with adapter out of the wall | Yes | Yes |
| Reversed polarity | D2 conducts; adapter shuts down, or D2 heats and burns; servos dead | No | Yes, but not subtle |
| Ground bounce from servo current | Drops linked to motion or load | No | Yes |
| ESD | Single event, or lasting damage afterwards | Not repeating | Not repeating |

- **The DC jack has no real reverse-polarity protection.** A wrong-polarity replacement adapter could destroy the board and servos. Check polarity before any swap.

### Gaps
- No source describes the plug-strain fault on this board; it is a hypothesis.

## What USB error patterns say about noise versus brownout

### Takeaway
The logged errors lean towards corrupted data or poor contact and away from a clean loss of power. They cannot tell electrical noise from a bad contact.

### Cited Findings
- A hub declares **disconnection** when both data lines stay low for roughly 2-2.5 µs. It moves a port to **disabled** when it detects a port error. — [USB specification, 11.5 (mirror)](https://studfile.net/preview/305400/page:69/)
- A port error arises when an enabled port is still sending, or is not idle, at the end of a frame; a port still sending is "disabled as a babble port". — [USB specification, 11.7.4 and 11.8.1 (mirror)](https://studfile.net/preview/305400/page:72/). These mirrors are unofficial and appear to be revision 1.1; check against USB 2.0.
- Linux documentation says protocol-type errors (bad CRC, bit stuffing, no response) normally indicate hardware problems such as bad devices or cables. It adds that controllers often cannot distinguish a protocol error from a missing response, including one caused by disconnection. — [Linux USB error codes](https://docs.kernel.org/driver-api/usb/error-codes.html) (search excerpt)
- Linux prints "disabled by hub (EMI?)" when a port loses its enabled state with the device still attached. "EMI?" is the developers' guess, not a diagnosis. — [Linux USB mailing list](https://lore.kernel.org/linux-usb/6a4fe396ab5ae6cda548e904c57bc823103999d7.camel@infinera.com/) (search excerpt; attribution to this exact message is uncertain)

### Inferences
- "Transaction error": a packet was damaged or never answered.
- "Hardware port disabled": probably the hub shut the port after a signalling error with the device still attached. Matching macOS wording to the specification term is my reading.
- "Device descriptor fragment is invalid": the device was present and answering, but the first bytes arrived wrong or short.
- A brownout removes the chip's pull-up, so it should show mainly as clean disconnects and reconnects. The three messages together favour signal corruption or intermittent contact. Noise strong enough to reset the chip could produce both patterns.

### Gaps
- I found no Apple documentation defining these three messages.

## Which tests separate the causes safely

### Takeaway
Do test 1 first: it is free, takes minutes and splits the field in two. Do not buy an isolator before it. If the adapter turns out to be responsible, replace it with a known-brand unit of the right voltage and polarity.

### Cited Findings
- STS3215 (7.4 V version) is listed as 4-7.4 V by [Waveshare](https://docs.waveshare.com/ST3215_Servo) (search excerpt). Some sellers list 5-8.4 V, e.g. [Seeed](https://www.seeedstudio.com/STS3215-19kg-cm-7-4V-Serial-Servo-p-6338.html) (search excerpt). Use the stricter limit.
- Stall current is about 2 A at 6 V per servo. — [DFRobot](https://www.dfrobot.com/product-2961.html) (search excerpt)
- ADuM3160 and ADuM4160 isolate USB at 1.5 and 12 Mbps; they do not pass high speed (480 Mbps). — [Analog Devices ADuM4160](https://www.analog.com/en/products/adum4160.html), [AN-2561](https://www.analog.com/en/resources/app-notes/an-2561.html) (search excerpts)
- ISOUSB211 supports 480 Mbps and breaks the ground loop. — [TI SLLA601](https://ti.com/lit/pdf/slla601)
- STS3215 servos default to 1,000,000 baud. — [Waveshare FAQ](https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ)

### Inferences

**Safety rules for every test**
- Do not open the adapter, probe a mains socket, or touch the metal pins of a mains plug.
- Support the arm first; it can fall when servo power goes. Keep torque off throughout.
- If the adapter buzzes, smells, is hot, has cracked casing, or anything metal tingles: unplug it at the wall and stop using it.
- Do not use "touch the arm and see" as a test. The adapter is of unknown make.
- Never 12 V. Never earth the board with an improvised wire.

**Test order.** At 50 or more drops a minute, 2-3 minutes per state is enough. Go back to the failing state after each change (fail, change, fail again), so that chance or a shifted cable is not mistaken for a cure.

| # | Test | If drops stop | If drops continue |
|---|---|---|---|
| 1 | Pull the adapter fully out of the strip or wall. Leave the DC plug in the board, cable undisturbed | The mains connection matters: mechanisms 1, 4 (or 5) | Mains is not needed: plug, strain, the cable acting as an antenna, or the board |
| 2 | Only if test 1 still drops: unplug USB, support the DC cable so it does not pull on the board, reseat both plugs, reconnect | Contact or strain | Suspect board, or a different board design |
| 3 | Strip OFF, adapter's two-prong plug turned round (hold the plastic body) | OFF state depends on which wire stays connected: strong sign of the Y-capacitor path | Inconclusive; fast noise or mechanics remain |
| 4 | Board straight into the Mac on battery; HDMI, Ethernet, powered hubs and other chargers unplugged | A loop through other equipment | Loop not excluded; fast noise needs no wire |
| 5 | Another good adapter: 6 V (never above 7.4 V), centre-positive for this schematic, enough current, checked with a meter first | Original adapter is the culprit | Wiring environment, plug or board |
| 6 | 4×AA holder instead of the adapter, torque off, reading only | Battery has no mains link, so the mains path is confirmed | Plug, board or servo rail |
| 7 | Clip-on ferrite, several turns, on USB near the board, then on the DC lead | Fast common-mode noise | Little information; one turn often does nothing |
| 8 | Full-speed USB isolator between Mac and board | Ground path through the Mac | Fault is on the board side or mechanical |

**Batteries**
- Four fresh alkaline AA cells give about 6.0-6.5 V; four NiMH about 5 V. Both are within 4-7.4 V. They suit reading positions only, as six servos under load can demand far more current than AA cells deliver.
- A fully charged 2S Li-ion or LiPo pack is 8.4 V, **above the 7.4 V limit**. Waveshare's "2S is fine if it matches the servo" does not make it right for these servos. Lithium packs also bring a short-circuit and fire risk, so they are not a beginner's test.

**Isolator and 1 Mbaud**
- A full-speed isolator suits this board: CH343 links at 12 Mbps here, and 1 Mbaud serial is only about 0.1 MB/s. The isolator carries USB packets and does not see the serial rate.
- Check that it is specified for 12 Mbps (some cheap ones have a 1.5/12 Mbps switch) and that its isolated side supplies enough current for the board logic. Servo power stays on the DC supply.
- It treats the ground path. It does not repair a faulty adapter or a bad contact.

**Multimeter (low-voltage DC side only)**
- With the DC plug out of the board, set the meter to DC volts, red probe in the plug centre, black on the sleeve, without bridging them. Expect about +6.0 to +6.5 V. A minus sign means reversed polarity: do not connect it. Above 7.4 V: do not connect it.
- A normal reading does **not** clear the adapter of leakage or noise.
- Skip AC measurements against earth: they invite probing a socket, and a high-impedance meter shows alarming voltages even on healthy adapters.

**Practical fix if test 1 stops the drops:** replace the adapter with a known-brand one and use a two-pole strip or pull the plug. The strip switch should not be treated as full isolation.

### Gaps
- The full-speed isolator's effect on latency with this board and LeRobot was not found.
- 4×AA voltages and the 2S 8.4 V figure are general battery knowledge; I did not source them.
