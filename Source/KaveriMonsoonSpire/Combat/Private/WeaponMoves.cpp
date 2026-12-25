#include "WeaponMoves.h"

namespace
{
	constexpr float Frame = 1.0f / 30.0f;

	const FWeaponMove BladeCombo[] = {
		{ TEXT("BladeA"), EMoveEffect::Swing, 4 * Frame, 0.12f, { 80, 20 }, 1.0f, 150.0f, 0.4f },
		{ TEXT("BladeB"), EMoveEffect::Swing, 3 * Frame, 0.14f, { 80, 20 }, 1.0f, 150.0f, 0.4f },
		{ TEXT("BladeC"), EMoveEffect::Swing, 5 * Frame, 0.25f, { 110, 30 }, 2.0f, 550.0f, 0.2f },
	};
	const FWeaponMove BladeAir = { TEXT("BladeAir"), EMoveEffect::Swing, 4 * Frame, 0.14f, { 80, 10 }, 1.0f, 150.0f };
	const FWeaponMove BladeHeld = { TEXT("BladeHeld"), EMoveEffect::SoundWave, 10 * Frame, 0.25f, { 110, 20 }, 3.0f, 0.0f, 0.2f, 0, 0, true };

	// She has the bow in hand between the two repeat times, so quick repeat shots only draw the string again
	const FWeaponMove BowShot = { TEXT(""), EMoveEffect::Shots, 12 * Frame, 0.0f, { 75, 44 }, 1.0f, 0.0f, 1.0f, 7 * Frame, 17 * Frame, false, TEXT("BowRun") };
	const FWeaponMove BowAir = { TEXT("BowAir"), EMoveEffect::Shots, 12 * Frame, 0.0f, { 75, 44 }, 1.0f, 0.0f, 1.0f, 7 * Frame, 17 * Frame };
	const FWeaponMove BowHeld = { TEXT("BowHeld"), EMoveEffect::Vajra, 8 * Frame, 0.3f, { 80, 44 }, 3.0f, 0.0f, 0.2f, 0, 0, true };

	const FWeaponMove GourdPour = { TEXT("GourdA"), EMoveEffect::Shots, 5 * Frame, 0.12f, { 80, 45 }, 1.0f, 0.0f, 1.0f, 0, 0, false, TEXT("GourdRun") };
	const FWeaponMove GourdAir = { TEXT("GourdAir"), EMoveEffect::Shots, 5 * Frame, 0.12f, { 80, 45 } };
	const FWeaponMove GourdHeld = { TEXT("GourdHeld"), EMoveEffect::Rain, 8 * Frame, 0.4f, { 0, 120 }, 1.0f, 0.0f, 0.2f, 0, 0, true };

	const FWeaponMove BellSmite = { TEXT("BellA"), EMoveEffect::Slam, 9 * Frame, 0.35f, { 105, -80 }, 1.0f, 900.0f, 0.2f };
	const FWeaponMove BellAir = { TEXT("BellAir"), EMoveEffect::Plunge, 5 * Frame, 0.0f, { 20, -80 }, 1.0f, 900.0f };
	const FWeaponMove BellHeld = { TEXT("BellHeld"), EMoveEffect::Toll, 6 * Frame, 0.4f, { 60, 30 }, 0.67f, 500.0f, 0.2f, 0, 0, true };

	const FWeaponMove LotusFling[] = {
		{ TEXT("LotusA"), EMoveEffect::Shots, 4 * Frame, 0.08f, { 70, 35 }, 1.0f, 0.0f, 1.0f, 0, 0, false, TEXT("LotusRunA") },
		{ TEXT("LotusB"), EMoveEffect::Shots, 4 * Frame, 0.08f, { 80, 35 }, 1.0f, 0.0f, 1.0f, 0, 0, false, TEXT("LotusRunB") },
	};
	const FWeaponMove LotusAir = { TEXT("LotusAir"), EMoveEffect::Shots, 4 * Frame, 0.08f, { 70, 35 } };
	const FWeaponMove LotusSpinRing = { TEXT(""), EMoveEffect::LotusRing, 0.0f, 0.0f, { 0, 0 } };
	const FWeaponMove LotusHeld = { TEXT("LotusHeld"), EMoveEffect::LotusWheel, 8 * Frame, 0.3f, { 0, 0 }, 1.0f, 0.0f, 0.2f, 0, 0, true };
}

const FWeaponMove& FWeaponMove::Pick(EWeaponType Weapon, int32 Combo, bool bInAir, bool bHeldAttack)
{
	switch (Weapon)
	{
	case EWeaponType::ThunderBow:
		return bHeldAttack ? BowHeld : bInAir ? BowAir : BowShot;
	case EWeaponType::MonsoonGourd:
		return bHeldAttack ? GourdHeld : bInAir ? GourdAir : GourdPour;
	case EWeaponType::TempleBell:
		return bHeldAttack ? BellHeld : bInAir ? BellAir : BellSmite;
	case EWeaponType::LotusShuriken:
		return bHeldAttack ? LotusHeld : bInAir ? LotusAir : LotusFling[Combo % UE_ARRAY_COUNT(LotusFling)];
	default:
		return bHeldAttack ? BladeHeld : bInAir ? BladeAir : BladeCombo[Combo % UE_ARRAY_COUNT(BladeCombo)];
	}
}

const FWeaponMove& FWeaponMove::LotusSpin()
{
	return LotusSpinRing;
}

const FWeaponMove& FWeaponMove::PlungeLanding()
{
	return BellSmite;
}
