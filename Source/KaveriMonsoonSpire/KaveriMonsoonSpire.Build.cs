using System.IO;
using UnrealBuildTool;

public class KaveriMonsoonSpire : ModuleRules
{
	public KaveriMonsoonSpire(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		// Each feature folder has its own Public folder
		PublicIncludePaths.AddRange(
			new string[] {
				Path.Combine(ModuleDirectory, "Public"),
				Path.Combine(ModuleDirectory, "Player/Public"),
				Path.Combine(ModuleDirectory, "Combat/Public"),
				Path.Combine(ModuleDirectory, "Enemies/Public"),
				Path.Combine(ModuleDirectory, "Level/Public"),
				Path.Combine(ModuleDirectory, "UI/Public"),
				Path.Combine(ModuleDirectory, "Audio/Public"),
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
				"CascadeRuntime",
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
	}
}
