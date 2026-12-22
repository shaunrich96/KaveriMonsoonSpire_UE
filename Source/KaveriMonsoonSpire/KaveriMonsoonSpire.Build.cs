using UnrealBuildTool;

public class KaveriMonsoonSpire : ModuleRules
{
	public KaveriMonsoonSpire(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicIncludePaths.AddRange(
			new string[] {
				"KaveriMonsoonSpire",
				"KaveriMonsoonSpire/Player",
				"KaveriMonsoonSpire/Combat",
				"KaveriMonsoonSpire/Enemies",
				"KaveriMonsoonSpire/Level",
				"KaveriMonsoonSpire/UI",
				"KaveriMonsoonSpire/Save",
				"KaveriMonsoonSpire/Audio",
			}
		);

		PrivateIncludePaths.AddRange(
			new string[] {
				"KaveriMonsoonSpire/Private",
			}
		);

		PublicDependencyModuleNames.AddRange(
			new string[]
			{
				"Core",
				"CoreUObject",
				"Engine",
				"InputCore",
				"EnhancedInput",
				"UMG",
				"Slate",
				"SlateCore",
				"Paper2D",
				"NavigationSystem",
				"AIModule",
				"GameplayAbilities",
				"GameplayTags",
				"GameplayTasks",
			}
		);

		PrivateDependencyModuleNames.AddRange(
			new string[]
			{
				"Projects",
				"InputCore",
				"HeadMountedDisplay",
				"EnhancedInput",
				"UMG",
				"Slate",
				"SlateCore",
				"Paper2D",
			}
		);

		DynamicallyLoadedModuleNames.AddRange(
			new string[]
			{
			}
		);

		if (Target.bBuildEditor)
		{
			PrivateDependencyModuleNames.Add("UnrealEd");
		}

		bUseUnity = false;
		bUsePrecompiled = true;
		bEnforceIWYU = false;
	}
}
