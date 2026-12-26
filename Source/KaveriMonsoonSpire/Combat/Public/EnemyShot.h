#pragma once

#include "CoreMinimal.h"
#include "EnemyShot.generated.h"

class ABullet;
class UPaperFlipbook;

// What an enemy throws. The pictures come from draw_shots.py and draw_bolts.py in Art/Enemies/source
UENUM(BlueprintType)
enum class EEnemyShot : uint8
{
	Ember,   // burning clay, falls in an arc
	Boulder, // carved granite, falls in an arc
	Wheel,   // a stone chariot wheel that rolls along the floor
	Wisp,    // spirit light, passes through walls
	Eclipse, // a black sun that weaves up and down
	Leaf,    // a page of the Archivist's palm-leaf book, flies straight
	Bubble,  // slow, bobs up and down
	Harpoon, // fast and straight
	Venom,   // falls in an arc
	Flame,   // a short breath of fire
	Beat,    // a drum beat that runs along the floor
	Knife,   // spins, flies straight
	Dust,    // burning dust from a moth's wings, falls
	Fig,     // falls in an arc
	Root,    // a banyan's root, breaks out of the floor
	Pillar   // fire that breaks out of the floor
};

struct FEnemyShot
{
	// Gives a shot its picture, size, movement and the way it breaks. Call after Initialize.
	// False if the art isn't imported: then it still flies the same, but needs AddOrb to be seen
	static bool Dress(ABullet* Bullet, EEnemyShot Kind);

	// The velocity that makes an Ember or Boulder come down on Target. Speed is how fast it covers ground
	static FVector GetLobVelocity(const UWorld* World, const FVector& From, const FVector& Target, float Speed);

	// How far this place is past the left or right edge of the screen. 0 on the screen
	static float GetDistanceOffScreen(const UObject* Context, float X);

	// A picture that plays once at a place, such as Warn, where the floor is about to break open
	static void PlayEffect(UWorld* World, const TCHAR* Name, const FVector& Location);

	// The sound it makes when it is thrown
	static FName GetSound(EEnemyShot Kind);

	// All pictures. Keep them in a UPROPERTY, so that they aren't loaded again for each shot
	static TArray<UPaperFlipbook*> LoadArt();
};
