# Reported cases similar to our servo-board USB dropouts

Researched 2026-12-27, web only, no hardware touched. "Match" is my own rating against our case: USB re-enumerates 50-116 times/min only when the DC supply is plugged in, **even when it is switched off**.

Search limits: Reddit is blocked to the search tool, Discord was not searched, and GitHub/web keyword search can miss threads. "Not found" below means "not found with these tools".

## Who reported the same thing on SO-100/SO-101 or Feetech/Waveshare boards, and what fixed it?

### Takeaway
I found **no** report on an SO-100/SO-101, Feetech or Waveshare board where plugging in the DC supply makes USB re-enumerate. The LeRobot reports I found concern servo-bus errors or wrong voltage, with the USB port still present.

### Cited Findings
- **lerobot #3131, SO-101 follower disconnects during teleoperation.** Linux, 12 V 20 A supply, Hiwonder servos. The failure is `Failed to sync read 'Present_Position'`, i.e. servo-bus communication; the report shows no USB re-enumeration. The author replaced the power supply, all cables and the controller board without a cure. 30 Hz instead of 60 Hz reduced the errors; the workaround was retrying the read. Closed with no root cause; a maintainer guessed wiring. **Match: weak** — [GitHub](https://github.com/huggingface/lerobot/issues/3131)
- **SO-ARM100 #174, "Input voltage error".** A 12 V supply with 7.4 V STS3215-C001 servos on a Waveshare adapter; the USB port stayed usable. A commenter blamed the 12 V supply and advised 5 V, at least 4 A. The author had not confirmed the fix. **Match: weak** — [GitHub](https://github.com/TheRobotStudio/SO-ARM100/issues/174)
- **SO-ARM100 #151, wrong adapter in a kit.** The seller later sent a different 5 V 6 A supply. No USB symptom reported. **Match: none, but shows that adapter mix-ups occur** — [GitHub](https://github.com/TheRobotStudio/SO-ARM100/issues/151)
- Waveshare gives 9-12.6 V as the input range but adds that 5-8.4 V can also be used, so 6-6.5 V is inside what the vendor allows — [Waveshare docs](https://docs.waveshare.com/Bus_Servo_Adapter_A)
- The Waveshare wiki page has no troubleshooting section on USB disconnects — [Waveshare wiki](https://www.waveshare.com/wiki/Bus_Servo_Adapter_(A))

### What the Waveshare schematic shows (my reading; applies only if our board is this model or a close copy)
Source: [Bus Servo Adapter (A) schematic](https://files.waveshare.com/wiki/Bus_Servo_Adapter_A/Bus_Servo_Adapter_A.pdf)
- The DC jack ground and the USB ground are the same net. There is no isolation, so plugging in the DC lead ties the adapter's output negative to the Mac's USB ground.
- USB 5 V and the 5 V made from the DC input each pass through their own Schottky diode (D4, D3) before the 3.3 V regulator that feeds the CH343. The DC side should therefore not push current back into USB 5 V while the diodes are healthy.
- The DC jack feeds the servo rail directly. The P-MOSFET (M1), which looks like reverse-polarity protection, sits only on the screw terminal, not on the jack.

### Inferences
- The common LeRobot explanations (bad servo wiring, too low or too high voltage, teleoperation rate) do not fit: our USB link itself drops, and it does so with the supply off.
- With the supply off, the obvious remaining changes are the added ground/cable connection, the adapter's passive output circuit, and the mechanical effect of inserting the plug.

### Gaps
- Our exact board model was not given. The Seeed and Feetech board schematics were not checked.

## Do people report adapters, plugs, polarity or noise causing USB drops on similar controllers?

### Takeaway
Yes. The closest symptom match is a RAMPS/Arduino Mega case (backfeed). The best documented case of the USB link dropping while the board keeps running is an ODrive thread (grounding). Neither reports failure with the supply switched off.

### Cited Findings
| Case | Symptom | Cause / fix | Status | Match |
|---|---|---|---|---|
| [V1E forum, RAMPS 1.4 + Arduino Mega, 2019](https://forum.v1e.com/t/solved-arduino-disconnects-when-12v-plugged-in/10042) | Fine on USB alone and on 12 V alone; with both, the PC drops it as "Unknown USB device", in either plug order. Worked from a bench supply up to about 8 V | Author concluded the Arduino was powered from two sources; removing diode D1 cured it | Fix confirmed by author | **Medium-high on symptom, low on mechanism**: needs a live supply, and the Waveshare schematic has separating diodes |
| [ODrive forum, 2019](https://discourse.odriverobotics.com/t/usb-reliability-when-in-axis-state-closed-loop-control/3607) | USB drops and re-enumerates while the controller keeps running with no error; several hosts, cables and boards | Stopped on battery power. USB isolator and 3300-13200 uF capacitors did **not** help. Final fix: 0 V connected to the metal frame right beside the controller ("was a grounding issue") | Fix confirmed by author | **Medium**: same kind of USB failure, but only with the motor powered |
| Same thread, another user's RoboClaw + Jetson | Similar USB dropouts | "instantly solved with a USB isolator" | Second-hand detail, user's own account | **Medium** |
| [grbl #1158, Arduino CNC, 2022](https://github.com/gnea/grbl/issues/1158) | Random USB disconnects during jobs; new shielded cable, new Arduino, other computer and powered hub did not help | Ferrites on the USB, stepper and spindle cables; author believes the USB ones did it | Fix reported after three long jobs; which ferrite mattered is a guess | **Medium-low**: motors were running |
| [Pololu Maestro, 2011](https://forum.pololu.com/t/micro-maestro-is-turning-off/3541/1) | USB errors after re-plugging the servo DC supply | Author blamed an overloaded 500 mA supply; staggering servo start fixed it | Fix confirmed by author | **Low-medium**: supply was on |
| [Arduino Uno + servo, 2013](https://forum.arduino.cc/t/usb-connection-breaks-every-second-while-using-a-servo/150133) | USB drops about once a second | Servo ran from USB power; separate battery supply fixed it | Fix confirmed by author | **Low**: similar rate, opposite condition (ours fails with the supply plugged in) |
| [Arduino, USB + external 5 V](https://forum.arduino.cc/t/both-usb-and-5v-external-power/63726) | Computer reports a power surge and disconnects | Cutting the red 5 V wire in the USB cable worked; capacitor inrush was only a guess | Fix confirmed, cause not | **Low-medium** |
| [Arduino Mega, shared ground, 2016](https://forum.arduino.cc/t/power-supply-common-ground-crashes-arduino/419562) | Serial stops when the other supplies on a power bar are switched on | Never resolved; ground loop was one guess | No fix | **Low-medium** |
| [Hackaday delta printer](https://hackaday.io/project/14688/log/56086) | USB cable became very hot, boards destroyed | A short at the heated bed; the power supply was blamed first, wrongly | Cause stated by author | **Safety warning, not a match** |

- Duet's documentation explains the general mechanism: the USB cable gives supply current and ground transients a second path, which can reset the board. It lists a laptop on battery and a USB isolator as ways to avoid the loop, and ferrites as mitigation — [Duet3D](https://docs.duet3d.com/User_manual/Overview/USB_ground_loops)
- Y-capacitors inside mains adapters pass a small leakage current to the output side. The thread does not say this causes USB drops — [EEVblog](https://www.eevblog.com/forum/beginners/usb-power-supply-sparks-usb-shieldground-to-mains-earth-via-y-cap/)

### Inferences
- **Classic mains ground loop: weakened.** We still fail with the MacBook on battery, which Duet lists as a way to break the loop. It stays possible if anything else on the Mac or its hubs, or the arm itself, is earthed (powered hub, monitor, metal bench).
- **Backfeed into USB: weakened** by failure with the supply off, and by the schematic if our board is the Waveshare.
- **Overload, voltage sag, switching noise from a running adapter, reversed polarity: weakened** as sole causes, because an adapter that is truly off does none of these. Reversed polarity could still have caused earlier damage.
- **"Off" is ambiguous.** A power-strip or wall switch may cut only one mains wire, leaving a leakage path; an output-side switch leaves the adapter live. The key check is the DC plug in the board with the adapter **physically out of the wall**:
  - Drops stop: mains-related path (leakage, earth or noise through the adapter).
  - Drops continue: not mains. Suspect plug insertion straining the USB-C connector or a cracked joint, a damaged jack, or the lead and its passive load. I found no published case of this.
- The next most informative check is a different supply (known-good isolated adapter or battery pack of the correct voltage and polarity). In the ODrive case, battery power was the test that separated the causes.
- The new metal-cased wrist camera could add another ground path if the case touches metal parts or its cable ground is shared. Unproven; test with the camera unplugged and removed.

### Gaps
- No case found with failure while the supply is switched off.
- No case found of a bad or reversed adjustable adapter causing repeated USB re-enumeration on such a board.

## Are there macOS / Apple Silicon problems with CH343/CH34x that would fit?

### Takeaway
There are real macOS problems with WCH chips, but those I found are about installing the driver, the device not appearing, or hubs. None depends on a DC supply, so they do not explain our on/off pattern.

### Cited Findings
- WCH's macOS driver tracker is mostly "cannot install" and "not recognized" reports, including macOS 26. None of the listed titles describes a disconnect loop — [WCH issues](https://github.com/WCHSoftGroup/ch34xser_macos/issues)
- **Issue #37:** a Waveshare ESP32-S3 board with a WCH chip works directly on an Intel Mac but never appears through six different hubs. No replies, no fix — [GitHub](https://github.com/WCHSoftGroup/ch34xser_macos/issues/37)
- **Issue #41:** CH343 not recognised on a MacBook Air M4. It later worked after both an OS change and a new USB-C cable; the author was not sure which helped — [GitHub](https://github.com/WCHSoftGroup/ch34xser_macos/issues/41)
- A conflict between Apple's CDC driver and the WCH driver is mentioned in one unofficial reference as reported by "some users", without a confirmed case — [ELM327 reference](https://github.com/TheTom/elm327_obd_for_mac/blob/main/ELM327_TECHNICAL_REFERENCE.md) (seen as a search summary only, page not opened)

### Inferences
- A driver conflict should also appear with the board on USB alone. Ours is stable there, so this is unlikely to be the main cause.
- "Transaction error" and "hardware port disabled" read like a link-level or electrical fault rather than a serial-driver fault. This is my interpretation; I found no Apple document defining these messages.
- Hubs may reduce the margin. A short, direct connection to the Mac with every other USB device unplugged is a cheap check, but hubs do not explain the dependence on the DC plug.

### Gaps
- No source ties USB-C to USB-C cables to this failure on CH343 servo boards.
- Whether the WCH driver is installed on our Mac was not given.
