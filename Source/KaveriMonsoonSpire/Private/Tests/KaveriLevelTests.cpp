#include "KaveriPlay.h"
#include "KaveriClimber.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "BossBase.h"
#include "EnemyAI.h"
#include "EnemyRoster.h"
#include "Components/StaticMeshComponent.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "PaperSpriteComponent.h"
#include "ItemSpawner.h"
#include "KaveriBosses.h"
#include "LevelDifficulty.h"
#include "LevelGenerator.h"
#include "LevelLoader.h"
#include "LevelRegions.h"
#include "LevelShrines.h"
#include "LevelSupports.h"
#include "LevelTiles.h"
#include "LevelTraps.h"
#include "PowerUp.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/DamageEvents.h"
#include "Engine/OverlapResult.h"
#include "EngineUtils.h"

using KaveriPlayTests::FClimber;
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
	void OpenGame(const TSharedRef<FPlay>& P, bool bKeepSave = false)
	{
		P->ExpectNewMap();
		P->Do([bKeepSave]()
		{
			if (!bKeepSave)
			{
				FPlay::UseEmptySave(); // or it would go on from another test's checkpoint
			}
			FApp::SetFixedDeltaTime(KaveriPlayTests::FrameTime);
			FApp::SetUseFixedTimeStep(true);
			UGameplayStatics::OpenLevel(FPlay::World(), TEXT("/Engine/Maps/Entry"));
		});
		P->UntilNewMap();
		P->Until(TEXT("she lands on the floor of the level"), 2.0f, []() { return FPlay::OnGround(); });
	}

	void Defeat(const TSharedRef<FPlay>& P)
	{
		P->Do([]()
		{
			FPlay::Kaveri()->InvulnTimer = 0.0f;
			FPlay::Kaveri()->TakeKaveriDamage(100);
		});
	}

	void LoadLevel(const TSharedRef<FPlay>& P, int32 Index)
	{
		P->Do([Index]() { First<ALevelLoader>()->LoadLevel(Index); });
		P->Until(TEXT("she lands in the new level"), 2.0f, []() { return FPlay::OnGround(); });
	}

	// Finds its way along a level with her real keys: runs, jumps gaps and steps, dashes over the long ones,
	// waits for rafts and lifts, and hits what is in the way
	class FRunner
	{
	public:
		int32 Falls = 0;

		void Step()
		{
			AKaveriCharacter* Kaveri = FPlay::Kaveri();
			const FVector At = Kaveri->GetActorLocation();
			const double Feet = At.Z - Kaveri->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();

			// The spikes are switched off for this, so after a fall she goes on from where she last stood well
			if (Feet < -80.0)
			{
				++Falls;
				Stop();
				Kaveri->StartLevelAt(Safe);
				LandingX = 0.0; // of the jump that failed
				bNeedsDash = false;
				return;
			}
			if (FPlay::OnGround() && Kaveri->GetMovementBase() && !Cast<AMovingPlatform>(Kaveri->GetMovementBase()->GetOwner())
				&& IsLevel(At.X - 60.0, Feet) && IsLevel(At.X + 60.0, Feet))
			{
				Safe = At;
			}

			if (EnemyAhead(At))
			{
				// Enemies are solid, so she beats them before she goes on
				Hold(EKeys::SpaceBar, bJumping, false);
				Hold(EKeys::D, bRunning, !FPlay::OnGround() && At.X < LandingX);
				if (GFrameCounter % 20 == 0)
				{
					FPlay::SendKey(EKeys::Z, IE_Pressed);
					FPlay::SendKey(EKeys::Z, IE_Released);
				}
				return;
			}

			if (FPlay::OnGround())
			{
				if (bJumping && ++FramesHeld < 12)
				{
					return; // the jump is only just asked for
				}
				FramesDown = bJumping ? 0 : FramesDown; // a key let go and pressed in one frame counts as held
				Hold(EKeys::SpaceBar, bJumping, false);
				Hold(EKeys::X, bDashing, false);
				if (++FramesDown < 4)
				{
					return;
				}
				// She takes off at the very edge, at full speed
				if (HasFloor(At.X + 30.0, Feet) && !IsBlocked(At.X, Feet))
				{
					Hold(EKeys::D, bRunning, true);
					LandingX = UE_BIG_NUMBER;
					return;
				}

				bNeedsDash = false;
				if (FindLanding(At.X, Feet))
				{
					Hold(EKeys::D, bRunning, true);
					Hold(EKeys::SpaceBar, bJumping, true);
					FramesHeld = 0;
					return;
				}
				// Nothing in reach yet: stand and wait, or break what is there
				Hold(EKeys::D, bRunning, false);
				if (GFrameCounter % 30 == 0)
				{
					FPlay::SendKey(EKeys::Z, IE_Pressed);
					FPlay::SendKey(EKeys::Z, IE_Released);
				}
				return;
			}

			FramesDown = 0;
			const double Rise = Kaveri->GetVelocity().Z;
			if (bNeedsDash && Rise < 200.0)
			{
				Hold(EKeys::X, bDashing, true);
				bNeedsDash = false;
			}
			if (Rise < 0.0)
			{
				Hold(EKeys::SpaceBar, bJumping, false);
			}
			// She can come to rest against the corner of a block, so she always moves on in the end
			Hold(EKeys::D, bRunning, At.X < LandingX || FMath::Abs(Rise) < 5.0);
		}

		void Stop()
		{
			Hold(EKeys::D, bRunning, false);
			Hold(EKeys::SpaceBar, bJumping, false);
			Hold(EKeys::X, bDashing, false);
		}

	private:
		bool bRunning = false;
		bool bJumping = false;
		bool bDashing = false;
		bool bNeedsDash = false;
		int32 FramesHeld = 0; // since jump was pressed
		int32 FramesDown = 0; // since she landed
		double LandingX = 0.0;
		FVector Safe = FVector::ZeroVector;

		static void Hold(const FKey& Key, bool& bHeld, bool bWanted)
		{
			if (bHeld != bWanted)
			{
				bHeld = bWanted;
				FPlay::SendKey(Key, bWanted ? IE_Pressed : IE_Released);
			}
		}

		static FCollisionQueryParams Unseen()
		{
			FCollisionQueryParams Params(NAME_None, false, FPlay::Kaveri());
			for (TActorIterator<AEnemyBase> It(FPlay::World()); It; ++It)
			{
				Params.AddIgnoredActor(*It); // one that floats over a pit is no place to land
			}
			return Params;
		}

		// What a plumb line meets, unless it is the bottom of a pit
		static bool Plumb(double X, double From, double To, FHitResult& Hit)
		{
			return FPlay::World()->LineTraceSingleByChannel(Hit, FVector(X, 0.0, From), FVector(X, 0.0, To), ECC_WorldStatic, Unseen())
				&& !Cast<ASpikePit>(Hit.GetActor());
		}

		static bool EnemyAhead(const FVector& At)
		{
			for (TActorIterator<AEnemyBase> It(FPlay::World()); It; ++It)
			{
				const FVector Away = It->GetActorLocation() - At;
				if (Away.X > -30.0 && Away.X < 110.0 && FMath::Abs(Away.Z) < 120.0)
				{
					return true;
				}
			}
			return false;
		}

		static bool HasFloor(double X, double Feet)
		{
			FHitResult Hit;
			return Plumb(X, Feet + 100.0, Feet - 900.0, Hit);
		}

		static bool IsLevel(double X, double Feet)
		{
			FHitResult Hit;
			return Plumb(X, Feet + 20.0, Feet - 20.0, Hit) && !Hit.bStartPenetrating && !Cast<ACrumblingLedge>(Hit.GetActor());
		}

		static bool IsBlocked(double X, double Feet)
		{
			FHitResult Hit;
			for (const double Height : { 45.0, 100.0, 170.0 })
			{
				if (FPlay::World()->LineTraceSingleByChannel(Hit, FVector(X, 0.0, Feet + Height), FVector(X + 75.0, 0.0, Feet + Height), ECC_WorldStatic, Unseen()))
				{
					return true;
				}
			}
			return false;
		}

		bool FindLanding(double X, double Feet)
		{
			for (double Away = 60.0; Away < 700.0; Away += 20.0)
			{
				FHitResult Hit;
				if (!Plumb(X + Away, Feet + 380.0, Feet - 900.0, Hit))
				{
					continue;
				}
				if (Hit.bStartPenetrating)
				{
					return false; // too high to jump on
				}
				// Seconds until she comes down to this height, from her jump speed and gravity
				const double Height = Hit.ImpactPoint.Z - Feet;
				const double Gravity = 980.0 * 2.2;
				const double Seconds = (1300.0 + FMath::Sqrt(FMath::Max(0.0, 1300.0 * 1300.0 - 2.0 * Gravity * Height))) / Gravity;
				const double Reach = 480.0 * Seconds - 25.0;
				if (Height > 360.0 || Away > Reach + 220.0)
				{
					return false;
				}
				bNeedsDash = Away > Reach;
				LandingX = X + Away + 45.0;
				return true;
			}
			return false;
		}
	};

	// Runs along a level of rooms, or climbs through one with a map
	class FCrosser
	{
	public:
		FRunner Runner;
		TUniquePtr<FClimber> Climber;

		void Step()
		{
			if (!First<ALevelGenerator>()->GetLayout().bMap)
			{
				Runner.Step();
				return;
			}
			if (!Climber)
			{
				Climber = MakeUnique<FClimber>();
			}
			Climber->Step();
		}

		void Stop()
		{
			Climber ? Climber->Stop() : Runner.Stop();
		}

		int32 GetFalls() const { return Climber ? Climber->Mishaps : Runner.Falls; }
	};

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

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriLevelShapeTest, "Kaveri.Play.RegionsAreWellFormed", KaveriPlayTests::Flags)
bool FKaveriLevelShapeTest::RunTest(const FString& Parameters)
{
	TestEqual(TEXT("Every level is a region of its own"), LevelRegions::Num(), GetDefault<AKaveriGameMode>()->TotalLevels);
	TSet<FName> Names;
	TSet<FString> Stories;
	for (int32 Index = 0; Index < LevelRegions::Num(); ++Index)
	{
		const FLevelRegion& Region = LevelRegions::Get(Index);
		Names.Add(Region.Name);
		const FString Story = LevelRegions::GetStory(Index);
		TestTrue(Region.Name.ToString() + TEXT(" has a line of its own that fits on the screen"), Story.Len() > 20 && Story.Len() <= 76 && !Stories.Contains(Story));
		Stories.Add(Story);
		int32 Pits = 0;
		int32 Traps = 0;
		for (int32 i = 0; i < Region.Rooms.Num(); ++i)
		{
			const FLevelRoom& Room = Region.Rooms[i];
			const FString Which = FString::Printf(TEXT("%s, room %d: "), *Region.Name.ToString(), i + 1);
			for (const FString& Row : Room.Rows)
			{
				TestEqual(Which + TEXT("each row is as long as a room"), Row.Len(), LevelRegions::RoomWidth);
				for (const TCHAR Mark : Row)
				{
					TestTrue(Which + TEXT("only known marks are used"), FString(TEXT("#.~^tfokeM>L|pcb")).Contains(FString::Chr(Mark), ESearchCase::CaseSensitive));
					Traps += FString(TEXT("^tfok~ML")).Contains(FString::Chr(Mark), ESearchCase::CaseSensitive) ? 1 : 0;
				}
			}
			for (int32 X = 0; X < LevelRegions::RoomWidth; ++X)
			{
				Pits += Room.At(X, 0) != TEXT('#') && Room.At(X - 1, 0) == TEXT('#') ? 1 : 0;
				for (int32 Z = 0; Z < Room.Rows.Num(); ++Z)
				{
					const TCHAR Mark = Room.At(X, Z);
					if (Mark != TEXT('.') && FString(TEXT("^tfepc")).Contains(FString::Chr(Mark), ESearchCase::CaseSensitive))
					{
						TestTrue(Which + FString::Printf(TEXT("%c in column %d stands on something"), Mark, X), Room.At(X, Z - 1) == TEXT('#'));
					}
				}
				if (X < 2 || X > 16)
				{
					TestTrue(Which + TEXT("it starts and ends on floor"), Room.At(X, 0) == TEXT('#'));
					TestTrue(Which + TEXT("nothing solid stands on its ends"), Room.At(X, 1) != TEXT('#') && Room.At(X, 2) != TEXT('#'));
				}
			}
		}
		AddInfo(FString::Printf(TEXT("%s: %d rooms, %d pits, %d traps and moving parts"), *Region.Name.ToString(), Region.Rooms.Num(), Pits, Traps));
		TestTrue(Region.Name.ToString() + TEXT(" has several pits"), Pits >= 2);
		TestTrue(Region.Name.ToString() + TEXT(" is not a boss's arena only"), Region.Rooms.Num() >= 3);
	}
	TestEqual(TEXT("Every region has pictures of its own"), Names.Num(), LevelRegions::Num());

	for (int32 Index = 0; Index < LevelRegions::Num(); ++Index)
	{
		const FLevelMap& Map = LevelRegions::Get(Index).Map;
		const FString Which = LevelRegions::Get(Index).Name.ToString() + TEXT(", map: ");
		int32 Springs = 0;
		for (const TPair<TCHAR, TArray<FLevelRoom>>& Chamber : Map.Chambers)
		{
			bool bSpring = false;
			for (const FLevelRoom& Room : Chamber.Value)
			{
				const FString Where = Which + FString::Printf(TEXT("chamber %c, "), Chamber.Key);
				TestEqual(Where + TEXT("it is as high as the others"), Room.Rows.Num(), LevelRegions::ChamberHeight);
				for (const FString& Row : Room.Rows)
				{
					TestEqual(Where + TEXT("each row is as long as a room"), Row.Len(), LevelRegions::RoomWidth);
					for (const TCHAR Mark : Row)
					{
						TestTrue(Where + TEXT("only known marks are used"), FString(TEXT("#=.~^tfokeM>L|pcbsr@XS!BGxl:")).Contains(FString::Chr(Mark), ESearchCase::CaseSensitive));
					}
					bSpring |= Row.Contains(TEXT("s"), ESearchCase::CaseSensitive);
				}
				for (int32 X = 0; X < LevelRegions::RoomWidth; ++X)
				{
					for (int32 Z = 1; Z < LevelRegions::ChamberHeight; ++Z)
					{
						const TCHAR Mark = Room.At(X, Z);
						const TCHAR Under = Room.At(X, Z - 1);
						if (Mark != TEXT('.') && FString(TEXT("^tfepcs@X")).Contains(FString::Chr(Mark), ESearchCase::CaseSensitive))
						{
							TestTrue(Where + FString::Printf(TEXT("%c in column %d stands on something"), Mark, X), Under == TEXT('#') || Under == TEXT('='));
						}
					}
				}
			}
			Springs += bSpring ? 1 : 0;
		}
		TestEqual(Which + TEXT("there is one place for a hidden spring"), Springs, Map.IsEmpty() ? 0 : 1);
		for (const FString& Row : Map.Plan)
		{
			TestEqual(Which + TEXT("the plan is a full grid"), Row.Len(), Map.Plan[0].Len());
			for (const TCHAR Mark : Row)
			{
				TestTrue(Which + TEXT("each chamber of the plan is drawn"), Mark == TEXT('#') || Mark == TEXT('.') || Map.Chambers.Contains(Mark));
			}
		}
	}

	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	P->Do([this]()
	{
		ALevelGenerator* Generator = First<ALevelGenerator>();
		for (int32 Index = 0; Index < LevelRegions::Num(); ++Index)
		{
			Generator->LevelIndex = Index;
			Generator->GenerateLevel();
			const FString Level = FString::Printf(TEXT("Level %d: "), Index + 1);
			for (TActorIterator<AEnemyBase> It(FPlay::World()); It; ++It)
			{
				// They come in different sizes, so this asks the level itself
				const UCapsuleComponent* Body = It->GetCapsuleComponent();
				const FCollisionShape Shape = FCollisionShape::MakeCapsule(Body->GetScaledCapsuleRadius() - 2.0f, Body->GetScaledCapsuleHalfHeight() - 2.0f);
				FCollisionQueryParams Params;
				Params.AddIgnoredActor(*It);
				TArray<FOverlapResult> Hits;
				FPlay::World()->OverlapMultiByObjectType(Hits, It->GetActorLocation(), FQuat::Identity, FCollisionObjectQueryParams(FCollisionObjectQueryParams::AllObjects), Shape, Params);
				const FOverlapResult* Hit = Hits.FindByPredicate([](const FOverlapResult& Found) { return Found.Component.IsValid() && !Found.Component->GetOwner()->IsA<APawn>() && Found.Component->GetCollisionResponseToChannel(ECC_Pawn) == ECR_Block; });
				TestNull(Level + FString::Printf(TEXT("%s at %.0f, %.0f starts clear of everything, not in %s"), *UEnum::GetValueAsString(It->EnemyType), It->GetActorLocation().X, It->GetActorLocation().Z, Hit ? *GetNameSafe(Hit->GetActor()) : TEXT("anything")), Hit);
			}
			TestEqual(Level + TEXT("ledges that float in the air"), First<ALevelSupports>()->CountFloating(), 0);
			if (Generator->IsBossLevel())
			{
				const float Middle = (Generator->Chunks - 1) * Generator->ChunkWidth * Generator->TileSize;
				for (TActorIterator<ALevelTrap> It(FPlay::World()); It; ++It)
				{
					TestTrue(Level + TEXT("the boss has no traps or pits around it"), FMath::Abs(It->GetActorLocation().X - Middle) > 1500.0f);
				}
			}
			for (TActorIterator<ALevelTile> It(FPlay::World()); It; ++It)
			{
				TestTrue(Level + TEXT("everything belongs to its region"), It->Region == LevelRegions::Get(Index).Name);
			}
		}
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriDifficultyTest, "Kaveri.Play.EveryLevelIsHarder", KaveriPlayTests::Flags)
bool FKaveriDifficultyTest::RunTest(const FString& Parameters)
{
	for (int32 Index = 1; Index < LevelRegions::Num(); ++Index)
	{
		const FLevelDifficulty Before = FLevelDifficulty::Of(Index - 1);
		const FLevelDifficulty Now = FLevelDifficulty::Of(Index);
		const FString Level = FString::Printf(TEXT("Level %d "), Index + 1);
		TestTrue(Level + TEXT("is faster and tougher than the one before"), Now.EnemyHealth > Before.EnemyHealth && Now.EnemySpeed > Before.EnemySpeed
			&& Now.ShotRate > Before.ShotRate && Now.ShotSpeed > Before.ShotSpeed && Now.BossHealth > Before.BossHealth && Now.BossRate > Before.BossRate && Now.TrapRate > Before.TrapRate);
		TestTrue(Level + TEXT("is not shorter or emptier"), Now.Rooms >= Before.Rooms && Now.ExtraEnemies >= Before.ExtraEnemies && Now.Raindrops >= Before.Raindrops);
	}

	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	P->Do([this]()
	{
		ALevelGenerator* Generator = First<ALevelGenerator>();
		const FLevelDifficulty Easiest = FLevelDifficulty::Of(0);
		TestTrue(TEXT("Level 1 is as it was made"), Easiest.EnemyHealth == 1.0f && Easiest.ShotRate == 1.0f && Easiest.TrapRate == 1.0f && Easiest.ExtraEnemies == 0);

		// Built several times, because the rooms and enemies are drawn at random
		for (int32 Index : { 10, 24, 38, 49 })
		{
			const FLevelDifficulty D = FLevelDifficulty::Of(Index);
			const FString Level = FString::Printf(TEXT("Level %d "), Index + 1);
			for (int32 Time = 0; Time < 5; ++Time)
			{
				Generator->LevelIndex = Index;
				Generator->GenerateLevel();
				TestEqual(Level + TEXT("is as long as it should be"), Generator->Chunks, D.Rooms + (Generator->IsBossLevel() ? 2 : 0) + (FPlay::Game()->HidesSanctum(Index) ? 1 : 0));
				TArray<AEnemyAI*> Enemies;
				for (TActorIterator<AEnemyAI> It(FPlay::World()); It; ++It)
				{
					Enemies.Add(*It);
				}
				for (const AEnemyAI* It : Enemies)
				{
					AEnemyAI* AsMade = AEnemyAI::Summon(FPlay::World(), It->EnemyType, FVector(0.0f, 0.0f, 9000.0f)); // one of its kind that no level has changed
					TestTrue(Level + TEXT("has tougher enemies"), It->MaxHp > AsMade->MaxHp);
					TestEqual(Level + TEXT("has enemies that attack sooner"), It->ShootInterval, AsMade->ShootInterval / D.ShotRate, 0.001f);
					TestEqual(Level + TEXT("has quicker shots"), It->BulletSpeed, AsMade->BulletSpeed * D.ShotSpeed, 0.1f);
					TestTrue(Level + TEXT("keeps them out of her starting place"), It->GetActorLocation().X > 700.0);
					TestTrue(Level + TEXT("has its own kinds of enemies"), EnemyRoster::GetEnemies(Index).Contains(It->EnemyType));
					AsMade->Destroy();
				}
				TestTrue(Level + TEXT("has its extra enemies"), Enemies.Num() >= D.ExtraEnemies);
				for (TActorIterator<AKaveriBoss> It(FPlay::World()); It; ++It)
				{
					TestTrue(Level + TEXT("has a tougher boss"), It->CurrentHealth > GetDefault<AKaveriBoss>(It->GetClass())->MaxHealth);
				}
			}
		}
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriCrossingTest, "Kaveri.Play.EveryLevelCanBeCrossed", KaveriPlayTests::Flags)
bool FKaveriCrossingTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	P->Do([]() { First<ALevelGenerator>()->bBorrowRooms = false; }); // each room once is enough
	for (int32 Index = 0; Index < LevelRegions::Num(); ++Index)
	{
		TSharedRef<FCrosser> Runner = MakeShared<FCrosser>();
		LoadLevel(P, Index);
		P->Do([]()
		{
			// This is about the way, not about dying
			FPlay::Kaveri()->InvulnTimer = 100000.0f;
			for (TActorIterator<ASpikePit> It(FPlay::World()); It; ++It)
			{
				It->HurtBox->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			}
		});
		P->Until(*FString::Printf(TEXT("she gets through level %d"), Index + 1), 240.0f, [Runner]()
		{
			Runner->Step();
			const ALevelGenerator* Generator = First<ALevelGenerator>();
			const int32 Rooms = Generator->Chunks - (Generator->IsBossLevel() ? 2 : 0);
			return FPlay::Game()->HasWon() || FPlay::Kaveri()->GetActorLocation().X > Rooms * Generator->ChunkWidth * Generator->TileSize;
		});
		P->Do([this, Runner, Index]()
		{
			Runner->Stop();
			AddInfo(FString::Printf(TEXT("Level %d crossed with %d mishaps"), Index + 1, Runner->GetFalls()));
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriMapsTest, "Kaveri.Play.MapsCanBeClimbed", KaveriPlayTests::Flags)
bool FKaveriMapsTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	for (int32 Index = 0; Index < LevelRegions::Num(); ++Index)
	{
		if (LevelRegions::Get(Index).Map.IsEmpty())
		{
			continue;
		}
		for (int32 Climb = 0; Climb < 3; ++Climb) // the chambers differ each time
		{
			TSharedRef<TUniquePtr<FClimber>> Climber = MakeShared<TUniquePtr<FClimber>>();
			const FString Level = FString::Printf(TEXT("Level %d, climb %d"), Index + 1, Climb + 1);
			LoadLevel(P, Index);
			P->Do([this, Climber, Level]()
			{
				FPlay::Kaveri()->InvulnTimer = 100000.0f;
				*Climber = MakeUnique<FClimber>();
				for (const FIntPoint& Spot : (*Climber)->FindDeadEnds())
				{
					AddError(Level + TEXT(": she could never get out of ") + Spot.ToString());
				}
				TestTrue(Level + TEXT(" has a shut gate"), Count<ASealedGate>() > 0 && !First<ASealedGate>()->IsOpen());
				TestTrue(Level + TEXT(" has a swing"), Count<ASwingingPlatform>() > 0 || FPlay::Game()->CurrentLevelIndex == 3);
			});
			P->Until(*(Level + TEXT(": she gets through")), 240.0f, [Climber]()
			{
				(*Climber)->Step();
				const ALevelGenerator* Generator = First<ALevelGenerator>();
				const int32 Rooms = Generator->Chunks - (Generator->IsBossLevel() ? 2 : 0);
				return FPlay::Game()->HasWon() || (Generator->IsBossLevel() && FPlay::Kaveri()->GetActorLocation().X > Rooms * Generator->ChunkWidth * Generator->TileSize);
			});
			P->Do([this, Climber, Level]()
			{
				(*Climber)->Stop();
				TestTrue(Level + TEXT(" goes up or down"), (*Climber)->Highest - (*Climber)->Lowest > 1500.0f);
				AddInfo(FString::Printf(TEXT("%s: from %.0f to %.0f high, %d mishaps"), *Level, (*Climber)->Lowest, (*Climber)->Highest, (*Climber)->Mishaps));
				Climber->Reset();
			});
		}
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSwingTest, "Kaveri.Play.SwingsBellsAndGates", KaveriPlayTests::Flags)
bool FKaveriSwingTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TSharedRef<TWeakObjectPtr<ASwingingPlatform>> Swing = MakeShared<TWeakObjectPtr<ASwingingPlatform>>();
	TSharedRef<FBox> Way = MakeShared<FBox>(ForceInit);
	P->Do([Swing]()
	{
		*Swing = SpawnBeside<ASwingingPlatform>(0.0f, 800.0f);
		FPlay::Kaveri()->StartLevelAt((*Swing)->GetActorLocation() + FVector(0.0, 0.0, 250.0));
	});
	P->Until(TEXT("she lands on the swing"), 2.0f, [Swing]() { return FPlay::OnGround() && FPlay::Kaveri()->GetMovementBase() && FPlay::Kaveri()->GetMovementBase()->GetOwner() == Swing->Get(); });
	P->Until(TEXT("a whole swing goes by"), 6.0f, [Swing, Way, Frames = MakeShared<int32>(0)]()
	{
		*Way += FPlay::Kaveri()->GetActorLocation();
		return ++*Frames > 4.5 * 60;
	});
	P->Do([this, Swing, Way]()
	{
		TestTrue(TEXT("It carries her from side to side"), Way->GetSize().X > 350.0);
		TestTrue(TEXT("and a little up and down"), Way->GetSize().Z > 30.0 && Way->GetSize().Z < 120.0);
		TestTrue(TEXT("She is still on it"), FPlay::Kaveri()->GetMovementBase() && FPlay::Kaveri()->GetMovementBase()->GetOwner() == Swing->Get());
		TestTrue(TEXT("It stays level"), FMath::IsNearlyZero((*Swing)->GetActorRotation().Pitch));
	});

	// Two bells, and the gate opens with the second
	P->Start();
	TSharedRef<TWeakObjectPtr<ASealedGate>> Gate = MakeShared<TWeakObjectPtr<ASealedGate>>();
	TSharedRef<TArray<TWeakObjectPtr<ATempleBell>>> Bells = MakeShared<TArray<TWeakObjectPtr<ATempleBell>>>();
	P->Do([Gate, Bells]()
	{
		for (TActorIterator<ATempleBell> It(FPlay::World()); It; ++It)
		{
			It->Destroy(); // the level's own, far below
		}
		*Gate = SpawnBeside<ASealedGate>(500.0f, -38.0f);
		Bells->Add(SpawnBeside<ATempleBell>(100.0f));
		Bells->Add(SpawnBeside<ATempleBell>(-700.0f));
	});
	P->Press(EKeys::D);
	P->Wait(1.5f);
	P->Release(EKeys::D);
	P->Do([this, Gate, Bells]()
	{
		const double Away = (*Gate)->GetActorLocation().X - FPlay::Kaveri()->GetActorLocation().X;
		TestTrue(TEXT("The gate stops her, and the bell doesn't"), Away > 50.0 && Away < 150.0);
		(*Bells)[0]->TakeDamage(5.0f, FDamageEvent(), nullptr, FPlay::Kaveri());
		TestTrue(TEXT("The bell rings"), (*Bells)[0]->HasRung());
		TestFalse(TEXT("One bell of two is not enough"), (*Gate)->IsOpen());
		(*Bells)[1]->TakeDamage(5.0f, FDamageEvent(), nullptr, FPlay::Kaveri());
		TestTrue(TEXT("Both bells open the gate"), (*Gate)->IsOpen());
	});
	P->Wait(2.5f);
	P->Press(EKeys::D);
	P->Until(TEXT("she walks through"), 3.0f, [Gate]() { return FPlay::Kaveri()->GetActorLocation().X > (*Gate)->GetActorLocation().X + 150.0; });
	P->Release(EKeys::D);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriTrapsTest, "Kaveri.Play.PitsAndTraps", KaveriPlayTests::Flags)
bool FKaveriTrapsTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	TSharedRef<TWeakObjectPtr<AActor>> Part = MakeShared<TWeakObjectPtr<AActor>>();
	P->Start();

	const auto Reset = [P, Part]()
	{
		P->Do([Part]()
		{
			if (Part->IsValid())
			{
				(*Part)->Destroy();
			}
			AKaveriCharacter* Kaveri = FPlay::Kaveri();
			Kaveri->StartLevelAt(FVector(0.0f, 0.0f, KaveriPlayTests::FloorZ + 90.0f));
			Kaveri->Stats->CurrentHp = Kaveri->GetMaxHp();
			Kaveri->InvulnTimer = 0.0f;
		});
		P->Wait(0.3f);
	};
	const auto Hurt = []() { return FPlay::Kaveri()->GetCurrentHp() < FPlay::Kaveri()->GetMaxHp(); };
	constexpr float OnFloor = -38.0f;

	Reset();
	P->Do([Part]()
	{
		ASpikes* Spikes = SpawnBeside<ASpikes>(0.0f, OnFloor);
		Spikes->bComesAndGoes = true;
		*Part = Spikes;
	});
	P->Wait(1.0f);
	P->Do([this, Hurt]() { TestFalse(TEXT("Spikes that are in don't hurt"), Hurt()); });
	P->Until(TEXT("they come out and hurt her"), 2.0f, Hurt);

	Reset();
	P->Do([Part]() { *Part = SpawnBeside<AFireJet>(0.0f, OnFloor); });
	P->Wait(1.6f);
	P->Do([this, Hurt]() { TestFalse(TEXT("The warning flame doesn't hurt"), Hurt()); });
	P->Until(TEXT("the fire burns her"), 1.0f, Hurt);

	Reset();
	P->Do([Part]()
	{
		AFallingWeight* Weight = SpawnBeside<AFallingWeight>(600.0f, OnFloor + 500.0f);
		Weight->Drop = 485.0f;
		*Part = Weight;
	});
	P->Wait(1.0f);
	P->Do([this, Part]() { TestTrue(TEXT("The weight hangs while she is away"), Cast<ALevelTile>(Part->Get())->Picture->GetRelativeLocation().Z == 0.0f); });
	P->Do([]() { FPlay::Kaveri()->StartLevelAt(FVector(600.0f, 0.0f, KaveriPlayTests::FloorZ + 90.0f)); });
	P->Until(TEXT("it falls on her"), 2.0f, Hurt);
	P->Until(TEXT("she gets out from under it"), 2.0f, [Part]() { return FPlay::OnGround() && FMath::Abs(FPlay::Kaveri()->GetActorLocation().Z - KaveriPlayTests::FloorZ - 90.0f) < 5.0f; });

	// It is solid when it doesn't fall, and lifts her when she stands on it
	Reset();
	P->Do([Part]()
	{
		AFallingWeight* Weight = SpawnBeside<AFallingWeight>(200.0f, OnFloor + 200.0f);
		Weight->Drop = 185.0f;
		Weight->Reach = 0.0f; // stays up
		*Part = Weight;
		FPlay::Kaveri()->StartLevelAt(Weight->GetActorLocation() + FVector(0.0f, 0.0f, 170.0f));
	});
	P->Wait(0.6f);
	P->Do([this, Part]() { TestTrue(TEXT("She stands on a weight that hangs"), FPlay::OnGround() && FPlay::Kaveri()->GetActorLocation().Z > (*Part)->GetActorLocation().Z + 130.0f); });
	Reset();
	P->Do([Part]()
	{
		AFallingWeight* Weight = SpawnBeside<AFallingWeight>(140.0f, OnFloor + 500.0f);
		Weight->Drop = 485.0f;
		*Part = Weight;
	});
	const auto WeightAt = [Part]() { return (*Part)->GetActorLocation().Z + Cast<ALevelTile>(Part->Get())->Shape->GetRelativeLocation().Z; };
	P->Until(TEXT("it falls beside her"), 3.0f, [WeightAt]() { return WeightAt() < KaveriPlayTests::FloorZ + 70.0f; });
	P->Press(EKeys::D);
	P->Wait(0.4f);
	P->Do([this, Part, Hurt]()
	{
		TestFalse(TEXT("It only hurts where it comes down"), Hurt());
		TestTrue(TEXT("It is in her way while it lies there"), FPlay::Kaveri()->GetActorLocation().X < (*Part)->GetActorLocation().X - 90.0f);
	});
	P->Release(EKeys::D);
	P->Do([WeightAt, Part]() { FPlay::Kaveri()->StartLevelAt(FVector((*Part)->GetActorLocation().X, 0.0f, WeightAt() + 155.0f)); });
	P->Until(TEXT("it carries her up"), 4.0f, []() { return FPlay::OnGround() && FPlay::Kaveri()->GetActorLocation().Z > KaveriPlayTests::FloorZ + 600.0f; });
	P->Do([this, Hurt]() { TestFalse(TEXT("Riding it is safe"), Hurt()); });

	Reset();
	P->Do([Part]()
	{
		ASwingingBlade* Blade = SpawnBeside<ASwingingBlade>(200.0f, OnFloor + 500.0f);
		Blade->Length = 455.0f;
		*Part = Blade;
	});
	P->Until(TEXT("the blade swings into her"), 4.0f, Hurt);

	// Rafts carry her, ledges drop her
	Reset();
	P->Do([Part]()
	{
		const FTransform Place(FPlay::Kaveri()->GetActorLocation() + FVector(0.0f, 0.0f, 150.0f));
		AMovingPlatform* Raft = FPlay::World()->SpawnActorDeferred<AMovingPlatform>(AMovingPlatform::StaticClass(), Place);
		Raft->Travel = FVector(500.0f, 0.0f, 0.0f);
		Raft->FinishSpawning(Place);
		*Part = Raft;
		FPlay::Kaveri()->StartLevelAt(Place.GetLocation() + FVector(0.0f, 0.0f, 150.0f));
	});
	P->Until(TEXT("a raft carries her along"), 6.0f, []() { return FPlay::OnGround() && FPlay::Kaveri()->GetActorLocation().X > 450.0f; });

	Reset();
	P->Do([Part]()
	{
		const FVector Place = FPlay::Kaveri()->GetActorLocation() + FVector(0.0f, 0.0f, 250.0f);
		*Part = FPlay::World()->SpawnActor<ACrumblingLedge>(Place, FRotator::ZeroRotator);
		FPlay::Kaveri()->StartLevelAt(Place + FVector(0.0f, 0.0f, 145.0f));
	});
	P->Wait(0.3f);
	P->Do([this]() { TestTrue(TEXT("A crumbling ledge holds her at first"), FPlay::OnGround() && FPlay::Kaveri()->GetActorLocation().Z > KaveriPlayTests::FloorZ + 300.0f); });
	P->Until(TEXT("then it lets her fall"), 2.0f, []() { return FPlay::OnGround() && FPlay::Kaveri()->GetActorLocation().Z < KaveriPlayTests::FloorZ + 150.0f; });

	// The pit's own floor lies at the height of this one. Last, because nothing saves her there
	Reset();
	P->Do([Part]()
	{
		*Part = FPlay::World()->SpawnActor<ASpikePit>(FVector(300.0f, 0.0f, KaveriPlayTests::FloorZ + 150.0f), FRotator::ZeroRotator);
		FPlay::Kaveri()->InvulnTimer = 100.0f;
	});
	P->Press(EKeys::D);
	P->Until(TEXT("the spikes of a pit kill her, whatever protects her"), 3.0f, []() { return FPlay::Kaveri()->IsDead(); });
	P->Release(EKeys::D);
	P->Wait(1.5f);
	P->Do([this]()
	{
		const AKaveriCharacter* Kaveri = FPlay::Kaveri();
		TestEqual(TEXT("No health is left"), Kaveri->GetCurrentHp(), 0);
		TestTrue(TEXT("The game is over"), FPlay::Game()->CurrentGameState == EGameState::GameOver);
		TestTrue(TEXT("She hangs on the spikes"), Kaveri->GetVelocity().IsNearlyZero() && FMath::Abs(Kaveri->GetActorLocation().Z - KaveriPlayTests::FloorZ - Kaveri->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()) < 2.0f);
		TestTrue(TEXT("Her impale animation plays"), Kaveri->Sprite->GetFlipbook() && Kaveri->Sprite->GetFlipbook()->GetName().Contains(TEXT("Impaled")));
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
	TSharedRef<FCrosser> Runner = MakeShared<FCrosser>();
	P->Do([]() { FPlay::Kaveri()->InvulnTimer = 1000.0f; });
	P->Until(TEXT("she reaches the door with the real keys"), 240.0f, [Runner]()
	{
		Runner->Step();
		return FPlay::Game()->HasWon();
	});
	P->Do([Runner]() { Runner->Stop(); });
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

	P->Do([]()
	{
		for (TActorIterator<APowerUp> It(FPlay::World()); It; ++It)
		{
			It->Destroy(); // the level's own, far below
		}
	});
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

	for (int32 Index : { 2, 5, 8, 9, 14, 19, 24, 29, 34, 39, 44, 49 })
	{
		LoadLevel(P, Index);
		P->Do([this, Index]()
		{
			const FString Level = FString::Printf(TEXT("Level %d "), Index + 1);
			TestEqual(Level + TEXT("has one boss"), Count<AKaveriBoss>(), 1);
			TestTrue(Level + TEXT("has its own boss"), First<AKaveriBoss>()->GetClass() == EnemyRoster::GetBoss(Index));
			TestTrue(Level + TEXT("lets the boss stand on the floor"), First<AKaveriBoss>()->GetCharacterMovement()->IsMovingOnGround());
			for (TActorIterator<AEnemyBase> It(FPlay::World()); It; ++It)
			{
				const double Away = FMath::Abs(It->GetActorLocation().X - First<AKaveriBoss>()->GetActorLocation().X);
				TestTrue(Level + TEXT("keeps other enemies away from the boss"), Away > 1500.0);
			}
			TestTrue(Level + TEXT("knows about the boss"), FPlay::Game()->bIsBossAlive);
			FPlay::Kaveri()->InvulnTimer = 1000.0f;
			FPlay::Kaveri()->StartLevelAt(First<ALevelGenerator>()->GetExitPosition());
		});
		P->Wait(0.5f);
		P->Do([this, Index]()
		{
			TestFalse(TEXT("The door stays shut while the boss lives"), FPlay::Game()->HasWon());
			First<AKaveriBoss>()->ApplyHit(10000, FVector::ZeroVector, 0.0f);
			TestTrue(TEXT("Beating the boss wins"), FPlay::Game()->CurrentGameState == (Index == 49 ? EGameState::Victory : EGameState::LevelEnd));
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

	// After the last boss, jump takes her home
	P->ExpectNewMap();
	P->Tap(EKeys::SpaceBar);
	P->UntilNewMap();
	P->Do([this]()
	{
		TestTrue(TEXT("She is in the courtyard"), FPlay::Game()->CurrentGameState == EGameState::Hub && FPlay::Game()->Place == EClimbPlace::Courtyard);
		TestTrue(TEXT("The lamp of the last gate burns"), FPlay::Game()->HasOpenedGate(9));
		TestEqual(TEXT("The next climb starts at level 1"), FPlay::Game()->CurrentLevelIndex, 0);
		TestEqual(TEXT("The place is built once"), Count<AExitDoor>(), 1);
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

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriLevelResetTest, "Kaveri.Play.DeathBuildsTheLevelAgain", KaveriPlayTests::Flags)
bool FKaveriLevelResetTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	const auto Contents = []() { return FIntVector(Count<AEnemyBase>(), Count<APot>(), Count<AChest>()); };
	OpenGame(P);
	P->Do([this, Contents]()
	{
		TestTrue(TEXT("Level 1 has enemies, pots and a chest"), Contents().GetMin() > 0);
		for (TActorIterator<AEnemyBase> It(FPlay::World()); It; ++It)
		{
			It->Destroy();
		}
		for (TActorIterator<ALevelProp> It(FPlay::World()); It; ++It)
		{
			It->Destroy();
		}
	});
	LoadLevel(P, 3);
	Defeat(P);
	P->Wait(1.2f);
	P->ExpectNewMap();
	P->Tap(EKeys::SpaceBar);
	P->UntilNewMap();
	P->Do([this, Contents]()
	{
		TestEqual(TEXT("Dying on level 4 leads back to level 1"), FPlay::Game()->CurrentLevelIndex, 0);
		TestTrue(TEXT("There are enemies, pots and a chest again"), Contents().GetMin() > 0); // how many depends on the chambers of this climb
		TestEqual(TEXT("The level is built once"), Count<AExitDoor>(), 1);
		TestTrue(TEXT("She is at its start"), FPlay::Kaveri()->GetActorLocation().X < 400.0f);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriCheckpointTest, "Kaveri.Play.CheckpointsAndLives", KaveriPlayTests::Flags)
bool FKaveriCheckpointTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	const auto Expect = [this, P](const TCHAR* When, int32 Level, int32 Lives, int32 Raindrops)
	{
		P->Do([this, When = FString(When), Level, Lives, Raindrops]()
		{
			TestEqual(When + TEXT(": the level, from 0"), FPlay::Game()->CurrentLevelIndex, Level);
			TestEqual(When + TEXT(": lives"), FPlay::Game()->Lives, Lives);
			TestEqual(When + TEXT(": raindrops"), FPlay::Game()->Raindrops, Raindrops);
			TestTrue(When + TEXT(": she keeps her skills"), FPlay::Game()->IsSkillOwned(TEXT("blade")));
			TestTrue(When + TEXT(": she can play"), FPlay::Game()->CurrentGameState == EGameState::Playing && !FPlay::Kaveri()->IsDead());
		});
	};
	const auto PressAfterDefeat = [P](const FKey& Key)
	{
		P->Wait(1.2f);
		P->ExpectNewMap();
		P->Tap(Key);
		P->UntilNewMap();
	};
	P->Start(); // an empty save
	P->OwnSkill(TEXT("blade"));
	OpenGame(P, true);

	// Winning level 10 is enough, even if the player quits on the level clear screen
	LoadLevel(P, 8);
	P->Do([this]()
	{
		FPlay::Game()->SetBossAlive(false);
		FPlay::Game()->CompleteLevel();
		TestEqual(TEXT("Level 10 is no checkpoint"), FPlay::Game()->CheckpointLevel, 0);
	});
	LoadLevel(P, 9);
	P->Do([this]()
	{
		FPlay::Game()->SetBossAlive(false);
		FPlay::Game()->CompleteLevel();
		TestEqual(TEXT("Level 11 is a checkpoint"), FPlay::Game()->CheckpointLevel, 10);
	});
	OpenGame(P, true);
	Expect(TEXT("Back after quitting"), 10, 3, 0);

	// A death further on leads back to it
	LoadLevel(P, 17);
	P->Do([]() { FPlay::Game()->Raindrops = 12; });
	Defeat(P);
	PressAfterDefeat(EKeys::SpaceBar);
	Expect(TEXT("After the first death"), 10, 2, 0);

	// So does the door of the courtyard
	P->Do([]() { FPlay::Game()->Raindrops = 5; });
	Defeat(P);
	PressAfterDefeat(EKeys::T);
	P->Until(TEXT("she stands in the courtyard"), 2.0f, []() { return FPlay::Game()->Place == EClimbPlace::Courtyard && FPlay::OnGround(); });
	P->Press(EKeys::D);
	P->Until(TEXT("she walks through the door"), 20.0f, []() { return FPlay::Game()->Place == EClimbPlace::Level; });
	P->Release(EKeys::D);
	P->Wait(0.3f);
	Expect(TEXT("After the second death"), 10, 1, 0);

	// The last life. Quitting instead of pressing a key changes nothing
	LoadLevel(P, 23);
	P->Do([this]() { TestEqual(TEXT("Level 21 is the next checkpoint"), FPlay::Game()->CheckpointLevel, 20); });
	Defeat(P);
	P->Do([this]() { TestEqual(TEXT("No life is left"), FPlay::Game()->Lives, 0); });
	OpenGame(P, true);
	Expect(TEXT("After the last death"), 0, 3, 0);

	LoadLevel(P, 30);
	P->Do([]() { FPlay::Game()->Lives = 1; });
	Defeat(P);
	PressAfterDefeat(EKeys::SpaceBar);
	Expect(TEXT("The last death, with a key"), 0, 3, 0);

	// Winning the game ends the climb too
	LoadLevel(P, 49);
	P->Do([this]()
	{
		TestEqual(TEXT("Level 41 is the last checkpoint"), FPlay::Game()->CheckpointLevel, 40);
		FPlay::Game()->SetBossAlive(false);
		FPlay::Game()->CompleteLevel();
		TestFalse(TEXT("After a victory the next climb is a new one"), FPlay::Game()->IsClimbUnderway());
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriQuietPlacesTest, "Kaveri.Play.QuietPlacesAreWellFormed", KaveriPlayTests::Flags)
bool FKaveriQuietPlacesTest::RunTest(const FString& Parameters)
{
	TSet<FName> Names;
	TSet<FString> Stories;
	const auto Check = [this, &Names, &Stories](EClimbPlace Place, int32 Index)
	{
		const FLevelRegion& Region = LevelRegions::In(Place, Index);
		const FString Name = Region.Name.ToString();
		const FString Story = LevelRegions::GetStoryIn(Place, Index);
		Names.Add(Region.Name);
		Stories.Add(Story);
		TestTrue(Name + TEXT(" has a line that fits on the screen"), Story.Len() > 20 && Story.Len() <= 76);
		int32 Raindrops = 0;
		int32 Lamps = 0;
		for (const FLevelRoom& Room : Region.Rooms)
		{
			for (int32 Z = 0; Z < Room.Rows.Num(); ++Z)
			{
				TestEqual(Name + TEXT(": each row is as long as a room"), Room.Rows[Z].Len(), LevelRegions::RoomWidth);
				for (int32 X = 0; X < LevelRegions::RoomWidth; ++X)
				{
					const TCHAR Mark = Room.At(X, Z);
					TestTrue(Name + TEXT(" has no pit"), Z > 0 || Mark == TEXT('#'));
					TestFalse(Name + TEXT(" has no danger"), FString(TEXT("^tfoke")).Contains(FString::Chr(Mark)));
					Raindrops += Mark == TEXT('r');
					Lamps += Mark == TEXT('g');
				}
			}
		}
		TestTrue(Name + TEXT(" has what belongs in it"), Place == EClimbPlace::Courtyard ? Lamps == 9 && Raindrops == 0 : Raindrops == 6);
	};
	Check(EClimbPlace::Courtyard, 0);
	for (int32 Index = 0; Index < 50; Index += 10)
	{
		Check(EClimbPlace::Sanctum, Index);
	}
	TestEqual(TEXT("Each Sanctum has its own look"), Names.Num(), 6);
	TestEqual(TEXT("Each place has its own line"), Stories.Num(), 6);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriCourtyardTest, "Kaveri.Play.CourtyardLeadsToTheClimb", KaveriPlayTests::Flags)
bool FKaveriCourtyardTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	const auto LitLamps = []()
	{
		int32 Lit = 0;
		for (TActorIterator<AGateLamp> It(FPlay::World()); It; ++It)
		{
			Lit += It->IsLit() ? 1 : 0;
		}
		return Lit;
	};
	P->Start(); // an empty save

	// After the last defeat, the skill tree key takes her home instead
	P->Do([this]()
	{
		FPlay::Game()->PurchaseSkill(TEXT("blade"), 0);
		FPlay::Game()->MaxLevelUnlocked = 16; // past the gates of levels 10 and 15
		FPlay::Game()->Lives = 1;
		FPlay::Game()->Raindrops = 5;
		FPlay::Kaveri()->TakeKaveriDamage(100);
	});
	P->Tap(EKeys::T);
	P->Do([this]() { TestTrue(TEXT("Not before the game over screen has been seen"), FPlay::Game()->CurrentGameState == EGameState::GameOver); });
	P->Wait(1.2f);
	P->ExpectNewMap();
	P->Tap(EKeys::T);
	P->UntilNewMap();
	P->Until(TEXT("she stands in the courtyard"), 2.0f, []() { return FPlay::OnGround(); });
	P->Do([this, LitLamps]()
	{
		TestTrue(TEXT("The courtyard is the hub"), FPlay::Game()->CurrentGameState == EGameState::Hub && FPlay::Game()->Place == EClimbPlace::Courtyard);
		TestEqual(TEXT("Nobody attacks her here"), Count<AEnemyBase>(), 0);
		TestEqual(TEXT("There are no traps"), Count<ALevelTrap>(), 0);
		TestEqual(TEXT("There is a lamp for each gate"), Count<AGateLamp>(), 9);
		TestEqual(TEXT("Those of the gates she has passed burn"), LitLamps(), 2);
		TestEqual(TEXT("Her raindrops are gone"), FPlay::Game()->Raindrops, 0);
		TestTrue(TEXT("Her skills are not"), FPlay::Game()->IsSkillOwned(TEXT("blade")));
	});

	// Pausing and the skill tree come back to the courtyard
	for (const FKey& Key : { EKeys::T, EKeys::Escape })
	{
		P->Tap(Key);
		P->Do([this]() { TestTrue(TEXT("The game stops"), FPlay::World()->IsPaused()); });
		P->Tap(Key);
		P->Do([this]() { TestTrue(TEXT("She is still in the courtyard"), FPlay::Game()->CurrentGameState == EGameState::Hub); });
	}

	// The gate is at the end
	P->Press(EKeys::D);
	P->Until(TEXT("she walks through the gate into level 1"), 20.0f, []() { return FPlay::Game()->Place == EClimbPlace::Level; });
	P->Release(EKeys::D);
	P->Wait(0.3f);
	P->Do([this]()
	{
		TestTrue(TEXT("The climb is on"), FPlay::Game()->CurrentGameState == EGameState::Playing);
		TestEqual(TEXT("It starts at level 1"), FPlay::Game()->CurrentLevelIndex, 0);
		TestEqual(TEXT("The courtyard is gone"), Count<AGateLamp>(), 0);
		TestTrue(TEXT("There are enemies"), Count<AEnemyBase>() > 0);
		TestTrue(TEXT("She is at the start"), FPlay::Kaveri()->GetActorLocation().X < 600.0);
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSanctumTest, "Kaveri.Play.HiddenSpringOpensASanctum", KaveriPlayTests::Flags)
bool FKaveriSanctumTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	TSharedRef<int32> Hidden = MakeShared<int32>(INDEX_NONE);
	P->Start();
	OpenGame(P);
	P->Do([this, Hidden]()
	{
		for (int32 First = 0; First < 50; First += 5)
		{
			int32 Springs = 0;
			for (int32 Index = First; Index < First + 5; ++Index)
			{
				Springs += FPlay::Game()->HidesSanctum(Index) ? 1 : 0;
			}
			TestEqual(FString::Printf(TEXT("Levels %d to %d hide one spring"), First + 1, First + 5), Springs, 1);
		}
		TestFalse(TEXT("The last level hides none"), FPlay::Game()->HidesSanctum(49));

		*Hidden = 0;
		while (!FPlay::Game()->HidesSanctum(*Hidden))
		{
			++*Hidden;
		}
		First<ALevelLoader>()->LoadLevel(*Hidden);

		TestEqual(TEXT("The level has one spring"), Count<AHiddenSpring>(), 1);
		for (TActorIterator<AEnemyBase> It(FPlay::World()); It; ++It)
		{
			It->Destroy();
		}
		// In front of the weak wall, on whichever side it is
		const FVector Spring = First<AHiddenSpring>()->GetActorLocation();
		double Side = 0.0;
		for (TActorIterator<ABreakableWall> It(FPlay::World()); It; ++It)
		{
			const FVector Away = It->GetActorLocation() - Spring;
			Side = FMath::Abs(Away.X) < 250.0 && FMath::Abs(Away.Z) < 50.0 ? FMath::Sign(Away.X) : Side;
		}
		TestTrue(TEXT("The chamber has a weak wall"), Side != 0.0);
		FPlay::Kaveri()->StartLevelAt(Spring + FVector(300.0 * Side, 0.0, 60.0));
		FPlay::Kaveri()->InvulnTimer = 1000.0f;
	});
	P->Until(TEXT("she stands on the ledge"), 2.0f, []() { return FPlay::OnGround(); });
	P->Do([this]()
	{
		const FVector Spring = First<AHiddenSpring>()->GetActorLocation();
		TestTrue(TEXT("The ledge is as high as the chamber"), FMath::Abs(FPlay::Kaveri()->GetActorLocation().Z - Spring.Z) < 100.0);
		TestFalse(TEXT("Standing outside finds nothing"), FPlay::Game()->HasFoundSanctum());
		FPlay::SendKey(Spring.X > FPlay::Kaveri()->GetActorLocation().X ? EKeys::D : EKeys::A, IE_Pressed);
	});
	P->Wait(0.6f);
	P->Do([this]() { TestFalse(TEXT("The wall keeps her out"), FPlay::Game()->HasFoundSanctum()); });
	P->Tap(EKeys::Z);
	P->Until(TEXT("she breaks in and touches the spring"), 4.0f, []()
	{
		if (GFrameCounter % 30 == 0)
		{
			FPlay::SendKey(EKeys::Z, IE_Pressed);
			FPlay::SendKey(EKeys::Z, IE_Released);
		}
		return FPlay::Game()->HasFoundSanctum();
	});
	P->Release(EKeys::D);
	P->Release(EKeys::A);
	P->Do([this]() { TestFalse(TEXT("The chamber shows itself"), First<AHiddenSpring>()->IsVeiled()); });

	// It opens once the level is won
	P->Do([]() { FPlay::Game()->SetBossAlive(false); FPlay::Kaveri()->StartLevelAt(First<ALevelGenerator>()->GetExitPosition()); });
	P->Until(TEXT("the level is won"), 1.0f, []() { return FPlay::Game()->CurrentGameState == EGameState::LevelEnd; });
	P->Wait(1.1f);
	P->Do([]() { FPlay::Kaveri()->Stats->CurrentHp = 1; });
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("she lands in the Sanctum"), 2.0f, []() { return FPlay::Game()->Place == EClimbPlace::Sanctum && FPlay::OnGround(); });
	TSharedRef<int32> Drops = MakeShared<int32>(0);
	P->Do([this, Hidden, Drops]()
	{
		TestTrue(TEXT("She can move"), FPlay::Game()->CurrentGameState == EGameState::Playing);
		TestEqual(TEXT("It counts as no level of its own"), FPlay::Game()->CurrentLevelIndex, *Hidden);
		TestEqual(TEXT("Nobody attacks her here"), Count<AEnemyBase>(), 0);
		TestEqual(TEXT("There are no traps"), Count<ALevelTrap>(), 0);
		TestEqual(TEXT("There are raindrops to collect"), Count<APowerUp>(), 6);
		*Drops = FPlay::Game()->Raindrops;
		TActorIterator<APowerUp> Raindrop(FPlay::World());
		FPlay::Kaveri()->StartLevelAt(Raindrop->GetActorLocation());
	});
	P->Until(TEXT("she catches one"), 1.0f, [Drops]() { return FPlay::Game()->Raindrops >= *Drops + 10; });
	P->Do([]() { FPlay::Kaveri()->StartLevelAt(First<ARainBowl>()->GetActorLocation() + FVector(0.0, 0.0, 50.0)); });
	P->Until(TEXT("the rain bowl gives back all her health"), 1.0f, []() { return FPlay::Kaveri()->GetCurrentHp() == FPlay::Kaveri()->GetMaxHp(); });
	P->Press(EKeys::D);
	P->Until(TEXT("the door leads to the next level"), 20.0f, [Hidden]() { return FPlay::Game()->Place == EClimbPlace::Level && FPlay::Game()->CurrentLevelIndex == *Hidden + 1; });
	P->Release(EKeys::D);
	P->Do([this]() { TestFalse(TEXT("The next level's Sanctum has to be found again"), FPlay::Game()->HasFoundSanctum()); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSanctumCrossingTest, "Kaveri.Play.EverySanctumCanBeCrossed", KaveriPlayTests::Flags)
bool FKaveriSanctumCrossingTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	OpenGame(P);
	for (int32 Index = 4; Index < 50; Index += 10)
	{
		P->Do([Index]()
		{
			FPlay::Game()->CurrentLevelIndex = Index;
			First<ALevelLoader>()->LoadSanctum();
		});
		P->Until(TEXT("she lands in the Sanctum"), 2.0f, []() { return FPlay::OnGround(); });
		TSharedRef<FRunner> Runner = MakeShared<FRunner>();
		P->Until(*FString::Printf(TEXT("she gets through the Sanctum of level %d"), Index + 1), 40.0f, [Runner]()
		{
			if (FPlay::Game()->Place != EClimbPlace::Sanctum)
			{
				return true;
			}
			Runner->Step();
			return false;
		});
		P->Do([this, Runner, Index]()
		{
			Runner->Stop();
			TestEqual(TEXT("She never falls"), Runner->Falls, 0);
			TestEqual(TEXT("She goes on to the next level"), FPlay::Game()->CurrentLevelIndex, Index + 1);
		});
	}
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
