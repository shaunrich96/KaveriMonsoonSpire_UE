#include "WeatherKinds.h"

static FWeatherKind Make(EWeather Kind)
{
	constexpr EWeatherDepth Sky = EWeatherDepth::Sky;
	constexpr EWeatherDepth Back = EWeatherDepth::Back;
	constexpr EWeatherDepth Front = EWeatherDepth::Front;

	FWeatherKind K;
	const auto Add = [&K](const TCHAR* Picture, int32 Pictures, EWeatherDepth Depth, int32 Count, double X, double Z, float Opacity, float Sway = 0.0f) -> FWeatherLayer&
	{
		return K.Layers.Add_GetRef(FWeatherLayer{Picture, Pictures, Depth, Count, FVector2D(X, Z), Opacity, Sway});
	};
	const auto AddRain = [&Add](int32 Far, int32 Near, int32 InFront, double Wind)
	{
		Add(TEXT("RainFar"), 1, Back, Far, 0.75 * Wind, -1250.0, 0.7f).bSlants = true;
		Add(TEXT("RainNear"), 1, Back, Near, Wind, -1650.0, 0.75f).bSlants = true;
		Add(TEXT("RainNear"), 1, Front, InFront, 1.2 * Wind, -1950.0, 0.4f).bSlants = true;
	};
	const auto AddClouds = [&Add](int32 Count, double Wind) { Add(TEXT("Cloud"), 2, Sky, Count, Wind, 0.0, 0.85f).bTinted = true; };
	const auto AddBanks = [&Add](const TCHAR* Picture, int32 Behind, int32 InFront, double Wind, float Opacity, bool bGround)
	{
		for (const EWeatherDepth Depth : { Back, Front })
		{
			const bool bFront = Depth == Front;
			FWeatherLayer& Layer = Add(Picture, 2, Depth, bFront ? InFront : Behind, bFront ? 1.4 * Wind : Wind, 0.0, bFront ? 0.25f * Opacity : Opacity, 10.0f);
			Layer.bTinted = true;
			Layer.bHugsGround = bGround;
		}
	};
	const auto AddTumbling = [&Add](const TCHAR* Picture, int32 Behind, int32 InFront, double X, double Z, float Sway)
	{
		Add(Picture, 8, Back, Behind, X, Z, 1.0f, Sway).bTumbles = true;
		if (InFront > 0)
		{
			Add(Picture, 8, Front, InFront, 1.3 * X, 1.3 * Z, 0.9f, Sway).bTumbles = true;
		}
	};
	const auto AddWind = [&Add](int32 Count, double Speed) { Add(TEXT("Gust"), 2, Back, Count, Speed, 0.0, 0.4f, 14.0f); };

	switch (Kind)
	{
	case EWeather::Drizzle:
		AddRain(80, 20, 6, -120.0);
		K.Shade = FLinearColor(0.03f, 0.07f, 0.11f, 0.12f);
		K.SplashesPerSecond = 12.0f;
		break;
	case EWeather::Rain:
		AddClouds(4, -30.0);
		AddRain(150, 70, 14, -260.0);
		K.Shade = FLinearColor(0.02f, 0.05f, 0.10f, 0.28f);
		K.SplashesPerSecond = 36.0f;
		break;
	case EWeather::Storm:
	case EWeather::Cyclone:
		AddClouds(6, -70.0);
		AddRain(200, 110, 22, Kind == EWeather::Cyclone ? -900.0 : -520.0);
		AddTumbling(TEXT("Leaf"), 8, 2, -620.0, -120.0, 50.0f);
		if (Kind == EWeather::Cyclone)
		{
			AddTumbling(TEXT("Frond"), 5, 1, -760.0, -90.0, 60.0f);
			AddWind(8, -1300.0);
		}
		K.Shade = FLinearColor(0.01f, 0.03f, 0.08f, 0.42f);
		K.SplashesPerSecond = 55.0f;
		K.BoltEvery = 8.0f;
		break;
	case EWeather::DryStorm:
		AddClouds(6, -50.0);
		Add(TEXT("Ash"), 3, Back, 50, -160.0, -70.0, 0.9f, 30.0f);
		AddWind(4, -900.0);
		K.Shade = FLinearColor(0.04f, 0.01f, 0.06f, 0.36f);
		K.BoltEvery = 7.0f;
		break;
	case EWeather::Mist:
		AddBanks(TEXT("Mist"), 7, 3, -32.0, 0.6f, true);
		K.Shade = FLinearColor(0.45f, 0.55f, 0.58f, 0.10f);
		break;
	case EWeather::Clouds:
		AddBanks(TEXT("Mist"), 8, 2, -280.0, 0.6f, false);
		AddWind(7, -1000.0);
		break;
	case EWeather::Dust:
		AddBanks(TEXT("Mist"), 8, 3, -420.0, 0.7f, true);
		AddBanks(TEXT("Dust"), 7, 0, -330.0, 0.5f, true);
		Add(TEXT("Sand"), 3, Back, 170, -900.0, -50.0, 1.0f, 16.0f).bTinted = true;
		Add(TEXT("Sand"), 3, Front, 26, -1200.0, -60.0, 0.8f, 16.0f).bTinted = true;
		AddWind(5, -1100.0);
		K.Shade = FLinearColor(0.30f, 0.16f, 0.07f, 0.24f);
		break;
	case EWeather::Leaves:
		AddTumbling(TEXT("Leaf"), 20, 4, -250.0, -80.0, 45.0f);
		AddTumbling(TEXT("DryLeaf"), 20, 4, -280.0, -95.0, 45.0f);
		AddWind(5, -900.0);
		break;
	case EWeather::Petals:
		AddTumbling(TEXT("Marigold"), 42, 8, -80.0, -105.0, 45.0f);
		AddTumbling(TEXT("Hibiscus"), 18, 4, -95.0, -90.0, 45.0f);
		break;
	case EWeather::Jasmine:
		AddTumbling(TEXT("Jasmine"), 48, 9, -60.0, -85.0, 40.0f);
		break;
	case EWeather::Pages:
		AddTumbling(TEXT("Page"), 10, 2, -130.0, -45.0, 60.0f);
		Add(TEXT("Grain"), 3, Back, 40, -70.0, -20.0, 0.7f, 30.0f).bTinted = true;
		break;
	case EWeather::Ash:
		AddBanks(TEXT("Mist"), 7, 2, -60.0, 0.6f, false);
		Add(TEXT("Ash"), 3, Back, 90, -45.0, -75.0, 0.9f, 30.0f);
		Add(TEXT("Ash"), 3, Front, 16, -60.0, -100.0, 0.8f, 30.0f);
		K.Shade = FLinearColor(0.03f, 0.02f, 0.03f, 0.18f);
		break;
	case EWeather::Embers:
		Add(TEXT("Spark"), 3, Back, 80, 40.0, 170.0, 1.0f, 30.0f).bBlinks = true;
		Add(TEXT("Spark"), 3, Front, 10, 55.0, 230.0, 1.0f, 30.0f).bBlinks = true;
		AddTumbling(TEXT("Scrap"), 14, 3, 30.0, 95.0, 50.0f);
		K.Shade = FLinearColor(0.35f, 0.06f, 0.0f, 0.12f);
		break;
	case EWeather::Fireflies:
		Add(TEXT("Firefly"), 3, Back, 34, 9.0, 6.0, 1.0f, 70.0f).bBlinks = true;
		Add(TEXT("Firefly"), 3, Front, 7, 12.0, 8.0, 1.0f, 70.0f).bBlinks = true;
		break;
	case EWeather::Drips:
		Add(TEXT("RainFar"), 1, Back, 9, 0.0, -950.0, 0.8f).bSlants = true;
		Add(TEXT("RainNear"), 1, Front, 2, 0.0, -1200.0, 0.6f).bSlants = true;
		AddBanks(TEXT("Mist"), 4, 1, -18.0, 0.35f, true);
		K.SplashesPerSecond = 7.0f;
		break;
	case EWeather::Bubbles:
		Add(TEXT("Bubble"), 3, Back, 40, 8.0, 130.0, 0.85f, 18.0f);
		Add(TEXT("Bubble"), 3, Front, 8, 10.0, 170.0, 0.8f, 18.0f);
		AddBanks(TEXT("Mist"), 4, 1, 60.0, 0.25f, false);
		break;
	default:
		break;
	}
	return K;
}

