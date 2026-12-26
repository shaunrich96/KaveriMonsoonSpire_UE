#pragma once

#include "CoreMinimal.h"
#include "EnemyBase.h"

class ACharacter;

// Who lives where. Every ten levels bring other enemies and bosses. Levels count from 0
namespace EnemyRoster
{
	constexpr int32 LevelsPerGroup = 10;

	// The kinds of enemies a level picks from
	const TArray<EEnemyType>& GetEnemies(int32 LevelIndex);

	// Null on a level without a boss
	TSubclassOf<ACharacter> GetBoss(int32 LevelIndex);
}
