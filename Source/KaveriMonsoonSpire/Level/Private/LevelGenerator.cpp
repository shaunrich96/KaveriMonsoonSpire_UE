#include "LevelGenerator.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "EnemyAI.h"
#include "ItemSpawner.h"
#include "KaveriBosses.h"
#include "LevelBackdrop.h"
#include "LevelRegions.h"
#include "LevelTiles.h"
#include "LevelTraps.h"
#include "Components/BoxComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/WorldSettings.h"

ALevelGenerator::ALevelGenerator()
{
	PrimaryActorTick.bCanEverTick = false;

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	TileFloorPrefab = ALevelTile::StaticClass();
	TileWallPrefab = ALevelWall::StaticClass();
	LedgePrefab = ALevelLedge::StaticClass();
	BreakableWallPrefab = ABreakableWall::StaticClass();
	ExitDoorPrefab = AExitDoor::StaticClass();
	PotPrefab = APot::StaticClass();
	ChestPrefab = AChest::StaticClass();
	BackdropClass = ALevelBackdrop::StaticClass();
	BossClasses = { AYakshaGatekeeper::StaticClass(), AArchivist::StaticClass(), AEclipseWarden::StaticClass(), ADroughtAsura::StaticClass() };

	// Tiles are placed in world space, so the exit is too. It stays off until a level is built
	ExitTrigger = CreateDefaultSubobject<UBoxComponent>(TEXT("ExitTrigger"));
	ExitTrigger->SetupAttachment(RootComponent);
	ExitTrigger->SetAbsolute(true, true, true);
	ExitTrigger->SetCollisionProfileName(TEXT("Trigger"));
	ExitTrigger->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	ExitTrigger->OnComponentBeginOverlap.AddDynamic(this, &ALevelGenerator::OnExitReached);
}

void ALevelGenerator::GenerateLevel()
{
	ClearLevel();

	// Side-on layout: X runs along the level, Z is height, and everything sits at Y = 0 with Kaveri
	const FLevelRegion& Region = LevelRegions::Get(LevelIndex);
	TArray<const FLevelRoom*> Rooms;
	for (const FLevelRoom& Room : Region.Rooms)
	{
		Rooms.Add(&Room);
	}
	if (bShuffleRooms)
	{
		for (int32 i = Rooms.Num() - 1; i > 1; --i)
		{
			Rooms.Swap(i, FMath::RandRange(1, i));
		}
	}
	if (IsBossLevel())
	{
		// The boss stands between these two, with room to walk and teleport on both sides
		Rooms.Add(&LevelRegions::Arena());
		Rooms.Add(&LevelRegions::Arena());
	}

	ChunkWidth = LevelRegions::RoomWidth;
	Chunks = Rooms.Num();
	const int32 TotalWidth = Chunks * ChunkWidth;

	// Unreal's default kill height is so low that falling out of the level would take minutes
	if (AWorldSettings* WorldSettings = GetWorld()->GetWorldSettings())
	{
		WorldSettings->KillZ = FMath::Max(WorldSettings->KillZ, -KillDepth);
	}

	for (int32 i = 0; i < Rooms.Num(); ++i)
	{
		BuildRoom(*Rooms[i], i * ChunkWidth);
	}

	// Walls at both ends, so she can't walk off the level
	for (int32 z = 0; z < ChunkHeight; ++z)
	{
		for (const float X : { -TileSize, TotalWidth * TileSize })
		{
			ALevelTile* Wall = Cast<ALevelTile>(SpawnTile(TileWallPrefab, FVector(X, 0.0f, z * TileSize), FName("Wall")));
			if (Wall && z == 0)
			{
				Wall->ShowGround(); // the ground goes on under the wall
			}
		}
	}

	if (ALevelBackdrop* Backdrop = Cast<ALevelBackdrop>(SpawnTile(BackdropClass, FVector::ZeroVector, FName("Backdrop"))))
	{
		Backdrop->Build(Region, TotalWidth * TileSize, TileSize);
	}

	// Exit door at end
	SpawnTile(ExitDoorPrefab, FVector((TotalWidth - 2) * TileSize, 0.0f, TileSize), FName("Exit"));
	ExitTrigger->SetBoxExtent(FVector(0.5f, 1.0f, 1.5f) * TileSize);
	ExitTrigger->SetWorldLocation(GetExitPosition());
	ExitTrigger->SetCollisionEnabled(ECollisionEnabled::QueryOnly);

	if (IsBossLevel())
	{
		SpawnBoss();
	}
}

template <typename T>
void ALevelGenerator::SpawnPart(const FVector& Position, TFunctionRef<void(T&)> SetUp)
{
	const FTransform Place(Position);
	if (T* Part = GetWorld()->SpawnActorDeferred<T>(T::StaticClass(), Place, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn))
	{
		Part->Region = LevelRegions::Get(LevelIndex).Name;
		SetUp(*Part);
		Part->FinishSpawning(Place);
		SpawnedTiles.Add(Part);
	}
}

