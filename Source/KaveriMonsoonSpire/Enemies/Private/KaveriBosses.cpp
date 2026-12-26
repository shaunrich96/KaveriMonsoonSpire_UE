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

	// Charge and Leap. Speed is that of the run, or of the waves where it lands
	FBossAttackPattern Rush(const TCHAR* Name, float Cooldown, float Speed, float Range = 1500.0f)
	{
		FBossAttackPattern Attack = Hit(Name, Cooldown, Range);
		Attack.ProjectileSpeed = Speed;
		return Attack;
	}

	// Rounds of an Eruption come in pairs: a warning, then the blow
	FBossAttackPattern Eruption(float Cooldown, int32 Count, int32 Blows, float Delay = 0.5f)
	{
		return Shots(TEXT("Eruption"), Cooldown, Count, 520.0f, Blows * 2, Delay);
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

	Phase1Attacks = { Shots(TEXT("Wheel"), 3.4f, 10, 330.0f, 2, 0.45f, 18.0f), Hit(TEXT("MeleeCombo"), 2.5f, 260.0f), Hit(TEXT("GroundSlam"), 4.2f, 380.0f) };
	Phase2Attacks = { Shots(TEXT("Wheel"), 2.8f, 12, 350.0f, 3, 0.35f, 10.0f), Hit(TEXT("TeleportStrike"), 2.8f, 260.0f), Shots(TEXT("Shockwave"), 2.4f, 5, 600.0f), Hit(TEXT("GroundSlam"), 2.8f, 420.0f) };
	Phase3Attacks = { Shots(TEXT("Wheel"), 2.4f, 12, 370.0f, 5, 0.28f, 9.0f), Hit(TEXT("MeleeCombo"), 1.5f, 280.0f), Shots(TEXT("Shockwave"), 1.8f, 7, 700.0f), Hit(TEXT("TeleportStrike"), 2.1f, 280.0f) };
	EnragedAttacks = { Shots(TEXT("Wheel"), 1.8f, 12, 420.0f, 7, 0.24f, -9.0f), Hit(TEXT("TeleportStrike"), 1.3f, 300.0f), Hit(TEXT("GroundSlam"), 1.6f, 460.0f) };
}

AArchivist::AArchivist()
{
	ArtName = TEXT("Archivist");
	BossName = TEXT("The Archivist");
	BossTitle = TEXT("Who Unwrites the Rain");
	BossLevel = 6;
	SetBody(this, 60.0f, 160.0f);
	HoverHeight = 35.0f;
	MaxHealth = CurrentHealth = 150;
	TeleportCooldown = 6.0f;
	MoveSpeed = 160.0f;
	ShotKinds = { EEnemyShot::Leaf };
	ShotColors = { FLinearColor(1.0f, 0.75f, 0.3f), FLinearColor(0.1f, 0.6f, 1.0f) };

	Phase1Attacks = { Shots(TEXT("Lanes"), 4.2f, 2, 520.0f, 4, 0.7f), Shots(TEXT("MeteorRain"), 3.8f, 7, 420.0f), Hit(TEXT("MeleeCombo"), 2.5f, 300.0f) };
	Phase2Attacks = { Shots(TEXT("Lanes"), 3.5f, 3, 580.0f, 6, 0.6f), Hit(TEXT("TeleportStrike"), 2.4f, 300.0f), Shots(TEXT("MeteorRain"), 2.8f, 7, 460.0f, 2, 0.8f), Shots(TEXT("Shockwave"), 2.1f, 3, 700.0f, 2, 0.3f) };
	Phase3Attacks = { Shots(TEXT("Lanes"), 3.0f, 3, 640.0f, 8, 0.52f), Shots(TEXT("Wheel"), 2.4f, 14, 350.0f, 2, 0.5f, 13.0f), Hit(TEXT("TeleportStrike"), 1.8f, 300.0f), Shots(TEXT("MeteorRain"), 2.4f, 9, 500.0f, 2, 0.7f) };
	EnragedAttacks = { Shots(TEXT("MeteorRain"), 1.8f, 9, 540.0f, 3, 0.7f), Hit(TEXT("TeleportStrike"), 1.3f, 320.0f), Shots(TEXT("Lanes"), 2.3f, 3, 700.0f, 8, 0.48f) };
}

