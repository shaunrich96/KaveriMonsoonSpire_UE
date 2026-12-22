#include "LevelGenerator.h"
#include "KaveriGameMode.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"

ALevelGenerator::ALevelGenerator()
{
	PrimaryActorTick.bCanEverTick = false;
}

void ALevelGenerator::GenerateLevel()
{
	ClearLevel();

	// Side-on layout: X runs along the level, Z is height, and everything sits at Y = 0 with Kaveri
	int32 TotalWidth = Chunks * ChunkWidth;

	// Floor
	for (int32 x = 0; x < TotalWidth; ++x)
	{
		SpawnTile(TileFloorPrefab, FVector(x * TileSize, 0.0f, 0.0f), FName("Floor"));
	}

	// Pits and platforms per chunk
	for (int32 c = 0; c < Chunks; ++c)
	{
		int32 ChunkStart = c * ChunkWidth;
		// Keep the first few tiles clear so she never starts inside something
		int32 StartGap = c == 0 ? 5 : 0;

		// Random pit
		if (FMath::FRand() < 0.25f && c > 0 && c < Chunks - 1)
		{
			int32 PitX = ChunkStart + FMath::RandRange(2, ChunkWidth - 2);
			// Don't spawn floor at pit
		}

		// Platforms
		int32 PlatformCount = FMath::RandRange(1, 2);
		for (int32 p = 0; p < PlatformCount; ++p)
		{
			int32 Px = ChunkStart + FMath::RandRange(FMath::Max(2, StartGap), ChunkWidth - 4);
			int32 Py = FMath::RandRange(2, 5);
			for (int32 q = 0; q < FMath::RandRange(2, 4); ++q)
			{
				SpawnTile(TileFloorPrefab, FVector((Px + q) * TileSize, 0.0f, Py * TileSize), FName("Platform"));
			}
		}

		// Secret alcove with breakable wall + chest
		if (FMath::FRand() < 0.18f && c > 0 && c < Chunks - 2)
		{
			int32 Bx = ChunkStart + FMath::RandRange(3, ChunkWidth - 4);
			SpawnTile(BreakableWallPrefab, FVector(Bx * TileSize, 0.0f, TileSize), FName("Breakable"));
			SpawnTile(ChestPrefab, FVector((Bx + 1) * TileSize, 0.0f, TileSize), FName("Chest"));
		}

		// Pots
		for (int32 i = 0; i < 2; ++i)
		{
			int32 Gx = ChunkStart + FMath::RandRange(FMath::Max(1, StartGap), ChunkWidth - 2);
			SpawnTile(PotPrefab, FVector(Gx * TileSize, 0.0f, TileSize), FName("Pot"));
		}
	}

	// Exit door at end
	SpawnTile(ExitDoorPrefab, FVector((TotalWidth - 2) * TileSize, 0.0f, TileSize), FName("Exit"));

	// Camera bounds would be set via Blueprint or CameraActor
}

void ALevelGenerator::ClearLevel()
{
	for (AActor* Tile : SpawnedTiles)
	{
		if (Tile)
			Tile->Destroy();
	}
	SpawnedTiles.Empty();
}

void ALevelGenerator::SpawnTile(TSubclassOf<AActor> Prefab, FVector Position, FName Tag)
{
	if (!Prefab || !GetWorld())
		return;

	FActorSpawnParameters SpawnParams;
	AActor* Tile = GetWorld()->SpawnActor<AActor>(Prefab, Position, FRotator::ZeroRotator, SpawnParams);
	if (Tile)
	{
#if WITH_EDITOR
		Tile->SetActorLabel(Tag.ToString());
#endif
		SpawnedTiles.Add(Tile);
	}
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
