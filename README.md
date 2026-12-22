# Bayou 1815 • Les Ailes de l’Acadie

A playable historical exploration prototype, version 0.1.0. You play Étienne Beausoleil, an imagined Acadian boatman who can take the form of a great blue heron.

## Start playing

Open **index.html** in a desktop browser with WebGL 2 and hardware acceleration. All models and code are embedded. The build works without a network connection. Online historical references in the journal are optional. If your device only previews downloaded HTML, serve the folder as static files. For local use on a computer, run `python3 -m http.server 8080 --bind 127.0.0.1` in this directory and visit http://127.0.0.1:8080/.

Choose **Atlas → Start The Dispatch → Witness the British offer → Carry word upriver**. Walk toward the cathedral. Each encounter opens a brief historical note with a button to proceed. At the plantation, use Land within the marked area. The letters, errands, and bird transformation belong to the fiction.

You can also use the atlas to visit all ten starting points independently. Choose **British approach** to see the entire east bank from above. Pause the timeline, move the slider, and fly around the formations. Free travel to a battle entry restarts its replay. The world keeps moving while you travel. The atlas and journal pause the scene.

| Action | Desktop | Touch |
|---|---|---|
| Move and steer | W/S, A/D | Left stick |
| Look around | Drag | Swipe on the scene |
| Change zoom | Wheel | Use View to switch perspective |
| Beach or reboard | E close to shore or boat | Step out or Board |
| Fly or land | F | Fly or Land |
| Ascend or descend | Space or Shift | Hold Rise or Dive |
| Run | Shift while walking | Full stick for normal walk |
| First or third person | V | View |
| Return to pirogue | B | Atlas → Return to boat |
| Read about location | J | Journal |
| Travel, save or load | M | Atlas |

Land over exposed ground, clear of trees and buildings. Landing moves you to the ground immediately. Keep the pirogue near a bank for a short walk back. The atlas lets you recover the boat even from far inland.

**Save position** writes a single checkpoint in local browser storage, including your boat and replay time. **Load position** restores it. The guided route also remembers its last chapter separately. Browser privacy settings, a different URL, renaming the file or clearing site data can make a checkpoint unavailable. No accounts or cloud saves.

## Editing

- Open the three Blender projects in the assets directory to edit the boat and paddle, the animated heron or the winter cypress. The exports used in the game are the four GLB files. The character, architecture, other vegetation and formations are created in game.js.
- Use Node.js 22 or newer, run `npm ci`, then `npm run build` to rebuild index.html from shell.html and game.js. The included build is ready to run. Three.js is distributed under the accompanying MIT license.
- Blender 4.3.2 can regenerate the cypress with `blender -b -P cypress.py`. This replaces both cypress files. Preserve edits first.
- Playwright tests use Python. Install playwright and its Chromium browser or set CHROME to your local Chromium executable. Run `python checks.py`, `python touch.py` and `python route-test.py` from this directory. The last test builds a temporary instrumented copy for deterministic movement. It steers the character through the route using the game's movement and collision loop. It does not evaluate human handling or historical fidelity.
- To serve publicly, the only file required is index.html. No public deployment was made.

## Scope

This is an exploration game and an observer’s reconstruction. You can move during combat and replay the events. You cannot command formations, fire weapons, or change the outcome. The two-minute timelines condense events. Troops represent units, with scripted movement, shared equipment and simplified uniforms. The Lake Borgne replay depicts the approach with a text outcome. Buildings are exterior models. The scenes use a stylized terrain, simplified collision, simulated ripples and a rocking boat. There is no hydrodynamic solver, swimming, full wildlife simulation, surveyed map, or continuous historical campaign. The same dawn lighting and largely winter vegetation appear across the dates. The December and September scenes are local vignettes. Change dates through the atlas before exploring other regions.

See HISTORY.md for historical sourcing and limitations.
