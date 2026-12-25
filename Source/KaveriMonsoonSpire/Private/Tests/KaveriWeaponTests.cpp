#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Bullet.h"
#include "Components/SphereComponent.h"
#include "EnemyAI.h"
#include "LevelTiles.h"
#include "Camera/PlayerCameraManager.h"
#include "EngineUtils.h"
#include "PaperFlipbookComponent.h"
#include "WeaponMoves.h"
#include "WeaponSystem.h"

using KaveriPlayTests::FPlay;

namespace
{
	// Her own shots that are still flying
	int32 CountShots()
	{
		int32 Count = 0;
		for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
		{
			Count += It->BulletOwner == TEXT("Player") ? 1 : 0;
		}
		return Count;
	}

	// Picks a weapon and lets the switch strike pass, so that damage is the weapon's own
	void TakeWeapon(FPlay& P, const TCHAR* Skill, const FKey& Key)
	{
		P.OwnSkill(Skill);
		P.Tap(Key);
		P.Wait(1.2f);
	}

	void HoldAttack(FPlay& P)
	{
		P.Press(EKeys::Z);
		P.Wait(1.0f);
		P.Release(EKeys::Z);
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBladeComboTest, "Kaveri.Play.BladeCombo", KaveriPlayTests::Flags)
bool FKaveriBladeComboTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 100.0f, false);
	P->Do([P]() { P->Enemy->CurrentHealth = 50; P->Enemy->KnockbackResistance = 1.0f; });

	const int32 HealthAfter[] = {49, 48, 46};
	for (int32 Stroke = 0; Stroke < 3; ++Stroke)
	{
		P->Tap(EKeys::Z);
		P->Until(TEXT("the stroke lands"), 1.0f, [P, Expected = HealthAfter[Stroke]]() { return P->Enemy->CurrentHealth <= Expected; });
		P->Do([this, P, Stroke, Expected = HealthAfter[Stroke]]()
		{
			TestEqual(FString::Printf(TEXT("Damage up to stroke %d; the third counts double"), Stroke + 1), P->Enemy->CurrentHealth, Expected);
		});
	}
	P->Until(TEXT("she lowers the blade"), 1.0f, []() { return FPlay::Kaveri()->GetCurrentMove() == nullptr; });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBladeHeldTest, "Kaveri.Play.BladeHeld", KaveriPlayTests::Flags)
