# Bayou 1815 · Barataria at first light

## Play in Unreal Engine 5.9

Open **Bayou1815.uproject**, let shader preparation finish and press **Play** in the editor. Click the viewport to capture input. Press Escape to stop playing. The compiled editor module is available in the local working project. The portable source ZIP includes the level, materials and 30 meshes. Allow Unreal to rebuild the module when opening the extracted copy with Xcode installed.

Follow the channel as it curves left toward the fishing camp. Approach the end of the dock and press E. On foot, walk up the planks to the gallery. Press F to take flight and hold Space to rise past the treetops. Use B to return to the boat from anywhere.

| Key | Action |
| --- | --- |
| W / S | Paddle, walk or fly forward and back |
| A / D | Turn |
| Mouse / wheel | Look around and change distance |
| R / V | Recenter view / switch perspective |
| E | Step onto a nearby bank or dock, or reboard nearby |
| F | Become a great blue heron or land on nearby ground. Over open water you return to your boat |
| Space / Left Shift | Gain or lose height in flight |
| Left Shift | Run on foot |
| H | Toggle controls |
| B | Return to pirogue |

## Scope and provenance

This short, bounded waterway is an imagined Barataria fishing camp. It is a playable Unreal environment study. The campaign, historical notes, New Orleans, Grande Terre and battle replays are in the companion browser game. The cabin is an exterior. Navigation approximates the banks, gallery, trunks and dock. Branches can intersect the camera or bird. The water uses shader ripples, reflections and a speed-dependent wake. The bird cycles through eight mesh poses. These are artistic reconstructions.

Étienne’s head and neck derive from MakeHuman hm08, released under [CC0](https://creativecommons.org/publicdomain/zero/1.0/) by Data Collection AB, Joel Palmius and Jonas Hauquier in September 2020.

## Developer notes

The repository stores the Unreal C++ and generation scripts under Unreal. The editable Blender scenes and imported project assets are included in the local release archives. For everyday editing start from the Unreal ZIP. Keep a copy of edited assets before regenerating the level.

1. Place Bayou1815UE alongside the extracted Bayou1815 folder with its five .blend files in assets. Set BAYOU_FBX to a scratch directory. Run Blender 5.3 in background mode with Tools/export.py and then Tools/landscape.py using the same directory.
2. Build Bayou1815Editor for Mac Development. For a clean content rebuild, run UnrealEditor-Cmd with the absolute .uproject path, -unattended -nullrhi -run=pythonscript and -script= followed by the absolute path to Tools/import_models.py. Keep BAYOU_FBX set. This imports missing meshes. For an existing mesh, reimport its FBX in the editor.
3. Run that command again with Tools/create_level.py. This replaces generated actors prefixed B1815_ and the generated materials. The scene is generated from a fixed seed. Keep the height function in BayouGuide.cpp in sync with the landscape scripts.
4. For a rendered check run UnrealEditor-Cmd with the project file and -game -RenderOffscreen -windowed -ResX=1600 -ResY=900 -unattended -BayouAudit. Check Saved for three screenshots and the log for BAYOU_CHECK movement, dock, fly and board. The audit exits automatically in development builds.
