# The Healing Garden: Neighbourhood Park, Ajman

A community park where nature becomes art and art becomes a way to connect with yourself and with other people.
Site: 25.420189, 55.534366 (Ajman). Final project: Neighbourhood Park Design in Ajman / Ajman Agriculture Competition 2026.

## Deliverables in this repository

| File | Use |
|---|---|
| `output/Healing_Garden_Landscape_Plan.pdf` / `.png` | Rendered landscape master plan with key, materials, and tree schedule (vector PDF for the A0 poster) |
| `output/Healing_Garden_Zoning.png` | Zoning bubble diagram + site analysis (noise, shamal wind, sun, entrances) |
| `output/Healing_Garden_3D_View.png` | 3D massing preview |
| `Healing_Garden_Revit2026.dyn` | Dynamo graph that builds the same park in Revit 2026 for your 3D views |
| `park_geometry.py` | Single source of the layout (all drawings and the Revit model come from it) |

Regenerate: `python tools/build_park_graph.py`, `python tools/park_plan.py` (needs matplotlib + numpy), and run the tests with `python -m unittest discover -s tests -v`.

## Site reading (site analysis, 2 marks)

- **Plot:** a rounded rectangle about **250 × 140 m (~3.5 ha)**. The size is estimated from map data and your CAD site plan, so **check it against the official affection plan** and enter the real size into the Dynamo graph's Length/Width inputs.
- **Orientation:** the long axis runs WNW–ESE. It is turned about 20.7° clockwise from east, so the north arrow on the plan is tilted.
- **North edge:** Sheikh Mohammed bin Rashid Al Maktoum Road with a frontage road, which brings **traffic noise and dust**.
- **South edge:** a local road and the **residential neighbourhood**, which is where most people will walk in from.
- **West:** a roundabout at the south-west corner that gives car and drop-off access. **East:** a local road.
- **Climate:** very hot summers. The NW *shamal* wind brings dust. Low south and west sun means shade is the top priority. The ground is sandy, so use water-wise planting with TSE drip irrigation.

## Review of your layout

The colour-coded zoning image was not among the attachments. The two CAD screenshots are identical and have no colours. I therefore placed the four zones (red/quiet, blue/activities, pink/family, yellow/kids) where the site supports them best. If your coloured version is different, send it and I'll adjust `park_geometry.py`.

**What works in your concept:**
- An organic, curvy layout inside a rectilinear plot reads strongly. It matches your references and the "nature as art" theme.
- The perimeter loop (greenery, track, service road) keeps fitness traffic out of the calm interior.
- The courts at the west end sit close to the roundabout and car access, away from the quiet side.

**What I changed or recommend:**
1. **Combine the cycling track and the golf-cart service road** into one 3.5 m lane. Carts run off-peak at walking speed. Three separate loops (run, cycle, service) would take ~18 m off each side of a 140 m-deep plot and leave little interior. The running track (2.5 m rubber) stays separate behind a 1.5 m planted strip.
2. **Put the quiet zone at the east end**, the farthest point from the courts and play area. Planted earth berms and dense Ghaf/Athel screen it from the main road on the north side.
3. **Kids play sits next to the family zone and the main south entrance**, away from the main road. Parents can watch from the Heart, the lawn and the pergolas. Paths go around the play area, never through it.
4. **Replace the many loose CAD paths with two spines plus small loops.** This is your yin-yang idea:
   - **Yang (white limestone) spine** = energy. It runs from the south gate to the Heart, then on to the kids play area, the activities zone and the west gate.
   - **Yin (black basalt) spine** = calm. It runs from the north gate to the Heart, then on to the quiet garden and the east gate.
   - The spines meet at **The Healing Heart**, a 30 m yin-yang paved art plaza in the family zone, where active and calm life balance.
5. **Four entrances**, each with an Ajman Parks identity totem and a date palm pair. Gate plazas cross the track and lane as raised, paved crossings so runners and cyclists slow down.
6. **Shade everywhere people stop:** sails over play, majlis pergolas, shaded meditation pods, and tree canopy along the spines.

## Programme (see the key on the plan)

1–4 Entrances · 5 The Healing Heart (yin-yang plaza with a twisted sculpture on the light "eye") · 6 Community art amphitheatre (grass/stone steps facing the Heart) · 7 Family picnic lawn · 8 Shaded majlis pergolas · 9 Children's play garden (EPDM, shade sails, play domes, climbing tower) · 10 Two multi-use courts (28 × 15 m, long axis close to N–S) · 11 Outdoor fitness pod · 12 Expression art wall (community mural; also screens the road) · 13 Scent garden room · 14 Touch & sound garden room · 15 Reflection pool + meditation pods · 16 Sculpture walk · 17 Noise-screen planted berms · 18 Prayer room, WC, kiosk, guard · 19 Running track ≈ 640 m loop · 20 Cycling + service-cart lane · 21 Native tree buffer.

