// Jatun Wasi - modulo JWRendimientoXR: la app pide 72 Hz al visor por OpenXR (XR_FB_display_refresh_rate).
// Antes se forzaba con "adb shell setprop debug.oculus.refreshRate 72", que se pierde al reiniciar el visor.
using UnrealBuildTool;

public class JWRendimientoXR : ModuleRules
{
	public JWRendimientoXR(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PrivateDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "HeadMountedDisplay", "XRBase", "OpenXRHMD" });
		AddEngineThirdPartyPrivateStaticDependencies(Target, "OpenXR");
	}
}
