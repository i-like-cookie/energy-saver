# Energy Saver

A data centre built **underground**, sending its waste heat to the town above and banking
the summer surplus in **two seasonal thermal stores**.

Two pages, each self-contained — no build step, no dependencies, no network access:

| File | What it is |
|---|---|
| `idea.html` | The pitch. Explains the idea in about two minutes, with a live cross-section that cycles the seasons, and a **Run simulation** button. |
| `index.html` | The simulation itself. Set the plant, the stores, the town and the climate, then run a year. |

Open either in a browser. Both have a dark mode button in the header.

**Live:** **[the idea](https://i-like-cookie.github.io/energy-saver/idea.html)**
→ **[the simulation](https://i-like-cookie.github.io/energy-saver/)**

---

## What it simulates

You configure a site and run a year, month by month:

| Control | What it changes |
|---|---|
| **IT load** | The servers' own electricity draw, 2–150 MW. Everything else scales from it. |
| **Siting** — surface / underground | Stable ~10 °C rock lets the site free-cool for most of the year, so PUE drops. |
| **Cooling** — evaporative / closed loop | Evaporative towers are cheap but boil water away and return heat too cold to reuse. A sealed liquid loop consumes almost no water and returns water hot enough to be worth lifting. |
| **Export heat to the town** | Whether a district heating network exists at all. |
| **Pit store** | A lined, insulated pit of hot water, 0–600,000 m³. Dense and hot, but it leaks — and the smaller it is, the faster. |
| **Aquifer store** | Warm water pushed into deep groundwater, 0–12,000,000 m³. Far cheaper and effectively unlimited, but it holds less per m³ and gives back only 80%. |
| **Size both stores for zero venting** | Solves for the smallest pair of stores that gets a whole year through without venting anything, then doubles it so there is room to grow. |

### Sizing the stores automatically

The button binary-searches the total capacity at which annual vented heat hits
zero, splits it between the two stores (the pit takes ~30% and caps out, because
real pit stores don't scale past a few hundred thousand m³; the aquifer takes the
rest), and applies 2× for headroom.

It will also refuse. **A store moves heat through the year — it cannot invent
demand for it.** If the hall makes more heat in a year than the town burns in a
year, no pair of stores can absorb the excess, and the button says so and tells
you the two numbers that would fix it: the IT load to drop below, or the number
of homes to connect. At 60 MW against 12,000 homes it reports that the hall makes
464 GWh against the town's 180 GWh, and that you need to get under 23.3 MW or
connect about 31,000 homes.
| **Town size** | How many homes are connected. |
| **Climate** — Copenhagen / Minneapolis / Singapore | Sets both the annual heat demand per home and its month-by-month shape, from Eurostat and NOAA heating-degree-day data. |

The year runs on the monthly step below, and the dashboard reports water saved,
homes kept warm, share of waste heat actually used, reservoir charge, and net CO₂
avoided.

## The monthly step

```
captured   = facilityMW × captureFraction × hours        # useful heat off the racks
delivered  = captured × COP/(COP−1) × (1 − networkLoss)  # lifted by heat pumps, minus pipe loss

direct     = min(delivered, demand)
surplus    = delivered − direct
deficit    = demand − direct

chargedA   = min(surplus, roomInPit)                     # bank in the pit first — it is hottest
chargedB   = min(surplus − chargedA, roomInAquifer)      # then overflow into the aquifer
dumped     = surplus − chargedA − chargedB               # vented; the waste this design exists to stop

fromA      = min(deficit, socA)                          # draw the pit back first
fromB      = min(deficit − fromA, socB × recovery)       # then the aquifer, which returns 80%
socA      ×= (1 − standingLoss)                          # the pit leaks while it waits
unmet      = deficit − fromA − fromB                     # still burning gas
```

Pit capacity is `volume × 1.16 kWh/m³·K × ΔT`, the standard heat-capacity-of-water
relation. Aquifer capacity is `volume × 35 kWh/m³` — rock holds far less than a tank,
which is why ATES sites are enormous.

**The two stores lose heat in deliberately different ways.** A pit store's published
performance is quoted as *standing loss over time*, so it gets a monthly leak of
`15% × (V/3,000)^(−1/3)` (15%/month at 3,000 m³, 3.2% at 300,000 m³) and no recovery
factor. An aquifer's is quoted as a *recovery factor* — 72–89% at real sites — which
already contains its losses, so it gets a recovery factor and no monthly leak. Giving
either one both would count the same loss twice. Measured pit-store "efficiency"
(Dronninglund 90%, Marstal 66%) is *defined* as `1 − losses/charged`, which is exactly
the standing loss.

The year is **run twice**. The store therefore starts January holding whatever it held
the previous December, instead of starting empty — otherwise the first winter would be
unfairly cold and the model would flatter the no-storage case.

## Does it agree with reality?

The constants come from published figures — LBNL and Uptime for PUE and water, Lefdal
Mine for the underground case, Eurostat and NOAA for degree days, Danish pit stores for
the reservoir. But the interesting test is whether the *assembled* model reproduces a
result it was not fitted to.

Size the plant so its annual heat exactly equals the town's, give it no storage, and ask
how much still gets thrown away:

| | Derived independently from degree-day data | This model |
|---|---|---|
| Heat dumped, Copenhagen | 23.95% | **23.99%** |
| Heat dumped, Minneapolis | 31.41% | **31.46%** |
| Largest zero-waste plant, Copenhagen | 26.1% of town demand | **26.1%** |
| Largest zero-waste plant, Minneapolis | 20.8% of town demand | **20.8%** |

So the seasonal mismatch the design exists to solve is real, and about this big: even a
perfectly sized data centre wastes about a quarter of its heat without somewhere to put
the summer surplus.

## What it is honest about

The simulation is built to be argued with, not to sell anything. It will happily show
you the design failing:

- **Singapore** has almost no space-heating demand, so ~90% of the heat is vented no
  matter what you build. Heat reuse only pays where winters are cold.
- **An oversized hall** next to a small town vents most of its heat even with a large
  reservoir. A 150 MW site cannot be absorbed by 3,000 homes.
- **No reservoir** means summer heat is thrown away while the same town still burns gas
  in January.
- **Capital cost is not modelled at all.** Shafts, caverns, aquifer wells and the street
  pipework are where these schemes usually live or die.
- **The headline water number is measured against the worst common practice**, not a
  typical new build. A legacy evaporative hall drinks about 1.9 L/kWh; the US fleet
  already averages 0.36 L/kWh. Against that average the saving is roughly five times
  smaller — and the page says so.

The full list of simplifications is in the "model, its sources, and what it gets wrong"
panel at the foot of the page, alongside every constant the model uses.

## Design notes

- **One file.** `index.html` holds the markup, the styles, the simulation, the canvas
  renderer and the charts. Nothing is fetched.
- **The simulation is a pure function.** `simulate(state)` takes the settings and returns
  every series the dashboard needs. It has no side effects and does not touch the DOM,
  so the physics can be reasoned about on its own.
- **Charts are built from a validated palette.** The three data colours — heat `#eb6834`,
  reservoir `#1baf7a`, water `#2a78d6` — pass the lightness-band, chroma-floor,
  colourblind-separation, normal-vision and contrast checks in both light and dark mode.
  Colour follows the entity, so the reservoir is the same green everywhere it appears.
- **Every chart has a table view**, and no value is reachable only through a tooltip.
- **Light and dark are both designed**, not flipped. Use the switch in the footer, or
  let it follow the OS.
- **Respects `prefers-reduced-motion`** — the particle flows and weather stop.

## Publishing it

`index.html` is a complete document, but a hosted Artifact supplies its own
`<!doctype>`, `<head>` and `<body>`, so it needs the page content without that
wrapper. Rather than keep a second hand-edited copy that would drift, generate it:

```
python3 tools/build-artifact.py
```

That writes `dist/energy-saver.artifact.html` — the same `<title>`, `<style>` and
body, wrapper stripped — and fails loudly if a document wrapper survives. `dist/` is
gitignored; regenerate after editing `index.html`, then republish.

## Layout

```
energy-saver/
  idea.html                  the pitch page, links to the simulation
  index.html                 the simulation
  tools/build-artifact.py    strips the wrapper for hosted publishing
  README.md
```

`idea.html` holds the simulation's published URL in a single `SIM_URL` constant at the
top of its script; all three **Run simulation** buttons read from it.

## Seasons

The scene is driven by the month, not decoration. Winter brings a pale sky, snow on the
ground and roofs, bare trees and falling snow; summer brings a high sun, deep green and
leafy trees; autumn drops orange leaves. The windows carry the actual number — they glow
amber in proportion to the heat the town is drawing that month, so in January they are
warm and in July they are plain blue glass, and the heat particles running up the service
pipes thin out to almost nothing over summer.