bool FKaveriBladeHeldTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 400.0f, false);
	P->Press(EKeys::Z);
	P->Wait(1.0f);
	P->Do([this, P]()
	{
		TestEqual(TEXT("Holding attack fills the charge"), FPlay::Kaveri()->GetCharge(), 1.0f);
		TestEqual(TEXT("The stroke itself doesn't reach that far"), P->Enemy->CurrentHealth, 5);
	});
	P->Release(EKeys::Z);
	P->Until(TEXT("letting go sends a sound wave to an enemy further off"), 2.0f, [P]() { return P->Enemy->CurrentHealth < 5; });
	P->Wait(0.5f);
	P->Do([this, P]() { TestEqual(TEXT("The wave does 3 damage, once"), P->Enemy->CurrentHealth, 2); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBowHeldTest, "Kaveri.Play.BowHeld", KaveriPlayTests::Flags)
bool FKaveriBowHeldTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TakeWeapon(*P, TEXT("wbow"), EKeys::Two);
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 400.0f, false);
	P->Do([P]() { P->Enemy->CurrentHealth = 50; });
	HoldAttack(*P);
	P->Wait(1.5f);
	P->Do([this, P]() { TestEqual(TEXT("Three plain arrows (2 each) and a lightning arrow (6)"), P->Enemy->CurrentHealth, 38); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriGourdTest, "Kaveri.Play.MonsoonGourd", KaveriPlayTests::Flags)
bool FKaveriGourdTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TakeWeapon(*P, TEXT("wgourd"), EKeys::Three);
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 220.0f, false);
	P->Do([P]() { P->Enemy->CurrentHealth = 50; });
	P->Tap(EKeys::Z);
	P->Until(TEXT("the water reaches an enemy close by"), 1.0f, [P]() { return P->Enemy->CurrentHealth < 50; });
	P->Until(TEXT("the drops splash on the floor or the enemy"), 1.0f, []() { return CountShots() == 0; });
	P->Do([P]() { P->Enemy->CurrentHealth = 50; });
	HoldAttack(*P);
	P->Until(TEXT("rain is falling"), 1.0f, []() { return CountShots() >= 5; });
	P->Wait(1.6f);
	P->Do([this, P]()
	{
		TestTrue(TEXT("The rain hits what stands under it"), P->Enemy->CurrentHealth < 47);
		TestEqual(TEXT("The rain ends"), CountShots(), 0);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBellTest, "Kaveri.Play.TempleBell", KaveriPlayTests::Flags)
bool FKaveriBellTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TakeWeapon(*P, TEXT("wbell"), EKeys::Four);
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 150.0f, false);
	P->Do([P]()
	{
		P->Enemy->CurrentHealth = 50;
		P->Enemy->SpawnDefaultController(); // without one it can't be moved
	});
	P->Tap(EKeys::Z);
	P->Until(TEXT("the bell lands on the enemy"), 1.0f, [P]() { return P->Enemy->CurrentHealth < 50; });
	P->Do([this, P]()
	{
		TestEqual(TEXT("It does 3 damage"), P->Enemy->CurrentHealth, 47);
		TestTrue(TEXT("It stuns"), P->Enemy->bIsStunned);
	});
	P->Wait(0.3f);
	P->Do([this, P]() { TestTrue(TEXT("It throws the enemy back"), P->Enemy->GetActorLocation().X > 170.0f); });
	P->Wait(0.8f);

	// Three shots that hang in the air around her. The level has shots of its own, far below
	TSharedRef<TArray<TWeakObjectPtr<ABullet>>> Shots = MakeShared<TArray<TWeakObjectPtr<ABullet>>>();
	P->Do([Shots]()
	{
		FPlay::Kaveri()->InvulnTimer = 100.0f;
		for (float X : {-200.0f, 150.0f, 250.0f})
		{
			ABullet* Shot = FPlay::World()->SpawnActor<ABullet>(FPlay::Kaveri()->GetActorLocation() + FVector(X, 0.0f, 60.0f), FRotator::ZeroRotator);
			Shot->Initialize(FVector::ForwardVector, 0.0f, 1.0f, false, FLinearColor::Red, TEXT("Enemy"));
			Shot->SetMotion(EBulletMotion::Straight, 10.0f);
			Shots->Add(Shot);
		}
	});
	HoldAttack(*P);
	P->Until(TEXT("ringing the bell wipes out enemy shots"), 1.0f, [Shots]()
	{
		return !Shots->ContainsByPredicate([](const TWeakObjectPtr<ABullet>& Shot) { return Shot.IsValid(); });
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBellStunTest, "Kaveri.Play.BellStunsLevelEnemies", KaveriPlayTests::Flags)
bool FKaveriBellStunTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TakeWeapon(*P, TEXT("wbell"), EKeys::Four);
	TSharedRef<TWeakObjectPtr<AEnemyAI>> Guard = MakeShared<TWeakObjectPtr<AEnemyAI>>();
	P->Do([Guard]()
	{
		const FTransform Place(FPlay::Kaveri()->GetActorLocation() + FVector(150.0f, 0.0f, 5.0f));
		AEnemyAI* Spawned = FPlay::World()->SpawnActorDeferred<AEnemyAI>(AEnemyAI::StaticClass(), Place);
		Spawned->EnemyType = EEnemyType::Guard;
		Spawned->FinishSpawning(Place);
		Spawned->CurrentHp = 50;
		Spawned->SpawnDefaultController();
		*Guard = Spawned;
		FPlay::Kaveri()->InvulnTimer = 1000.0f;
	});
	P->Tap(EKeys::Z);
	P->Until(TEXT("the bell stuns a guard"), 1.0f, [Guard]() { return (*Guard)->IsStunned(); });
	P->Until(TEXT("the guard comes round"), 1.0f, [Guard]() { return !(*Guard)->IsStunned(); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBellPlungeTest, "Kaveri.Play.BellPlunge", KaveriPlayTests::Flags)
bool FKaveriBellPlungeTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TakeWeapon(*P, TEXT("wbell"), EKeys::Four);
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 130.0f, false);
	P->Tap(EKeys::SpaceBar);
	P->Wait(0.25f);
	P->Tap(EKeys::Z);
	P->Until(TEXT("the bell pulls her down fast"), 0.5f, []() { return FPlay::Kaveri()->GetVelocity().Z < -1500.0f; });
	P->Until(TEXT("she lands"), 1.0f, []() { return FPlay::OnGround(); });
	P->Wait(0.1f);
	P->Do([this, P]() { TestEqual(TEXT("The landing hits the enemy beside her for 3"), P->Enemy->CurrentHealth, 2); });
	P->Until(TEXT("she gets up again"), 1.0f, []() { return FPlay::Kaveri()->GetCurrentMove() == nullptr; });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriLotusTest, "Kaveri.Play.LotusShuriken", KaveriPlayTests::Flags)