void ALevelGenerator::BuildRoom(const FLevelRoom& Room, int32 StartX)
{
	const auto IsSolid = [&Room](int32 X, int32 Z) { return Room.At(X, Z) == TEXT('#'); };

	// The highest block of what stands on the floor here, or of the nearest thing below a height
	const auto TopBelow = [&IsSolid](int32 X, int32 Z)
	{
		while (Z >= 0 && !IsSolid(X, Z))
		{
			--Z;
		}
		return Z; // -1 over a pit
	};

	for (int32 X = 0; X < LevelRegions::RoomWidth; ++X)
	{
		// Traps side by side take turns
		const float Turn = (StartX + X) * 0.37f;

		if (!IsSolid(X, 0))
		{
			int32 Edge = X;
			while (Edge > 0 && !IsSolid(Edge, 0))
			{
				--Edge;
			}
			int32 Top = 0;
			while (IsSolid(Edge, Top + 1))
			{
				++Top;
			}
			// With room for a run-up, if the ground is level there and nothing stands on it
			if (Edge > 0 && IsSolid(Edge - 1, Top) && Room.At(Edge - 1, Top + 1) == TEXT('.'))
			{
				--Edge;
			}
			const FVector WayBack((StartX + Edge) * TileSize, 0.0f, (Top + 1) * TileSize + 50.0f);
			SpawnPart<ASpikePit>(FVector((StartX + X) * TileSize, 0.0f, 0.0f), [&WayBack](ASpikePit& Pit) { Pit.WayBack = WayBack; });
		}

		for (int32 Z = 0; Z < Room.Rows.Num(); ++Z)
		{
			const FVector Place((StartX + X) * TileSize, 0.0f, Z * TileSize);
			switch (Room.At(X, Z))
			{
			case TEXT('#'):
				if (Z > 0 && !IsSolid(X, Z - 1))
				{
					SpawnTile(LedgePrefab, Place, FName("Platform"));
				}
				else if (ALevelTile* Tile = Cast<ALevelTile>(SpawnTile(IsSolid(X, Z + 1) ? TileWallPrefab : TileFloorPrefab, Place, FName("Floor"))))
				{
					if (Z == 0)
					{
						Tile->ShowGround();
					}
				}
				break;
			case TEXT('~'):
				SpawnPart<ACrumblingLedge>(Place, [](ACrumblingLedge&) {});
				break;
			case TEXT('M'):
			case TEXT('L'):
			{
				const bool bLift = Room.At(X, Z) == TEXT('L');
				int32 Steps = 0;
				while (bLift ? Room.At(X, Z + Steps + 1) == TEXT('|') : Room.At(X + Steps + 1, Z) == TEXT('>'))
				{
					++Steps;
				}
				// It is two blocks wide, so its middle lies between them and it stops one short of the last arrow
				const FVector Travel = bLift ? FVector(0.0f, 0.0f, Steps * TileSize) : FVector((Steps - 1) * TileSize, 0.0f, 0.0f);
				SpawnPart<AMovingPlatform>(Place + FVector(TileSize / 2.0f, 0.0f, 0.0f), [&Travel](AMovingPlatform& Platform) { Platform.Travel = Travel; });
				break;
			}
			case TEXT('^'):
			case TEXT('t'):
			{
				const bool bComesAndGoes = Room.At(X, Z) == TEXT('t');
				SpawnPart<ASpikes>(Place, [bComesAndGoes, Turn](ASpikes& Spikes)
				{
					Spikes.bComesAndGoes = bComesAndGoes;
					Spikes.Clock = Turn;
				});
				break;
			}
			case TEXT('f'):
				SpawnPart<AFireJet>(Place, [Turn](AFireJet& Jet) { Jet.Clock = Turn; });
				break;
			case TEXT('o'):
			{
				// The blade's lowest point is just above the ground
				const float Length = (Z - TopBelow(X, Z)) * TileSize - 145.0f;
				SpawnPart<ASwingingBlade>(Place, [Length, Turn](ASwingingBlade& Blade)
				{
					Blade.Length = Length;
					Blade.Clock = Turn;
				});
				break;
			}
			case TEXT('k'):
			{
				const float Drop = (Z - TopBelow(X, Z)) * TileSize - 115.0f;
				SpawnPart<AFallingWeight>(Place, [Drop](AFallingWeight& Weight) { Weight.Drop = Drop; });
				break;
			}
			case TEXT('b'):
				SpawnTile(BreakableWallPrefab, Place, FName("Breakable"));
				break;
			case TEXT('c'):
				SpawnTile(ChestPrefab, Place, FName("Chest"));
				break;
			case TEXT('p'):
				SpawnTile(PotPrefab, Place, FName("Pot"));
				break;
			case TEXT('e'):
				// Just above the floor, which it settles on
				SpawnEnemy(Place + FVector(0.0f, 0.0f, 45.0f));
				break;
			default:
				break;
			}
		}
	}
}

