#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Bullet.h"
#include "Components/SphereComponent.h"
#include "EnemyAI.h"
#include "EnemyShot.h"
#include "EngineUtils.h"
#include "GameFramework/ProjectileMovementComponent.h"
#include "LevelTraps.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "WeaponEffect.h"
#include "WeaponSystem.h"

using KaveriPlayTests::FPlay;

namespace KaveriShotTests
{
	using FShot = TSharedRef<TWeakObjectPtr<ABullet>>;

	int32 Count(const TCHAR* Owner)
	{
		int32 Found = 0;
		for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
		{
			// The level far below has enemies of its own
			Found += It->BulletOwner == Owner && It->CollisionComponent->GetComponentLocation().Z > KaveriPlayTests::FloorZ - 500.0f ? 1 : 0;
		}
		return Found;
	}

	// An enemy's shot that starts this far from her middle
	void Throw(FPlay& P, FShot Shot, EEnemyShot Kind, FVector From, FVector Velocity)
	{
		P.Do([&Test = P.Test, Shot, Kind, From, Velocity]()
		{
			FPlay::Kaveri()->InvulnTimer = 0.0f;
			FPlay::Kaveri()->Stats->CurrentHp = 4;
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			const FVector Dir = Velocity.GetSafeNormal();
			ABullet* Spawned = FPlay::World()->SpawnActor<ABullet>(FPlay::Kaveri()->GetActorLocation() + From, Dir.Rotation(), Params);
			Spawned->Initialize(Dir, Velocity.Size(), 1.0f, false, FLinearColor::Red, TEXT("Enemy"));
			Test.TestTrue(TEXT("The shot has a picture"), FEnemyShot::Dress(Spawned, Kind));
			*Shot = Spawned;
		});
	}

	TSharedRef<TWeakObjectPtr<AEnemyAI>> SpawnLevelEnemy(FPlay& P, EEnemyType Type, float X)
	{
		TSharedRef<TWeakObjectPtr<AEnemyAI>> Enemy = MakeShared<TWeakObjectPtr<AEnemyAI>>();
		P.Do([Enemy, Type, X]()
		{
			const FTransform Place(FPlay::Kaveri()->GetActorLocation() + FVector(X, 0.0f, 5.0f));
			AEnemyAI* Spawned = FPlay::World()->SpawnActorDeferred<AEnemyAI>(AEnemyAI::StaticClass(), Place);
			Spawned->EnemyType = Type;
			Spawned->FinishSpawning(Place);
			Spawned->SpawnDefaultController();
			*Enemy = Spawned;
		});
		return Enemy;
	}
}

using namespace KaveriShotTests;

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriShotClashTest, "Kaveri.Play.HerShotsDestroyEnemyShots", KaveriPlayTests::Flags)
bool FKaveriShotClashTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	FShot Shot = MakeShared<TWeakObjectPtr<ABullet>>();
	P->Start();

	struct FCase { const TCHAR* Skill; FKey Key; EEnemyShot Kind; FVector From; FVector Velocity; };
	const FCase Cases[] = {
		{ TEXT("wlotus"), EKeys::Five, EEnemyShot::Eclipse, FVector(420.0f, 0.0f, 0.0f), FVector(-300.0f, 0.0f, 0.0f) },
		{ TEXT("wbow"), EKeys::Two, EEnemyShot::Wheel, FVector(600.0f, 0.0f, -46.0f), FVector(-300.0f, 0.0f, 0.0f) },
		{ TEXT("wgourd"), EKeys::Three, EEnemyShot::Wisp, FVector(330.0f, 0.0f, -10.0f), FVector(-250.0f, 0.0f, 0.0f) },
	};
	for (const FCase& Case : Cases)
	{
		P->OwnSkill(Case.Skill);
		P->Tap(Case.Key);
		P->Wait(1.2f);
		Throw(*P, Shot, Case.Kind, Case.From, Case.Velocity);
		P->Tap(EKeys::Z);
		P->Until(*FString::Printf(TEXT("%s destroys the shot"), Case.Skill), 1.5f, [Shot]() { return !Shot->IsValid(); });
		P->Do([this, Skill = FString(Case.Skill)]()
		{
			TestEqual(Skill + TEXT(" keeps her unhurt"), FPlay::Kaveri()->GetCurrentHp(), 4);
			TestTrue(Skill + TEXT(" flies on"), Count(TEXT("Player")) > 0);
		});
		P->Until(TEXT("her shots are gone"), 3.0f, []() { return Count(TEXT("Player")) == 0; });
	}

	// Some shots can be made to withstand hers
	P->Tap(EKeys::Two);
	P->Wait(1.2f);
	Throw(*P, Shot, EEnemyShot::Eclipse, FVector(500.0f, 0.0f, 0.0f), FVector(-300.0f, 0.0f, 0.0f));
	P->Do([Shot]() { (*Shot)->bUnbreakable = true; });
	P->Tap(EKeys::Z);
	P->Until(TEXT("an unbreakable shot gets through"), 2.5f, []() { return FPlay::Kaveri()->GetCurrentHp() == 3; });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriShotKindsTest, "Kaveri.Play.EnemyShotKinds", KaveriPlayTests::Flags)
