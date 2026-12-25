#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "BossBase.h"
#include "EnemyAI.h"
#include "Components/StaticMeshComponent.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "PaperSpriteComponent.h"
#include "ItemSpawner.h"
#include "KaveriBosses.h"
#include "LevelGenerator.h"
#include "LevelLoader.h"
#include "LevelTiles.h"
#include "PowerUp.h"
#include "Engine/DamageEvents.h"
#include "EngineUtils.h"

using KaveriPlayTests::FPlay;

// These play the levels the game builds by itself in an empty map
namespace
{
	template <typename T>
	int32 Count()
	{
		int32 Found = 0;
		for (TActorIterator<T> It(FPlay::World()); It; ++It)
		{
			++Found;
		}
		return Found;
	}

	template <typename T>
	T* First()
	{
		TActorIterator<T> It(FPlay::World());
		return It ? *It : nullptr;
	}

	// Opens the map a fresh copy of the game starts in, and leaves everything as the game set it up
	void OpenGame(const TSharedRef<FPlay>& P)
	{
		P->ExpectNewMap();
		P->Do([]()
		{
			FApp::SetFixedDeltaTime(KaveriPlayTests::FrameTime);
			FApp::SetUseFixedTimeStep(true);
			UGameplayStatics::OpenLevel(FPlay::World(), TEXT("/Engine/Maps/Entry"));
		});
		P->UntilNewMap();
		P->Until(TEXT("she lands on the floor of the level"), 2.0f, []() { return FPlay::OnGround(); });
	}

	void LoadLevel(const TSharedRef<FPlay>& P, int32 Index)
	{
		P->Do([Index]() { First<ALevelLoader>()->LoadLevel(Index); });
		P->Until(TEXT("she lands in the new level"), 2.0f, []() { return FPlay::OnGround(); });
	}

