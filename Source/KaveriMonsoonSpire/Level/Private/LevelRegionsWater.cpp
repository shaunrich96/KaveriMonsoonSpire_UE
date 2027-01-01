#include "LevelRegionGroups.h"

// Levels 11 to 20: fields, coast and flooded stone
void AddWaterRegions(TArray<FLevelRegion>& Regions)
{
	// 11. Steps up and down between the rice fields
	Regions.Add({TEXT("Paddy"), TEXT("Emerald Terraces"), 18, FVector2D(-70.0, 8.0)});

	// 12. Boats for rafts, and cargo that falls
	Regions.Add({TEXT("Harbour"), TEXT("Pearl Harbour"), 16, FVector2D(-55.0, 14.0)});

	// 13. The coconut grove in a cyclone: nuts come down, planks give way
	Regions.Add({TEXT("GroveStorm"), TEXT("Cyclone Grove"), 60, FVector2D(-160.0, -1250.0)});

	// 14. Small footholds between roots
	Regions.Add({TEXT("Mangrove"), TEXT("Root Maze"), 20, FVector2D(-12.0, 16.0)});

	// 15. A stepped temple tank, as deep as a tower is high
	Regions.Add({TEXT("Tank"), TEXT("Thousand Steps"), 14, FVector2D(-20.0, -12.0)});

	// 16. Wide and open: long jumps
	Regions.Add({TEXT("Saltpan"), TEXT("White Salt Flats"), 20, FVector2D(-130.0, 6.0)});

	// 17. The first temple again, in the rain and full of traps
	Regions.Add({TEXT("TempleStorm"), TEXT("Flooded Steps"), 60, FVector2D(-160.0, -1250.0)});

	// 18. Up and down beside the water
	Regions.Add({TEXT("Falls"), TEXT("Thunder Falls"), 56, FVector2D(-30.0, -700.0)});

	// 19. Rafts and blades by moonlight
	Regions.Add({TEXT("AqueductNight"), TEXT("Moonlit Channels"), 30, FVector2D(-10.0, 12.0)});

	// 20. A temple the sea has taken
	Regions.Add({TEXT("Reef"), TEXT("Sunken Shore Temple"), 34, FVector2D(4.0, 70.0)});
}
