#include "LevelRegionGroups.h"

// Levels 31 to 40: festival, bronze and stone
void AddFestivalRegions(TArray<FLevelRegion>& Regions)
{
	// 31. Lengths of silk that give way
	Regions.Add({TEXT("Weavers"), TEXT("Silk Weavers' Lane"), 18, FVector2D(-40.0, -18.0)});

	// 32. The spice market after dark
	Regions.Add({TEXT("BazaarNight"), TEXT("Night Market"), 26, FVector2D(14.0, 34.0)});

	// 33. Halls cut out of the living rock
	Regions.Add({TEXT("Carver"), TEXT("Hall of a Thousand Chisels"), 22, FVector2D(-8.0, -30.0)});

	// 34. Battlements under fire
	Regions.Add({TEXT("Fort"), TEXT("Granite Fort"), 14, FVector2D(-90.0, 10.0)});

	// 35. Fireworks in the street of the great chariot
	Regions.Add({TEXT("Festival"), TEXT("Chariot Street"), 34, FVector2D(-16.0, 40.0)});

	// 36. The palace with every lamp lit
	Regions.Add({TEXT("PalaceNight"), TEXT("Palace by Lamplight"), 24, FVector2D(-20.0, 26.0)});

	// 37. Everything falls to one beat
	Regions.Add({TEXT("Drums"), TEXT("Hall of Drums"), 24, FVector2D(0.0, 44.0)});

	// 38. The first temple on the night of lamps
	Regions.Add({TEXT("TempleNight"), TEXT("Temple of Lamps"), 36, FVector2D(-10.0, 36.0)});

	// 39. The palm-leaf library, with sparks between the shelves
	Regions.Add({TEXT("LibraryDusk"), TEXT("Burning Archives"), 32, FVector2D(18.0, 60.0)});

	// 40. Molten bronze and falling moulds
	Regions.Add({TEXT("Foundry"), TEXT("Bell Foundry"), 40, FVector2D(10.0, 110.0)});
}