Rough area take-off: plot ≈ 34,700 m². About 35–40% is hard surface (paths, plazas, courts, track, lane, buildings). About 60–65% is soft (buffer planting, mounds, lawn, mulched tree areas).

## Softscape: UAE-adapted planting

**Trees and palms (on the plan, 103 total)**

| Species | Botanical | Where / why |
|---|---|---|
| Ghaf | *Prosopis cineraria* | UAE national tree; perimeter, quiet grove, family shade |
| Sidr | *Ziziphus spina-christi* | Native shade tree; perimeter and activities edge (thorny, so kept away from play) |
| Samr | *Vachellia tortilis* | Native umbrella acacia; perimeter and quiet zone (thorny, so kept away from play) |
| Athel | *Tamarix aphylla* | Native windbreak and noise screen on the road side |
| Neem | *Azadirachta indica* | Fast, dense, thornless shade for play and family areas |
| Date palm | *Phoenix dactylifera* | Heritage palm at gateways, around the Heart and along the main avenue |

**Shrubs and groundcovers (planted mounds and beds):** Arak / miswak (*Salvadora persica*), Markh (*Leptadenia pyrotechnica*), Awsaj (*Lycium shawii*), Ghada (*Haloxylon persicum*), Texas sage (*Leucophyllum frutescens*), Bougainvillea, Lantana, sea purslane (*Sesuvium portulacastrum*), and native grasses such as Thumam (*Panicum turgidum*).

**Sensory garden rooms:**
- **Scent room:** Arabian jasmine (*Jasminum sambac*), Taif rose, lemongrass, rosemary, basil, mint.
- **Touch & sound room:** Aloe, soft grasses, smooth stones and a water rill, plus wind chimes and rustling Athel.

**Lawn:** only where people sit (picnic lawn, amphitheatre). Use seashore paspalum (*Paspalum vaginatum*), which tolerates salt and TSE water.

**Avoid:**
- Conocarpus. Several UAE municipalities have restricted new planting because its roots damage utilities.
- Toxic plants such as Oleander (*Nerium*) and *Calotropis* near children.
- Invasive fountain grass (*Pennisetum setaceum*).

## Hardscape materials

- **Yin paths:** black basalt / dark granite.
- **Yang paths:** white limestone / light granite. Use a honed or textured finish against glare and slipping.
- **Plazas:** permeable sand-tone concrete pavers.
- **Running track:** EPDM rubber.
- **Cycle + cart lane:** coloured asphalt.
- **Play:** poured EPDM safety surface.
- **Mulch and gravel:** desert gravel and organic mulch under trees.
- **Structures:** recycled-plastic or thermally treated timber seating; GRC or bronze sculptures; tensile shade sails; GRC art walls with community murals.

## Sustainability and SDGs

- **SDG 3, Good health:** walking, running and cycling loops, fitness, and quiet spaces for mental wellbeing.
- **SDG 6, Clean water:** native low-water planting, TSE drip irrigation with soil-moisture sensors, mulch, small lawns, and a recirculating pool.
- **SDG 11, Sustainable communities:** inclusive, walkable neighbourhood park with community art and accessible entrances and routes.
- **SDG 13, Climate action:** tree canopy and shade structures against urban heat, permeable paving, and solar-powered LED lighting.
- **SDG 15, Life on land:** native species (Ghaf, Sidr, Samr, Arak) for local biodiversity and birds.

## Ajman alignment

- The gateways use the **Ajman Parks unified visual identity** (totem and logo) launched by the Municipality and Planning Department.
- The plant palette follows native and adapted UAE species.
- Ajman's own park standards (setbacks, parking ratios, lighting, accessibility) are not in this repository. Check each one against the brief your tutor gave you.

## Revit 2026 (for the 3D views)

1. Open a project in Revit 2026, then choose **Manage → Dynamo** and open `Healing_Garden_Revit2026.dyn`.
2. Set the plot Length and Width, then click **Run**. The graph creates 24 Generic Model elements, one per material (paths, plazas, courts, water, trees and so on), named `HealingGarden - …`.
3. Re-run with the same Model key to update the elements.
4. Local +X bears 110.7°. Rotate the model to true north if your site plan needs it.

**Note:** the graph has only been checked offline with stand-in Revit APIs. It has not been run in Revit itself.

## Suggested A0 portrait poster layout

- **Top:** title + concept text + site analysis / zoning diagram (Site analysis).
- **Middle, ~45% of the poster:** landscape plan PDF (Landscape plan).
- **Below the plan:** 3–4 Revit views: the Heart, quiet garden, play garden and entrance (3D views).
- **Bottom left:** plant palette photos + materials board (Hardscape and softscape).
- **Bottom right:** SDG icons and sustainability strategies (Sustainability and SDGs).
