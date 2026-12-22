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
			int32 Px = ChunkStart + FMath::RandRange(2, ChunkWidth - 4);
			int32 Py = FMath::RandRange(2, 5);
			for (int32 q = 0; q < FMath::RandRange(2, 4); ++q)
			{
				SpawnTile(TileFloorPrefab, FVector((Px + q) * TileSize, Py * TileSize, 0.0f), FName("Platform"));
			}
		}

		// Secret alcove with breakable wall + chest
		if (FMath::FRand() < 0.18f && c > 0 && c < Chunks - 2)
		{
			int32 Bx = ChunkStart + FMath::RandRange(3, ChunkWidth - 4);
			SpawnTile(BreakableWallPrefab, FVector(Bx * TileSize, 100.0f, 0.0f), FName("Breakable"));
			SpawnTile(ChestPrefab, FVector((Bx + 1) * TileSize, 100.0f, 0.0f), FName("Chest"));
		}

		// Pots
		for (int32 i = 0; i < 2; ++i)
		{
			int32 Gx = ChunkStart + FMath::RandRange(1, ChunkWidth - 2);
			SpawnTile(PotPrefab, FVector(Gx * TileSize, 100.0f, 0.0f), FName("Pot"));
		}
	}

	// Exit door at end
	SpawnTile(ExitDoorPrefab, FVector((TotalWidth - 2) * TileSize, 100.0f, 0.0f), FName("Exit"));

	// Set camera bounds
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		// Camera bounds would be set via Blueprint or CameraActor
	}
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
		Tile->SetActorLabel(Tag.ToString());
		SpawnedTiles.Add(Tile);
	}
}

FVector ALevelGenerator::GetPlayerStartPosition() const
{
	return FVector(2 * TileSize + 50.0f, 1 * TileSize + 50.0f, 0.0f);
}

FVector ALevelGenerator::GetExitPosition() const
{
	return FVector((Chunks * ChunkWidth - 2) * TileSize, 1 * TileSize + 50.0f, 0.0f);
}

bool ALevelGenerator::IsBossLevel() const
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		return (LevelIndex + 1) % 3 == 0 || LevelIndex == GM->TotalLevels - 1;
	}
	return false;
}