AEclipseWarden::AEclipseWarden()
{
	ArtName = TEXT("Warden");
	BossName = TEXT("Eclipse Warden");
	BossTitle = TEXT("The Forgotten");
	BossLevel = 9;
	SetBody(this, 75.0f, 170.0f);
	MaxHealth = CurrentHealth = 180;
	bCanTeleport = false;
	MoveSpeed = 230.0f;
	ShotKinds = { EEnemyShot::Eclipse, EEnemyShot::Boulder };
	ShotColors = { FLinearColor(0.6f, 0.2f, 1.0f), FLinearColor(1.0f, 0.7f, 0.15f) };

	Phase1Attacks = { Hit(TEXT("MeleeCombo"), 2.1f, 340.0f), Shots(TEXT("GroundWave"), 3.4f, 1, 480.0f, 2, 0.9f), Shots(TEXT("Shockwave"), 3.4f, 3, 560.0f) };
	Phase2Attacks = { Shots(TEXT("GroundWave"), 2.8f, 1, 540.0f, 3, 0.8f), Hit(TEXT("MeleeCombo"), 1.8f, 340.0f), Shots(TEXT("Wheel"), 3.1f, 16, 330.0f), Hit(TEXT("GroundSlam"), 2.4f, 460.0f) };
	Phase3Attacks = { Shots(TEXT("Wheel"), 2.4f, 16, 350.0f, 2, 0.8f, 11.0f), Shots(TEXT("GroundWave"), 2.4f, 1, 600.0f, 4, 0.75f), Hit(TEXT("MeleeCombo"), 1.2f, 360.0f), Shots(TEXT("Shockwave"), 1.8f, 5, 640.0f, 2, 0.4f) };
	EnragedAttacks = { Hit(TEXT("GroundSlam"), 1.3f, 520.0f), Shots(TEXT("GroundWave"), 2.1f, 1, 680.0f, 5, 0.7f), Shots(TEXT("Wheel"), 1.8f, 18, 370.0f, 3, 0.7f, 10.0f), Hit(TEXT("MeleeCombo"), 1.2f, 360.0f) };
}

ADroughtAsura::ADroughtAsura()
{
	ArtName = TEXT("Asura");
	BossName = TEXT("Drought Asura");
	BossTitle = TEXT("Thief of the Monsoon");
	BossLevel = 10;
	SetBody(this, 80.0f, 190.0f);
	HoverHeight = 25.0f;
	MaxHealth = CurrentHealth = 240;
	TeleportCooldown = 7.0f;
	ShotKinds = { EEnemyShot::Ember, EEnemyShot::Ember, EEnemyShot::Eclipse };
	ShotColors = { FLinearColor(1.0f, 0.35f, 0.03f), FLinearColor(1.0f, 0.08f, 0.02f), FLinearColor(1.0f, 0.75f, 0.2f) };

	Phase1Attacks = { Shots(TEXT("Wheel"), 3.4f, 12, 330.0f, 3, 0.4f, 12.0f), Hit(TEXT("MeleeCombo"), 2.5f, 320.0f), Shots(TEXT("GroundWave"), 3.4f, 1, 500.0f, 3, 0.8f) };
	Phase2Attacks = { Shots(TEXT("MeteorRain"), 3.1f, 9, 460.0f, 2, 0.8f), Hit(TEXT("TeleportStrike"), 2.4f, 320.0f), Shots(TEXT("Lanes"), 3.5f, 3, 580.0f, 6, 0.6f), Hit(TEXT("GroundSlam"), 2.4f, 460.0f) };
	Phase3Attacks = { Shots(TEXT("Wheel"), 2.7f, 12, 370.0f, 6, 0.3f, 8.0f), Shots(TEXT("GroundWave"), 2.4f, 1, 620.0f, 4, 0.7f), Hit(TEXT("TeleportStrike"), 1.8f, 340.0f), Shots(TEXT("MeteorRain"), 2.4f, 11, 520.0f, 2, 0.7f), Shots(TEXT("Shockwave"), 1.8f, 7, 700.0f) };
	EnragedAttacks = { Shots(TEXT("Wheel"), 2.1f, 14, 420.0f, 8, 0.26f, -8.0f), Hit(TEXT("TeleportStrike"), 1.3f, 360.0f), Shots(TEXT("MeteorRain"), 1.8f, 11, 580.0f, 3, 0.6f), Hit(TEXT("GroundSlam"), 1.3f, 520.0f), Shots(TEXT("GroundWave"), 1.8f, 1, 700.0f, 5, 0.6f) };
}

// ---- Levels 11 to 50. Their drawings are at their real size

