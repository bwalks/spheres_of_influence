The companion app is now a 3D map tracker. **[Play it here](https://bwalks.github.io/spheres_of_influence)**.

### New
- **3D world map:** all 75 territories are raised hexes. Each one takes the controlling faction's color, and taller means more regional production. Capitals have markers, and a ring appears over any sphere one faction fully controls.
- **Tap to claim:** pick a faction and tap territories. Undo works with the button or Ctrl+Z.
- **Standings:** factions are ranked by spheres, then capitals, then start location cards.
- **Mobilization order:** shows the order factions place units in and how many each places. Units count production, start cards and spheres.
- **Turn deck:** turn cards are 2 + oil fields (only 2 in round 1). The deck is shuffled each round and turns are revealed one at a time. The reveal button locks for 2 seconds to prevent double clicks.
- **Rounds and winner:** rounds follow the rules (6 for 5 to 7 factions, 5 for 8), with bonus rounds for ties.
- **Saving:** games save in your browser. A copyable game code moves a game to another device, and the page can be installed as an app from the Claude desktop app.

### Other changes
- The original 2D tracker is still available at [/classic/](https://bwalks.github.io/spheres_of_influence/classic/).
- The map is generated from `board.jpg` by the scripts in `tools/map-builder/`.

The attached `spheres-of-influence-tracker.html` is the whole app in one file. Download it and open it in a browser to play offline. It still needs internet access to load Three.js and fonts from public CDNs.
