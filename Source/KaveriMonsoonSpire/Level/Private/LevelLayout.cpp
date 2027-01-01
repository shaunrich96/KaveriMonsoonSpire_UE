#include "LevelLayout.h"

FLevelLayout FLevelLayout::OfRooms(TConstArrayView<const FLevelRoom*> Rooms)
{
	FLevelLayout Layout;
	Layout.Width = Rooms.Num() * LevelRegions::RoomWidth;
	for (const FLevelRoom* Room : Rooms)
	{
		Layout.Height = FMath::Max(Layout.Height, Room->Rows.Num());
	}
	for (int32 Z = Layout.Height - 1; Z >= 0; --Z)
	{
		FString& Row = Layout.Grid.Rows.AddDefaulted_GetRef();
		for (const FLevelRoom* Room : Rooms)
		{
			for (int32 X = 0; X < LevelRegions::RoomWidth; ++X)
			{
				Row.AppendChar(Room->At(X, Z));
			}
		}
	}
	Layout.Indoors.Init(false, Layout.Width * Layout.Height);
	Layout.Exit = FIntPoint(Layout.Width - 2, 1);
	return Layout;
}

FLevelLayout FLevelLayout::OfMap(const FLevelMap& Map, bool bHidesSpring, int32 ArenaRooms)
{
	constexpr int32 Wide = LevelRegions::RoomWidth;
	constexpr int32 High = LevelRegions::ChamberHeight;
	const int32 Across = Map.Plan[0].Len();
	const int32 Up = Map.Plan.Num();

	FLevelLayout Layout;
	Layout.bMap = true;
	Layout.Width = (Across + ArenaRooms) * Wide;
	Layout.Height = Up * High;
	Layout.Below = Map.RowsBelow * High;
	Layout.Indoors.Init(false, Layout.Width * Layout.Height);
	Layout.Exit = FIntPoint(Layout.Width - 2, Layout.Below + 1);

	FString Empty;
	for (int32 X = 0; X < Layout.Width; ++X)
	{
		Empty.AppendChar(TEXT('.'));
	}
	Layout.Grid.Rows.Init(Empty, Layout.Height);
	const auto Set = [&Layout](int32 X, int32 Z, TCHAR Mark) { Layout.Grid.Rows[Layout.Height - 1 - Z][X] = Mark; };

	// One drawing for each letter, so that a letter used twice looks the same
	TMap<TCHAR, const FLevelRoom*> Picked;
	TCHAR SpringIn = 0;
	const auto HasSpring = [](const FLevelRoom& Room) { return Room.Rows.ContainsByPredicate([](const FString& Row) { return Row.Contains(TEXT("s"), ESearchCase::CaseSensitive); }); };
	if (bHidesSpring)
	{
		for (const TPair<TCHAR, TArray<FLevelRoom>>& Chamber : Map.Chambers)
		{
			SpringIn = Chamber.Value.ContainsByPredicate(HasSpring) ? Chamber.Key : SpringIn;
		}
	}
	for (const TPair<TCHAR, TArray<FLevelRoom>>& Chamber : Map.Chambers)
	{
		TArray<const FLevelRoom*> Choice;
		for (const FLevelRoom& Room : Chamber.Value)
		{
			if (HasSpring(Room) == (Chamber.Key == SpringIn))
			{
				Choice.Add(&Room);
			}
		}
		Picked.Add(Chamber.Key, Choice[FMath::RandRange(0, Choice.Num() - 1)]);
	}

	for (int32 PlanZ = 0; PlanZ < Up; ++PlanZ)
	{
		for (int32 PlanX = 0; PlanX < Across + ArenaRooms; ++PlanX)
		{
			const TCHAR Letter = PlanX < Across ? Map.Plan[Up - 1 - PlanZ][PlanX] : TEXT('.');
			const bool bGround = PlanX >= Across && PlanZ <= Map.RowsBelow; // under a boss
			for (int32 Z = 0; Z < High; ++Z)
			{
				for (int32 X = 0; X < Wide; ++X)
				{
					const int32 AtX = PlanX * Wide + X;
					const int32 AtZ = PlanZ * High + Z;
					if (Letter == TEXT('#') || (bGround && (PlanZ < Map.RowsBelow || Z == 0)))
					{
						Set(AtX, AtZ, TEXT('#'));
					}
					if (const FLevelRoom* const* Room = Picked.Find(Letter))
					{
						TCHAR Mark = (*Room)->At(X, Z);
						Layout.Indoors[AtZ * Layout.Width + AtX] = FChar::IsUpper(Letter) && Mark != TEXT(':');
						if (Mark == TEXT('@'))
						{
							Layout.Start = FIntPoint(AtX, AtZ);
						}
						if (Mark == TEXT('X'))
						{
							Layout.Exit = FIntPoint(AtX, AtZ);
						}
						Mark = Mark == TEXT(':') || Mark == TEXT('@') || Mark == TEXT('X') ? TEXT('.') : Mark;
						Set(AtX, AtZ, Mark);
					}
				}
			}
		}
	}
	// The back wall of a hall reaches up behind the floor that is its ceiling
	for (int32 Z = High; Z < Layout.Height; Z += High)
	{
		for (int32 X = 0; X < Layout.Width; ++X)
		{
			Layout.Indoors[Z * Layout.Width + X] = Layout.Indoors[Z * Layout.Width + X] || Layout.Indoors[(Z - 1) * Layout.Width + X];
		}
	}
	return Layout;
}

bool FLevelLayout::IsIndoors(int32 X, int32 Z) const
{
	return X >= 0 && X < Width && Z >= 0 && Z < Height && Indoors[Z * Width + X];
}

TArray<int32> FLevelLayout::FindRoofs() const
{
	constexpr int32 AtLeast = 8; // blocks wide. The rain goes past anything less
	TArray<int32> Roofs;
	Roofs.Init(0, Width);
	for (int32 Z = 1; Z < Height; ++Z)
	{
		for (int32 X = 0; X < Width; ++X)
		{
			int32 End = X;
			while (End < Width && IsSolid(End, Z))
			{
				++End;
			}
			for (int32 At = X; At < End && End - X >= AtLeast; ++At)
			{
				Roofs[At] = Z;
			}
			X = FMath::Max(X, End);
		}
	}
	// A hole in a roof lets in only what falls straight through, and that is next to nothing
	for (int32 X = 1; X + 1 < Width; ++X)
	{
		if (IsIndoors(X, Roofs[X] + 1))
		{
			Roofs[X] = FMath::Max(Roofs[X], Roofs[X - 1]);
		}
	}
	return Roofs;
}

bool FLevelLayout::IsBuried(int32 X, int32 Z) const
{
	if (!bMap || Z == 0)
		return false;

	for (int32 Side = -1; Side <= 1; ++Side)
	{
		for (int32 Up = -1; Up <= 1; ++Up)
		{
			const bool bOutside = X + Side < 0 || X + Side >= Width;
			if (!bOutside && !IsSolid(X + Side, Z + Up))
				return false;
		}
	}
	return true;
}

int32 FLevelLayout::TopBelow(int32 X, int32 Z) const
{
	while (Z >= 0 && !IsSolid(X, Z))
	{
		--Z;
	}
	return Z;
}

int32 FLevelLayout::CeilingAbove(int32 X, int32 Z) const
{
	for (; Z < Height; ++Z)
	{
		if (IsSolid(X, Z))
			return Z;
	}
	return INDEX_NONE;
}
