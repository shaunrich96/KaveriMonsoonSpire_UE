#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "KaveriLevel.generated.h"

class AKaveriCharacter;
class UDataTable;

UENUM(BlueprintType)
enum class ELevelTheme : uint8
{
	Temple,
	Bazaar,
	Jungle,
	Aqueduct,
	Grove,
	Library,
	Mine,
	Palace,
	Spire,
	Core
};

UENUM(BlueprintType)
enum class ERoomType : uint8
{
	Combat,
	Platforming,
	Puzzle,
	Secret,
	Boss,
	Shop,
	SavePoint
};

USTRUCT(BlueprintType)
struct FLevelSegment
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	ERoomType RoomType = ERoomType::Combat;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TSubclassOf<class AActor> RoomBlueprint;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FVector RelativePosition = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FRotator RelativeRotation = FRotator::ZeroRotator;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Width = 1000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Height = 500.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TArray<FName> RequiredAbilities;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 MinEnemyCount = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 MaxEnemyCount = 3;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bHasSecret = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FVector SecretPosition = FVector::ZeroVector;
};

USTRUCT(BlueprintType)
struct FLevelData
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString LevelName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	ELevelTheme Theme = ELevelTheme::Temple;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 LevelIndex = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TArray<FLevelSegment> Segments;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TSubclassOf<class AActor> BossClass;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FVector BossPosition = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString MusicTrack;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 RequiredLevel = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString UnlockRequirement;
};

UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriLevel : public AActor
{
	GENERATED_BODY()

public:
	AKaveriLevel();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Level")
	FLevelData LevelData;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Level")
	int32 CurrentSegmentIndex = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Level")
	TArray<class AActor*> SpawnedSegments;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Level")
	class AActor* CurrentBoss = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Level")
	bool bLevelComplete = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Level")
	bool bBossDefeated = false;

	UFUNCTION(BlueprintCallable, Category = "Level")
	void GenerateLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void LoadNextSegment();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void SpawnBoss();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void OnBossDefeated();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void CompleteLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	FVector GetPlayerStartPosition() const;

	UFUNCTION(BlueprintCallable, Category = "Level")
	FVector GetLevelExitPosition() const;

protected:
	virtual void BeginPlay() override;

private:
	void SpawnSegment(const FLevelSegment& Segment, int32 Index);
	void SetupSegmentConnections();
};
