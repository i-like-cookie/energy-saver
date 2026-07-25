# Energy Saver

An interactive simulation of a data centre built **underground**, that sends its
waste heat to the town above and banks the summer surplus in a **seasonal thermal
reservoir**.

Open `index.html` in a browser. No build step, no dependencies, no network access —
it is one self-contained file.

---

## What it simulates

You configure a site and run a year, month by month:

| Control | What it changes |
|---|---|
| **IT load** | The servers' own electricity draw, 2–150 MW. Everything else scales from it. |
| **Siting** — surface / underground | Stable ~10 °C rock lets the site free-cool for most of the year, so PUE drops. |
| **Cooling** — evaporative / closed loop | Evaporative towers are cheap but boil water away and return heat too cold to reuse. A sealed liquid loop consumes almost no water and returns water hot enough to be worth lifting. |
| **Export heat to the town** | Whether a district heating network exists at all. |
| **Thermal reservoir** | A water-filled pit or aquifer, 0–1,000,000 m³, that moves heat from summer into winter. |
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

charged    = min(surplus, roomInStore)                   # bank what the town cannot take
dumped     = surplus − charged                           # vented; the waste this design exists to stop
fromStore  = min(deficit, storeCharge)                   # draw it back in winter
storeCharge×= (1 − standingLoss)                         # the store leaks while it waits
unmet      = deficit − fromStore                         # still burning gas
```

Store capacity is `volume × 1.16 kWh/m³·K × ΔT`, the standard heat-capacity-of-water
relation.

Standing loss is **the only store loss modelled**, and it scales with size:
`15% × (V/3,000)^(−1/3)` per month, fitted to measured pit stores. A 3,000 m³ store
leaks 15% a month; a 300,000 m³ store leaks 3.2%. Measured "efficiency" figures for real
stores (Dronninglund 90%, Marstal 66%) are *defined* as `1 − losses/charged`, so applying
a separate round-trip factor on top would double-count the same loss.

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
  index.html                 the whole thing
  tools/build-artifact.py    strips the wrapper for hosted publishing
  README.md
```