bool FKaveriLotusTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TakeWeapon(*P, TEXT("wlotus"), EKeys::Five);
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 250.0f, false);
	P->Do([P]() { P->Enemy->CurrentHealth = 50; });
	P->Tap(EKeys::Z);
	P->Until(TEXT("both lotuses hit"), 1.0f, [P]() { return P->Enemy->CurrentHealth <= 48; });
	P->Until(TEXT("they fly back and she catches them"), 1.0f, []() { return CountShots() == 0; });
	P->Do([this, P]()
	{
		TestEqual(TEXT("Each lotus hits once"), P->Enemy->CurrentHealth, 48);
		P->Enemy->SetActorLocation(FPlay::Kaveri()->GetActorLocation() + FVector(130.0f, 0.0f, 0.0f));
	});
	HoldAttack(*P);
	P->Until(TEXT("six lotuses circle her"), 1.0f, []() { return CountShots() == 6; });
	P->Wait(1.0f);
	P->Do([this, P]() { TestTrue(TEXT("They keep hitting an enemy that stands close"), P->Enemy->CurrentHealth < 43); });
	P->Until(TEXT("the lotuses fade"), 3.0f, []() { return CountShots() == 0; });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSwitchTest, "Kaveri.Play.SwitchStrike", KaveriPlayTests::Flags)