AOldMudjaw::AOldMudjaw()
{
	ArtName = TEXT("Crocodile");
	SpritePixelScale = 1.0f;
	BossName = TEXT("Old Mudjaw");
	BossTitle = TEXT("Who Drank the Ferry Landing");
	BossLevel = 15;
	SetBody(this, 80.0f, 80.0f);
	MaxHealth = CurrentHealth = 200;
	bCanTeleport = false;
	MoveSpeed = 210.0f;
	ShotKinds = { EEnemyShot::Bubble };
	ShotColors = { FLinearColor(0.2f, 0.7f, 0.9f) };

	Phase1Attacks = { Rush(TEXT("Charge"), 3.2f, 850.0f), Shots(TEXT("Shockwave"), 3.2f, 5, 330.0f), Hit(TEXT("MeleeCombo"), 2.1f, 290.0f), Hit(TEXT("GroundSlam"), 2.8f, 420.0f) };
	Phase2Attacks = { Rush(TEXT("Charge"), 2.6f, 950.0f), Shots(TEXT("MeteorRain"), 3.0f, 7, 420.0f, 2, 0.8f), Hit(TEXT("MeleeCombo"), 1.7f, 290.0f), Shots(TEXT("Shockwave"), 2.4f, 5, 370.0f, 2, 0.5f) };
	Phase3Attacks = { Rush(TEXT("Charge"), 1.7f, 1050.0f), Rush(TEXT("Charge"), 2.4f, 1050.0f), Shots(TEXT("Wheel"), 2.4f, 12, 330.0f, 2, 0.6f, 15.0f), Hit(TEXT("GroundSlam"), 1.7f, 460.0f) };
	EnragedAttacks = { Rush(TEXT("Charge"), 1.4f, 1150.0f), Shots(TEXT("Shockwave"), 1.8f, 7, 420.0f, 2, 0.4f), Hit(TEXT("MeleeCombo"), 1.2f, 310.0f) };
}

AMakara::AMakara()
{
	ArtName = TEXT("Makara");
	SpritePixelScale = 1.0f;
	BossName = TEXT("Makara");
	BossTitle = TEXT("The River That Turned Back");
	BossLevel = 20;
	SetBody(this, 90.0f, 190.0f);
	MaxHealth = CurrentHealth = 240;
	bCanTeleport = false;
	MoveSpeed = 190.0f;
	ShotKinds = { EEnemyShot::Bubble, EEnemyShot::Bubble, EEnemyShot::Harpoon };
	ShotColors = { FLinearColor(0.15f, 0.6f, 0.9f) };
	EruptionKind = EEnemyShot::Pillar;

	Phase1Attacks = { Shots(TEXT("Lanes"), 3.6f, 2, 480.0f, 4, 0.7f), Hit(TEXT("GroundSlam"), 2.8f, 460.0f), Shots(TEXT("Wheel"), 3.2f, 12, 310.0f, 2, 0.6f, 15.0f), Hit(TEXT("MeleeCombo"), 2.1f, 320.0f) };
	Phase2Attacks = { Rush(TEXT("Charge"), 2.8f, 800.0f), Shots(TEXT("MeteorRain"), 2.8f, 9, 440.0f, 2, 0.8f), Hit(TEXT("MeleeCombo"), 1.8f, 330.0f), Shots(TEXT("Lanes"), 3.2f, 3, 540.0f, 6, 0.6f) };
	Phase3Attacks = { Shots(TEXT("Wheel"), 2.4f, 12, 350.0f, 5, 0.32f, 9.0f), Rush(TEXT("Charge"), 2.1f, 920.0f), Hit(TEXT("GroundSlam"), 1.7f, 480.0f), Shots(TEXT("Shockwave"), 1.8f, 7, 600.0f) };
	EnragedAttacks = { Shots(TEXT("MeteorRain"), 1.8f, 11, 520.0f, 3, 0.6f), Rush(TEXT("Charge"), 1.6f, 1050.0f), Shots(TEXT("Wheel"), 1.8f, 14, 390.0f, 6, 0.28f, -9.0f), Hit(TEXT("MeleeCombo"), 1.2f, 340.0f) };
}

