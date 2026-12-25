#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Bullet.h"
#include "KaveriBosses.h"
#include "PaperFlipbookComponent.h"
#include "Components/CapsuleComponent.h"
#include "EngineUtils.h"
#include "PowerUp.h"
#include "WeaponSystem.h"

using KaveriPlayTests::FPlay;

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriWalkTest, "Kaveri.Play.Walk", KaveriPlayTests::Flags)
bool FKaveriWalkTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	P->Press(EKeys::D);
	P->Wait(0.6f);
	P->Do([this]()
	{
		TestTrue(TEXT("D moves her right"), FPlay::Kaveri()->GetActorLocation().X > 100.0f);
		TestNearlyEqual(TEXT("She reaches her walk speed"), FPlay::Kaveri()->GetVelocity().X, 320.0, 10.0);
		TestTrue(TEXT("She faces right"), FPlay::Kaveri()->bFacingRight);
		TestTrue(TEXT("The run animation plays"), FPlay::Kaveri()->CurrentAnim == EKaveriAnim::Sprint);
	});
	P->Release(EKeys::D);
	P->Wait(0.5f);
	P->Do([this]()
	{
		TestNearlyEqual(TEXT("She stops when the key is let go"), FPlay::Kaveri()->GetVelocity().X, 0.0, 1.0);
	});

	P->Press(EKeys::A);
	P->Wait(0.6f);
	P->Do([this]()
	{
		TestNearlyEqual(TEXT("A walks her left"), FPlay::Kaveri()->GetVelocity().X, -320.0, 10.0);
		TestFalse(TEXT("She faces left"), FPlay::Kaveri()->bFacingRight);
	});
	P->Release(EKeys::A);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriJumpTest, "Kaveri.Play.Jump", KaveriPlayTests::Flags)
