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
	return FirstLevels[FMath::Max(LevelIndex, 0) % LevelsPerGroup];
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

	// Stand-ins until the later groups have their own
	switch (InGroup)
	{
	case 5: return AEclipseWarden::StaticClass();
	case 10: return ADroughtAsura::StaticClass();
	default: return nullptr;
	}
}