const FWeatherKind& GetWeatherKind(EWeather Kind)
{
	static const TArray<FWeatherKind> Kinds = []()
	{
		TArray<FWeatherKind> All;
		for (int32 i = 0; i < int32(EWeather::Count); ++i)
		{
			All.Add(Make(EWeather(i)));
		}
		return All;
	}();
	return Kinds[FMath::Clamp(int32(Kind), 0, Kinds.Num() - 1)];
}

// Which places have which weather. The dry lands wait for rain, and under the eclipse even the thunder is dry
TArray<FWeatherSpell> LevelWeathers::Of(FName Region)
{
	using enum EWeather;
	const auto Tint = [](const TCHAR* Hex) { return FLinearColor(FColor::FromHex(Hex).ReinterpretAsLinear()); };
	const FLinearColor Sand = Tint(TEXT("e0b070"));
	const FLinearColor Spice = Tint(TEXT("e88838"));
	const FLinearColor Salt = Tint(TEXT("f0e8f0"));
	const FLinearColor Chalk = Tint(TEXT("d8c8a8"));
	const FLinearColor Smoke = Tint(TEXT("60505c"));
	const FLinearColor RainCloud = Tint(TEXT("54687c"));
	const FLinearColor Cyclonic = Tint(TEXT("305468"));
	const FLinearColor Violet = Tint(TEXT("503868"));
	const FLinearColor Night = Tint(TEXT("6080b0"));
	const FLinearColor Green = Tint(TEXT("b8d8b0"));
	const FLinearColor Dark = Tint(TEXT("583048"));
	const FLinearColor White = FLinearColor::White;

	static const TMap<FName, TArray<FWeatherSpell>> All = {
		// The dry lands, and the two places where some rain is left
		{ TEXT("Temple"), {{ Leaves, 0.1f }, { Dust, 0.0f, Sand }} },
		{ TEXT("Bazaar"), {{ Dust, 0.0f, Spice }, { Petals }} },
		{ TEXT("Jungle"), {{ Storm, 0.0f, RainCloud }, { Rain, 0.35f, RainCloud }} },
		{ TEXT("Aqueduct"), {{ Rain, 0.25f, RainCloud }, { Mist, 0.3f }} },
		{ TEXT("Grove"), {{ Leaves, 0.15f }, { Dust, 0.0f, Sand }} },
		{ TEXT("Library"), {{ Pages, 0.15f, Chalk }, { Dust, 0.0f, Chalk }} },
		{ TEXT("Mine"), {{ Drips, 0.3f, Night }, { Dust, 0.0f, Spice }} },
		{ TEXT("Palace"), {{ Petals, 0.2f }, { Leaves }} },
		{ TEXT("Spire"), {{ Clouds, 0.25f, Night }, { Mist, 0.0f, Night }} },
		{ TEXT("Core"), {{ Embers, 0.3f }, { Ash, 0.2f, Smoke }} },

		// Water country, where the stolen rain is kept
		{ TEXT("Paddy"), {{ Rain, 0.0f, RainCloud }, { Mist, 0.15f }} },
		{ TEXT("Harbour"), {{ Mist, 0.1f }, { Rain, 0.0f, RainCloud }} },
		{ TEXT("GroveStorm"), {{ Cyclone, 0.4f, Cyclonic }} },
		{ TEXT("Mangrove"), {{ Mist, 0.35f, Green }, { Drizzle }} },
		{ TEXT("Tank"), {{ Drizzle }, { Leaves }} },
		{ TEXT("Saltpan"), {{ Dust, 0.0f, Salt }, { Clouds }} },
		{ TEXT("TempleStorm"), {{ Storm, 0.4f, RainCloud }} },
		{ TEXT("Falls"), {{ Mist, 0.4f }, { Storm, 0.0f, RainCloud }} },
		{ TEXT("AqueductNight"), {{ Mist, 0.2f, Night }, { Drizzle }} },
		{ TEXT("Reef"), {{ Bubbles, 0.3f, Night }} },

		// The hills where clouds are netted
		{ TEXT("Hills"), {{ Mist, 0.2f }, { Drizzle }} },
		{ TEXT("Bamboo"), {{ Leaves, 0.2f }, { Mist, 0.1f, Green }} },
		{ TEXT("JungleNight"), {{ Fireflies, 0.4f }, { Mist, 0.0f, Night }} },
		{ TEXT("Boulder"), {{ Dust, 0.0f, Sand }, { Leaves }} },
		{ TEXT("Ember"), {{ Embers, 0.3f }, { Ash, 0.2f, Smoke }} },
		{ TEXT("Gorge"), {{ Clouds, 0.2f }, { Leaves, 0.1f }, { Dust, 0.0f, Sand }} },
		{ TEXT("MineEmber"), {{ Embers, 0.3f }, { Ash, 0.1f, Smoke }} },
		{ TEXT("Jasmine"), {{ Jasmine, 0.3f }, { Fireflies, 0.1f }, { Mist, 0.0f, Night }} },
		{ TEXT("HillsStorm"), {{ Storm, 0.4f, Violet }} },
		{ TEXT("Banyan"), {{ Leaves, 0.2f }, { Drizzle }} },

		// The town that waits for its rain festival
		{ TEXT("Weavers"), {{ Petals, 0.1f }, { Leaves }} },
		{ TEXT("BazaarNight"), {{ Petals, 0.2f }, { Dust, 0.0f, Spice }} },
		{ TEXT("Carver"), {{ Dust, 0.1f, Chalk }, { Leaves }} },
		{ TEXT("Fort"), {{ Dust, 0.0f, Sand }, { Leaves }} },
		{ TEXT("Festival"), {{ Petals, 0.4f }, { DryStorm, 0.0f, RainCloud }} },
		{ TEXT("PalaceNight"), {{ Fireflies, 0.3f }, { Petals }} },
		{ TEXT("Drums"), {{ Petals, 0.1f }, { Dust, 0.0f, Chalk }} },
		{ TEXT("TempleNight"), {{ Petals, 0.2f }, { Fireflies, 0.2f }} },
		{ TEXT("LibraryDusk"), {{ Embers, 0.3f }, { Ash, 0.2f, Smoke }, { Pages, 0.0f, Chalk }} },
		{ TEXT("Foundry"), {{ Embers, 0.35f }, { Ash, 0.1f, Smoke }} },

		// Under the eclipse
		{ TEXT("PaddyEclipse"), {{ Dust, 0.0f, Sand }, { DryStorm, 0.0f, Dark }} },
		{ TEXT("HarbourEclipse"), {{ Mist, 0.2f, Night }, { DryStorm, 0.0f, RainCloud }} },
		{ TEXT("JungleEclipse"), {{ Ash, 0.2f, Violet }, { DryStorm, 0.0f, Violet }} },
		{ TEXT("TankEclipse"), {{ Dust, 0.0f, Spice }, { Ash, 0.2f, Smoke }} },
		{ TEXT("Puppet"), {{ Ash, 0.1f, Smoke }, { Embers, 0.1f }} },
		{ TEXT("Riverbed"), {{ Dust, 0.15f, Sand }, { DryStorm, 0.0f, Dark }} },
		{ TEXT("PalaceEclipse"), {{ Ash, 0.2f, Violet }, { DryStorm, 0.0f, Violet }} },
		{ TEXT("FallsEclipse"), {{ Ash, 0.3f, Smoke }, { Mist, 0.1f, Violet }} },
		{ TEXT("SpireEclipse"), {{ DryStorm, 0.0f, Violet }, { Clouds, 0.15f, Violet }} },
		{ TEXT("Crown"), {{ DryStorm, 0.3f, Dark }, { Embers, 0.3f }} },

		// Beside the levels
		{ TEXT("Courtyard"), {{ Petals, 0.2f }, { Fireflies, 0.2f }} },
		{ TEXT("SanctumSpring"), {{ Drizzle, 0.5f }} },
		{ TEXT("SanctumFalls"), {{ Mist, 0.4f }, { Drizzle, 0.3f }} },
		{ TEXT("SanctumMist"), {{ Mist, 0.5f }, { Drizzle, 0.2f }} },
		{ TEXT("SanctumLamps"), {{ Fireflies, 0.4f }, { Drizzle, 0.3f }} },
		{ TEXT("SanctumLast"), {{ Rain, 0.4f, RainCloud }} },
	};
	const TArray<FWeatherSpell>* Found = All.Find(Region);
	return Found ? *Found : TArray<FWeatherSpell>();
}

bool LevelWeathers::BringsRain(FName Region)
{
	return Of(Region).ContainsByPredicate([](const FWeatherSpell& Spell) { return GetWeatherKind(Spell.Kind).SplashesPerSecond > 0.0f && Spell.Kind != EWeather::Drips; });
}