void ALevelGenerator::SpawnBoss()
{
	if (BossClasses.Num() == 0)
	{
		UE_LOG(LogTemp, Warning, TEXT("Level %d is a boss level but BossClasses is empty on the level generator. The exit door will end it."), LevelIndex + 1);
		return;
	}

	// Boss levels are 3, 6, 9 and the last one
	const TSubclassOf<ACharacter> BossClass = BossClasses[FMath::Min(LevelIndex / 3, BossClasses.Num() - 1)];
	if (!BossClass)
		return;

	// One chunk before the end: she meets the boss before the door, and it has room to teleport
	const FVector Position((Chunks - 1) * ChunkWidth * TileSize, 0.0f, TileSize + 50.0f);

	FActorSpawnParameters SpawnParams;
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
	ACharacter* Boss = GetWorld()->SpawnActor<ACharacter>(BossClass, Position, FRotator::ZeroRotator, SpawnParams);
	if (!Boss)
		return;

	// Characters spawned during play get no controller by default, and can't walk without one
	if (!Boss->GetController())
	{
		Boss->SpawnDefaultController();
	}

	Boss->OnDestroyed.AddDynamic(this, &ALevelGenerator::OnBossGone);
	SpawnedTiles.Add(Boss);
}

void ALevelGenerator::SpawnEnemy(const FVector& Position)
{
	const bool bUseDefault = EnemyClasses.Num() == 0;
	const TSubclassOf<AEnemyBase> EnemyClass = bUseDefault
		? TSubclassOf<AEnemyBase>(AEnemyAI::StaticClass())
		: EnemyClasses[FMath::RandRange(0, EnemyClasses.Num() - 1)];
	if (!EnemyClass)
		return;

	const FTransform Transform(Position);
	AEnemyBase* Enemy = GetWorld()->SpawnActorDeferred<AEnemyBase>(EnemyClass, Transform, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
	if (!Enemy)
		return;

	if (bUseDefault)
	{
		const TArray<EEnemyType>& Types = LevelRegions::Get(LevelIndex).Enemies;
		Enemy->EnemyType = Types[FMath::RandRange(0, Types.Num() - 1)];
	}
	Enemy->FinishSpawning(Transform);

	// It can't walk or fall without a controller
	if (!Enemy->GetController())
	{
		Enemy->SpawnDefaultController();
	}
	SpawnedTiles.Add(Enemy);
}

void ALevelGenerator::OnBossGone(AActor* DestroyedActor)
{
	// Also covers a boss that falls off the level or is cleared away, so the exit never stays locked
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->SetBossAlive(false);
	}
}

void ALevelGenerator::OnExitReached(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (!Cast<AKaveriCharacter>(OtherActor))
		return;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->CompleteLevel();
	}
}

void ALevelGenerator::ClearLevel()
{
	for (AActor* Tile : SpawnedTiles)
	{
		if (IsValid(Tile))
			Tile->Destroy();
	}
	SpawnedTiles.Empty();

	for (TActorIterator<AItemSpawner> It(GetWorld()); It; ++It)
	{
		It->ClearItems();
	}
}

AActor* ALevelGenerator::SpawnTile(TSubclassOf<AActor> Prefab, FVector Position, FName Tag)
{
	if (!Prefab || !GetWorld())
		return nullptr;

	const FTransform Place(Position);
	AActor* Tile = GetWorld()->SpawnActorDeferred<AActor>(Prefab, Place, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (ALevelTile* LevelTile = Cast<ALevelTile>(Tile))
	{
		LevelTile->Region = LevelRegions::Get(LevelIndex).Name; // before it picks its picture
	}
	if (Tile)
	{
		Tile->FinishSpawning(Place);
#if WITH_EDITOR
		Tile->SetActorLabel(Tag.ToString());
#endif
		SpawnedTiles.Add(Tile);
	}
	return Tile;
}

FVector ALevelGenerator::GetPlayerStartPosition() const
{
	return FVector(2 * TileSize + 50.0f, 0.0f, 1 * TileSize + 50.0f);
}

FVector ALevelGenerator::GetExitPosition() const
{
	return FVector((Chunks * ChunkWidth - 2) * TileSize, 0.0f, 1 * TileSize + 50.0f);
}

bool ALevelGenerator::IsBossLevel() const
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		return (LevelIndex + 1) % 3 == 0 || LevelIndex == GM->TotalLevels - 1;
	}
	return false;
}

FString ALevelGenerator::GetRegionTitle() const
{
	return LevelRegions::Get(LevelIndex).Title;
}
