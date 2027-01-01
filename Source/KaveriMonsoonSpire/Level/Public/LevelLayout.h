#pragma once

#include "CoreMinimal.h"
#include "LevelRegions.h"

// A level put together from its drawings, before anything is built. Blocks are counted from the left and from the lowest row
struct FLevelLayout
{
	FLevelRoom Grid; // all rooms or chambers as one wide drawing
	int32 Width = 0;
	int32 Height = 0;
	int32 Below = 0; // rows under the ground. The ground's own row is at height 0 in the world
	bool bMap = false;
	TBitArray<> Indoors; // blocks with a back wall, row by row from the lowest
	FIntPoint Start = FIntPoint(2, 1);
	FIntPoint Exit = FIntPoint(0, 1);

	// Rooms one after the other on the ground
	static FLevelLayout OfRooms(TConstArrayView<const FLevelRoom*> Rooms);

	// bHidesSpring: whether this climb has a hidden spring here. ArenaRooms: stretches of flat ground after the last chamber
	static FLevelLayout OfMap(const FLevelMap& Map, bool bHidesSpring, int32 ArenaRooms);

	TCHAR At(int32 X, int32 Z) const { return Grid.At(X, Z); }
	bool IsSolid(int32 X, int32 Z) const { return At(X, Z) == TEXT('#') || At(X, Z) == TEXT('='); }
	bool IsIndoors(int32 X, int32 Z) const;

	// For each column, the highest block that belongs to a wide roof or floor. Under it no rain falls
	TArray<int32> FindRoofs() const;

	// Inside a mass of rock, where nobody can ever touch it
	bool IsBuried(int32 X, int32 Z) const;

	// The highest solid block under a height, or -1 over a pit
	int32 TopBelow(int32 X, int32 Z) const;

	// The lowest solid block over a height, or INDEX_NONE
	int32 CeilingAbove(int32 X, int32 Z) const;
};
