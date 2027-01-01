#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelLayout.h"
#include "LevelPlace.h"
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

	// Builds the courtyard or a Sanctum instead of the level itself
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Level")
	EClimbPlace Place = EClimbPlace::Level;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	int32 ChunkWidth = 20; // as long as a room's drawing

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	int32 ChunkHeight = 18; // out of reach of a double jump from the highest platform

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	float TileSize = 100.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	int32 Chunks = 5; // set by GenerateLevel: the rooms of the level's region, and two of flat ground for a boss

	// The rooms after the first come in a new order each time. Their drawings are in LevelRegions.cpp
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	bool bShuffleRooms = true;

	// Later levels are longer: besides their own rooms they have some from the levels before
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Grid")
	bool bBorrowRooms = true;

	// How far below the floor a fall counts as a death. Pits have a floor of their own, so this is only for falling out of the level
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pits")
	float KillDepth = 600.0f;

	// These start as the built-in temple blocks. Set Blueprints here to give a level another look
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> TileFloorPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> TileWallPrefab;

	// Blocks with nothing under them
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<AActor> LedgePrefab;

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

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prefabs")
	TSubclassOf<class ALevelWeather> WeatherClass;

	// Picked at random. With none set, EnemyRoster says who lives on this level
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemies")
	TArray<TSubclassOf<AEnemyBase>> EnemyClasses;

	// Decides what the next level will be like, which is when its start and its exit are known
	void LayOut();
	const FLevelLayout& GetLayout() const { return Layout; }

	// The middle of a block of the layout
	FVector GetSpot(int32 X, int32 Z) const;

	// Builds what was laid out, or something new
	UFUNCTION(BlueprintCallable, Category = "Level")
	void GenerateLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void ClearLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	int32 GetLevelWidth() const { return Chunks * ChunkWidth; }

	// The outer sides of the walls at both ends. Tiles are placed by their middle
	float GetLeftEdge() const { return -1.5f * TileSize; }
	float GetRightEdge() const { return (GetLevelWidth() + 0.5f) * TileSize; }

	// The top of the lowest floor
	float GetLowestFloor() const { return GetSpot(0, 0).Z + 0.5f * TileSize; }

	UFUNCTION(BlueprintCallable, Category = "Level")
	int32 GetLevelHeight() const { return FMath::Max(ChunkHeight, Layout.Height); }

	UFUNCTION(BlueprintCallable, Category = "Level")
	FVector GetPlayerStartPosition() const;

	UFUNCTION(BlueprintCallable, Category = "Level")
	FVector GetExitPosition() const;

	UFUNCTION(BlueprintCallable, Category = "Level")
	bool IsBossLevel() const;

	// The name of the place this level is in, such as Sacred Steps
	UFUNCTION(BlueprintPure, Category = "Level")
	FString GetRegionTitle() const;

private:
	// Reaching this ends the level, so the door Blueprint only has to look like a door
	UPROPERTY(VisibleAnywhere, Category = "Level")
	TObjectPtr<UBoxComponent> ExitTrigger;

	// A UPROPERTY so that pots and walls broken during play are cleared from the list instead of left dangling
	UPROPERTY(Transient)
	TArray<TObjectPtr<AActor>> SpawnedTiles;

	const FLevelRegion& GetRegion() const;
	void ChooseRooms(TArray<const FLevelRoom*>& Rooms) const;
	void BorrowRooms(TArray<const FLevelRoom*>& Rooms, int32 Wanted) const;
	void AddEnemies(int32 Width, int32 Count);
	TArray<FVector> FindStoryPlaces() const;
	FLevelLayout Layout;
	bool bLaidOut = false; // and not built yet
	int32 GateLamps = 0; // how many the rooms built so far have
	void BuildBlocks();

	template <typename T>
	void SpawnPlain(TFunctionRef<void(T&)> SetUp);

	template <typename T>
	void SpawnPart(const FVector& Position, TFunctionRef<void(T&)> SetUp);
	AActor* SpawnTile(TSubclassOf<AActor> Prefab, FVector Position, FName Tag);
	void SpawnBoss();
	void SpawnEnemy(const FVector& Position);

	UFUNCTION()
	void OnExitReached(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

	UFUNCTION()
	void OnBossGone(AActor* DestroyedActor);
};
