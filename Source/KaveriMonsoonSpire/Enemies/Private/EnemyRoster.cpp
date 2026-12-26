#include "EnemyRoster.h"
#include "KaveriBosses.h"

const TArray<EEnemyType>& EnemyRoster::GetEnemies(int32 LevelIndex)
{
	using E = EEnemyType;

	// The first ten levels, each with its own mix
	static const TArray<EEnemyType> FirstLevels[LevelsPerGroup] = {
		{ E::Guard, E::Imp },
		{ E::Imp, E::Cultist },
		{ E::Imp, E::Spirit },
		{ E::Guard, E::Spirit },
		{ E::Imp, E::Guard, E::Spirit },
		{ E::Cultist, E::Spirit },
		{ E::Imp, E::Guard, E::Cultist },
		{ E::Guard, E::Cultist },
		{ E::Spirit, E::Cultist },
		{ E::Guard, E::Cultist, E::Spirit }
	};
	// Later groups, from the mildest to the toughest: a group's first levels use only the first ones
	static const TArray<EEnemyType> LaterGroups[] = {
		{ E::Crab, E::Harpooner, E::Kingfisher },
		{ E::Cobra, E::Boar, E::Ghost },
		{ E::Drummer, E::Yali, E::Lampling },
		{ E::Moth, E::Puppet, E::Husk }
	};
	const int32 Group = FMath::Max(LevelIndex, 0) / LevelsPerGroup;
	return Group == 0 ? FirstLevels[FMath::Max(LevelIndex, 0)] : LaterGroups[(Group - 1) % UE_ARRAY_COUNT(LaterGroups)];
}

TSubclassOf<ACharacter> EnemyRoster::GetBoss(int32 LevelIndex)
{
	const int32 Group = LevelIndex / LevelsPerGroup;
	const int32 InGroup = LevelIndex % LevelsPerGroup + 1;
	if (Group == 0)
	{
		switch (InGroup)
		{
		case 3: return AYakshaGatekeeper::StaticClass();
		case 6: return AArchivist::StaticClass();
		case 9: return AEclipseWarden::StaticClass();
		case 10: return ADroughtAsura::StaticClass();
		default: return nullptr;
		}
	}

	switch ((Group - 1) % 4)
	{
	case 0: return InGroup == 5 ? AOldMudjaw::StaticClass() : InGroup == 10 ? AMakara::StaticClass() : nullptr;
	case 1: return InGroup == 5 ? AVetala::StaticClass() : InGroup == 10 ? ABanyanMother::StaticClass() : nullptr;
	case 2: return InGroup == 5 ? AFestivalChariot::StaticClass() : InGroup == 10 ? ABronzeYali::StaticClass() : nullptr;
	default: return InGroup == 5 ? APuppetMaster::StaticClass() : InGroup == 10 ? AEclipseSerpent::StaticClass() : nullptr;
	}
}
