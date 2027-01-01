#include "LevelRegions.h"
#include "LevelRegionGroups.h"
#include "LevelMaps.h"

namespace
{
	TArray<FLevelRegion> MakeRegions()
	{
		TArray<FLevelRegion> Regions;

		// 1. Broad temple stairs, and the first spiked pits
		Regions.Add({TEXT("Temple"), TEXT("Sacred Steps"), 10, FVector2D(-40.0, -25.0)});
		Regions.Last().Map = LevelMaps::Temple();

		// 2. Rooftops and awnings over the street. The cloth gives way
		Regions.Add({TEXT("Bazaar"), TEXT("Spice Market"), 14, FVector2D(18.0, 30.0)});

		// 3. Branches high up and rotten logs over a swamp
		Regions.Add({TEXT("Jungle"), TEXT("Monsoon Canopy"), 60, FVector2D(-110.0, -1150.0)});
		Regions.Last().Map = LevelMaps::Jungle();

		// 4. Rafts and lifts across flooded channels
		Regions.Add({TEXT("Aqueduct"), TEXT("Flooded Ruins"), 44, FVector2D(-60.0, -950.0)});
		Regions.Last().Map = LevelMaps::Aqueduct();

		// 5. From palm top to palm top above the backwater, under falling coconuts
		Regions.Add({TEXT("Grove"), TEXT("Coconut Grove"), 22, FVector2D(-90.0, -55.0)});

		// 6. Tall cases to climb, book presses that fall, swinging lamps
		Regions.Add({TEXT("Library"), TEXT("Dusty Archives"), 26, FVector2D(12.0, -14.0)});

		// 7. A cart ride, falling rocks and walled-up galleries
		Regions.Add({TEXT("Mine"), TEXT("Deep Spice Veins"), 24, FVector2D(8.0, 22.0)});

		// 8. Swinging blades, fire and grand double stairs
		Regions.Add({TEXT("Palace"), TEXT("Monsoon Palace"), 20, FVector2D(-45.0, -60.0)});

		// 9. Open sky: small islands, long gaps, a climb
		Regions.Add({TEXT("Spire"), TEXT("Eclipse Spire"), 26, FVector2D(-240.0, 10.0)});

		// 10. Everything at once, over cracked and burning ground
		Regions.Add({TEXT("Core"), TEXT("Heart of Drought"), 34, FVector2D(25.0, 130.0)});

		AddWaterRegions(Regions);
		AddHillRegions(Regions);
		AddFestivalRegions(Regions);
		AddEclipseRegions(Regions);
		AddDryMaps(Regions);
		AddWaterMaps(Regions);
		AddHillMaps(Regions);
		AddFestivalMaps(Regions);
		AddEclipseMaps(Regions);
		return Regions;
	}

	const TArray<FLevelRegion>& All()
	{
		static const TArray<FLevelRegion> Regions = MakeRegions();
		return Regions;
	}
}

int32 LevelRegions::Num()
{
	return All().Num();
}

const FLevelRegion& LevelRegions::Get(int32 LevelIndex)
{
	return All()[FMath::Max(LevelIndex, 0) % All().Num()];
}
