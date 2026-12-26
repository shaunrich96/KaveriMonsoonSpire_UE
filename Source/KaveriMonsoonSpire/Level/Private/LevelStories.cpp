#include "LevelRegions.h"

// One line for each level, shown with its name as she comes in. The nine gates are at the end of levels 10, 15, 20 and so on to 50.
// What stands in the scenery of each place is in Art/Level/source/draw_lore.py
static const TCHAR* const Stories[] = {
	// Outside the gates: the drought
	TEXT("Pilgrims washed their feet here once. The temple tank is dust."),
	TEXT("Everything is still for sale, but the only price anyone takes is water."),
	TEXT("The trees hold their last rain in their leaves and will not share it."),
	TEXT("Stolen water leaks from above and stands here with nowhere to go."),
	TEXT("It looks like home. Only the sea is missing."),
	TEXT("Every rainfall was written down here. The leaves are being scraped blank."),
	TEXT("They dug for water, found spice, and kept on digging."),
	TEXT("The court of the monsoon, still set for a guest who never comes."),
	TEXT("Above the clouds, under a black sun. The gates begin here."),
	TEXT("The first gate. The Drought Asura is waiting behind it."),
	// Behind the first gate: where the stolen water is kept
	TEXT("Behind the first gate the fields are green. This is where the rain went."),
	TEXT("The ships that carried the rain away still lie at their ropes."),
	TEXT("A storm on a chain, let out only when he wishes it."),
	TEXT("The roots drink day and night. None of it reaches the world below."),
	TEXT("The second gate. A thousand steps down to water that nobody may touch."),
	TEXT("He lets the water dry to salt, and calls that keeping it."),
	TEXT("The same steps as below, drowned in what was taken from them."),
	TEXT("A river falls here for ever, and never leaves this place."),
	TEXT("Canals built to bring water home. Now they carry it up."),
	TEXT("The third gate. A whole shore, sunk under the stolen sea."),
	// The hills, where the clouds are caught
	TEXT("Clouds used to rest on these hills. Now they are caught in nets."),
	TEXT("Even the bamboo is made to carry water up the Spire."),
	TEXT("The fireflies remember the way the rain came down."),
	TEXT("Kings who thought they owned the rain left only stones."),
	TEXT("The fourth gate. The forest prayed for rain and was sent fire."),
	TEXT("The wind still looks for the clouds it used to push."),
	TEXT("The spice burns in the rock, and there is nothing to put it out with."),
	TEXT("Jasmine opens at night here, for a dance that has stopped."),
	TEXT("Thunder without rain. He keeps the sound to frighten the hills."),
	TEXT("The fifth gate. Every root of the great banyan is somebody's prayer."),
	// The town that waits for its rain festival
	TEXT("Blue thread for the rain festival, woven year after year, and never worn."),
	TEXT("The Parched buy lamps now, so that nobody sees the empty jars."),
	TEXT("Here the dancers of her own line are carved, all who called the rain."),
	TEXT("Built to guard the water from thieves. Its lord became one."),
	TEXT("The sixth gate. The chariot is ready. It rolls only when it rains."),
	TEXT("The lamps are lit each night for a monsoon that does not come."),
	TEXT("These drums were the thunder's teachers. Nobody may strike them."),
	TEXT("One lamp for each year of drought. There is hardly room to walk."),
	TEXT("They could not scrape every leaf blank, so they set fire to the rest."),
	TEXT("The seventh gate. Temple bells are melted here to forge its seals."),
	// Under the eclipse: what is left when he has drunk
	TEXT("The green fields again, after he drank them."),
	TEXT("No tide has come in since the sun went black."),
	TEXT("The leaves gave up their last rain. It was not enough for him."),
	TEXT("A thousand steps down, and only dust at the bottom."),
	TEXT("The eighth gate. The shadows here play the theft again and again."),
	TEXT("The river she is named for once ran here."),
	TEXT("The guest came at last, and it was the eclipse."),
	TEXT("The fall has stopped. Listen: that is what he wanted."),
	TEXT("Eight gates stand open. The Spire shakes under her feet."),
	TEXT("The ninth gate, and all the rain of the world behind it."),
};

FString LevelRegions::GetStory(int32 LevelIndex)
{
	return Stories[FMath::Max(0, LevelIndex) % UE_ARRAY_COUNT(Stories)];
}

bool LevelRegions::FollowsGate(int32 LevelIndex)
{
	return LevelIndex >= 10 && LevelIndex < Num() && LevelIndex % 5 == 0;
}

int32 LevelRegions::GetGateLevel(int32 Gate)
{
	return 5 + 5 * Gate;
}
