#include "LevelRegions.h"

// The places that are not one of the fifty levels: the courtyard she starts from, and the hidden Monsoon Sanctums. Their rooms stay in this order

namespace
{
	struct FBeside
	{
		FLevelRegion Region;
		FString Story;
	};

	// One for each ten levels
	TArray<FBeside> MakeSanctums()
	{
		const FString Title = TEXT("Monsoon Sanctum");
		TArray<FBeside> Sanctums;

		// Stairs of roots up to a ledge
		Sanctums.Add({{TEXT("SanctumSpring"), Title, 70, FVector2D(-90.0, -1050.0), {
			{{
				TEXT(".............r.r...."),
				TEXT("............#####..."),
				TEXT("......r............."),
				TEXT(".....###............"),
				TEXT("...................."),
				TEXT("...................."),
				TEXT("####################")}},
			{{
				TEXT("....r..............."),
				TEXT("..#####.....r......."),
				TEXT("...........###......"),
				TEXT("...................."),
				TEXT("................r..."),
				TEXT(".......w....c......."),
				TEXT("####################")}}}},
			TEXT("Under the dry stone it still rains. He never found this place.")});

		// Rafts of leaves between the falls
		Sanctums.Add({{TEXT("SanctumFalls"), Title, 80, FVector2D(-60.0, -1200.0), {
			{{
				TEXT(".......r...r...r...."),
				TEXT("...................."),
				TEXT(".....M>>>>>>>>>>>..."),
				TEXT("...................."),
				TEXT("...................."),
				TEXT("####################")}},
			{{
				TEXT(".....r.......r......"),
				TEXT("....###.....###....."),
				TEXT(".........r.........."),
				TEXT("........###........."),
				TEXT("...................."),
				TEXT("......w.......c....."),
				TEXT("####################")}}}},
			TEXT("Pilgrims hid one fall from him, and sang so that he would not hear it.")});

		// Clouds that hold her for a moment
		Sanctums.Add({{TEXT("SanctumMist"), Title, 60, FVector2D(-70.0, -700.0), {
			{{
				TEXT(".....r.....r.....r.."),
				TEXT("....~~~...~~~...~~~."),
				TEXT("...................."),
				TEXT("...................."),
				TEXT("####################")}},
			{{
				TEXT(".........r.r.r......"),
				TEXT("........#######....."),
				TEXT(".....|.............."),
				TEXT(".....|.............."),
				TEXT(".....|.............."),
				TEXT(".....L.....w...c...."),
				TEXT("####################")}}}},
			TEXT("The clouds that got away from the nets come here to rain.")});

		// Terraces of a tank, with pots left as offerings
		Sanctums.Add({{TEXT("SanctumLamps"), Title, 50, FVector2D(-50.0, -950.0), {
			{{
				TEXT("..........r........."),
				TEXT("........#####......."),
				TEXT("...................."),
				TEXT(".....r.........r...."),
				TEXT("....###.......###..."),
				TEXT("...................."),
				TEXT("......p..p..p......."),
				TEXT("####################")}},
			{{
				TEXT("........r..r........"),
				TEXT("......########......"),
				TEXT("...................."),
				TEXT("....##.............."),
				TEXT("....##.........r...."),
				TEXT("....##..w....c......"),
				TEXT("####################")}}}},
			TEXT("Someone lights these lamps every night. The rain never puts them out.")});

		// The highest one
		Sanctums.Add({{TEXT("SanctumLast"), Title, 70, FVector2D(-120.0, -1100.0), {
			{{
				TEXT(".............r......"),
				TEXT("............###....."),
				TEXT(".........r.........."),
				TEXT("........###........."),
				TEXT(".....r.............."),
				TEXT("....###............."),
				TEXT("...................."),
				TEXT("...................."),
				TEXT("####################")}},
			{{
				TEXT("...r................"),
				TEXT("..####.............."),
				TEXT("..........r........."),
				TEXT("........#####......."),
				TEXT("...................."),
				TEXT("................r..."),
				TEXT(".......w....c......."),
				TEXT("####################")}}}},
			TEXT("The last clear pool in the Spire. All the others are his.")});

		return Sanctums;
	}

	const FBeside& Sanctum(int32 LevelIndex)
	{
		static const TArray<FBeside> Sanctums = MakeSanctums();
		return Sanctums[FMath::Clamp(LevelIndex / 10, 0, Sanctums.Num() - 1)];
	}

	const FBeside& Courtyard()
	{
		// The round stone she danced on, and a lamp for each of the nine gates
		static const FBeside Place{{TEXT("Courtyard"), TEXT("Temple Courtyard"), 16, FVector2D(-30.0, 14.0), {
			{{
				TEXT(".............d....g."),
				TEXT("####################")}},
			{{
				TEXT(".g.g.g.g.g.g.g.g...."),
				TEXT("####################")}}}},
			TEXT("Here she learned to dance for the rain. The Spire is waiting.")};
		return Place;
	}

	const FBeside& Beside(EClimbPlace Place, int32 LevelIndex)
	{
		return Place == EClimbPlace::Courtyard ? Courtyard() : Sanctum(LevelIndex);
	}
}

const FLevelRegion& LevelRegions::In(EClimbPlace Place, int32 LevelIndex)
{
	return Place == EClimbPlace::Level ? Get(LevelIndex) : Beside(Place, LevelIndex).Region;
}

FString LevelRegions::GetStoryIn(EClimbPlace Place, int32 LevelIndex)
{
	return Place == EClimbPlace::Level ? GetStory(LevelIndex) : Beside(Place, LevelIndex).Story;
}

const FLevelRoom& LevelRegions::HiddenSpring(int32 Which)
{
	// The chamber's weak wall is on the left in one and on the right in the other
	static const FLevelRoom Rooms[] = {
		{{
			TEXT("........=====......."),
			TEXT("........b...#......."),
			TEXT("........b.s.#......."),
			TEXT(".....########......."),
			TEXT("...................."),
			TEXT("...................."),
			TEXT("####################")}},
		{{
			TEXT(".......=====........"),
			TEXT(".......#...b........"),
			TEXT(".......#.s.b........"),
			TEXT(".......########....."),
			TEXT("...................."),
			TEXT("...................."),
			TEXT("####################")}}};
	return Rooms[FMath::Abs(Which) % UE_ARRAY_COUNT(Rooms)];
}
