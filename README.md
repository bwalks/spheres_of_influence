# Spheres of Influence Companion App
Companion web app for the [Spheres of Influence](https://littlenukegames.com/) board game. It replaces the progress chart and the turn hand, and shows the whole board as a 3D map colored by who controls each territory.

**[Play the demo](https://bwalks.github.io/spheres_of_influence)** · [Classic 2D version](https://bwalks.github.io/spheres_of_influence/classic/)

## What it does
- **3D map.** All 75 territories are raised hexes. An uncontrolled territory shows its sphere's color. A controlled one takes its faction's color and rises, and territories with more regional production stand taller. Capitals carry a gold marker, and a ring floats over any sphere that one faction controls completely. Labels show each territory's production, oil field and point of interest.
- **Tracks control.** Pick a faction, then tap a territory to claim it. Tap it again with the same faction (or use Clear) to release it. Undo works with the button or Ctrl+Z.
- **Standings.** Factions are ranked by spheres, then capitals, then start location cards. Each card also shows production, oil and territory count.
- **Mobilization.** Shows the order factions place units in, and how many units each one places.
- **Turn deck.** Builds and shuffles the global turn deck each round, then reveals one card at a time. The reveal button locks for 2 seconds after each card so a double click can't skip a turn.
- **Rounds.** Counts down the rounds (6 for 5 to 7 factions, 5 for 8), declares the winner and handles bonus rounds for ties.

### Rules it applies
- **Units placed** = units from regional production (1 + production ÷ 3, counting production up to 49) + 1 for each start location card held + 1 for each sphere controlled. Round 1 has no placement.
- **Turn cards** = 2 + 1 for each oil field controlled (at most 7 oil fields count). In round 1 every faction contributes only 2.
- **Placement order** follows regional production, with ties broken by spheres, then capitals, then oil.
- **Start location cards** count for whichever faction currently controls that card's capital.
- Units from discarding special cards are not tracked. Add those by hand.

## How to use
1. Open the [demo](https://bwalks.github.io/spheres_of_influence). The new-game screen opens when there is no saved game. Later, use **Game → Start a new game**.
2. Pick the factions at the table, enter player names if you like, and pick each faction's start location (or deal them randomly). The number of rounds is filled in from the rules.
3. In each round, check the mobilization order, then choose **Shuffle turn deck** and reveal turns one at a time (Space or → also reveals the next turn).
4. When control of a territory changes, pick that faction's chip above the map and tap the territory. Revealing a turn also selects that faction's chip automatically.
5. Drag to orbit the map, scroll or pinch to zoom, and use **Top view** for a flat look. Tap a sphere in the side panel to fly to it.

### Saving and sharing
- The game saves automatically in your browser's local storage. Nothing is sent to a server.
- To move a game to another device, use **Game → Copy game code**, then paste the code into **Load a game code** on the other device.
- `index.html` is a single file, so it also works offline once downloaded. It loads Three.js and fonts from public CDNs.

## Rebuilding the map
The map data is generated from `board.jpg` by the scripts in `tools/map-builder/` (needs Python 3 with Pillow and NumPy):

```bash
cd tools/map-builder
python3 seg.py 5     # segment board.jpg into a hex grid -> grid.json (+ preview.png)
python3 make.py      # inject grid.json into template.html -> ../../index.html
```

- `terr.py` lists every territory with its sphere, label position on the board image, production, oil, point of interest and capital.
- `template.html` holds the app's markup, styles and code.

To change the app, edit `template.html` and run `make.py`. If you change `terr.py`, run `seg.py` again first.

## Classic version
The original 2D image-map tracker lives in [`classic/`](classic/) and is still available at [/classic/](https://bwalks.github.io/spheres_of_influence/classic/).
