# Bayou 1815 · Les Ailes de l’Acadie

Version 0.7.0 for Unreal Engine 5.9. Play as Étienne Beausoleil, a fictional Cajun boatman who can turn into a great blue heron.

## Start on Mac

1. Open the Bayou1815-v07-UE folder. If you are using the project ZIP, extract the entire folder in Finder first. Close older Bayou game windows. Keep Content, Source and Config beside the launcher.
2. Double-click **Play.command**. Leave Terminal open. The launcher builds missing or outdated code with Unreal Engine 5.9 and Xcode. On first launch, allow several minutes for compilation. Blender is only needed to edit artwork.
3. Click inside the game. **I** opens or closes the route guide. **H** restores hidden controls. For editing, open Bayou1815.uproject, press Play and click the viewport.
4. To exit, press **Esc**. The route has no persistent save. Number keys let you revisit stops. Changing maps resets the battle you leave.

The complete project includes an illustrated PDF beside Play.command. If the game fails to start, check the Terminal output for build errors and Saved/Play.log for launch errors. The launcher expects /Users/Shared/Epic Games/UE_5.9. If your engine is elsewhere, set BAYOU_UE_ROOT to the directory containing Engine. A repository checkout alone lacks the binary Content folder.

## Play through the dispatch

1. **Barataria** · Paddle with W and steer with A and D. Try E near the shore, F to fly and B to return to the pirogue. Press **G** to take the dispatch.
2. **Grande Terre** · Walk straight down the pier to the landing party. When the gold marker is less than five metres away, press **G** on foot.
3. **New Orleans** · Walk between the market stalls and across the Place d’Armes toward the cathedral. Press **G** on foot within five metres of the marker. J opens the field notes.
4. **Lake Borgne** · Press **P** to start the two-minute replay. Tap the right arrow twice from the opening to pause at the first boarding attempt. Press P again to resume. C cycles views, Q visits all five US decks and L identifies ships. To board from the water, press 7, then B and E beside the flagship. After No. 23 surrenders, press **G** to move on. You can also advance early.
5. **Chalmette** · The assault begins automatically. Try P to pause around 0:47 and 3 to fly over the British approach. Resume with P and use 4 for the west bank around 1:35. Views 2, 3 and 4 share one two-minute clock. When “East bank holds” appears, press **G** to return to Barataria.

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
| G / J | Advance the dispatch, toggle field notes |
| I / Esc | Toggle route guide without pausing, exit play |
| P / T / Left or Right arrow | Pause or resume, restart, seek by chapter on the lake or by ten seconds at Chalmette |

## Historical interpretation

The preserved landscape, the 1815 street grid and period descriptions informed the composition. The playable distances, number of people, routes, buildings and shot timing are artistic choices.

