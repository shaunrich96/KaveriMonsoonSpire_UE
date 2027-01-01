#include "LevelRegionGroups.h"

// Levels 41 to 50: what the eclipse has done to the places below
void AddEclipseRegions(TArray<FLevelRegion>& Regions)
{
	// 41. The rice fields, dead and cracked
	Regions.Add({TEXT("PaddyEclipse"), TEXT("Withered Terraces"), 26, FVector2D(-120.0, 10.0)});

	// 42. A harbour without a sea
	Regions.Add({TEXT("HarbourEclipse"), TEXT("Dead Harbour"), 26, FVector2D(-60.0, 40.0)});

	// 43. The jungle without light
	Regions.Add({TEXT("JungleEclipse"), TEXT("Black Canopy"), 34, FVector2D(-20.0, 46.0)});

	// 44. The stepped tank, dry to its floor
	Regions.Add({TEXT("TankEclipse"), TEXT("Empty Tank"), 24, FVector2D(-20.0, 34.0)});

	// 45. Behind the lit cloth of a shadow play
	Regions.Add({TEXT("Puppet"), TEXT("Shadow Theatre"), 26, FVector2D(-6.0, 22.0)});

	// 46. The river itself, gone
	Regions.Add({TEXT("Riverbed"), TEXT("Bed of the Kaveri"), 30, FVector2D(-200.0, 14.0)});

	// 47. The palace under a black sun
	Regions.Add({TEXT("PalaceEclipse"), TEXT("Eclipsed Palace"), 30, FVector2D(-24.0, 50.0)});

	// 48. Where the water stopped in the air
	Regions.Add({TEXT("FallsEclipse"), TEXT("Silent Falls"), 28, FVector2D(-10.0, 60.0)});

	// 49. What is left of the spire
	Regions.Add({TEXT("SpireEclipse"), TEXT("Broken Spire"), 34, FVector2D(-260.0, 30.0)});

	// 50. The last climb, and everything she has learned
	Regions.Add({TEXT("Crown"), TEXT("Crown of the Eclipse"), 44, FVector2D(20.0, 150.0)});
}
