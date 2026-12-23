# Bayou 1815 · Lake Borgne

Version 0.6.0 for Unreal Engine 5.9. Play as Étienne Beausoleil, a fictional Cajun boatman who can turn into a great blue heron.

## Start playing

On this Mac, double-click Play.command inside the compiled working project to open Lake Borgne. The replay opens paused so you can choose your view. For editing, open Bayou1815.uproject in Unreal, press Play and click the viewport. The editor starts in Barataria. Press **7** for Lake Borgne. The portable project ZIP has the C++ source and imported assets. Rebuild its editor module with Unreal and Xcode before launching the extracted copy.

**Explore Lake Borgne.** Press **P** to start the two-minute replay. The left and right arrows pause on events. From the opening, tap the right arrow twice for the first boarding attempt. Press **C** to see the attack from the British approach and again to look down the line. **L** identifies ships in view. **J** opens the field notes. Press **7** then tap **C** four times to look forward from above the stern of No. 156. Use **V** to look through the heron’s eyes and **H** for a clean picture.

**Visit all five gunboats.** Press **Q** to stand on the flagship and look along its deck in first person. Press **Q** again to visit Nos. 163, 162, 5 and 23 in succession. The replay clock stays where you left it. Turn around to see the watch, or press **V** to see Étienne. For a closer view of a rowing stroke fly near an approaching launch, press **P**, then orbit with the mouse.

**Go aboard in the pirogue.** Press **7** for the flagship view and **B** for the pirogue beside No. 156. Press **E** to step onto the deck, then **V** for a first-person view. You can paddle to the other US gunboats and board near their sides. Fly over a deck and press **F** to land. **B** always returns you to your pirogue. **G** goes directly to Chalmette. Changing maps resets the naval scene.

**Take the dispatch.** Press **6** to reach Grande Terre. Walk straight down the pier toward the landing party. Read the field notes with **J** and press **G** within five metres of the marker. In New Orleans, walk between the market stalls and cross the Place d'Armes toward the cathedral. Press **G** there to advance to January 8. A gold square and distance readout guide you. This short story uses separate scenes and time jumps. You may also visit any location directly.

**Watch the battle.** Press **2** to stand between the batteries on Line Jackson. Try **P** to pause during the assault around 0:47, then **3** to fly above the British approach. Look across the river with **4** around 1:35. The three viewpoints share one clock. You can move while paused. Leaving the battlefield resets its replay. Use **B** for the pirogue and **E** beside either bank.

| Key | Action |
|---|---|
| 1 | Barataria at dawn |
| 2 / 3 / 4 | Line Jackson, British approach, west bank |
| 5 / 6 | New Orleans, Grande Terre |
| 7 | Lake Borgne or reset your view beside the flagship |
| Q | Visit the next gunboat deck in first person |
| C / L | Cycle five lake viewpoints, toggle ship numbers |
| W / S, A / D | Move forward or back, turn |
| Mouse / wheel | Look around, zoom |
| R / V / H | Recenter, switch perspective, hide or show controls |
| E / B | Go ashore or reboard nearby, return to the pirogue |
| F | Take flight or land on clear ground. Over open water you return to the boat |
| Space / Left Shift | Rise or descend in flight. Shift also runs on foot |
| G / J | Continue on foot near a story marker, toggle field notes |
| P / T / Left or Right arrow | Pause or resume, restart, seek by chapter on the lake or by ten seconds at Chalmette |

## Historical interpretation

The preserved landscape, the 1815 street grid and period descriptions informed the composition. The playable distances, number of people, routes, buildings and shot timing are artistic choices.

