#pragma once

#include "CoreMinimal.h"
#include "LevelPlace.h"

// A stretch of level 20 blocks long, drawn in text. The first row is the highest and the last one is the floor.
// It starts and ends on clear floor, so any room can follow any other:
//   #  solid block                     ~  ledge that crumbles under her
//   =  the same, drawn as thick as a wall even with nothing under it
//   ^  spikes                          t  spikes that come and go
//   f  jet of fire                     o  blade that swings on a chain from here
//   k  weight that falls on her        M> platform two blocks wide that travels along the arrows
//   e  enemy                           L  the same, travelling up along the | above it
//   p  pot   c  chest   b  breakable wall
//   s  hidden spring, in a chamber     r  raindrop to collect
//   w  bowl of rain that heals         d  dance stone, and  g  gate lamp: only in the courtyard
// A floor row without # is a pit, two blocks deep with spikes in it
struct FLevelRoom
{
	TArray<FString> Rows;

	// Blocks counted from the left and from the floor. Empty outside the drawing
	TCHAR At(int32 X, int32 Z) const
	{
		const int32 Row = Rows.Num() - 1 - Z;
		return Rows.IsValidIndex(Row) && Rows[Row].IsValidIndex(X) ? Rows[Row][X] : TEXT('.');
	}
};

// One of the fifty places on the way up the spire. Each has its own pictures, rooms and dangers. Who lives there is in EnemyRoster
struct FLevelRegion
{
	FName Name; // its pictures are Art/Level/<Name>_Sheet.png
	FString Title;
	int32 Motes = 0; // specks drifting through the air: rain, petals, sparks
	FVector2D MoteSpeed = FVector2D::ZeroVector;
	TArray<FLevelRoom> Rooms; // the first one is always where she starts
};

namespace LevelRegions
{
	constexpr int32 RoomWidth = 20;

	int32 Num();

	// Levels count from 0. After the last region they start over
	const FLevelRegion& Get(int32 LevelIndex);

	// The part of the tale that this place tells, in one line
	FString GetStory(int32 LevelIndex);

	// The nine gates of the Spire are at the end of the tenth level and of every fifth after it. She comes into the next level through an open one
	bool FollowsGate(int32 LevelIndex);

	// The last of the levels before a gate, counted from 1. Gates count from 1 as well
	int32 GetGateLevel(int32 Gate);

	// Any place she can be in. For a Sanctum, LevelIndex is the level she came from
	const FLevelRegion& In(EClimbPlace Place, int32 LevelIndex);
	FString GetStoryIn(EClimbPlace Place, int32 LevelIndex);

	// A stretch with a weak wall high up, and a hidden spring behind it. There are two
	const FLevelRoom& HiddenSpring(int32 Which);

	// Flat ground for a boss
	const FLevelRoom& Arena();
}
