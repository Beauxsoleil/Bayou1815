#!/bin/zsh
set -eu
here=${0:A:h}
ue="${BAYOU_UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
engine="$ue/Binaries/Mac/UnrealEditor-Cmd"
project="$here/Bayou1815.uproject"
module="$here/Binaries/Mac/libUnrealEditor-Bayou1815.dylib"
if [[ ! -x "$engine" ]]; then
  print -u2 "Unreal Engine 5.9 was not found. Set BAYOU_UE_ROOT to the folder containing Engine."
  exit 1
fi
if [[ ! -f "$here/Content/Bayou/Barataria.umap" ]]; then
  print -u2 "The project needs its Content folder. Use the complete Bayou 1815 archive."
  exit 1
fi
if [[ ! -f "$module" ]] || [[ -n "$(find "$here/Source" -type f -newer "$module" -print -quit)" ]]; then
  print "Building Bayou 1815 with Xcode. Leave this window open."
  "$ue/Build/BatchFiles/Mac/Build.sh" Bayou1815Editor Mac Development -Project="$project" -NoHotReload -MaxParallelActions=3
fi
mkdir -p "$here/Saved"
args=()
if [[ "${1:-}" == "--check" ]]; then args=(-RenderOffscreen -NoSound -unattended -PortsAudit); fi
exec "$engine" "$project" /Game/Bayou/Barataria -game "${args[@]}" -windowed -ResX=1440 -ResY=810 -NoLiveCoding -nosplash -nop4 -ExecCmds="t.MaxFPS 45" -abslog="$here/Saved/Play.log"