AVetala::AVetala()
{
	ArtName = TEXT("Vetala");
	SpritePixelScale = 1.0f;
	BossName = TEXT("Vetala");
	BossTitle = TEXT("Asker of the Last Riddle");
	BossLevel = 25;
	SetBody(this, 70.0f, 165.0f);
	MaxHealth = CurrentHealth = 200;
	TeleportCooldown = 5.0f;
	ShotKinds = { EEnemyShot::Wisp, EEnemyShot::Flame };
	ShotColors = { FLinearColor(0.3f, 1.0f, 0.6f) };
	SummonType = EEnemyType::Ghost;

	Phase1Attacks = { Shots(TEXT("Shockwave"), 2.8f, 5, 480.0f, 2, 0.5f), Hit(TEXT("TeleportStrike"), 2.6f, 290.0f), Hit(TEXT("GroundSlam"), 2.8f, 400.0f), Shots(TEXT("Wheel"), 3.2f, 10, 340.0f, 2, 0.5f, 18.0f) };
	Phase2Attacks = { Shots(TEXT("Summon"), 2.8f, 1, 0.0f), Hit(TEXT("TeleportStrike"), 2.1f, 290.0f), Shots(TEXT("Wheel"), 2.6f, 12, 360.0f, 3, 0.4f, 10.0f), Hit(TEXT("GroundSlam"), 2.0f, 430.0f) };
	Phase3Attacks = { Hit(TEXT("TeleportStrike"), 1.6f, 300.0f), Shots(TEXT("Shockwave"), 1.9f, 7, 580.0f, 2, 0.4f), Shots(TEXT("Summon"), 2.4f, 2, 0.0f), Hit(TEXT("TeleportStrike"), 1.6f, 300.0f), Shots(TEXT("MeteorRain"), 2.4f, 9, 480.0f, 2, 0.7f) };
	EnragedAttacks = { Hit(TEXT("TeleportStrike"), 1.2f, 310.0f), Shots(TEXT("Wheel"), 1.8f, 12, 420.0f, 5, 0.28f, -12.0f), Hit(TEXT("GroundSlam"), 1.3f, 480.0f) };
}

ABanyanMother::ABanyanMother()
{
	ArtName = TEXT("Banyan");
	SpritePixelScale = 1.0f;
	BossName = TEXT("Banyan Mother");
	BossTitle = TEXT("Roots Without Rain");
	BossLevel = 30;
	SetBody(this, 85.0f, 230.0f);
	MaxHealth = CurrentHealth = 240;
	bCanTeleport = false;
	MoveSpeed = 0.0f; // rooted, so everything she does has to reach far
	AttackRange = 1500.0f;
	ShotKinds = { EEnemyShot::Fig, EEnemyShot::Leaf };
	ShotColors = { FLinearColor(0.7f, 0.2f, 0.25f), FLinearColor(0.35f, 0.7f, 0.2f) };
	EruptionKind = EEnemyShot::Root;

	Phase1Attacks = { Eruption(3.4f, 3, 2, 0.6f), Shots(TEXT("Shockwave"), 2.8f, 5, 520.0f), Hit(TEXT("MeleeCombo"), 2.0f, 360.0f), Shots(TEXT("Sweep"), 3.0f, 1, 480.0f, 2, 0.9f), Shots(TEXT("MeteorRain"), 3.2f, 7, 430.0f) };
	Phase2Attacks = { Eruption(3.2f, 4, 3, 0.5f), Hit(TEXT("MeleeCombo"), 1.7f, 370.0f), Shots(TEXT("MeteorRain"), 2.8f, 9, 460.0f, 2, 0.8f), Shots(TEXT("Lanes"), 3.2f, 3, 560.0f, 6, 0.6f) };
	Phase3Attacks = { Eruption(3.0f, 5, 4, 0.42f), Shots(TEXT("Wheel"), 2.4f, 14, 360.0f, 3, 0.5f, 9.0f), Hit(TEXT("MeleeCombo"), 1.4f, 380.0f), Shots(TEXT("Sweep"), 2.2f, 1, 600.0f, 3, 0.75f), Shots(TEXT("Shockwave"), 1.8f, 7, 640.0f, 2, 0.4f) };
	EnragedAttacks = { Eruption(2.4f, 5, 4, 0.36f), Shots(TEXT("MeteorRain"), 1.8f, 11, 540.0f, 3, 0.6f), Hit(TEXT("GroundSlam"), 1.3f, 520.0f), Shots(TEXT("Shockwave"), 1.6f, 7, 720.0f, 2, 0.4f) };
}

