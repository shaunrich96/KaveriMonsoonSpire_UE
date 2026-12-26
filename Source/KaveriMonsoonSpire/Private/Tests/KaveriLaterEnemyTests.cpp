#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Bullet.h"
#include "EnemyAI.h"
#include "EnemyRoster.h"
#include "EngineUtils.h"
#include "KaveriBosses.h"
#include "LevelGenerator.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/DamageEvents.h"

using KaveriPlayTests::FPlay;

// The enemies and bosses of levels 11 to 50
namespace KaveriLaterEnemyTests
{
	using E = EEnemyType;
	const E NewEnemies[] = { E::JalaPishacha, E::Naga, E::Gandabherunda, E::Nagini, E::Mahisha, E::Churel, E::Bhuta, E::Yali, E::Kuttichathan, E::Nishachara, E::Maricha, E::Raktabija, E::Raktabindu };

	using FEnemy = TSharedRef<TWeakObjectPtr<AEnemyAI>>;

	FString NameOf(E Type) { return StaticEnum<EEnemyType>()->GetNameStringByValue(static_cast<int64>(Type)); }

	// Its middle is this far from hers, and a little above the floor
	FEnemy Spawn(FPlay& P, E Type, FVector From)
	{
		FEnemy Enemy = MakeShared<TWeakObjectPtr<AEnemyAI>>();
		P.Do([Enemy, Type, From]()
		{
			const FTransform Place(FPlay::Kaveri()->GetActorLocation() + From);
			AEnemyAI* Spawned = FPlay::World()->SpawnActorDeferred<AEnemyAI>(AEnemyAI::StaticClass(), Place, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
			Spawned->BecomeType(Type);
			Spawned->ItemDropChance = 0.0f;
			Spawned->FinishSpawning(Place);
			Spawned->SpawnDefaultController();
			*Enemy = Spawned;
			FPlay::Kaveri()->Stats->CurrentHp = 4;
			FPlay::Kaveri()->InvulnTimer = 0.0f;
		});
		return Enemy;
	}

	// The level far below may have some of its own
	int32 CountUpHere(E Type)
	{
		int32 Found = 0;
		for (TActorIterator<AEnemyAI> It(FPlay::World()); It; ++It)
		{
			Found += It->EnemyType == Type && !It->bIsDead && It->GetActorLocation().Z > KaveriPlayTests::FloorZ - 500.0f ? 1 : 0;
		}
		return Found;
	}

	void AddBlock(float X, float Top, float HalfLength)
	{
		AStaticMeshActor* Block = FPlay::World()->SpawnActor<AStaticMeshActor>(FVector(X, 0.0f, Top - 50.0f), FRotator::ZeroRotator);
		Block->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
		Block->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
		Block->SetActorScale3D(FVector(HalfLength / 50.0f, 4.0f, 1.0f));
	}
}

using namespace KaveriLaterEnemyTests;

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriRosterTest, "Kaveri.Play.EveryTenLevelsHaveTheirOwn", KaveriPlayTests::Flags)
bool FKaveriRosterTest::RunTest(const FString& Parameters)
{
	TSet<EEnemyType> SeenEnemies;
	TSet<UClass*> SeenBosses;
	for (int32 Group = 0; Group < 5; ++Group)
	{
		TSet<EEnemyType> Enemies;
		TSet<UClass*> Bosses;
		for (int32 Level = Group * 10; Level < Group * 10 + 10; ++Level)
		{
			Enemies.Append(EnemyRoster::GetEnemies(Level));
			if (UClass* Boss = EnemyRoster::GetBoss(Level))
			{
				Bosses.Add(Boss);
				TestTrue(FString::Printf(TEXT("Level %d's boss knows its level"), Level + 1), Boss->GetDefaultObject<AKaveriBoss>()->BossLevel == Level + 1);
			}
		}
		const FString Name = FString::Printf(TEXT("Levels %d to %d "), Group * 10 + 1, Group * 10 + 10);
		TestTrue(Name + TEXT("have three kinds of enemies or more"), Enemies.Num() >= 3);
		TestTrue(Name + TEXT("have two bosses or more"), Bosses.Num() >= 2);
		TestTrue(Name + TEXT("end with a boss"), EnemyRoster::GetBoss(Group * 10 + 9) != nullptr);
		TestEqual(Name + TEXT("share no enemies with earlier ones"), Enemies.Intersect(SeenEnemies).Num(), 0);
		TestEqual(Name + TEXT("share no bosses with earlier ones"), Bosses.Intersect(SeenBosses).Num(), 0);
		SeenEnemies.Append(Enemies);
		SeenBosses.Append(Bosses);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriLaterEnemiesTest, "Kaveri.Play.LaterEnemies", KaveriPlayTests::Flags)
bool FKaveriLaterEnemiesTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	for (EEnemyType Type : NewEnemies)
	{
		const FString Name = NameOf(Type);
		FEnemy Enemy = Spawn(*P, Type, FVector(450.0f, 0.0f, 10.0f));
		TSharedRef<TSet<FString>> Seen = MakeShared<TSet<FString>>();
		auto Look = [Enemy, Seen]()
		{
			if (Enemy->IsValid() && (*Enemy)->Sprite->GetFlipbook())
			{
				Seen->Add((*Enemy)->Sprite->GetFlipbook()->GetName());
			}
		};
		P->Wait(0.3f);
		P->Do([this, Enemy, Name]() { TestFalse(Name + TEXT("'s plain shape is hidden"), (*Enemy)->Placeholder->IsVisible()); });
		// She stands still and does nothing
		P->Until(*(Name + TEXT(" hurts her")), 12.0f, [Look]() { Look(); return FPlay::Kaveri()->GetCurrentHp() < 4; });
		P->Do([this, Enemy, Seen, Name, Type]()
		{
			const FString Move = TEXT("FB_") + Name + (Type == EEnemyType::Mahisha || Type == EEnemyType::Raktabindu || Type == EEnemyType::Yali ? TEXT("_Move") : TEXT("_Attack"));
			TestTrue(Name + TEXT("'s attack is drawn"), Seen->Contains(Move));
			FPlay::Kaveri()->InvulnTimer = 1000.0f;
			if (Enemy->IsValid() && !(*Enemy)->bIsDead)
			{
				(*Enemy)->TakeDamage(100.0f, FDamageEvent(), nullptr, nullptr);
			}
			TestTrue(Name + TEXT(" can be beaten"), !Enemy->IsValid() || (*Enemy)->bIsDead);
			TestTrue(Name + TEXT(" falls apart"), !Enemy->IsValid() || (*Enemy)->Sprite->GetFlipbook()->GetName() == TEXT("FB_") + Name + TEXT("_Defeat"));
		});
		P->Until(*(Name + TEXT(" is gone")), 2.0f, [Enemy]() { return !Enemy->IsValid(); });
		P->Do([]()
		{
			for (TActorIterator<AEnemyAI> It(FPlay::World()); It; ++It)
			{
				It->Destroy(); // what is left of a husk
			}
			for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
			{
				It->Destroy();
			}
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBladeHitsAllTest, "Kaveri.Play.LaterEnemiesCanBeHit", KaveriPlayTests::Flags)
bool FKaveriBladeHitsAllTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->OwnSkill(TEXT("wbow"));

	// Also those whose bodies don't stop her
	for (const FKey& Weapon : { EKeys::One, EKeys::Two })
	{
		P->Tap(Weapon);
		P->Wait(1.0f);
		for (EEnemyType Type : NewEnemies)
		{
			FEnemy Enemy = Spawn(*P, Type, FVector(125.0f, 0.0f, 0.0f));
			P->Do([Enemy]()
			{
				(*Enemy)->SetActorTickEnabled(false);
				(*Enemy)->GetCharacterMovement()->DisableMovement();
				FPlay::Kaveri()->InvulnTimer = 1000.0f;
				FPlay::Kaveri()->bFacingRight = true;
			});
			P->Tap(EKeys::Z);
			P->Until(*(FString(Weapon == EKeys::One ? TEXT("the blade hits ") : TEXT("an arrow hits ")) + NameOf(Type)), 1.5f, [Enemy]() { return !Enemy->IsValid() || (*Enemy)->CurrentHp < (*Enemy)->MaxHp; });
			P->Do([Enemy]() { if (Enemy->IsValid()) { (*Enemy)->Destroy(); } });
			P->Wait(0.6f);
		}
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriRushLedgeTest, "Kaveri.Play.LaterEnemiesStayOnTheirLedge", KaveriPlayTests::Flags)
bool FKaveriRushLedgeTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	constexpr float Top = KaveriPlayTests::FloorZ + 600.0f;
	P->Do([]()
	{
		// A gap of 700 between them. Too far for a leap
		AddBlock(0.0f, Top, 150.0f);
		AddBlock(1200.0f, Top, 350.0f);
		FPlay::Kaveri()->StartLevelAt(FVector(0.0f, 0.0f, Top + 100.0f));
	});
	P->Wait(0.5f);
	for (EEnemyType Type : { EEnemyType::Mahisha, EEnemyType::Yali, EEnemyType::Kuttichathan, EEnemyType::Raktabindu, EEnemyType::JalaPishacha, EEnemyType::Raktabija })
	{
		FEnemy Enemy = Spawn(*P, Type, FVector(1200.0f, 0.0f, 30.0f));
		TSharedRef<double> Lowest = MakeShared<double>(MAX_dbl);
		P->Do([Enemy]() { FPlay::Kaveri()->InvulnTimer = 1000.0f; (*Enemy)->PatrolDistance = 1000.0f; });
		P->Until(TEXT("eight seconds pass"), 9.0f, [Enemy, Lowest, Frames = MakeShared<int32>(0)]()
		{
			*Lowest = FMath::Min(*Lowest, Enemy->IsValid() ? (*Enemy)->GetActorLocation().Z : -MAX_dbl);
			return ++*Frames >= 480;
		});
		P->Do([this, Enemy, Lowest, Name = NameOf(Type)]()
		{
			TestTrue(Name + TEXT(" doesn't rush off its ledge"), *Lowest > Top);
			if (Enemy->IsValid())
			{
				(*Enemy)->Destroy();
			}
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSummonTest, "Kaveri.Play.RaktabijasSplitAndBossesCallHelp", KaveriPlayTests::Flags)
bool FKaveriSummonTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	FEnemy Raktabija = Spawn(*P, EEnemyType::Raktabija, FVector(400.0f, 0.0f, 20.0f));
	P->Wait(0.2f);
	P->Do([this, Raktabija]()
	{
		FPlay::Kaveri()->InvulnTimer = 1000.0f;
		(*Raktabija)->TakeDamage(100.0f, FDamageEvent(), nullptr, nullptr);
		TestEqual(TEXT("A broken husk leaves two shards"), CountUpHere(EEnemyType::Raktabindu), 2);
	});
	P->Wait(0.5f);
	P->Do([this]()
	{
		for (TActorIterator<ALevelGenerator> It(FPlay::World()); It; ++It)
		{
			It->ClearLevel();
		}
	});
	P->Wait(0.1f);
	P->Do([this]() { TestEqual(TEXT("Clearing the level takes the shards too"), CountUpHere(EEnemyType::Raktabindu), 0); });

	P->SpawnEnemy(AMayasura::StaticClass(), 500.0f, true);
	P->Do([P]()
	{
		AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
		Boss->Phase1Attacks = Boss->Phase2Attacks.FilterByPredicate([](const FBossAttackPattern& Attack) { return Attack.AttackName == TEXT("Summon"); });
		Boss->Phase1Attacks[0].Cooldown = 1.0f;
	});
	P->Until(TEXT("Mayasura calls two Marichas"), 6.0f, []() { return CountUpHere(EEnemyType::Maricha) == 2; });
	P->Wait(4.0f);
	P->Do([this, P]()
	{
		TestEqual(TEXT("Never more than two"), CountUpHere(EEnemyType::Maricha), 2);
		P->Enemy->ApplyHit(10000, FVector::ZeroVector, 0.0f);
		TestEqual(TEXT("They fall with their master"), CountUpHere(EEnemyType::Maricha), 0);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossRushTest, "Kaveri.Play.BossesChargeAndLeapInTheirArena", KaveriPlayTests::Flags)
bool FKaveriBossRushTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	struct FCase { TSubclassOf<AKaveriBoss> Boss; const TCHAR* Attack; };
	for (const FCase& Case : { FCase{ ANakra::StaticClass(), TEXT("Charge") }, FCase{ AKabandha::StaticClass(), TEXT("Charge") }, FCase{ AMahaYali::StaticClass(), TEXT("Leap") } })
	{
		const FString Name = Case.Boss->GetName() + TEXT(": ");
		P->Start();
		P->SpawnEnemy(Case.Boss, 700.0f, true);
		P->Do([P, Attack = FString(Case.Attack)]()
		{
			AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
			Boss->Phase1Attacks = Boss->Phase1Attacks.FilterByPredicate([Attack](const FBossAttackPattern& A) { return A.AttackName == Attack; });
			P->StartX = Boss->GetActorLocation().X;
		});
		P->Until(*(Name + TEXT("it reaches her and hurts her")), 8.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < 4; });

		// She stays outside its arena for a while
		P->Do([P]()
		{
			FPlay::Kaveri()->InvulnTimer = 1000.0f;
			FPlay::Kaveri()->StartLevelAt(FVector(P->StartX + 1450.0f, 0.0f, KaveriPlayTests::FloorZ + 100.0f));
		});
		TSharedRef<double> Farthest = MakeShared<double>(0.0);
		TSharedRef<bool> bRushed = MakeShared<bool>(false);
		P->Until(TEXT("ten seconds pass"), 11.0f, [P, Farthest, bRushed, Frames = MakeShared<int32>(0)]()
		{
			*Farthest = FMath::Max(*Farthest, FMath::Abs(P->Enemy->GetActorLocation().X - P->StartX));
			*bRushed |= Cast<AKaveriBoss>(P->Enemy.Get())->IsRushing();
			return ++*Frames >= 600;
		});
		P->Do([this, P, Name, Farthest, bRushed]()
		{
			TestTrue(Name + TEXT("it goes after her"), *bRushed);
			TestTrue(FString::Printf(TEXT("%sit stays in its arena (went %.0f)"), *Name, *Farthest), *Farthest < 1200.0);
			TestTrue(Name + TEXT("it is on the floor again"), FMath::Abs(P->Enemy->GetActorLocation().Z - P->Enemy->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() - KaveriPlayTests::FloorZ) < 10.0 || Cast<AKaveriBoss>(P->Enemy.Get())->IsRushing());
		});
	}

	// The one that can't walk has to be put on the floor, and what it calls has to come out of that floor
	P->Start();
	P->SpawnEnemy(ABrahmarakshasa::StaticClass(), 500.0f, true);
	P->Do([this, P]()
	{
		AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
		TestTrue(TEXT("The banyan stands on the floor"), FMath::Abs(Boss->GetActorLocation().Z - Boss->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() - KaveriPlayTests::FloorZ) < 10.0);
		Boss->Phase1Attacks = Boss->Phase1Attacks.FilterByPredicate([](const FBossAttackPattern& A) { return A.AttackName == TEXT("Eruption"); });
	});
	P->Until(TEXT("roots come up out of the floor and hurt her"), 8.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < 4; });
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
