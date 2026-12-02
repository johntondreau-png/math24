# Flyable printed rocket: specs, build plan and shopping list

![sections](sections.png)

A 3D-printed model rocket for **24 mm motors**. Fly it on an Estes D12 first, then an E12. Prototype it in **PETG or PLA** on the Bambu P2S, then reprint it in CF once the design is proven. It recovers on a parachute.

> All flight numbers are **estimates** from `flight_specs.py`, which uses a Barrowman stability calculation and a 1-D flight sim. Before the first flight, confirm them in **OpenRocket** (free) using the official thrust curves from thrustcurve.org. Then weigh the real parts and run a **swing test** (see the pre-flight checklist).

---

## 1. Specifications

| | |
|---|---|
| Length | **490 mm** (19.3 in) |
| Body diameter | **42 mm** (about a BT-60), 1.2 mm walls |
| Fins | 3, clipped delta. Root chord 100 mm, tip chord 40 mm, span 70 mm, 2.4 mm thick, through the wall to the motor tube |
| Nose cone | Tangent ogive, 150 mm long, hollow, with a 30 mm shoulder |
| Motor mount | 24 mm, 70 mm long, printed thrust ring. A D12 sits flush and an E12 sticks out 25 mm. Held in by a friction fit with masking tape |
| Launch guide | Printed lug for a **¼-inch rod** (it also slips over a 3/16-inch rod) |
| Recovery | Parachute ejected by the motor's ejection charge. The nose comes off and both halves stay tethered |
| Empty mass (PETG, no motor, no ballast) | about 212 g (computed, assuming solid walls) |
| CP (center of pressure) | 398 mm from the nose tip |

### Flight estimates (PETG, 18-inch parachute)

| | **D12-5**, 15 g nose clay | **E12-6**, 25 g nose clay |
|---|---|---|
| Liftoff mass | 271 g | 295 g |
| Stability margin | **1.52 cal** | **1.54 cal** |
| Speed leaving a 48-inch rod | 13.9 m/s | 14.4 m/s |
| Max speed | 46 m/s (Mach 0.13) | 74 m/s (Mach 0.21) |
| Peak acceleration | about 10 g | about 11 g |
| Apogee | **about 135 m / 440 ft** | **about 290 m / 950 ft** |
| Coast from burnout to apogee | 4.1 s → 5 s delay | 5.8 s → 6 s delay |
| Descent rate, 18-inch chute | 5.5 m/s | 5.6 m/s |
| Descent rate, 24-inch chute | 4.1 m/s | 4.2 m/s |

Full output is in [`specs_output.txt`](specs_output.txt). With no nose clay, the margin is only 1.1 cal on a D12 and 0.95 on an E12, so **don't skip the ballast**.

**Why a 48-inch rod?** Off a 36-inch rod the rocket only reaches about 12 m/s. You want at least 13 m/s so the fins have enough airflow to keep it straight.

---

## 2. Printing (Bambu P2S)

| Part | File | Orientation | Notes |
|---|---|---|---|
| Fit test | `fit_test.stl` | flat | **Print this first.** It takes about 15 minutes. See the fit check below |
| Nose cone | `nose.stl` | tip up | Spiral vase mode won't work because of the cord bar. Use 3 walls, and smooth the tip with 0.12 mm layers |
| Body tube | `body.stl` | upright | 3 walls, 0 % infill, 0 top layers. Brim recommended |
| Fin can | `fincan.stl` | aft end down (as exported) | 3 walls, 15–20 % infill, **5 mm brim** to keep the fin tips flat |

