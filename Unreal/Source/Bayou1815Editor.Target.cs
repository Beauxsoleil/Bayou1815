using UnrealBuildTool;
public class Bayou1815EditorTarget : TargetRules {
    public Bayou1815EditorTarget(TargetInfo target) : base(target) {
        Type=TargetType.Editor;
        DefaultBuildSettings=BuildSettingsVersion.V8;
        IncludeOrderVersion=EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("Bayou1815");
    }
}
