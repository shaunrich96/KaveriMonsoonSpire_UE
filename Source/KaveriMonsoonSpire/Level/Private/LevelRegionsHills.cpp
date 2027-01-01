#include "LevelRegionGroups.h"

// Levels 21 to 30: forest and hills
void AddHillRegions(TArray<FLevelRegion>& Regions)
{
	// 21. Slopes and hanging paths
	Regions.Add({TEXT("Hills"), TEXT("Cardamom Hills"), 16, FVector2D(-60.0, -10.0)});

	// 22. From stem to stem
	Regions.Add({TEXT("Bamboo"), TEXT("Bamboo Hollow"), 22, FVector2D(-45.0, -50.0)});

	// 23. The banyan jungle by night
	Regions.Add({TEXT("JungleNight"), TEXT("Firefly Canopy"), 40, FVector2D(-14.0, 18.0)});

	// 24. Over and between round rocks
	Regions.Add({TEXT("Boulder"), TEXT("Boulder Kingdom"), 12, FVector2D(-80.0, 6.0)});

	// 25. Fire comes out of the ground
	Regions.Add({TEXT("Ember"), TEXT("Smouldering Forest"), 40, FVector2D(30.0, 120.0)});

	// 26. Rope bridges with missing planks
	Regions.Add({TEXT("Gorge"), TEXT("Gorge of Winds"), 30, FVector2D(-420.0, -20.0)});

	// 27. The spice mine, on fire
	Regions.Add({TEXT("MineEmber"), TEXT("Burning Veins"), 34, FVector2D(12.0, 90.0)});

	// 28. Quiet paths, swinging blades
	Regions.Add({TEXT("Jasmine"), TEXT("Night Jasmine Garden"), 36, FVector2D(-25.0, -30.0)});

	// 29. The cardamom hills in a thunderstorm
	Regions.Add({TEXT("HillsStorm"), TEXT("Thundercloud Ridge"), 60, FVector2D(-160.0, -1250.0)});

	// 30. Under one tree as wide as a village
	Regions.Add({TEXT("Banyan"), TEXT("The Great Banyan"), 26, FVector2D(-18.0, -26.0)});
}
