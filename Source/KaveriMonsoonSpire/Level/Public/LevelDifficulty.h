#pragma once

#include "CoreMinimal.h"

class ACharacter;

// How hard a level is. Everything here rises from the first level to the last, and nothing ever gets easier again.
// 1 means as the enemies, bosses and traps are made
struct FLevelDifficulty
{
	int32 Rooms = 4; // before a boss's arena. A place with more rooms of its own keeps them all
	int32 ExtraEnemies = 0; // besides the ones in the rooms' drawings

	float EnemyHealth = 1.0f;
	float EnemySpeed = 1.0f;
	float ShotRate = 1.0f;
	float ShotSpeed = 1.0f;
	float BossHealth = 1.0f;
	float BossRate = 1.0f;
	float TrapRate = 1.0f; // warnings stay as long as they are
	int32 Raindrops = 1; // for each enemy

	// Levels count from 0
	static FLevelDifficulty Of(int32 LevelIndex);

	// For an enemy or a boss that is spawned but hasn't begun to play
	void ApplyTo(ACharacter& Enemy) const;
};
