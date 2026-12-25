#include "KaveriBosses.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"

namespace
{
	FBossAttackPattern Hit(const TCHAR* Name, float Cooldown, float Range)
	{
		FBossAttackPattern Attack;
		Attack.AttackName = Name;
		Attack.Cooldown = Cooldown;
		Attack.Range = Range;
		Attack.Damage = 1.0f;
		return Attack;
	}

	FBossAttackPattern Shots(const TCHAR* Name, float Cooldown, int32 Count, float Speed, int32 Volleys = 1, float VolleyDelay = 0.3f, float VolleyTurn = 0.0f)
	{
		FBossAttackPattern Attack = Hit(Name, Cooldown, 1500.0f);
		Attack.ProjectileCount = Count;
		Attack.ProjectileSpeed = Speed;
		Attack.Volleys = Volleys;
		Attack.VolleyDelay = VolleyDelay;
		Attack.VolleyTurn = VolleyTurn;
		return Attack;
	}

	// The shape her weapons hit. Wide enough for the body, not for the arms and weapons
	void SetBody(AKaveriBoss* Boss, float Radius, float HalfHeight)
	{
		Boss->GetCapsuleComponent()->SetCapsuleSize(Radius, HalfHeight);
		Boss->Placeholder->SetRelativeScale3D(FVector(Radius / 50.0f, 0.65f, HalfHeight / 50.0f));
		Boss->AttackWarningColor = FLinearColor(1.0f, 0.86f, 0.6f, 1.0f); // the moves are drawn, so a hint is enough
	}
}

AYakshaGatekeeper::AYakshaGatekeeper()
{
	ArtName = TEXT("Yaksha");
	BossName = TEXT("Yaksha Gatekeeper");
	BossTitle = TEXT("Keeper of the Canopy");
	BossLevel = 3;
	SetBody(this, 70.0f, 160.0f);
	HoverHeight = 45.0f;
	MaxHealth = CurrentHealth = 120;
	ShotKinds = { EEnemyShot::Ember, EEnemyShot::Eclipse };
	ShotColors = { FLinearColor(1.0f, 0.5f, 0.05f), FLinearColor(0.55f, 0.15f, 1.0f), FLinearColor(1.0f, 0.08f, 0.05f) };

	Phase1Attacks = { Shots(TEXT("Wheel"), 4.0f, 10, 300.0f, 2, 0.45f, 18.0f), Hit(TEXT("MeleeCombo"), 3.0f, 260.0f), Hit(TEXT("GroundSlam"), 5.0f, 380.0f) };
	Phase2Attacks = { Shots(TEXT("Wheel"), 4.0f, 12, 320.0f, 3, 0.35f, 10.0f), Hit(TEXT("TeleportStrike"), 4.0f, 260.0f), Shots(TEXT("Shockwave"), 3.5f, 5, 600.0f), Hit(TEXT("GroundSlam"), 4.0f, 420.0f) };
	Phase3Attacks = { Shots(TEXT("Wheel"), 4.0f, 12, 340.0f, 5, 0.28f, 9.0f), Hit(TEXT("MeleeCombo"), 2.5f, 280.0f), Shots(TEXT("Shockwave"), 3.0f, 7, 700.0f), Hit(TEXT("TeleportStrike"), 3.5f, 280.0f) };
	EnragedAttacks = { Shots(TEXT("Wheel"), 3.5f, 12, 380.0f, 7, 0.24f, -9.0f), Hit(TEXT("TeleportStrike"), 2.5f, 300.0f), Hit(TEXT("GroundSlam"), 3.0f, 460.0f) };
}

AArchivist::AArchivist()
{
	ArtName = TEXT("Archivist");
	BossName = TEXT("The Archivist");
	BossTitle = TEXT("Who Unwrites the Rain");
	BossLevel = 6;
	SetBody(this, 60.0f, 160.0f);
	HoverHeight = 35.0f;
	MaxHealth = CurrentHealth = 140;
	TeleportCooldown = 6.0f;
	MoveSpeed = 120.0f;
	ShotKinds = { EEnemyShot::Leaf };
	ShotColors = { FLinearColor(1.0f, 0.75f, 0.3f), FLinearColor(0.1f, 0.6f, 1.0f) };

	Phase1Attacks = { Shots(TEXT("Lanes"), 5.0f, 2, 520.0f, 4, 0.7f), Shots(TEXT("MeteorRain"), 4.5f, 7, 420.0f), Hit(TEXT("MeleeCombo"), 3.0f, 300.0f) };
	Phase2Attacks = { Shots(TEXT("Lanes"), 5.0f, 3, 580.0f, 6, 0.6f), Hit(TEXT("TeleportStrike"), 3.5f, 300.0f), Shots(TEXT("MeteorRain"), 4.0f, 7, 460.0f, 2, 0.8f), Shots(TEXT("Shockwave"), 3.0f, 3, 700.0f, 2, 0.3f) };
	Phase3Attacks = { Shots(TEXT("Lanes"), 5.0f, 3, 640.0f, 8, 0.52f), Shots(TEXT("Wheel"), 4.0f, 14, 320.0f, 2, 0.5f, 13.0f), Hit(TEXT("TeleportStrike"), 3.0f, 300.0f), Shots(TEXT("MeteorRain"), 4.0f, 9, 500.0f, 2, 0.7f) };
	EnragedAttacks = { Shots(TEXT("MeteorRain"), 3.5f, 9, 540.0f, 3, 0.7f), Hit(TEXT("TeleportStrike"), 2.5f, 320.0f), Shots(TEXT("Lanes"), 4.5f, 3, 700.0f, 8, 0.48f) };
}