- The Lake Borgne timeline follows [Jones’s report in Latour’s appendices](https://louisiana-anthology.org/texts/latour/latour--appendices.html) and [the 1815 reprint](https://msa.maryland.gov/megafile/msa/speccol/sc4800/sc4872/001287/pdf/m1287-1013.pdf#page=1). The five chapter marks run from the advance at 10:30 a.m. through the exchange of fire at 10:50, the first attack on No. 156 at about 11:49, its capture around 12:10 p.m. and the surrender of No. 23 at 12:40. See the [NPS riverfront study](https://irma.nps.gov/DataStore/FileSource/Get/2194944?filename=SearchLostRiverfront-Historical%26ArcheologicalInvestigations.pdf#page=73) for context. The scene represents 42 armed launches and five US gunboats. The smaller gigs are omitted. Relative ship positions, intervening captures, uniforms, approach lanes, numbers aboard and movements are illustrative.
- The [National Park Service account of Jean Lafitte](https://www.nps.gov/people/jeanlafitte.htm) describes the British approach and the Baratarians' activities, including the slave trade. The camp layout and the boatman's errand are invented. The boats use shared models.
- The New Orleans scene uses the [1815 survey](https://www.loc.gov/resource/g4014n.ct000684/), the [history of St. Louis Cathedral](https://64parishes.org/entry/st-louis-cathedral-2) and the [Cabildo history](https://64parishes.org/entry/the-cabildo). The church has two bell-shaped tower roofs. The design omits the later central tower and the Cabildo's later mansard.
- The [NPS Chalmette handbook](https://irma.nps.gov/DataStore/FileSource/Get/2194937?filename=ChalmetteHistoricHandbook29.pdf) and [riverfront history](https://www.nps.gov/parkhistory/online_books/jela/lost_riverfront/Part_1.pdf) informed the canal, defensive line and harvested fields. The [fifteen-stripe flag](https://www.nps.gov/articles/000/lewis-and-clark-s-american-flag.htm) serves as an orientation aid. The two-minute observer replay condenses the January 8 assault and later west bank action. The 628 figures stand for larger formations. Uniforms and batteries are illustrative.

The game uses handmade meshes, painted vertex colors, simulated ripples, a shader wake, smoke and synthesized sound effects. The building interiors, civilian routines and individual casualties are outside this version. Troops have simplified animation. Trees, crowds and some objects can intersect the camera, boat or character. The heron cycles through eight wing poses. There is no persistent checkpoint in this Unreal build. The naval battle is a scripted observer replay. You can explore it freely but cannot change its outcome. Moving launches can pass through the player. Only the five anchored vessels have walkable decks. Four face and clothing variants represent a larger American crew. The watch turns toward the fighting and reacts to shots. Rowers use two-segment arm animation to follow the oar handles. Body types, facial expressions and boarding motions are simplified. The local ship tour and sight lines are interpretive. Props and loose rigging may intersect other geometry. The companion browser version includes the longer story, checkpoint and atlas.

The guide, soldier and sailor heads derive from the MakeHuman hm08 mesh, released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/) by Data Collection AB, Joel Palmius and Jonas Hauquier in September 2020.

## Source and reproducibility

The Git repository contains the Unreal code and authoring tools. The local project archive includes the generated Unreal Content and eight Blender files. The scene libraries show one mesh at a time. Use the Outliner to switch the visible mesh. The level layouts are in Unreal.

1. For routine editing open the supplied project. For regeneration, set BAYOU_FBX to an empty scratch folder. Set BAYOU_ASSETS to the folder with Bayou1815.blend, Cypress.blend, Gunboat.blend, Heron.blend and Etienne.blend. In Blender 5.3 run Tools/export.py, landscape.py, chalmette.py, ports.py and lake.py using background mode and --python-exit-code 1. The lake script loads crew.py and fittings.py automatically. The last three scripts also write Chalmette.blend, Ports.blend and LakeBorgne.blend beside the scratch folder. Back up edits before regenerating.
2. Build Bayou1815Editor for Mac Development. Run UnrealEditor-Cmd with the absolute .uproject path, -unattended -nullrhi -run=pythonscript and -script= followed by the absolute path to the relevant script. Keep BAYOU_FBX set. Run Tools/import_models.py, create_level.py, create_battle.py, sound.py, create_ports.py and create_lake.py in order. For reimports set BAYOU_REFRESH to a comma-separated list of mesh names. The map scripts replace generated actors prefixed B1815_ and generated materials. Each level has its own C++ walking surface. Keep these in sync with the Blender profiles.
3. Run UnrealEditor-Cmd with the same project, -game -windowed -ResX=1600 -ResY=900 -RenderOffscreen -unattended -NoSound and one flag at a time from -BayouAudit, -PortsAudit, -ChalmetteAudit and -LakeAudit. These development checks save screenshots in Saved, write BAYOU_CHECK lines to the log and exit. The checks exercise controls and scene transitions. LakeAudit also checks each deck landing and logs maximum wrist displacement from the intended grip in centimetres. Review sound separately in game.