AFestivalChariot::AFestivalChariot()
{
	ArtName = TEXT("Chariot");
	SpritePixelScale = 1.0f;
	BossName = TEXT("The Runaway Chariot");
	BossTitle = TEXT("A Festival Nobody Stopped");
	BossLevel = 35;
	SetBody(this, 110.0f, 200.0f);
	MaxHealth = CurrentHealth = 210;
	bCanTeleport = false;
	MoveSpeed = 170.0f;
	ShotKinds = { EEnemyShot::Ember, EEnemyShot::Flame };
	ShotColors = { FLinearColor(1.0f, 0.55f, 0.1f) };
	EruptionKind = EEnemyShot::Pillar;

	Phase1Attacks = { Rush(TEXT("Charge"), 3.2f, 780.0f), Shots(TEXT("Shockwave"), 2.8f, 5, 520.0f), Shots(TEXT("GroundWave"), 3.0f, 1, 480.0f, 2, 0.8f), Shots(TEXT("Wheel"), 3.2f, 12, 320.0f) };
	Phase2Attacks = { Rush(TEXT("Charge"), 2.4f, 900.0f), Shots(TEXT("MeteorRain"), 2.8f, 9, 460.0f, 2, 0.8f), Shots(TEXT("GroundWave"), 2.6f, 1, 540.0f, 3, 0.75f), Shots(TEXT("Lanes"), 3.0f, 3, 560.0f, 5, 0.6f) };
	Phase3Attacks = { Rush(TEXT("Charge"), 1.6f, 1000.0f), Rush(TEXT("Charge"), 2.1f, 1000.0f), Eruption(2.8f, 4, 3, 0.45f), Shots(TEXT("Wheel"), 2.2f, 14, 360.0f, 3, 0.45f, 9.0f) };
	EnragedAttacks = { Rush(TEXT("Charge"), 1.3f, 1120.0f), Shots(TEXT("GroundWave"), 1.8f, 1, 680.0f, 4, 0.65f), Shots(TEXT("MeteorRain"), 1.7f, 11, 560.0f, 3, 0.6f) };
}

ABronzeYali::ABronzeYali()
{
	ArtName = TEXT("BronzeYali");
	SpritePixelScale = 1.0f;
	BossName = TEXT("The Bronze Yali");
	BossTitle = TEXT("Pillar That Learned to Hunt");
	BossLevel = 40;
	SetBody(this, 120.0f, 140.0f);
	MaxHealth = CurrentHealth = 250;
	bCanTeleport = false;
	MoveSpeed = 240.0f;
	ShotKinds = { EEnemyShot::Ember };
	ShotColors = { FLinearColor(1.0f, 0.65f, 0.15f) };
	WaveKind = EEnemyShot::Beat;
	EruptionKind = EEnemyShot::Pillar;

	Phase1Attacks = { Rush(TEXT("Leap"), 3.0f, 480.0f, 1100.0f), Hit(TEXT("MeleeCombo"), 2.0f, 330.0f), Shots(TEXT("Shockwave"), 2.8f, 5, 560.0f), Shots(TEXT("GroundWave"), 2.8f, 1, 500.0f, 2, 0.8f) };
	Phase2Attacks = { Rush(TEXT("Leap"), 2.0f, 540.0f, 1100.0f), Rush(TEXT("Leap"), 2.6f, 540.0f, 1100.0f), Eruption(3.0f, 4, 2, 0.5f), Hit(TEXT("MeleeCombo"), 1.6f, 340.0f), Shots(TEXT("Shockwave"), 2.0f, 5, 620.0f, 2, 0.4f) };
	Phase3Attacks = { Rush(TEXT("Charge"), 2.0f, 1050.0f), Rush(TEXT("Leap"), 1.7f, 600.0f, 1200.0f), Shots(TEXT("Wheel"), 2.4f, 14, 370.0f, 4, 0.36f, 9.0f), Hit(TEXT("MeleeCombo"), 1.3f, 350.0f), Eruption(2.6f, 5, 3, 0.42f) };
	EnragedAttacks = { Rush(TEXT("Leap"), 1.4f, 660.0f, 1200.0f), Rush(TEXT("Charge"), 1.4f, 1180.0f), Shots(TEXT("Shockwave"), 1.5f, 7, 720.0f, 2, 0.35f), Rush(TEXT("Leap"), 1.4f, 660.0f, 1200.0f) };
}