bool FKaveriShotKindsTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	FShot Shot = MakeShared<TWeakObjectPtr<ABullet>>();
	P->Start();

	// A wheel drops to the floor and rolls along it, and a jump clears it
	Throw(*P, Shot, EEnemyShot::Wheel, FVector(500.0f, 0.0f, 60.0f), FVector(-340.0f, 0.0f, 0.0f));
	P->Wait(0.7f);
	P->Do([this, Shot]() { TestEqual(TEXT("The wheel stands on the floor"), (*Shot)->CollisionComponent->GetComponentLocation().Z, double(KaveriPlayTests::FloorZ + 41.0f), 2.0); });
	P->Wait(0.2f);
	P->Press(EKeys::SpaceBar);
	P->Wait(0.8f);
	P->Release(EKeys::SpaceBar);
	P->Do([this, Shot]()
	{
		TestTrue(TEXT("The wheel rolled on under her"), Shot->IsValid() && (*Shot)->CollisionComponent->GetComponentLocation().X < FPlay::Kaveri()->GetActorLocation().X);
		TestEqual(TEXT("Jumping over it is safe"), FPlay::Kaveri()->GetCurrentHp(), 4);
	});
	P->Until(TEXT("she lands"), 2.0f, []() { return FPlay::OnGround(); });

	// A wall between them stops everything but a wisp
	P->Do([]()
	{
		AStaticMeshActor* Wall = FPlay::World()->SpawnActor<AStaticMeshActor>(FVector(200.0f, 0.0f, KaveriPlayTests::FloorZ + 200.0f), FRotator::ZeroRotator);
		Wall->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
		Wall->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
		Wall->SetActorScale3D(FVector(0.5f, 4.0f, 4.0f));
	});
	for (EEnemyShot Kind : { EEnemyShot::Ember, EEnemyShot::Boulder, EEnemyShot::Wheel, EEnemyShot::Eclipse })
	{
		Throw(*P, Shot, Kind, FVector(400.0f, 0.0f, 0.0f), FVector(-400.0f, 0.0f, 0.0f));
		P->Until(TEXT("the wall stops the shot"), 1.0f, [Shot]() { return !Shot->IsValid(); });
		P->Do([this]() { TestEqual(TEXT("The wall shields her"), FPlay::Kaveri()->GetCurrentHp(), 4); });
	}
	Throw(*P, Shot, EEnemyShot::Wisp, FVector(400.0f, 0.0f, 0.0f), FVector(-400.0f, 0.0f, 0.0f));
	P->Until(TEXT("a wisp passes through the wall"), 1.5f, []() { return FPlay::Kaveri()->GetCurrentHp() == 3; });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriEnemyAttacksTest, "Kaveri.Play.EnemyAttacks", KaveriPlayTests::Flags)
bool FKaveriEnemyAttacksTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([]() { FPlay::Kaveri()->InvulnTimer = 1000.0f; });

	auto OneFlies = [](EBulletMotion Motion, float Size)
	{
		for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
		{
			if (It->BulletOwner == TEXT("Enemy") && It->Motion == Motion && FMath::IsNearlyEqual(It->CollisionComponent->GetScaledSphereRadius(), Size)
				&& It->CollisionComponent->GetComponentLocation().Z > KaveriPlayTests::FloorZ - 500.0f)
				return true;
		}
		return false;
	};

	// The spirit takes turns between a ring and wisps that follow her
	TSharedRef<TWeakObjectPtr<AEnemyAI>> Spirit = SpawnLevelEnemy(*P, EEnemyType::Spirit, 600.0f);
	P->Until(TEXT("the spirit sends out a ring of eight"), 2.5f, []() { return Count(TEXT("Enemy")) == 8; });
	P->Until(TEXT("then wisps that follow her"), 2.5f, [OneFlies]() { return OneFlies(EBulletMotion::Home, 12.0f); });
	P->Do([Spirit]() { (*Spirit)->Destroy(); });

	// The guard rolls a wheel at her on its own floor, and throws a rock at her on another
	TSharedRef<TWeakObjectPtr<AEnemyAI>> Guard = SpawnLevelEnemy(*P, EEnemyType::Guard, 600.0f);
	P->Until(TEXT("the guard rolls a wheel"), 2.5f, [OneFlies]() { return OneFlies(EBulletMotion::Roll, 41.0f); });
	P->Do([Guard]()
	{
		(*Guard)->ShootInterval = 0.5f;
		FPlay::Kaveri()->SetActorLocation(FPlay::Kaveri()->GetActorLocation() + FVector(0.0f, 0.0f, 350.0f));
		FPlay::Kaveri()->GetCharacterMovement()->DisableMovement();
	});
	P->Until(TEXT("the guard throws a rock up at her"), 2.0f, [OneFlies]() { return OneFlies(EBulletMotion::Arc, 17.0f); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriEnemyLedgeTest, "Kaveri.Play.EnemiesStayOnTheirLedge", KaveriPlayTests::Flags)
bool FKaveriEnemyLedgeTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	constexpr float Middle = 400.0f;
	constexpr float HalfLength = 200.0f;
	constexpr float Top = KaveriPlayTests::FloorZ + 300.0f;
	P->Do([]()
	{
		FPlay::Kaveri()->InvulnTimer = 1000.0f;
		AStaticMeshActor* Ledge = FPlay::World()->SpawnActor<AStaticMeshActor>(FVector(Middle, 0.0f, Top - 50.0f), FRotator::ZeroRotator);
		Ledge->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
		Ledge->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
		Ledge->SetActorScale3D(FVector(HalfLength / 50.0f, 4.0f, 1.0f));
	});

	for (EEnemyType Type : { EEnemyType::Guard, EEnemyType::Imp })
	{
		const FString Name = StaticEnum<EEnemyType>()->GetNameStringByValue(static_cast<int64>(Type));
		TSharedRef<TWeakObjectPtr<AEnemyAI>> Enemy = SpawnLevelEnemy(*P, Type, Middle);
		P->Do([Enemy]()
		{
			(*Enemy)->SetActorLocation(FVector(Middle, 0.0f, Top + 95.0f));
			(*Enemy)->PatrolDistance = 1000.0f;
		});
		TSharedRef<FVector2D> Range = MakeShared<FVector2D>(Middle, Middle);
		P->Until(*(Name + TEXT(" walks the ledge both ways")), 15.0f, [Range, Enemy]()
		{
			const double X = (*Enemy)->GetActorLocation().X;
			Range->X = FMath::Min(Range->X, X);
			Range->Y = FMath::Max(Range->Y, X);
			return Range->X < Middle - HalfLength * 0.6 && Range->Y > Middle + HalfLength * 0.6 && FMath::Abs(X - Middle) < 20.0;
		});
		P->Do([this, Range, Enemy, Name]()
		{
			TestTrue(FString::Printf(TEXT("%s keeps its feet on the ledge: it went from %.0f to %.0f"), *Name, Range->X - Middle, Range->Y - Middle),
				Range->X > Middle - HalfLength + 20.0f && Range->Y < Middle + HalfLength - 20.0f);
			// Pushed so far that only its side still touches the ledge
			(*Enemy)->SetActorLocation(FVector(Middle + HalfLength + 25.0f, 0.0f, Top + 95.0f));
		});
		P->Until(*(Name + TEXT(" falls when there is nothing under its feet")), 2.0f, [Enemy]() { return (*Enemy)->GetActorLocation().Z < Top - 100.0f; });
		P->Do([Enemy]() { (*Enemy)->Destroy(); });
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPitTest, "Kaveri.Play.WheelsAndEnemiesBreakInPits", KaveriPlayTests::Flags)
bool FKaveriPitTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	FShot Shot = MakeShared<TWeakObjectPtr<ABullet>>();
	P->Start();

	// Three blocks of pit in the air beside her. Its floor is 150 below their middle
	const FVector Pit(300.0f, 0.0f, 500.0f);
	P->Do([Pit]()
	{
		for (float X : { -100.0f, 0.0f, 100.0f })
		{
			FPlay::World()->SpawnActor<ASpikePit>(FPlay::Kaveri()->GetActorLocation() + Pit + FVector(X, 0.0f, 0.0f), FRotator::ZeroRotator);
		}
	});
	Throw(*P, Shot, EEnemyShot::Wheel, Pit + FVector(-100.0f, 0.0f, 90.0f), FVector(150.0f, 0.0f, 0.0f));
	TSharedRef<float> Lowest = MakeShared<float>(MAX_flt);
	P->Until(TEXT("the wheel breaks on the spikes"), 1.5f, [Shot, Lowest]()
	{
		if (Shot->IsValid())
			*Lowest = (*Shot)->CollisionComponent->GetComponentLocation().Z - FPlay::Kaveri()->GetActorLocation().Z;
		return !Shot->IsValid();
	});
	P->Do([this, Lowest, Pit]()
	{
		TestTrue(TEXT("It breaks on the points, not on the floor under them"), *Lowest > Pit.Z - 150.0f + 41.0f + 20.0f);
		TestTrue(TEXT("It fell in first"), *Lowest < Pit.Z);
		bool bInPieces = false;
		for (TActorIterator<AWeaponEffect> It(FPlay::World()); It; ++It)
		{
			bInPieces |= It->Sprite->GetFlipbook() && It->Sprite->GetFlipbook()->GetName() == TEXT("FB_Shot_WheelBreak");
		}
		TestTrue(TEXT("It flies into pieces"), bInPieces);
	});

	TSharedRef<TWeakObjectPtr<AEnemyAI>> Guard = SpawnLevelEnemy(*P, EEnemyType::Guard, 600.0f);
	P->Do([Guard, Pit]() { (*Guard)->SetActorLocation(FPlay::Kaveri()->GetActorLocation() + Pit + FVector(0.0f, 0.0f, 100.0f)); });
	P->Until(TEXT("a guard that falls into the pit dies"), 2.0f, [Guard]() { return !Guard->IsValid() || (*Guard)->bIsDead; });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriOffScreenTest, "Kaveri.Play.EnemyShotsStayOnTheScreen", KaveriPlayTests::Flags)
