# Bayou 1815 • Les Ailes de l’Acadie

A playable historical exploration prototype, version 0.3.0. You play Étienne Beausoleil, an imagined Acadian boatman who can take the form of a great blue heron.

## New in 0.3.0 · Étienne and the wetlands

Start on the bayou and drag the view around Étienne to see the hand grips and the carved pirogue. Press F and climb above the cypress canopy for a close view of the heron’s flight feathers. At Lake Borgne, use the flagship camera to inspect the rigging and deck fittings. This pass also adds clothing, equipment and surface detail across the settlements and battlefield.

## Unreal Engine 5.9 · v0.6.0

The [Unreal project guide](Unreal/README.md) covers five native levels. Press **7** for Lake Borgne and **P** to start. Use the arrows to pause at an event, **C** to cycle views and **L** for ship IDs. Press **B** then **E** to board the flagship or **Q** to visit all five gunboat decks in turn. The lake scene includes articulated rowing crews, new watch positions, weathered decks and moving gun carriages. Press 6 to carry a dispatch from Grande Terre to New Orleans, or 2 for the Battle of New Orleans. Press 3 or 4 for aerial views and 1 for Barataria. The repository contains the native source and generators. The local Unreal archive holds the five maps, 83 imported meshes, sounds and eight editable Blender files. Browser v0.3.0 remains independently playable.

## Lake Borgne in the browser

Open **Atlas → Watch Lake Borgne**. Look for the two gunboats ahead of the American line. Use the event menu to pause at a reported time, then press **Play** to continue. Choose **View · Flagship** for a clear look at No. 156. The view button cycles through the flagship, the British approach, No. 23, and the whole line without resetting the clock. Use **V** to switch between first and third person. Red ID tags mark captured vessels. **Hide IDs** removes the overlays.

The two-minute replay covers about 10:30 a.m. to 12:40 p.m. on December 14, 1814. [History and sources](HISTORY.md) explains which times come from an eyewitness and which movements were staged for the game. The replay is separate from the guided campaign.

## Start playing

The downloadable ZIP includes the ready-to-play build. From a Git checkout, run `npm ci` and `npm run build` first using Node.js 22 or later.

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

**Save position** writes a single checkpoint in local browser storage, including your boat, camera, ship label preference and replay time. **Load position** restores it. The guided route also remembers its last chapter separately. Browser privacy settings, a different URL, renaming the file or clearing site data can make a checkpoint unavailable. No accounts or cloud saves.

## Editing

- The local ZIP includes five editable Blender scenes for Étienne, the pirogue and paddle, the animated heron, the winter cypress and the gunboat. The Git repository includes the six runtime GLBs. The paddle grip solver is in character.js. Additional geometry and surface shading live in models.js and surfaces.js. The world and travel systems are in game.js, with the naval replay in lake.js.
- Étienne’s head and neck use the MakeHuman hm08 base mesh, released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/) in September 2020 by Data Collection AB, Joel Palmius and Jonas Hauquier. To regenerate the character, set MPFB_DATA to the MPFB data directory containing 3dobjs/base.obj and run Blender with etienne.py. To repeat the boat and heron upgrade, set BAYOU_BASE to the original v0.2 assets directory and run details.py. Use the original files to avoid duplicating fittings. These scripts replace their corresponding files in assets.
- To rebuild the gunboat, run `blender -b --factory-startup --python-exit-code 1 -P gunboat.py` from this folder using Blender 5.3.1. Save any manual edits elsewhere first. The script replaces Gunboat.blend and Gunboat.glb. Keep the PivotGun object name and pivot intact for the replay.
- Use Node.js 22 or newer, run `npm ci`, then `npm run build` to rebuild index.html from shell.html and game.js. The included build is ready to run. Three.js is distributed under the accompanying MIT license.
- Blender 5.3.1 can regenerate the cypress with `blender -b -P cypress.py`. This replaces both cypress files. Preserve edits first.
- Playwright tests use Python. Install playwright and its Chromium browser or set CHROME to your local Chromium executable. Run `python checks.py`, `python touch.py`, `python lake-test.py` and `python route-test.py` from this directory. The last test builds a temporary instrumented copy for deterministic movement. It steers the character through the route using the game's movement and collision loop. It does not evaluate human handling or historical fidelity.
- To serve publicly, the only file required is index.html. No public deployment was made.

## Scope

This is an exploration game and an observer’s reconstruction. You can move during combat and replay the events. You cannot command formations, fire weapons, or change the outcome. The two-minute timelines condense events. Troops represent units, with scripted movement, shared equipment and simplified uniforms. The Lake Borgne replay uses scripted approaches and boarding parties. Boats can overlap in the crush. Oars, smoke, crew size and vessel damage are simplified. Buildings are exterior models. The scenes use a stylized terrain, simplified collision, simulated ripples and a rocking boat. There is no hydrodynamic solver, swimming, full wildlife simulation, surveyed map, or continuous historical campaign. Lake Borgne has daylight. The other scenes share dawn lighting, and vegetation remains largely winter across the dates. The December and September scenes are local vignettes. Change dates through the atlas before exploring other regions.

See HISTORY.md for historical sourcing and limitations.