APuppetMaster::APuppetMaster()
{
	ArtName = TEXT("Puppeteer");
	SpritePixelScale = 1.0f;
	BossName = TEXT("The Puppet Master");
	BossTitle = TEXT("Hands Behind the Lamp Screen");
	BossLevel = 45;
	SetBody(this, 85.0f, 200.0f);
	MaxHealth = CurrentHealth = 220;
	TeleportCooldown = 6.0f;
	MoveSpeed = 170.0f;
	ShotKinds = { EEnemyShot::Knife };
	ShotColors = { FLinearColor(1.0f, 0.7f, 0.2f) };
	SummonType = EEnemyType::Puppet;

	Phase1Attacks = { Shots(TEXT("Shockwave"), 2.6f, 5, 580.0f), Shots(TEXT("Summon"), 2.6f, 1, 0.0f), Hit(TEXT("MeleeCombo"), 2.0f, 330.0f), Shots(TEXT("MeteorRain"), 3.0f, 9, 460.0f) };
	Phase2Attacks = { Shots(TEXT("Lanes"), 3.0f, 3, 600.0f, 6, 0.58f), Hit(TEXT("TeleportStrike"), 2.0f, 320.0f), Shots(TEXT("Summon"), 2.4f, 2, 0.0f), Shots(TEXT("MeteorRain"), 2.6f, 9, 480.0f, 2, 0.8f) };
	Phase3Attacks = { Shots(TEXT("Wheel"), 2.4f, 14, 380.0f, 5, 0.32f, 8.0f), Hit(TEXT("TeleportStrike"), 1.6f, 330.0f), Shots(TEXT("Summon"), 2.2f, 2, 0.0f), Shots(TEXT("Lanes"), 2.6f, 3, 680.0f, 8, 0.5f) };
	EnragedAttacks = { Hit(TEXT("TeleportStrike"), 1.2f, 340.0f), Shots(TEXT("Shockwave"), 1.5f, 7, 740.0f, 2, 0.35f), Shots(TEXT("MeteorRain"), 1.7f, 11, 580.0f, 3, 0.6f), Shots(TEXT("Summon"), 1.8f, 2, 0.0f) };
}

AEclipseSerpent::AEclipseSerpent()
{
	ArtName = TEXT("Serpent");
	SpritePixelScale = 1.0f;
	BossName = TEXT("The Eclipse Serpent");
	BossTitle = TEXT("Swallower of the Last Monsoon");
	BossLevel = 50;
	SetBody(this, 110.0f, 210.0f);
	MaxHealth = CurrentHealth = 280;
	bCanTeleport = false;
	MoveSpeed = 210.0f;
	ShotKinds = { EEnemyShot::Eclipse, EEnemyShot::Flame, EEnemyShot::Eclipse };
	ShotColors = { FLinearColor(0.55f, 0.15f, 1.0f), FLinearColor(1.0f, 0.6f, 0.1f) };
	WaveKind = EEnemyShot::Beat;
	EruptionKind = EEnemyShot::Pillar;
	SummonType = EEnemyType::Moth;

	Phase1Attacks = { Shots(TEXT("Wheel"), 3.0f, 14, 340.0f, 3, 0.4f, 9.0f), Rush(TEXT("Charge"), 2.8f, 900.0f), Eruption(3.0f, 4, 2, 0.55f), Hit(TEXT("MeleeCombo"), 1.9f, 340.0f) };
	Phase2Attacks = { Shots(TEXT("MeteorRain"), 2.6f, 10, 480.0f, 2, 0.75f), Rush(TEXT("Charge"), 2.2f, 1000.0f), Shots(TEXT("Lanes"), 3.0f, 3, 600.0f, 6, 0.56f), Hit(TEXT("GroundSlam"), 1.8f, 500.0f), Shots(TEXT("Summon"), 2.4f, 1, 0.0f) };
	Phase3Attacks = { Eruption(2.6f, 5, 4, 0.4f), Shots(TEXT("Wheel"), 2.4f, 14, 390.0f, 6, 0.3f, 8.0f), Rush(TEXT("Charge"), 1.7f, 1100.0f), Shots(TEXT("GroundWave"), 2.0f, 1, 640.0f, 4, 0.68f), Hit(TEXT("MeleeCombo"), 1.3f, 350.0f) };
	EnragedAttacks = { Shots(TEXT("Wheel"), 1.8f, 16, 430.0f, 8, 0.26f, -8.0f), Rush(TEXT("Charge"), 1.3f, 1200.0f), Eruption(2.0f, 5, 4, 0.36f), Shots(TEXT("MeteorRain"), 1.7f, 11, 600.0f, 3, 0.6f), Hit(TEXT("GroundSlam"), 1.2f, 540.0f) };
}