bool FKaveriOffScreenTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	FShot Shot = MakeShared<TWeakObjectPtr<ABullet>>();
	P->Start();

	Throw(*P, Shot, EEnemyShot::Wisp, FVector(700.0f, 0.0f, 0.0f), FVector(400.0f, 0.0f, 0.0f));
	P->Until(TEXT("a shot that leaves the screen is gone"), 1.0f, [Shot]() { return !Shot->IsValid(); });

	TSharedRef<TWeakObjectPtr<AEnemyAI>> Cultist = SpawnLevelEnemy(*P, EEnemyType::Cultist, 1100.0f);
	TSharedRef<int32> Most = MakeShared<int32>(0);
	P->Do([Most]() { *Most = 0; });
	for (int32 i = 0; i < 40; ++i)
	{
		P->Wait(0.1f);
		P->Do([Most]() { *Most = FMath::Max(*Most, Count(TEXT("Enemy"))); });
	}
	P->Do([this, Most, Cultist]()
	{
		TestEqual(TEXT("An enemy she can't see doesn't shoot"), *Most, 0);
		(*Cultist)->SetActorLocation(FPlay::Kaveri()->GetActorLocation() + FVector(600.0f, 0.0f, 5.0f));
	});
	P->Until(TEXT("it shoots once it is on the screen"), 2.0f, []() { return Count(TEXT("Enemy")) == 3; });
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