	// The map has a level of its own far below, so a test has to keep hold of what it spawns
	template <typename T>
	T* SpawnBeside(float X, float Z = 0.0f)
	{
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		return FPlay::World()->SpawnActor<T>(FPlay::Kaveri()->GetActorLocation() + FVector(X, 0.0f, Z), FRotator::ZeroRotator, Params);
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriFreshStartTest, "Kaveri.Play.StartsLevelOneInAnEmptyMap", KaveriPlayTests::Flags)
bool FKaveriFreshStartTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	P->Do([this]()
	{
		TestTrue(TEXT("The game is running"), FPlay::Game()->CurrentGameState == EGameState::Playing);
		TestEqual(TEXT("It starts at level 1"), FPlay::Game()->CurrentLevelIndex, 0);
		TestEqual(TEXT("There is one level generator"), Count<ALevelGenerator>(), 1);
		TestTrue(TEXT("There is a floor"), Count<ALevelTile>() > 50);
		TestTrue(TEXT("There are enemies"), Count<AEnemyBase>() > 0);
		TestEqual(TEXT("There is an exit door"), Count<AExitDoor>(), 1);
	});
	P->Press(EKeys::A);
	P->Wait(3.0f);
	P->Release(EKeys::A);
	P->Do([this]() { TestTrue(TEXT("She can't walk off the left end"), FPlay::Kaveri()->GetActorLocation().Z > 100.0f && !FPlay::Kaveri()->IsDead()); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriLevelShapeTest, "Kaveri.Play.LevelsCanBeCrossed", KaveriPlayTests::Flags)
bool FKaveriLevelShapeTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	P->Do([this]()
	{
		ALevelGenerator* Generator = First<ALevelGenerator>();
		Generator->PitChance = 1.0f;
		int32 TooLow = 0;
		int32 InWall = 0;
		int32 High = 0;
		int32 OutOfReach = 0;
		for (int32 Try = 0; Try < 40; ++Try)
		{
			Generator->PitChance = Try % 2 ? 1.0f : 0.25f;
			Generator->GenerateLevel();
			TArray<FVector> Platforms;
			for (TActorIterator<ALevelTile> It(FPlay::World()); It; ++It)
			{
				const FVector Location = It->GetActorLocation();
				const bool bInside = Location.X > 0.0f && Location.X < Generator->GetLevelWidth() * Generator->TileSize;
				// The floor's top is at 50 and she is 176 tall
				if (bInside && It->GetClass() == ALevelTile::StaticClass() && Location.Z > 0.0f && Location.Z - 50.0f < 50.0f + 180.0f)
				{
					++TooLow;
				}
				if (bInside && It->GetClass() == ALevelTile::StaticClass() && Location.Z > 0.0f)
				{
					Platforms.Add(Location);
				}
			}
			for (const FVector& Tile : Platforms)
			{
				if (Tile.Z > 300.0f)
				{
					++High;
					const bool bStep = Platforms.ContainsByPredicate([&Tile](const FVector& Other)
					{
						// Up to two open tiles and the rest of the same platform between them
						return Other.Z == 300.0f && FMath::Abs(Other.X - Tile.X) < 650.0f;
					});
					OutOfReach += bStep ? 0 : 1;
				}
			}
			for (TActorIterator<AEnemyBase> It(FPlay::World()); It; ++It)
			{
				if (FMath::Abs(It->GetActorLocation().Z - 145.0f) > 5.0f)
				{
					++InWall; // it was pushed out of something
				}
			}
		}
		TestEqual(TEXT("No platform hangs too low to walk under"), TooLow, 0);
		TestTrue(TEXT("Some platforms are higher than one jump"), High > 0);
		TestEqual(TEXT("Every high platform has a low one beside it"), OutOfReach, 0);
		TestEqual(TEXT("No enemy starts inside something"), InWall, 0);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPlatformTest, "Kaveri.Play.JumpsOntoPlatforms", KaveriPlayTests::Flags)
bool FKaveriPlatformTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([]()
	{
		// The furthest apart the generator puts them: a low platform, two open tiles, then the highest one
		for (const FVector2D& Tile : { FVector2D(300.0, 250.0), FVector2D(400.0, 250.0), FVector2D(700.0, 450.0), FVector2D(800.0, 450.0) })
		{
			FPlay::World()->SpawnActor<ALevelTile>(FVector(Tile.X, 0.0f, KaveriPlayTests::FloorZ + Tile.Y), FRotator::ZeroRotator);
		}
	});

	const auto JumpOnto = [P](const TCHAR* What, float RunTo, float X, float Top)
	{
		P->Press(EKeys::D);
		P->Until(TEXT("she runs up to it"), 2.0f, [RunTo]() { return FPlay::Kaveri()->GetActorLocation().X > RunTo; });
		P->Press(EKeys::SpaceBar);
		P->Until(What, 2.0f, [X, Top]()
		{
			const FVector Location = FPlay::Kaveri()->GetActorLocation();
			return FPlay::OnGround() && Location.X > X && Location.Z > KaveriPlayTests::FloorZ + Top;
		});
		P->Release(EKeys::D);
		P->Release(EKeys::SpaceBar);
		P->Wait(0.5f);
	};
	JumpOnto(TEXT("she jumps from the floor onto a low platform"), 60.0f, 240.0f, 300.0f);
	JumpOnto(TEXT("she jumps from there onto the highest kind"), 420.0f, 640.0f, 500.0f);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriLowPlatformTest, "Kaveri.Play.JumpsUnderALowPlatform", KaveriPlayTests::Flags)
bool FKaveriLowPlatformTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([]()
	{
		// As low as the generator puts them, and long enough to run under for the whole test
		for (float X = 200.0f; X <= 4000.0f; X += 100.0f)
		{
			FPlay::World()->SpawnActor<ALevelTile>(FVector(X, 0.0f, KaveriPlayTests::FloorZ + 250.0f), FRotator::ZeroRotator);
		}
	});
	P->Press(EKeys::D);
	P->Until(TEXT("she runs in under it"), 3.0f, []() { return FPlay::Kaveri()->GetActorLocation().X > 400.0f; });

	// Counts how often she leaves the floor in a second and a half, letting go of jump after HoldFor seconds
	const auto Hops = [this, P](const TCHAR* What, float HoldFor)
	{
		struct FSeen
		{
			int32 Hops = 0;
			bool bWasOnGround = true;
			float LowestView = 0.0f;
			float HighestView = 0.0f;
		};
		TSharedRef<FSeen> Seen = MakeShared<FSeen>();
		P->Do([P, Seen]()
		{
			P->StartX = FPlay::Kaveri()->GetActorLocation().X;
			Seen->LowestView = Seen->HighestView = FPlay::View().Z;
			FPlay::SendKey(EKeys::SpaceBar, IE_Pressed);
		});
		for (int32 Frame = 0; Frame < 90; ++Frame)
		{
			const bool bLetGo = Frame == FMath::RoundToInt(HoldFor / KaveriPlayTests::FrameTime);
			P->Do([Seen, bLetGo]()
			{
				if (bLetGo)
				{
					FPlay::SendKey(EKeys::SpaceBar, IE_Released);
				}
			});
			P->Wait(KaveriPlayTests::FrameTime);
			P->Do([Seen]()
			{
				Seen->Hops += Seen->bWasOnGround && !FPlay::OnGround();
				Seen->bWasOnGround = FPlay::OnGround();
				const float View = FPlay::View().Z;
				Seen->LowestView = FMath::Min(Seen->LowestView, View);
				Seen->HighestView = FMath::Max(Seen->HighestView, View);
			});
		}
		P->Release(EKeys::SpaceBar);
		P->Do([this, P, Seen, What]()
		{
			TestEqual(FString::Printf(TEXT("%s: one press gives one jump"), What), Seen->Hops, 1);
			const float Ran = FPlay::Kaveri()->GetActorLocation().X - P->StartX;
			TestTrue(FString::Printf(TEXT("%s: she keeps running (went %.0f)"), What, Ran), Ran > 420.0f);
			const float Shake = Seen->HighestView - Seen->LowestView;
			TestTrue(FString::Printf(TEXT("%s: the view stays level (moved %.1f)"), What, Shake), Shake < 2.0f);
		});
		P->Wait(0.3f);
	};
	Hops(TEXT("A short tap"), 0.05f);
	Hops(TEXT("Held down"), 1.4f);
	P->Release(EKeys::D);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriCameraTest, "Kaveri.Play.CameraStaysInTheLevel", KaveriPlayTests::Flags)
bool FKaveriCameraTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	LoadLevel(P, 2);
	P->Wait(0.5f);