AEclipseWarden::AEclipseWarden()
{
	ArtName = TEXT("Warden");
	BossName = TEXT("Eclipse Warden");
	BossTitle = TEXT("The Forgotten");
	BossLevel = 9;
	SetBody(this, 75.0f, 170.0f);
	MaxHealth = CurrentHealth = 160;
	bCanTeleport = false;
	MoveSpeed = 190.0f;
	ShotKinds = { EEnemyShot::Eclipse, EEnemyShot::Boulder };
	ShotColors = { FLinearColor(0.6f, 0.2f, 1.0f), FLinearColor(1.0f, 0.7f, 0.15f) };

	Phase1Attacks = { Hit(TEXT("MeleeCombo"), 2.5f, 340.0f), Shots(TEXT("GroundWave"), 4.0f, 1, 480.0f, 2, 0.9f), Shots(TEXT("Shockwave"), 4.0f, 3, 560.0f) };
	Phase2Attacks = { Shots(TEXT("GroundWave"), 4.0f, 1, 540.0f, 3, 0.8f), Hit(TEXT("MeleeCombo"), 2.5f, 340.0f), Shots(TEXT("Wheel"), 4.5f, 16, 300.0f), Hit(TEXT("GroundSlam"), 3.5f, 460.0f) };
	Phase3Attacks = { Shots(TEXT("Wheel"), 4.0f, 16, 320.0f, 2, 0.8f, 11.0f), Shots(TEXT("GroundWave"), 4.0f, 1, 600.0f, 4, 0.75f), Hit(TEXT("MeleeCombo"), 2.0f, 360.0f), Shots(TEXT("Shockwave"), 3.0f, 5, 640.0f, 2, 0.4f) };
	EnragedAttacks = { Hit(TEXT("GroundSlam"), 2.5f, 520.0f), Shots(TEXT("GroundWave"), 4.0f, 1, 680.0f, 5, 0.7f), Shots(TEXT("Wheel"), 3.5f, 18, 340.0f, 3, 0.7f, 10.0f), Hit(TEXT("MeleeCombo"), 2.0f, 360.0f) };
}

ADroughtAsura::ADroughtAsura()
{
	ArtName = TEXT("Asura");
	BossName = TEXT("Drought Asura");
	BossTitle = TEXT("Thief of the Monsoon");
	BossLevel = 10;
	SetBody(this, 80.0f, 190.0f);
	HoverHeight = 25.0f;
	MaxHealth = CurrentHealth = 200;
	TeleportCooldown = 7.0f;
	ShotKinds = { EEnemyShot::Ember, EEnemyShot::Ember, EEnemyShot::Eclipse };
	ShotColors = { FLinearColor(1.0f, 0.35f, 0.03f), FLinearColor(1.0f, 0.08f, 0.02f), FLinearColor(1.0f, 0.75f, 0.2f) };

	Phase1Attacks = { Shots(TEXT("Wheel"), 4.0f, 12, 300.0f, 3, 0.4f, 12.0f), Hit(TEXT("MeleeCombo"), 3.0f, 320.0f), Shots(TEXT("GroundWave"), 4.0f, 1, 500.0f, 3, 0.8f) };
	Phase2Attacks = { Shots(TEXT("MeteorRain"), 4.5f, 9, 460.0f, 2, 0.8f), Hit(TEXT("TeleportStrike"), 3.5f, 320.0f), Shots(TEXT("Lanes"), 5.0f, 3, 580.0f, 6, 0.6f), Hit(TEXT("GroundSlam"), 3.5f, 460.0f) };
	Phase3Attacks = { Shots(TEXT("Wheel"), 4.5f, 12, 340.0f, 6, 0.3f, 8.0f), Shots(TEXT("GroundWave"), 4.0f, 1, 620.0f, 4, 0.7f), Hit(TEXT("TeleportStrike"), 3.0f, 340.0f), Shots(TEXT("MeteorRain"), 4.0f, 11, 520.0f, 2, 0.7f), Shots(TEXT("Shockwave"), 3.0f, 7, 700.0f) };
	EnragedAttacks = { Shots(TEXT("Wheel"), 4.0f, 14, 380.0f, 8, 0.26f, -8.0f), Hit(TEXT("TeleportStrike"), 2.5f, 360.0f), Shots(TEXT("MeteorRain"), 3.5f, 11, 580.0f, 3, 0.6f), Hit(TEXT("GroundSlam"), 2.5f, 520.0f), Shots(TEXT("GroundWave"), 3.5f, 1, 700.0f, 5, 0.6f) };
}