bool FKaveriSwitchTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->OwnSkill(TEXT("wbow"));
	P->OwnSkill(TEXT("wlotus"));
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 400.0f, false);
	P->Do([P]() { P->Enemy->CurrentHealth = 50; });

	P->Tap(EKeys::E);
	P->Do([this]() { TestTrue(TEXT("E takes the next weapon"), FPlay::Kaveri()->WeaponSystem->CurrentWeapon == EWeaponType::ThunderBow); });
	P->Tap(EKeys::Z);
	P->Until(TEXT("the arrow lands"), 2.0f, [P]() { return P->Enemy->CurrentHealth < 50; });
	P->Wait(0.2f);
	P->Do([this, P]() { TestEqual(TEXT("Each arrow of the first attack after a switch does 1 more"), P->Enemy->CurrentHealth, 41); });

	P->Tap(EKeys::Q);
	P->Do([this]() { TestTrue(TEXT("Q takes the one before"), FPlay::Kaveri()->WeaponSystem->CurrentWeapon == EWeaponType::VeenaBlade); });
	P->Wait(0.3f);
	P->Tap(EKeys::Q);
	P->Do([this]()
	{
		TestTrue(TEXT("Q goes round, past the weapons she doesn't own"), FPlay::Kaveri()->WeaponSystem->CurrentWeapon == EWeaponType::LotusShuriken);
		TestFalse(TEXT("Switching back and forth doesn't give another switch strike at once"), FPlay::Kaveri()->WeaponSystem->IsSwitchStrikeReady());
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriArrowRangeTest, "Kaveri.Play.ShotsHaveAShortRange", KaveriPlayTests::Flags)
bool FKaveriArrowRangeTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->OwnSkill(TEXT("spread")); // the bow shoots three with or without it
	TakeWeapon(*P, TEXT("wbow"), EKeys::Two);

	// One enemy within reach and one further off, still well inside the screen
	TSharedRef<TWeakObjectPtr<AKaveriEnemy>> Near = MakeShared<TWeakObjectPtr<AKaveriEnemy>>();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 420.0f, false);
	P->Do([P, Near]() { *Near = P->Enemy; });
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 740.0f, false);
	P->Do([P, Near]() { (*Near)->CurrentHealth = P->Enemy->CurrentHealth = 50; });
	P->Tap(EKeys::Z);
	P->Until(TEXT("she shoots three arrows"), 1.0f, []() { return CountShots() == 3; });
	P->Until(TEXT("the arrows are gone"), 1.0f, []() { return CountShots() == 0; });
	P->Do([this, P, Near]()
	{
		TestTrue(TEXT("An enemy within reach is hit"), (*Near)->CurrentHealth < 50);
		TestEqual(TEXT("An enemy further off is not"), P->Enemy->CurrentHealth, 50);
	});
	HoldAttack(*P);
	P->Wait(1.5f);
	P->Do([this, P]() { TestEqual(TEXT("Lightning flies further, but not that far"), P->Enemy->CurrentHealth, 50); });

	// Whatever its range, a shot of hers ends at the edge of the screen
	P->Do([P, Near]()
	{
		const APlayerCameraManager* Camera = FPlay::Controller()->PlayerCameraManager;
		const float Edge = Camera->GetCameraLocation().X + Camera->GetCameraCacheView().OrthoWidth * 0.5f;
		const FVector Here = FPlay::Kaveri()->GetActorLocation();
		(*Near)->SetActorLocation(FVector(Edge - 80.0f, Here.Y, Here.Z));
		P->Enemy->SetActorLocation(FVector(Edge + 60.0f, Here.Y, Here.Z));
		(*Near)->CurrentHealth = P->Enemy->CurrentHealth = 50;
		ABullet* Shot = FPlay::World()->SpawnActor<ABullet>(Here + FVector(60.0f, 0.0f, 0.0f), FRotator::ZeroRotator);
		Shot->Initialize(FVector::ForwardVector, 1600.0f, 1.0f, true, FLinearColor::White, TEXT("Player"));
	});
	P->Until(TEXT("the long shot is gone"), 1.5f, []() { return CountShots() == 0; });
	P->Do([this, P, Near]()
	{
		TestEqual(TEXT("It hits at the edge of the screen"), (*Near)->CurrentHealth, 49);
		TestEqual(TEXT("It doesn't hit off the screen"), P->Enemy->CurrentHealth, 50);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriShotsBreakWallsTest, "Kaveri.Play.ShotsBreakWalls", KaveriPlayTests::Flags)
bool FKaveriShotsBreakWallsTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TSharedRef<TWeakObjectPtr<AActor>> Wall = MakeShared<TWeakObjectPtr<AActor>>();
	const TPair<const TCHAR*, FKey> Shooters[] = {{TEXT("wbow"), EKeys::Two}, {TEXT("wgourd"), EKeys::Three}, {TEXT("wlotus"), EKeys::Five}};
	for (const TPair<const TCHAR*, FKey>& Shooter : Shooters)
	{
		TakeWeapon(*P, Shooter.Key, Shooter.Value);
		for (float X : {86.0f, 260.0f}) // right against her, and a few steps off
		{
			P->Do([Wall, X]() { *Wall = FPlay::World()->SpawnActor<ABreakableWall>(FPlay::Kaveri()->GetActorLocation() + FVector(X, 0.0f, -38.0f), FRotator::ZeroRotator); });
			P->Tap(EKeys::Z);
			P->Until(*FString::Printf(TEXT("%s breaks a wall %.0f away"), Shooter.Key, X), 1.5f, [Wall]() { return !Wall->IsValid(); });
			P->Wait(1.0f);
		}
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriLotusSpinTest, "Kaveri.Play.LotusSpin", KaveriPlayTests::Flags)
bool FKaveriLotusSpinTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TakeWeapon(*P, TEXT("wlotus"), EKeys::Five);
	P->Tap(EKeys::SpaceBar);
	P->Wait(0.1f);
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("she spins"), 0.5f, []() { return FPlay::Kaveri()->IsSpinning(); });
	P->Press(EKeys::Z);
	P->Until(TEXT("eight lotuses fly out"), 0.3f, []() { return CountShots() == 8; });
	P->Do([this]()
	{
		// One in each eighth of the circle
		TSet<int32> Ways;
		for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
		{
			if (It->BulletOwner == TEXT("Player"))
				Ways.Add((FMath::RoundToInt(FMath::RadiansToDegrees(FMath::Atan2(It->Direction.Z, It->Direction.X)) / 45.0f) + 8) % 8);
		}
		TestEqual(TEXT("They fly in all directions"), Ways.Num(), 8);
		TestTrue(TEXT("She keeps spinning"), FPlay::Kaveri()->IsSpinning() && FPlay::Kaveri()->GetCurrentMove() == nullptr);
	});
	P->Release(EKeys::Z);
	P->Until(TEXT("they come back to her"), 2.0f, []() { return CountShots() == 0; });
	P->Until(TEXT("she lands"), 2.0f, []() { return FPlay::OnGround(); });
	P->Do([this]() { TestFalse(TEXT("On the ground she no longer spins"), FPlay::Kaveri()->IsSpinning()); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriRunAndShootTest, "Kaveri.Play.RunAndShoot", KaveriPlayTests::Flags)
bool FKaveriRunAndShootTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TakeWeapon(*P, TEXT("wbow"), EKeys::Two);
	P->Tap(EKeys::Z);
	P->Do([this]() { TestFalse(TEXT("Standing still she shoots with her feet planted"), FPlay::Kaveri()->Legs->IsVisible()); });
	P->Wait(1.0f);

	P->Press(EKeys::D);
	P->Wait(0.5f);
	P->Tap(EKeys::Z);
	TSharedRef<float> Before = MakeShared<float>(0.0f);
	P->Do([this, Before]()
	{
		TestTrue(TEXT("On the run her legs are drawn by themselves"), FPlay::Kaveri()->Legs->IsVisible());
		*Before = FPlay::Kaveri()->Legs->GetPlaybackPosition();
	});
	P->Wait(0.1f);
	P->Do([this, Before]() { TestNotEqual(TEXT("They keep running"), FPlay::Kaveri()->Legs->GetPlaybackPosition(), *Before); });
	P->Until(TEXT("the shot ends and she sprints on"), 2.0f, []() { return FPlay::Kaveri()->CurrentAnim == EKaveriAnim::Sprint && !FPlay::Kaveri()->Legs->IsVisible(); });
	P->Release(EKeys::D);
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
