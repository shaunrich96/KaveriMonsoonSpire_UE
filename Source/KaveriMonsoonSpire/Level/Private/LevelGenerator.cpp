#include "LevelGenerator.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "EnemyAI.h"
#include "ItemSpawner.h"
#include "KaveriBosses.h"
#include "LevelBackdrop.h"
#include "LevelTiles.h"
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
	int32 TotalWidth = Chunks * ChunkWidth;

	// Choose the pits first, so the floor can leave them open
	const TSet<int32> PitTiles = PickPitTiles();
	auto IsNearPit = [&PitTiles](int32 X, int32 Margin)
	{
		for (int32 Offset = -Margin; Offset <= Margin; ++Offset)
		{
			if (PitTiles.Contains(X + Offset))
				return true;
		}
		return false;
	};

	// Unreal's default kill height is so low that falling into a pit would take minutes
	if (AWorldSettings* WorldSettings = GetWorld()->GetWorldSettings())
	{
		WorldSettings->KillZ = FMath::Max(WorldSettings->KillZ, -KillDepth);
	}

	// Floor
	for (int32 x = 0; x < TotalWidth; ++x)
	{
		if (PitTiles.Contains(x))
			continue;

		if (ALevelTile* Tile = Cast<ALevelTile>(SpawnTile(TileFloorPrefab, FVector(x * TileSize, 0.0f, 0.0f), FName("Floor"))))
		{
			Tile->ShowGround();
		}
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
		Backdrop->Build(TotalWidth * TileSize, TileSize);
	}

	// Floor tiles with something standing on them, so nothing is placed inside something else
	TSet<int32> UsedTiles;

	// Platforms and props per chunk
	for (int32 c = 0; c < Chunks; ++c)
	{
		int32 ChunkStart = c * ChunkWidth;
		// Keep the first few tiles clear so she never starts inside something
		int32 StartGap = c == 0 ? 5 : 0;

		// Platforms. Lower than 3 leaves less room than her height underneath and would wall off the level.
		// One at 3 can be jumped to from the floor. A higher one only comes one or two tiles beside such a low one, as the next step up
		const int32 PlatformCount = FMath::RandRange(1, 2);
		int32 StepStart = 0;
		int32 StepEnd = -1; // the first platform's tiles, none yet
		for (int32 p = 0; p < PlatformCount; ++p)
		{
			int32 Px = ChunkStart + FMath::RandRange(FMath::Max(2, StartGap), ChunkWidth - 4);
			int32 Py = 3;
			const int32 Length = FMath::RandRange(2, 4);

			if (StepEnd >= StepStart)
			{
				const int32 Gap = FMath::RandRange(1, 2);
				const bool bFitsAfter = StepEnd + Gap + Length < ChunkStart + ChunkWidth;
				const int32 Beside = bFitsAfter ? StepEnd + Gap + 1 : StepStart - Gap - Length;
				const int32 Height = FMath::RandRange(3, 5);

				bool bPit = false;
				for (int32 q = 0; q < Length; ++q)
				{
					bPit |= IsNearPit(Beside + q, 2);
				}
				if (Height > 3 && !bPit && Beside >= ChunkStart + StartGap)
				{
					Px = Beside;
					Py = Height;
				}
			}

			for (int32 q = 0; q < Length; ++q)
			{
				// A platform over a pit would leave no headroom to jump it
				if (IsNearPit(Px + q, 2))
					continue;

				SpawnTile(TileFloorPrefab, FVector((Px + q) * TileSize, 0.0f, Py * TileSize), FName("Platform"));
				if (p == 0)
				{
					StepStart = StepEnd < StepStart ? Px + q : StepStart;
					StepEnd = Px + q;
				}
			}
		}

		// Secret alcove with breakable wall + chest
		if (FMath::FRand() < 0.18f && c > 0 && c < Chunks - 2)
		{
			int32 Bx = ChunkStart + FMath::RandRange(3, ChunkWidth - 4);
			if (!IsNearPit(Bx, 1))
			{
				SpawnTile(BreakableWallPrefab, FVector(Bx * TileSize, 0.0f, TileSize), FName("Breakable"));
				SpawnTile(ChestPrefab, FVector((Bx + 1) * TileSize, 0.0f, TileSize), FName("Chest"));
				UsedTiles.Add(Bx);
				UsedTiles.Add(Bx + 1);
			}
		}

		// Pots
		for (int32 i = 0; i < 2; ++i)
		{
			int32 Gx = ChunkStart + FMath::RandRange(FMath::Max(1, StartGap), ChunkWidth - 2);
			if (!PitTiles.Contains(Gx) && !UsedTiles.Contains(Gx))
			{
				SpawnTile(PotPrefab, FVector(Gx * TileSize, 0.0f, TileSize), FName("Pot"));
				UsedTiles.Add(Gx);
			}
		}

		// Enemies
		if (c > 0 && !IsBossLevel())
		{
			// Some places are taken, so it tries more often than it needs to
			int32 Wanted = EnemiesPerChunk;
			for (int32 Try = 0; Try < EnemiesPerChunk * 10 && Wanted > 0; ++Try)
			{
				const int32 Ex = ChunkStart + FMath::RandRange(2, ChunkWidth - 4);
				const bool bInWall = UsedTiles.Contains(Ex - 1) || UsedTiles.Contains(Ex) || UsedTiles.Contains(Ex + 1);
				if (!IsNearPit(Ex, 1) && !bInWall)
				{
					// Just above the floor, which it settles on
					SpawnEnemy(FVector(Ex * TileSize, 0.0f, TileSize + 45.0f));
					UsedTiles.Add(Ex);
					--Wanted;
				}
			}
		}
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

TSet<int32> ALevelGenerator::PickPitTiles() const
{
	TSet<int32> PitTiles;

	// Bosses walk and teleport freely, so they get solid ground
	const int32 LastStart = ChunkWidth - PitWidth - 2;
	if (IsBossLevel() || PitWidth <= 0 || LastStart < 2)
		return PitTiles;

	// Start and exit chunks stay whole. Two solid tiles at each end keep pits in neighbouring chunks apart
	for (int32 c = 1; c < Chunks - 1; ++c)
	{
		if (FMath::FRand() >= PitChance)
			continue;

		const int32 PitX = c * ChunkWidth + FMath::RandRange(2, LastStart);
		for (int32 i = 0; i < PitWidth; ++i)
		{
			PitTiles.Add(PitX + i);
		}
	}
	return PitTiles;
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
		Enemy->EnemyType = static_cast<EEnemyType>(FMath::RandRange(0, static_cast<int32>(EEnemyType::Cultist)));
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

	FActorSpawnParameters SpawnParams;
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AActor* Tile = GetWorld()->SpawnActor<AActor>(Prefab, Position, FRotator::ZeroRotator, SpawnParams);
	if (Tile)
	{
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
