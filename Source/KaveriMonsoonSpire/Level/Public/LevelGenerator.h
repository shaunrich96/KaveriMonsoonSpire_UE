#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelGenerator.generated.h"

class ACharacter;
class AEnemyBase;
class UBoxComponent;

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

	// Chance of a pit in each chunk, 0 to 1. The first and last chunks never have one, and neither do boss levels
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pits")
	float PitChance = 0.25f;

	// In tiles. Two is a comfortable running jump; four or more needs a dash
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pits")
	int32 PitWidth = 2;

	// How far below the floor a fall counts as a death
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pits")
	float KillDepth = 600.0f;

	// These start as the built-in temple blocks. Set Blueprints here to give a level another look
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

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<class ALevelBackdrop> BackdropClass;

	// One per boss level, in order. The last one repeats if there are too few. With none set, the exit door ends boss levels too
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TArray<TSubclassOf<ACharacter>> BossClasses;

	// Picked at random. With none set, plain Imps, Guards, Spirits and Cultists are used
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemies")
	TArray<TSubclassOf<AEnemyBase>> EnemyClasses;

	// The chunk she starts in and boss levels have none
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemies")
	int32 EnemiesPerChunk = 1;

	UFUNCTION(BlueprintCallable, Category = "Level")
	void GenerateLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void ClearLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	int32 GetLevelWidth() const { return Chunks * ChunkWidth; }

	// The outer sides of the walls at both ends. Tiles are placed by their middle
	float GetLeftEdge() const { return -1.5f * TileSize; }
	float GetRightEdge() const { return (GetLevelWidth() + 0.5f) * TileSize; }

	UFUNCTION(BlueprintCallable, Category = "Level")
	int32 GetLevelHeight() const { return ChunkHeight; }

	UFUNCTION(BlueprintCallable, Category = "Level")
	FVector GetPlayerStartPosition() const;

	UFUNCTION(BlueprintCallable, Category = "Level")
	FVector GetExitPosition() const;

	UFUNCTION(BlueprintCallable, Category = "Level")
	bool IsBossLevel() const;

private:
	// Reaching this ends the level, so the door Blueprint only has to look like a door
	UPROPERTY(VisibleAnywhere, Category = "Level")
	TObjectPtr<UBoxComponent> ExitTrigger;

	// A UPROPERTY so that pots and walls broken during play are cleared from the list instead of left dangling
	UPROPERTY(Transient)
	TArray<TObjectPtr<AActor>> SpawnedTiles;

	TSet<int32> PickPitTiles() const;
	AActor* SpawnTile(TSubclassOf<AActor> Prefab, FVector Position, FName Tag);
	void SpawnBoss();
	void SpawnEnemy(const FVector& Position);

	UFUNCTION()
	void OnExitReached(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnBossGone(AActor* DestroyedActor);
};