bool FKaveriJumpTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	P->Do([P]() { P->StartZ = FPlay::Kaveri()->GetActorLocation().Z; });
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("the space bar lifts her off the floor"), 0.5f, []() { return !FPlay::OnGround(); });
	P->Until(TEXT("she lands again"), 3.0f, [P]()
	{
		P->PeakZ = FMath::Max(P->PeakZ, static_cast<float>(FPlay::Kaveri()->GetActorLocation().Z));
		return FPlay::OnGround();
	});
	P->Do([this, P]()
	{
		const float Height = P->PeakZ - P->StartZ;
		TestTrue(FString::Printf(TEXT("The jump is high enough to be useful, over 100 (was %.0f)"), Height), Height > 100.0f);
	});
	P->Wait(0.3f);
	P->Do([this]() { TestTrue(TEXT("One press gives one jump"), FPlay::OnGround()); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriDashTest, "Kaveri.Play.Dash", KaveriPlayTests::Flags)
bool FKaveriDashTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	P->Do([P]() { P->StartX = FPlay::Kaveri()->GetActorLocation().X; });
	P->Tap(EKeys::X);
	P->Do([this]()
	{
		TestTrue(TEXT("X starts a dash"), FPlay::Kaveri()->bIsDashing);
		TestTrue(TEXT("The dash is much faster than walking"), FPlay::Kaveri()->GetVelocity().X > 1000.0f);
	});
	P->Until(TEXT("the dash ends by itself"), 0.3f, []() { return !FPlay::Kaveri()->bIsDashing; });
	P->Do([this, P]()
	{
		TestTrue(TEXT("The dash covers ground"), FPlay::Kaveri()->GetActorLocation().X - P->StartX > 200.0f);
	});
	P->Tap(EKeys::X);
	P->Do([this]() { TestFalse(TEXT("She can't dash again straight away"), FPlay::Kaveri()->bIsDashing); });
	P->Wait(0.5f);
	P->Tap(EKeys::X);
	P->Do([this]() { TestTrue(TEXT("She can dash again after the cooldown"), FPlay::Kaveri()->bIsDashing); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSprintTest, "Kaveri.Play.HoldDashToSprint", KaveriPlayTests::Flags)
bool FKaveriSprintTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	const auto Sprints = [this, P](const TCHAR* What, float Speed)
	{
		P->Do([this, What = FString(What), Speed]()
		{
			TestNearlyEqual(What + TEXT(": her speed"), FPlay::Kaveri()->GetVelocity().X, static_cast<double>(Speed), 15.0);
			TestTrue(What + TEXT(": the trail shows only while she sprints"), FPlay::Kaveri()->AfterImages[0]->IsVisible() == (FMath::Abs(Speed) > 400.0f));
		});
	};
	P->Press(EKeys::X);
	P->Wait(0.8f);
	P->Do([this]() { TestFalse(TEXT("The dash itself is over"), FPlay::Kaveri()->bIsDashing); });
	Sprints(TEXT("Holding only dash"), 640.0f);
	P->Press(EKeys::A);
	P->Wait(0.8f);
	Sprints(TEXT("Turning round"), -640.0f);

	P->Tap(EKeys::SpaceBar);
	P->Wait(0.3f);
	P->Do([this]()
	{
		TestFalse(TEXT("She can jump out of it"), FPlay::OnGround());
		TestTrue(TEXT("A sprinting jump keeps its speed"), FPlay::Kaveri()->GetVelocity().X < -600.0f);
	});
	P->Until(TEXT("she lands"), 3.0f, []() { return FPlay::OnGround(); });
	P->Wait(0.05f);
	Sprints(TEXT("Straight after landing"), -640.0f);

	P->Release(EKeys::X);
	P->Wait(0.5f);
	Sprints(TEXT("Letting go of dash"), -320.0f);
	P->Release(EKeys::A);
	P->Wait(0.5f);
	Sprints(TEXT("Letting go of everything"), 0.0f);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriAirDashTest, "Kaveri.Play.AirDash", KaveriPlayTests::Flags)
bool FKaveriAirDashTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	// High enough to still be falling after the dash cooldown
	auto DropHer = [P]()
	{
		P->Do([]() { FPlay::Kaveri()->StartLevelAt(FVector(0.0f, 0.0f, KaveriPlayTests::FloorZ + 2500.0f)); });
		P->Wait(0.1f);
	};

	DropHer();
	P->Tap(EKeys::X);
	P->Do([this]() { TestTrue(TEXT("She can dash in the air"), FPlay::Kaveri()->bIsDashing); });
	P->Wait(0.6f);
	P->Tap(EKeys::X);
	P->Do([this]()
	{
		TestFalse(TEXT("She is still in the air for the second try"), FPlay::OnGround());
		TestFalse(TEXT("She only gets one dash per jump"), FPlay::Kaveri()->bIsDashing);
	});
	P->Until(TEXT("she lands"), 3.0f, []() { return FPlay::OnGround(); });
	P->Wait(0.6f);

	DropHer();
	P->Tap(EKeys::X);
	P->Do([this]() { TestTrue(TEXT("Landing gives the air dash back"), FPlay::Kaveri()->bIsDashing); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriMeleeTest, "Kaveri.Play.VeenaBlade", KaveriPlayTests::Flags)
bool FKaveriMeleeTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 110.0f, false);
	P->Tap(EKeys::Z);
	P->Do([this]() { TestTrue(TEXT("The attack animation plays"), FPlay::Kaveri()->CurrentAnim == EKaveriAnim::Attack); });
	P->Until(TEXT("Z hurts an enemy beside her"), 1.5f, [P]() { return P->Enemy->CurrentHealth < 5; });
	P->Wait(0.5f);
	P->Do([this, P]() { TestEqual(TEXT("One press does one hit of 1 damage"), P->Enemy->CurrentHealth, 4); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBowTest, "Kaveri.Play.ThunderBow", KaveriPlayTests::Flags)
bool FKaveriBowTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->OwnSkill(TEXT("wbow"));
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 600.0f, false);
	P->Tap(EKeys::Two);
	P->Do([P]() { P->Enemy->CurrentHealth = 50; });
	P->Wait(1.2f); // the first attack right after a switch is stronger
	P->Tap(EKeys::Z);
	P->Until(TEXT("an arrow reaches an enemy further off"), 2.0f, [P]() { return P->Enemy->CurrentHealth < 50; });
	P->Wait(0.5f);
	P->Do([this, P]() { TestEqual(TEXT("Three arrows do 2 damage each, once"), P->Enemy->CurrentHealth, 44); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriWeaponKeysTest, "Kaveri.Play.WeaponKeys", KaveriPlayTests::Flags)
bool FKaveriWeaponKeysTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	P->Tap(EKeys::Two);
	P->Do([this]()
	{
		TestTrue(TEXT("A weapon she hasn't bought stays locked"), FPlay::Kaveri()->WeaponSystem->CurrentWeapon == EWeaponType::VeenaBlade);
	});
	P->OwnSkill(TEXT("wbow"));
	P->OwnSkill(TEXT("wgourd"));
	P->OwnSkill(TEXT("wbell"));
	P->OwnSkill(TEXT("wlotus"));

	// Ends on 1, because she already holds that weapon at the start
	const TArray<TPair<FKey, EWeaponType>> Keys = {
		{EKeys::Two, EWeaponType::ThunderBow},
		{EKeys::Three, EWeaponType::MonsoonGourd},
		{EKeys::Four, EWeaponType::TempleBell},
		{EKeys::Five, EWeaponType::LotusShuriken},
		{EKeys::One, EWeaponType::VeenaBlade},
	};
	for (const TPair<FKey, EWeaponType>& Pair : Keys)
	{
		P->Tap(Pair.Key);
		P->Do([this, Pair]()
		{
			TestTrue(FString::Printf(TEXT("Key %s picks its weapon"), *Pair.Key.ToString()), FPlay::Kaveri()->WeaponSystem->CurrentWeapon == Pair.Value);
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPauseTest, "Kaveri.Play.PauseAndSkillTree", KaveriPlayTests::Flags)
bool FKaveriPauseTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	const TArray<TPair<FKey, EGameState>> Keys = {
		{EKeys::Escape, EGameState::Paused},
		{EKeys::S, EGameState::SkillTree},
	};
	for (const TPair<FKey, EGameState>& Pair : Keys)
	{
		const FString Name = Pair.Key.ToString();
		P->Tap(Pair.Key);
		P->Do([this, Pair, Name]()
		{
			TestTrue(Name + TEXT(" opens its screen"), FPlay::Game()->CurrentGameState == Pair.Value);
			TestTrue(Name + TEXT(" stops the game"), FPlay::World()->IsPaused());
		});
		P->Tap(Pair.Key);
		P->Do([this, Pair, Name]()
		{
			TestFalse(Name + TEXT(" closes its screen again"), FPlay::Game()->CurrentGameState == Pair.Value);
			TestFalse(Name + TEXT(" lets the game go on"), FPlay::World()->IsPaused());
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPowerUpTest, "Kaveri.Play.TimedPowerUps", KaveriPlayTests::Flags)
bool FKaveriPowerUpTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	auto PickUpAll = [P]()
	{
		P->Do([]()
		{
			for (EPowerUpType Type : {EPowerUpType::RapidFire, EPowerUpType::SpreadShot, EPowerUpType::DamageUp, EPowerUpType::SpeedUp})
			{
				FPlay::Kaveri()->StartTimedPowerUp(Type, 1.0f);
			}
		});
	};
	auto CheckActive = [this, P](const TCHAR* When, bool bActive)
	{
		P->Do([this, When = FString(When), bActive]()
		{
			const UPlayerStats* Stats = FPlay::Kaveri()->Stats;
			TestEqual(TEXT("Rapid Fire ") + When, Stats->bRapidFireActive, bActive);
			TestEqual(TEXT("Spread Shot ") + When, Stats->bSpreadShotActive, bActive);
			TestEqual(TEXT("Damage Up ") + When, Stats->ExtraDamage, bActive ? 1.0f : 0.0f);
			TestEqual(TEXT("Speed Up ") + When, Stats->ExtraMoveSpeed, bActive ? 0.4f : 0.0f);
		});
	};

	PickUpAll();
	CheckActive(TEXT("starts"), true);
	P->Wait(0.6f);
	PickUpAll();
	CheckActive(TEXT("doesn't stack"), true);
	P->Wait(0.7f);
	CheckActive(TEXT("lasts longer after a second pickup"), true);
	P->Wait(0.6f);
	CheckActive(TEXT("ends"), false);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriEnemyFightTest, "Kaveri.Play.EnemyChasesAndDefeatsHer", KaveriPlayTests::Flags)
bool FKaveriEnemyFightTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 600.0f, true);
	P->Until(TEXT("the enemy walks up and hurts her"), 10.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < 4; });
	P->Do([this]() { TestEqual(TEXT("A hit takes one heart"), FPlay::Kaveri()->GetCurrentHp(), 3); });
	P->Until(TEXT("the enemy defeats her"), 40.0f, []() { return FPlay::Kaveri()->IsDead(); });
	P->Do([this]() { TestTrue(TEXT("The game is over"), FPlay::Game()->CurrentGameState == EGameState::GameOver); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossFightTest, "Kaveri.Play.BossFight", KaveriPlayTests::Flags)
bool FKaveriBossFightTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->SpawnEnemy(AKaveriBoss::StaticClass(), 700.0f, true);
	P->Until(TEXT("the boss hurts her"), 30.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < 4; });
	P->Do([this]()
	{
		TestTrue(TEXT("The level is locked while the boss lives"), FPlay::Game()->bIsBossAlive);
		FPlay::Kaveri()->InvulnTimer = 1000.0f; // the rest is about the boss
	});

	// Wears the boss down as steady blade hits would, but without aiming
	TSharedRef<TSet<EBossPhase>> Phases = MakeShared<TSet<EBossPhase>>();
	P->Until(TEXT("the boss can be worn down"), 60.0f, [P, Phases]()
	{
		AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
		if (!Boss)
		{
			return false; // it fell or was removed, which must not happen
		}
		Phases->Add(Boss->CurrentPhase);
		if (GFrameCounter % 6 == 0)
		{
			Boss->ApplyHit(1, FVector::ZeroVector, 0.0f);
		}
		return Boss->IsDead();
	});
	P->Do([this, Phases]()
	{
		TestTrue(TEXT("The boss goes through phase 2"), Phases->Contains(EBossPhase::Phase2));
		TestTrue(TEXT("The boss goes through phase 3"), Phases->Contains(EBossPhase::Phase3));
		TestTrue(TEXT("The boss gets enraged"), Phases->Contains(EBossPhase::Enraged));
		TestFalse(TEXT("The level is unlocked again"), FPlay::Game()->bIsBossAlive);
		TestTrue(TEXT("Beating the boss wins the level"), FPlay::Game()->CurrentGameState == EGameState::LevelEnd);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossesTest, "Kaveri.Play.EachBoss", KaveriPlayTests::Flags)
bool FKaveriBossesTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	for (const TSubclassOf<AKaveriBoss>& BossClass : { TSubclassOf<AKaveriBoss>(AYakshaGatekeeper::StaticClass()), TSubclassOf<AKaveriBoss>(AArchivist::StaticClass()),
		TSubclassOf<AKaveriBoss>(AEclipseWarden::StaticClass()), TSubclassOf<AKaveriBoss>(ADroughtAsura::StaticClass()) })
	{
		const FString Name = BossClass->GetName() + TEXT(": ");
		P->Start();
		P->SpawnEnemy(BossClass, 700.0f, true);

		TSharedRef<TSet<EBossAnim>> Seen = MakeShared<TSet<EBossAnim>>();
		TSharedRef<int32> MostShots = MakeShared<int32>(0);
		TSharedRef<bool> bAllDrawn = MakeShared<bool>(true);
		P->Wait(0.5f);
		P->Do([this, P, Name]()
		{
			AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
			for (const EBossAnim Anim : { EBossAnim::Idle, EBossAnim::Strike, EBossAnim::Slam, EBossAnim::Cast, EBossAnim::Rage, EBossAnim::Defeat })
			{
				TestTrue(Name + TEXT("move ") + StaticEnum<EBossAnim>()->GetNameStringByValue(static_cast<int64>(Anim)) + TEXT(" is drawn"), Boss->HasAnim(Anim));
			}
			TestFalse(Name + TEXT("the plain shape is hidden"), Boss->Placeholder->IsVisible());
			TestTrue(Name + TEXT("it stands on the floor"), Boss->GetCharacterMovement()->IsMovingOnGround());
			TestTrue(Name + TEXT("the fight is on"), Boss->IsFightActive());
			FPlay::Kaveri()->InvulnTimer = 1000.0f;
		});
		P->Until(TEXT("the first phase shows every kind of attack"), 40.0f, [P, Seen]()
		{
			Seen->Add(Cast<AKaveriBoss>(P->Enemy.Get())->GetAnim());
			return Seen->Contains(EBossAnim::Strike) && Seen->Contains(EBossAnim::Slam) && Seen->Contains(EBossAnim::Cast);
		});
		P->Until(TEXT("the boss can be worn down"), 90.0f, [P, Seen, MostShots, bAllDrawn]()
		{
			AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
			if (!Boss)
				return false;
			Seen->Add(Boss->GetAnim());
			int32 Shots = 0;
			for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
			{
				if (It->GetOwner() == Boss) // the level far below has enemies that shoot too
				{
					++Shots;
					*bAllDrawn &= It->HitEffect != nullptr;
				}
			}
			*MostShots = FMath::Max(*MostShots, Shots);
			if (GFrameCounter % 12 == 0)
			{
				Boss->ApplyHit(1, FVector::ZeroVector, 0.0f);
			}
			return Boss->IsDead();
		});
		P->Do([this, P, Name, Seen, MostShots, bAllDrawn]()
		{
			AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
			TestTrue(Name + TEXT("it shows its rage between phases"), Seen->Contains(EBossAnim::Rage));
			TestTrue(Name + TEXT("it threw many shots at once"), *MostShots >= 5);
			TestTrue(Name + TEXT("its shots are drawn"), *bAllDrawn);
			TestTrue(Name + TEXT("it falls apart"), Boss->GetAnim() == EBossAnim::Defeat);
			int32 ShotsLeft = 0;
			for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
			{
				ShotsLeft += It->GetOwner() == Boss ? 1 : 0;
			}
			TestEqual(Name + TEXT("its shots are gone with it"), ShotsLeft, 0);
			TestFalse(Name + TEXT("the fight is over"), Boss->IsFightActive());
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossPressureTest, "Kaveri.Play.BossKeepsUpThePressure", KaveriPlayTests::Flags)
bool FKaveriBossPressureTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);

	TSharedRef<int32> AllHits = MakeShared<int32>(0);

	// Touching it hurts, even if it never attacks
	P->Start();
	P->SpawnEnemy(AYakshaGatekeeper::StaticClass(), 300.0f, true);
	P->Do([P]() { Cast<AKaveriBoss>(P->Enemy.Get())->Phase1Attacks.Reset(); });
	P->Press(EKeys::D);
	P->Until(TEXT("walking into the boss hurts her"), 3.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < FPlay::Kaveri()->GetMaxHp(); });
	P->Release(EKeys::D);

	for (const TSubclassOf<AKaveriBoss>& BossClass : { TSubclassOf<AKaveriBoss>(AYakshaGatekeeper::StaticClass()), TSubclassOf<AKaveriBoss>(AArchivist::StaticClass()),
		TSubclassOf<AKaveriBoss>(AEclipseWarden::StaticClass()), TSubclassOf<AKaveriBoss>(ADroughtAsura::StaticClass()) })
	{
		const FString Name = BossClass->GetName() + TEXT(": ");
		P->Start();
		P->SpawnEnemy(BossClass, 500.0f, true);
		TSharedRef<int32> Hits = MakeShared<int32>(0);
		TSharedRef<int32> Frames = MakeShared<int32>(0);
		P->Until(TEXT("20 seconds pass"), 21.0f, [Hits, Frames]()
		{
			AKaveriCharacter* Kaveri = FPlay::Kaveri();
			if (Kaveri->GetCurrentHp() < Kaveri->GetMaxHp())
			{
				++*Hits;
				Kaveri->Heal(Kaveri->GetMaxHp());
			}
			return ++*Frames >= 1200;
		});
		P->Do([P, Name, Hits, AllHits]()
		{
			UE_LOG(LogTemp, Display, TEXT("%s%d hits in 20 seconds"), *Name, *Hits);
			*AllHits += *Hits;

			// Running out of its arena doesn't make it forget her
			P->Enemy->SetActorLocation(P->Enemy->GetActorLocation() + FVector(1000.0f, 0.0f, 0.0f));
			FPlay::Kaveri()->StartLevelAt(P->Enemy->GetActorLocation() + FVector(600.0f, 0.0f, 0.0f));
		});
		P->Until(TEXT("it still attacks her outside its arena"), 8.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < FPlay::Kaveri()->GetMaxHp(); });
	}

	// Its teleport strike stays in the arena, because there are pits outside
	P->Start();
	P->SpawnEnemy(AYakshaGatekeeper::StaticClass(), 500.0f, true);
	P->Do([P]()
	{
		AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
		Boss->bCanTeleport = false;
		Boss->Phase1Attacks = Boss->Phase2Attacks.FilterByPredicate([](const FBossAttackPattern& Attack) { return Attack.AttackName == TEXT("TeleportStrike"); });
		P->StartX = Boss->GetActorLocation().X;
		FPlay::Kaveri()->StartLevelAt(Boss->GetActorLocation() + FVector(1700.0f, 0.0f, 0.0f));
	});
	P->Wait(8.0f);
	P->Do([this, P]() { TestTrue(TEXT("The boss doesn't teleport out of its arena"), P->Enemy->GetActorLocation().X - P->StartX < 1100.0f); });

	P->Do([this, AllHits]() { TestTrue(FString::Printf(TEXT("Standing still is punished, 16 hits or more from the four of them (was %d)"), *AllHits), *AllHits >= 16); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriFallTest, "Kaveri.Play.FallingOutIsDeath", KaveriPlayTests::Flags)
bool FKaveriFallTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([]()
	{
		FPlay::World()->GetWorldSettings()->KillZ = KaveriPlayTests::FloorZ - 500.0f;
		FPlay::Kaveri()->StartLevelAt(FVector(2.0f * KaveriPlayTests::FloorHalfLength, 0.0f, KaveriPlayTests::FloorZ));
	});
	P->Until(TEXT("falling out of the level defeats her"), 5.0f, []() { return FPlay::Kaveri() && FPlay::Kaveri()->IsDead(); });
	P->Do([this]() { TestTrue(TEXT("The game is over"), FPlay::Game()->CurrentGameState == EGameState::GameOver); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriRetryTest, "Kaveri.Play.DieAndRetry", KaveriPlayTests::Flags)
bool FKaveriRetryTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([this]()
	{
		FPlay::Game()->CurrentLevelIndex = 1;
		FPlay::Game()->Raindrops = 7;
		FPlay::Kaveri()->TakeKaveriDamage(4);
		TestTrue(TEXT("Losing every heart defeats her"), FPlay::Kaveri()->IsDead());
		TestTrue(TEXT("The game is over"), FPlay::Game()->CurrentGameState == EGameState::GameOver);
	});
	P->ExpectNewMap();
	P->Tap(EKeys::SpaceBar);
	P->Wait(0.5f);
	P->Do([this]() { TestTrue(TEXT("Mashing jump doesn't skip the game over screen"), FPlay::Kaveri()->IsDead()); });
	P->Wait(0.6f);
	P->Tap(EKeys::SpaceBar);

	P->StandInNewMap();
	P->Do([this]()
	{
		TestFalse(TEXT("She is alive again"), FPlay::Kaveri()->IsDead());
		TestEqual(TEXT("She has all her hearts back"), FPlay::Kaveri()->GetCurrentHp(), 4);
		TestTrue(TEXT("The game is running"), FPlay::Game()->CurrentGameState == EGameState::Playing);
		TestEqual(TEXT("She is still on the level she died in"), FPlay::Game()->CurrentLevelIndex, 1);
		TestEqual(TEXT("She keeps her raindrops"), FPlay::Game()->Raindrops, 7);
	});
	P->Press(EKeys::D);
	P->Wait(0.5f);
	P->Do([this]() { TestTrue(TEXT("The controls still work"), FPlay::Kaveri()->GetActorLocation().X > 50.0f); });
	P->Release(EKeys::D);
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