- The Lake Borgne timeline follows [Jones’s report in Latour’s appendices](https://louisiana-anthology.org/texts/latour/latour--appendices.html) and [the 1815 reprint](https://msa.maryland.gov/megafile/msa/speccol/sc4800/sc4872/001287/pdf/m1287-1013.pdf#page=1). The five chapter marks run from the advance at 10:30 a.m. through the exchange of fire at 10:50, the first attack on No. 156 at about 11:49, its capture around 12:10 p.m. and the surrender of No. 23 at 12:40. See the [NPS riverfront study](https://irma.nps.gov/DataStore/FileSource/Get/2194944?filename=SearchLostRiverfront-Historical%26ArcheologicalInvestigations.pdf#page=73) for context. The scene represents 42 armed launches and five US gunboats. The smaller gigs are omitted. Relative ship positions, intervening captures, uniforms, approach lanes, numbers aboard and movements are illustrative.
- The [National Park Service account of Jean Lafitte](https://www.nps.gov/people/jeanlafitte.htm) describes the British approach and the Baratarians' activities, including the slave trade. The camp layout and the boatman's errand are invented. The boats use shared models.
- The New Orleans scene uses the [1815 survey](https://www.loc.gov/resource/g4014n.ct000684/), the [history of St. Louis Cathedral](https://64parishes.org/entry/st-louis-cathedral-2) and the [Cabildo history](https://64parishes.org/entry/the-cabildo). The church has two bell-shaped tower roofs. The design omits the later central tower and the Cabildo's later mansard.
- The [NPS Chalmette handbook](https://irma.nps.gov/DataStore/FileSource/Get/2194937?filename=ChalmetteHistoricHandbook29.pdf) and [riverfront history](https://www.nps.gov/parkhistory/online_books/jela/lost_riverfront/Part_1.pdf) informed the canal, defensive line and harvested fields. The [fifteen-stripe flag](https://www.nps.gov/articles/000/lewis-and-clark-s-american-flag.htm) serves as an orientation aid. The two-minute observer replay condenses the January 8 assault and later west bank action. The 628 figures stand for larger formations. Uniforms and batteries are illustrative.

The game uses handmade meshes, painted vertex colors, simulated ripples, a shader wake, smoke and synthesized sound effects. The building interiors, civilian routines and individual casualties are outside this version. Troops have simplified animation. Trees, crowds and some objects can intersect the camera, boat or character. The heron cycles through 24 wing poses and banks through turns. There is no persistent checkpoint in this Unreal build. The naval battle is a scripted observer replay. You can explore it freely but cannot change its outcome. Moving launches can pass through the player. Only the five anchored vessels have walkable decks. Four face and clothing variants represent a larger American crew. The watch turns toward the fighting and reacts to shots. Rowers use two-segment arm animation to follow the oar handles. Body types, facial expressions and boarding motions are simplified. The local ship tour and sight lines are interpretive. Props and loose rigging may intersect other geometry. The companion browser version includes the longer story, checkpoint and atlas.

The guide, resident, soldier and sailor heads derive from the MakeHuman hm08 mesh, released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/) by Data Collection AB, Joel Palmius and Jonas Hauquier in September 2020.

## Artwork and materials

The [model inventory](Model%20inventory.csv) lists 99 Unreal meshes including separate body parts and 24 heron poses. It records triangle counts, dimensions, UV data, surface profiles and scan credits. The project uses 19 material profiles with 29 texture maps from ten [Poly Haven CC0 sources](https://polyhaven.com/license). The original 1K JPEG files are in Art/Scans. Vertex colors provide the leather and skin tones. Scan detail is blended according to the selected profile. Groups such as ships and buildings combine several materials in one mesh, so the surface treatment is approximate.

## Source and reproducibility

The Git repository contains the Unreal code and authoring tools. The local project archive includes the generated Unreal Content and eight Blender files. The scene libraries show one mesh at a time. Use the Outliner to switch the visible mesh. The level layouts are in Unreal.

1. For routine editing open the supplied project. For regeneration, set BAYOU_FBX to an empty scratch folder. Set BAYOU_ASSETS to the folder with Bayou1815.blend, Cypress.blend, Gunboat.blend, Heron.blend and Etienne.blend. In Blender 5.3 run Tools/export.py, landscape.py, chalmette.py, ports.py and lake.py using background mode and --python-exit-code 1. The lake script loads crew.py and fittings.py automatically. The last three scripts also write Chalmette.blend, Ports.blend and LakeBorgne.blend beside the scratch folder. Back up edits before regenerating. Run python3 Tools/inventory.py with BAYOU_FBX still set to update the model inventory.
2. Build Bayou1815Editor for Mac Development. Run UnrealEditor-Cmd with the absolute .uproject path, -unattended -nullrhi -run=pythonscript and -script= followed by the absolute path to the relevant script. Keep BAYOU_FBX set. Run Tools/import_models.py, create_level.py, create_battle.py, sound.py, create_ports.py, create_lake.py and finally surfaces.py in order. Keep Art/Scans inside the project. For reimports set BAYOU_REFRESH to all or a comma-separated list of mesh names. The map scripts replace generated actors prefixed B1815_ and generated materials. Each level has its own C++ walking surface. Keep these in sync with the Blender profiles.
3. Run UnrealEditor-Cmd with the same project, -game -windowed -ResX=1600 -ResY=900 -RenderOffscreen -unattended -NoSound and one flag at a time from -BayouAudit, -PortsAudit, -ChalmetteAudit and -LakeAudit. These development checks save screenshots in Saved, write BAYOU_CHECK lines to the log and exit. The checks exercise controls and scene transitions. LakeAudit also checks each deck landing and logs maximum wrist displacement from the intended grip in centimetres. Review sound separately in game.