	constexpr float HalfWidth = 800.0f;
	constexpr float HalfHeight = 450.0f; // of a 16:9 window
	P->Do([this]()
	{
		const float LeftOfWall = First<ALevelGenerator>()->GetLeftEdge();
		TestTrue(TEXT("At the start, nothing beyond the wall shows"), FPlay::View().X - HalfWidth >= LeftOfWall - 1.0f);

		constexpr float FloorTop = 50.0f;
		const auto DownTheScreen = [](float Z) { return (FPlay::View().Z + HalfHeight - Z) / (2.0f * HalfHeight); };
		TestTrue(TEXT("The ground fills less than 30% of the screen"), DownTheScreen(FloorTop) > 0.7f);
		// The prompt ends at about 0.61. Lying down she is under 60 tall
		TestTrue(TEXT("The game over prompt is above her when she lies on the floor"), DownTheScreen(FloorTop + 60.0f) > 0.62f);

		const ALevelGenerator* Generator = First<ALevelGenerator>();
		FPlay::Kaveri()->SetActorLocation(FVector((Generator->GetLevelWidth() - 4) * Generator->TileSize, 0.0f, 145.0f));
	});
	P->Wait(0.5f);
	P->Do([this]()
	{
		const ALevelGenerator* Generator = First<ALevelGenerator>();
		const float RightOfWall = Generator->GetRightEdge();
		TestTrue(TEXT("At the end, nothing beyond the wall shows"), FPlay::View().X + HalfWidth <= RightOfWall + 1.0f);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPlayLevelTest, "Kaveri.Play.LevelOneFromStartToDoor", KaveriPlayTests::Flags)
bool FKaveriPlayLevelTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	P->Do([]()
	{
		// Pits everywhere they can be, and no dying: this is about the way to the door
		First<ALevelGenerator>()->PitChance = 1.0f;
		First<ALevelLoader>()->LoadLevel(0);
		FPlay::Kaveri()->InvulnTimer = 1000.0f;
	});
	P->Wait(0.5f);
	P->Press(EKeys::D);

	// Runs right, jumps at pits and walls, and keeps attacking
	P->Until(TEXT("she reaches the door with the real keys"), 120.0f, []()
	{
		AKaveriCharacter* Kaveri = FPlay::Kaveri();
		if (FPlay::Game()->HasWon() || Kaveri->IsDead())
		{
			return FPlay::Game()->HasWon();
		}

		const FVector Ahead = Kaveri->GetActorLocation() + FVector(60.0f, 0.0f, 0.0f);
		FHitResult Hit;
		const bool bFloorAhead = FPlay::World()->LineTraceSingleByChannel(Hit, Ahead, Ahead - FVector(0.0f, 0.0f, 300.0f), ECC_WorldStatic);
		const bool bBlocked = Kaveri->GetVelocity().X < 20.0f && GFrameCounter % 90 == 0;
		if (FPlay::OnGround() && (!bFloorAhead || bBlocked))
		{
			FPlay::SendKey(EKeys::SpaceBar, IE_Pressed);
		}
		else if (!FPlay::OnGround() && Kaveri->GetVelocity().Z < 0.0f)
		{
			FPlay::SendKey(EKeys::SpaceBar, IE_Released);
		}
		if (GFrameCounter % 20 == 0)
		{
			FPlay::SendKey(EKeys::Z, IE_Pressed);
			FPlay::SendKey(EKeys::Z, IE_Released);
		}
		return false;
	});
	P->Release(EKeys::SpaceBar);
	P->Release(EKeys::D);
	P->Do([this]()
	{
		TestTrue(TEXT("The level is won"), FPlay::Game()->CurrentGameState == EGameState::LevelEnd);
		TestTrue(TEXT("Level 2 is unlocked"), FPlay::Game()->MaxLevelUnlocked >= 2);
	});

	P->Wait(1.1f);
	P->Tap(EKeys::SpaceBar);
	P->Wait(0.5f);
	P->Do([this]()
	{
		TestTrue(TEXT("Jump goes on to the next level"), FPlay::Game()->CurrentGameState == EGameState::Playing);
		TestEqual(TEXT("It is level 2"), FPlay::Game()->CurrentLevelIndex, 1);
		TestTrue(TEXT("She is back at the start"), FPlay::Kaveri()->GetActorLocation().X < 500.0f);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPropsTest, "Kaveri.Play.PotsChestsAndWalls", KaveriPlayTests::Flags)
bool FKaveriPropsTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	TSharedRef<int32> Before = MakeShared<int32>(0);
	TSharedRef<TWeakObjectPtr<AActor>> Prop = MakeShared<TWeakObjectPtr<AActor>>();
	constexpr float OnFloor = -38.0f; // a tile is lower than the middle of her body
	P->Start();

	P->Do([Prop]() { *Prop = SpawnBeside<ABreakableWall>(110.0f, OnFloor); });
	P->Tap(EKeys::Z);
	P->Until(TEXT("the blade breaks a breakable wall"), 1.5f, [Prop]() { return !Prop->IsValid(); });
	P->Wait(1.0f);

	P->Do([Before, Prop]()
	{
		*Before = FPlay::Game()->Raindrops;
		*Prop = SpawnBeside<APot>(110.0f, OnFloor);
	});
	P->Tap(EKeys::Z);
	P->Until(TEXT("the blade breaks a pot and a raindrop appears"), 1.5f, [Prop]() { return !Prop->IsValid() && Count<APowerUp>() == 1; });
	P->Press(EKeys::D);
	P->Until(TEXT("she picks the raindrop up"), 2.0f, []() { return Count<APowerUp>() == 0; });
	P->Release(EKeys::D);
	P->Do([this, Before]() { TestEqual(TEXT("A raindrop pickup is worth 10"), FPlay::Game()->Raindrops - *Before, 10); });
	P->Wait(0.5f);

	P->Do([Before, Prop]()
	{
		*Before = FPlay::Game()->Raindrops;
		*Prop = SpawnBeside<AChest>(200.0f, OnFloor);
	});
	P->Press(EKeys::D);
	P->Until(TEXT("walking into a chest opens it"), 2.0f, [Prop]() { return !Prop->IsValid(); });
	P->Release(EKeys::D);
	P->Do([this, Before]() { TestTrue(TEXT("A chest gives raindrops"), FPlay::Game()->Raindrops - *Before >= 10); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriLevelEnemyTest, "Kaveri.Play.LevelEnemies", KaveriPlayTests::Flags)
bool FKaveriLevelEnemyTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	TSharedRef<TWeakObjectPtr<AEnemyAI>> Enemy = MakeShared<TWeakObjectPtr<AEnemyAI>>();
	TSharedRef<int32> Before = MakeShared<int32>(0);
	P->Start();

	auto Spawn = [P, Enemy](EEnemyType Type, float X)
	{
		P->Do([Enemy, Type, X]()
		{
			if (Enemy->IsValid())
			{
				(*Enemy)->Destroy();
			}
			const FTransform Place(FPlay::Kaveri()->GetActorLocation() + FVector(X, 0.0f, 5.0f));
			AEnemyAI* Spawned = FPlay::World()->SpawnActorDeferred<AEnemyAI>(AEnemyAI::StaticClass(), Place);
			Spawned->EnemyType = Type;
			Spawned->ItemDropChance = 0.0f;
			Spawned->FinishSpawning(Place);
			Spawned->SpawnDefaultController();
			*Enemy = Spawned;
			FPlay::Kaveri()->Stats->CurrentHp = 4;
			FPlay::Kaveri()->InvulnTimer = 0.0f;
		});
	};

	// Shots, from far enough away that nothing touches her
	for (EEnemyType Type : { EEnemyType::Imp, EEnemyType::Guard, EEnemyType::Cultist, EEnemyType::Spirit })
	{
		Spawn(Type, 500.0f);
		const FString Name = StaticEnum<EEnemyType>()->GetNameStringByValue(static_cast<int64>(Type));
		P->Until(*(Name + TEXT("'s shots reach her")), 12.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < 4; });
		P->Wait(0.5f);
	}

	// Patrol: it walks both ways and stays on the floor
	Spawn(EEnemyType::Guard, 900.0f);
	TSharedRef<FVector2D> Range = MakeShared<FVector2D>(0.0, 0.0);
	P->Do([Range, Enemy]() { Range->X = Range->Y = (*Enemy)->GetActorLocation().X; FPlay::Kaveri()->InvulnTimer = 1000.0f; });
	P->Until(TEXT("a guard walks its whole patrol, both ways"), 15.0f, [Range, Enemy]()
	{
		const double X = (*Enemy)->GetActorLocation().X;
		Range->X = FMath::Min(Range->X, X);
		Range->Y = FMath::Max(Range->Y, X);
		return Range->Y - Range->X > 580.0;
	});
	P->Do([this, Enemy]() { TestTrue(TEXT("It walks on the floor"), (*Enemy)->GetCharacterMovement()->IsMovingOnGround()); });

	// Touching it hurts
	Spawn(EEnemyType::Cultist, 200.0f);
	P->Do([Enemy]() { (*Enemy)->ShootInterval = 1000.0f; });
	P->Wait(0.2f);
	P->Press(EKeys::D);
	P->Until(TEXT("walking into an enemy hurts her"), 3.0f, []() { return FPlay::Kaveri()->GetCurrentHp() == 3; });
	P->Release(EKeys::D);
	P->Wait(1.0f);

	// Beating it pays
	Spawn(EEnemyType::Cultist, 110.0f);
	P->Do([Enemy, Before]()
	{
		(*Enemy)->ShootInterval = 1000.0f;
		FPlay::Kaveri()->InvulnTimer = 1000.0f;
		FPlay::Kaveri()->bFacingRight = true;
		*Before = FPlay::Game()->Raindrops;
	});
	P->Tap(EKeys::Z);
	P->Until(TEXT("the blade beats it"), 2.0f, [Enemy]() { return !Enemy->IsValid() || (*Enemy)->bIsDead; });
	P->Do([this, Before]() { TestEqual(TEXT("It gives a raindrop"), FPlay::Game()->Raindrops - *Before, 1); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriEnemyArtTest, "Kaveri.Play.EnemyMovesAndLevelArt", KaveriPlayTests::Flags)
bool FKaveriEnemyArtTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	TSharedRef<TWeakObjectPtr<AEnemyAI>> Enemy = MakeShared<TWeakObjectPtr<AEnemyAI>>();
	P->Start();

	auto Shows = [Enemy](const FString& Name)
	{
		const UPaperFlipbook* Flipbook = Enemy->IsValid() ? (*Enemy)->Sprite->GetFlipbook() : nullptr;
		return Flipbook && Flipbook->GetName() == TEXT("FB_") + Name;
	};

	for (EEnemyType Type : { EEnemyType::Imp, EEnemyType::Guard, EEnemyType::Spirit, EEnemyType::Cultist })
	{
		const FString Name = StaticEnum<EEnemyType>()->GetNameStringByValue(static_cast<int64>(Type));
		const bool bWalks = Type == EEnemyType::Imp || Type == EEnemyType::Guard;
		P->Do([Enemy, Type]()
		{
			const FTransform Place(FPlay::Kaveri()->GetActorLocation() + FVector(500.0f, 0.0f, 5.0f));
			AEnemyAI* Spawned = FPlay::World()->SpawnActorDeferred<AEnemyAI>(AEnemyAI::StaticClass(), Place);
			Spawned->EnemyType = Type;
			Spawned->MaxHp = 2;
			Spawned->ItemDropChance = 0.0f;
			Spawned->FinishSpawning(Place);
			Spawned->SpawnDefaultController();
			*Enemy = Spawned;
			FPlay::Kaveri()->InvulnTimer = 1000.0f;
		});
		P->Until(*(Name + (bWalks ? TEXT(" walks") : TEXT(" stands"))), 1.0f, [Shows, Name, bWalks]() { return Shows(Name + (bWalks ? TEXT("_Move") : TEXT("_Idle"))); });
		P->Do([this, Enemy, Name]() { TestFalse(Name + TEXT("'s plain shape is hidden"), (*Enemy)->Placeholder->IsVisible()); });
		P->Until(*(Name + TEXT(" attacks")), 2.0f, [Shows, Name]() { return Shows(Name + TEXT("_Attack")); });
		P->Wait(0.1f);
		P->Do([this, Enemy, Name]()
		{
			TestTrue(Name + TEXT(" stands still to attack"), FMath::Abs((*Enemy)->GetVelocity().X) < 60.0f);
			(*Enemy)->TakeDamage(1.0f, FDamageEvent(), nullptr, nullptr);
		});
		P->Do([this, Shows, Name]() { TestTrue(Name + TEXT(" flinches"), Shows(Name + TEXT("_Hit"))); });
		P->Do([Enemy]() { (*Enemy)->TakeDamage(1.0f, FDamageEvent(), nullptr, nullptr); });
		P->Do([this, Shows, Name]() { TestTrue(Name + TEXT(" falls apart"), Shows(Name + TEXT("_Defeat"))); });
		P->Until(*(Name + TEXT(" is gone")), 1.5f, [Enemy]() { return !Enemy->IsValid(); });
	}

	P->Do([this]()
	{
		ALevelTile* Tile = FPlay::World()->SpawnActor<ALevelTile>(FVector(2000.0f, 0.0f, 2000.0f), FRotator::ZeroRotator);
		TestTrue(TEXT("A block shows its picture"), Tile && Tile->Picture->GetSprite() && !Tile->Shape->IsVisible());
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPatrolTest, "Kaveri.Play.ChaserPatrolsBothWays", KaveriPlayTests::Flags)
bool FKaveriPatrolTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	TSharedRef<bool> bWentFar = MakeShared<bool>(false);
	P->Start();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 2000.0f, true); // too far away to notice her
	P->Do([P]() { P->Enemy->SetState(EEnemyState::Patrol); });
	P->Until(TEXT("it walks to the end of its patrol and back"), 10.0f, [P, bWentFar]()
	{
		const double Offset = P->Enemy->GetActorLocation().X - 2000.0;
		*bWentFar |= Offset > 230.0;
		return *bWentFar && Offset < 60.0;
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossLevelTest, "Kaveri.Play.BossLevels", KaveriPlayTests::Flags)
bool FKaveriBossLevelTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);

	for (int32 Index : { 2, 5, 8, 9 })
	{
		LoadLevel(P, Index);
		P->Do([this, Index]()
		{
			const FString Level = FString::Printf(TEXT("Level %d "), Index + 1);
			TestEqual(Level + TEXT("has one boss"), Count<AKaveriBoss>(), 1);
			UClass* Expected = Index == 2 ? AYakshaGatekeeper::StaticClass() : Index == 5 ? AArchivist::StaticClass() : Index == 8 ? AEclipseWarden::StaticClass() : ADroughtAsura::StaticClass();
			TestTrue(Level + TEXT("has its own boss"), First<AKaveriBoss>()->GetClass() == Expected);
			TestTrue(Level + TEXT("lets the boss stand on the floor"), First<AKaveriBoss>()->GetCharacterMovement()->IsMovingOnGround());
			TestEqual(Level + TEXT("has no other enemies"), Count<AEnemyBase>(), 0);
			TestTrue(Level + TEXT("knows about the boss"), FPlay::Game()->bIsBossAlive);
			FPlay::Kaveri()->InvulnTimer = 1000.0f;
			FPlay::Kaveri()->StartLevelAt(First<ALevelGenerator>()->GetExitPosition());
		});
		P->Wait(0.5f);
		P->Do([this, Index]()
		{
			TestFalse(TEXT("The door stays shut while the boss lives"), FPlay::Game()->HasWon());
			First<AKaveriBoss>()->ApplyHit(1000, FVector::ZeroVector, 0.0f);
			TestTrue(TEXT("Beating the boss wins"), FPlay::Game()->CurrentGameState == (Index == 9 ? EGameState::Victory : EGameState::LevelEnd));
		});
		P->Wait(1.1f);
		if (Index == 2)
		{
			P->Tap(EKeys::SpaceBar);
			P->Wait(0.5f);
			P->Do([this]()
			{
				TestEqual(TEXT("Level 4 comes after the first boss"), FPlay::Game()->CurrentLevelIndex, 3);
				TestEqual(TEXT("The boss is gone"), Count<AKaveriBoss>(), 0);
				TestTrue(TEXT("Normal enemies are back"), Count<AEnemyBase>() > 0);
			});
		}
	}

	// After the last boss, jump starts the climb again
	P->ExpectNewMap();
	P->Tap(EKeys::SpaceBar);
	P->UntilNewMap();
	P->Do([this]()
	{
		TestTrue(TEXT("A new climb starts"), FPlay::Game()->CurrentGameState == EGameState::Playing);
		TestEqual(TEXT("It starts at level 1"), FPlay::Game()->CurrentLevelIndex, 0);
		TestEqual(TEXT("The level is built once"), Count<AExitDoor>(), 1);
		TestEqual(TEXT("She has full health"), FPlay::Kaveri()->GetCurrentHp(), FPlay::Kaveri()->GetMaxHp());
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSimpleBossTest, "Kaveri.Play.SimpleBossChangesPhase", KaveriPlayTests::Flags)
bool FKaveriSimpleBossTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([this]()
	{
		ABossBase* Boss = SpawnBeside<ABossBase>(600.0f);
		Boss->TakeDamage(Boss->GetMaxHp() / 2 - 1, FDamageEvent(), nullptr, nullptr);
		TestEqual(TEXT("It starts in phase 1"), Boss->CurrentPhase, 1);
		Boss->TakeDamage(1, FDamageEvent(), nullptr, nullptr);
		TestEqual(TEXT("At half health, damage from her weapons brings on phase 2"), Boss->CurrentPhase, 2);
		Boss->TakeDamage(1000, FDamageEvent(), nullptr, nullptr);
		TestTrue(TEXT("Beating it wins the level"), FPlay::Game()->CurrentGameState == EGameState::LevelEnd);
	});
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
