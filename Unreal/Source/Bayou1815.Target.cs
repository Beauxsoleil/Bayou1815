using UnrealBuildTool;
public class Bayou1815Target : TargetRules {
    public Bayou1815Target(TargetInfo target) : base(target) {
        Type=TargetType.Game;
        DefaultBuildSettings=BuildSettingsVersion.V8;
        IncludeOrderVersion=EngineIncludeOrderVersion.Unreal5_9;
        ExtraModuleNames.Add("Bayou1815");
    }
}