- **No supports.** Every overhang is 45° or less and the longest bridge is about 18 mm.
- **Material for prototypes:** PETG is the best choice. It's tougher and handles heat better than PLA. PLA is fine for a first flight, but it's brittle on hard landings and softens in a hot car. If you print in PLA, use the 24-inch parachute.
- **Material for the CF version later:** PA-CF or PET-CF works with the P2S hardened nozzle. Dry PA-CF before printing. **Reprint `fit_test.stl` in CF first**, because it shrinks differently from PETG. Then rerun `python3 flight_specs.py --material pa-cf`, since density changes the CG.
- **Fit check:** the shoulder ring should slide into the body ring with light drag. The coupler ring should push in firmly. A motor should slide into the motor ring with light friction. If a fit is off, adjust `FIT`, `GLUE_FIT` or `MOTOR_CLEAR` in `make_flyer.py` by 0.05 mm steps and run `python3 make_flyer.py` again.

---

## 3. Recovery: buy or make the parachute

**Buy:** get an 18-inch nylon parachute (use 24-inch if the parts are PLA or you'll land on hard ground). Ripstop nylon survives ejection heat better than the thin plastic kit parachutes.

**Make your own (hexagon):**
1. Cut a hexagon from **1.1 oz ripstop nylon**. For an 18-inch chute, make it 18 in across the flats, which means **10.4-inch sides**. For a 24-inch chute, make it 24 in across with 13.9-inch sides. Bright orange or pink is easiest to find in grass.
2. Seal the edges with a hot knife or soldering iron, or fold and hem them. Reinforce each corner with a square of strapping tape.
3. Tie **6 shroud lines** of 50–100 lb braided nylon or kite line, each about **24 in** long (30 in for the 24-inch chute), one at each corner. Gather the free ends to a small swivel.
4. A spill hole of about 2 in in the center is optional. It cuts swinging but makes the descent a little faster.

**Recovery harness:**
- Tie Kevlar cord, about 1 m, to a hole in the fin can's anchor plate. Use Kevlar here because it sits closest to the ejection charge.
- Connect it with a quick link to 1–1.5 m of ¼-inch elastic cord.
- Tie the other end of the elastic to the nose cone's cord bar.
- Clip the parachute's swivel to the elastic about one-third of the way from the nose.
- Pack wadding, or a Nomex chute protector, between the motor and the parachute.

---

## 4. Shopping list

Prices are rough 2026 US street prices for planning. Check your retailer.

### Needed to fly
| Item | Qty | Approx. cost | Notes |
|---|---|---|---|
| **Estes D12-5** motors | 1 pack of 2–3 | $20–30 | First flights. Starters (igniters) and plugs are included |
| **Estes E12-6** motors | 1 pack of 3 | $30–40 | Only after the D12 flights go well |
| Launch pad with a **¼-inch rod** | 1 | $40–60 | For example an Estes Pro Series II-class pad. If its rod is shorter than 48 in, buy a **48 × ¼-inch steel rod** from a hardware store ($5–10) |
| Launch controller | 1 | $20–35 | Any Estes-compatible controller with a safety key, such as the Estes Electron Beam |
| Parachute, 18-inch nylon (or 24-inch) | 1 | $10–20 | Or make your own (section 3): ripstop nylon $8–12 per yard plus line $5 |
| Kevlar shock cord, 100–150 lb | 1 m | $5–10 | Ties to the fin can |
| ¼-inch flat elastic shock cord | 1.5 m | $3–5 | |
| Small quick links (⅛-inch) and a fishing swivel | 2 + 1 | $3–6 | |
| Recovery wadding (or a 6-inch Nomex chute protector) | 1 | $5 (or $10–15) | The Nomex protector is reusable |
| Modeling clay or plasticine, for nose ballast | about 30 g | $3 | Press it into the nose tip and lock it with a dab of epoxy |
| 30-minute epoxy | 1 | $8–12 | Glues the coupler into the body tube and locks the ballast |
| Masking tape | 1 roll | $3 | Shims the motor for a tight friction fit |
| PETG filament | 1 kg | $18–25 | The whole rocket uses about 200 g, so one roll covers several builds |

**Total to first flight: about $140–220.** That's less if you fly at a club launch and use their pad and controller.

### Tools (you may already have these)
- A **digital scale** reading to 0.1 g, to weigh parts and set the ballast
- **Calipers**, for the fit checks
- Sandpaper (220–400 grit), a hobby knife, and **safety glasses**
- String, for the swing test

### Optional
| Item | Approx. cost | Why |
|---|---|---|
| Small altimeter that fits a 39 mm bay (for example Jolly Logic AltimeterOne-class) | $40–70 | Measures real apogee so you can check the sim |
| Spray primer and bright paint | $10–15 | Easier to see and find after landing |
| NAR or Tripoli membership | about $40–75 per year | Insurance, club launch sites, and the route to high-power certification |
| OpenRocket | free | Check stability and altitude before every new configuration |

---

## 5. Assembly
1. Print the fit test, adjust if needed, then print the three parts.
2. Dry-fit everything. Sand the coupler lightly if it's too tight.
3. Scuff the coupler and the inside of the body tube, then glue the **coupler into the body tube** with 30-minute epoxy. Keep the tube straight while it cures.
4. Tie the **Kevlar cord** through an anchor-plate hole. Use a bowline and add a drop of CA glue on the knot.
5. Build the recovery harness (section 3).
6. Press **15 g of clay** (D12) or **25 g** (E12) into the nose tip and lock it with a little epoxy. Weigh it as you add it.
7. Optional: prime and paint, keeping paint off the shoulder and coupler surfaces.

## 6. Pre-flight checklist
- [ ] Weigh every part and rerun `flight_specs.py --nose-g … --body-g … --fincan-g … --ballast-g …`. The margin must be ≥ 1.5 cal.
- [ ] **Balance-point check:** with the motor and packed parachute installed, find where the rocket balances (the CG). It must be at least about 63 mm (1.5 × 42 mm) **forward** of the CP mark at 398 mm from the tip.
- [ ] **Swing test:** tie a string at the CG and swing the rocket in a circle. It should fly nose-first without wobbling.
- [ ] The motor is a tight fit with tape, pushed fully against the thrust ring.
- [ ] Wadding is in, the parachute is folded and loose (not crammed), and the nose slides off with a light pull.
- [ ] The launch lug slides freely on the rod.
- [ ] Wind is under about 15 mph, no low clouds, a clear field, and no people or buildings downrange.

## 7. Safety and rules (US)
- With D or E motors and under 1,500 g, this is a **model rocket** under the NAR Model Rocket Safety Code. **No certification is needed.** Read the code, especially the minimum launch-site size table, which is roughly 500 ft for D and 1,000 ft for E.
- **Fly at a NAR or Tripoli club launch the first time.** The range safety officer will inspect a printed rocket, and the field and waivers are already handled.
- Check state and local rules, and fire danger. Some areas restrict E motors or ban launches in dry seasons. Get landowner permission, and stay well away from airports.
- Never modify motors. Never stand over the rocket once the controller is armed. Wait 60 seconds before approaching a motor that didn't fire.

## 8. Toward the supersonic goal
This airframe peaks around Mach 0.2. It's a test bed for print quality, recovery and the CF material. A rough next-step path:
1. Fly this on D12, then E12, and check the altimeter against the sim.
2. Reprint it in CF and fly again to compare strength.
3. Earn **NAR or Tripoli Level 1 certification** (H and I motors) on a larger 38 mm airframe.
4. Get **Level 2**, design a minimum-diameter CF or fiberglass airframe with flutter-checked fins, and go supersonic at a club launch with an FAA waiver.

---

### Files
| File | What it is |
|---|---|
| `make_flyer.py` | Parametric generator. Edit the parameters at the top, then run it |
| `flight_specs.py` | Mass, CG/CP stability, ballast and flight simulation |
| `section_view.py` | Draws `sections.png` |
| `nose.stl`, `body.stl`, `fincan.stl`, `fit_test.stl` | Print files |
| `specs_output.txt` | Saved estimate runs |
| `preview_flyer.png`, `sections.png` | Renders |

Requires: `pip install numpy trimesh manifold3d scipy shapely matplotlib`
