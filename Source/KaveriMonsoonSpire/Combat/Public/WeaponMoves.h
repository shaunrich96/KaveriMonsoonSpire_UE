#pragma once

#include "CoreMinimal.h"
#include "WeaponSystem.h"

// What happens at the moment an attack lands
enum class EMoveEffect : uint8
{
	Shots,       // the weapon's own projectiles
	Swing,       // hits everything within reach in front of her
	Slam,        // like Swing, but all round and along the floor
	Plunge,      // she drops with the bell and slams when she lands
	SoundWave,   // a large wave that passes through enemies
	Vajra,       // a lightning arrow
	Rain,        // drops fall ahead of her
	Toll,        // three round waves that wipe out enemy shots and stun
	LotusWheel,  // lotuses circle her
	LotusRing    // lotuses fly out in all directions
};

// One attack animation and its timing. Times are seconds into the flipbook; the frames are listed in Art/Weapons/README.md
struct FWeaponMove
{
	const TCHAR* Art;            // FB_Arsenal_<Art>, or the bow shot from her own sheet if empty
	EMoveEffect Effect;
	float Strike;                // when it lands
	float FollowThrough;         // how long after that the next attack may cut in
	FVector2D Muzzle;            // where the shot or blow appears in the picture: ahead of her middle, and above it
	float DamageScale = 1.0f;
	float Knockback = 0.0f;
	float WalkSpeed = 1.0f;      // share of her speed on the ground while it plays
	// A repeat that starts while the animation is between these two goes back only to the first
	float RepeatFrom = 0.0f;
	float RepeatUntil = 0.0f;
	bool bHeld = false;
	const TCHAR* RunArt = TEXT(""); // the same attack without her legs, for when she runs

	// Combo counts the attacks in an unbroken row, from 0
	static const FWeaponMove& Pick(EWeaponType Weapon, int32 Combo, bool bInAir, bool bHeldAttack);

	// The lotus attack in the middle of a somersault. It has no picture of its own: she spins on
	static const FWeaponMove& LotusSpin();

	// The landing half of the bell's plunge, played from the moment it touches the floor
	static const FWeaponMove& PlungeLanding();
	static constexpr float PlungeLandingStart = 9.0f / 30.0f;
	static constexpr float PlungeLoopStart = 7.0f / 30.0f; // the frames from here on repeat while she falls
};
