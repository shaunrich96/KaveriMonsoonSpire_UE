#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelGenerator.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API ALevelGenerator : public AActor
{
	GENERATED_BODY()

public:
	ALevelGenerator();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Level")
	int32 LevelIndex = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	int32 ChunkWidth = 20;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	int32 ChunkHeight = 11;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	float TileSize = 100.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	int32 Chunks = 4;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> TileFloorPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> TileWallPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> BreakableWallPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> ExitDoorPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> PotPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> ChestPrefab;

	UFUNCTION(BlueprintCallable, Category = "Level")
	void GenerateLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void ClearLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	int32 GetLevelWidth() const { return Chunks * ChunkWidth; }

	UFUNCTION(BlueprintCallable, Category = "Level")
	int32 GetLevelHeight() const { return ChunkHeight; }

	UFUNCTION(BlueprintCallable, Category = "Level")
	FVector GetPlayerStartPosition() const;

	UFUNCTION(BlueprintCallable, Category = "Level")
	FVector GetExitPosition() const;

	UFUNCTION(BlueprintCallable, Category = "Level")
	bool IsBossLevel() const;

private:
	TArray<AActor*> SpawnedTiles;

	void SpawnTile(TSubclassOf<AActor> Prefab, FVector Position, FName Tag);
};
