#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "KaveriSaveGame.generated.h"

USTRUCT(BlueprintType)
struct FSkillNodeData
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString SkillId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString Name;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString Description;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 Cost = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TArray<int32> Prerequisites;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bOwned = false;
};

USTRUCT(BlueprintType)
struct FWeaponUnlockData
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString WeaponName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bUnlocked = false;
};

UCLASS()
class KAVERIMONSOONSPIRE_API UKaveriSaveGame : public USaveGame
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 Raindrops = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 MaxLevelUnlocked = 1;

	// The climb she is on: the level to go back to, counted from 0, and the lives left. No lives means a new climb with all of them
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 CheckpointLevel = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 Lives = 0;

	// The first climb starts with the story, later ones don't
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bStorySeen = false;

	// She has won the last level at least once
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bReachedTheTop = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TArray<FSkillNodeData> Skills;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TArray<FWeaponUnlockData> Weapons;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 MaxHp = 4;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float DamageMult = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float FireRateMult = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float MoveSpeedMult = 1.0f;

	bool IsSkillOwned(const FString& SkillId) const;
	void SetSkillOwned(const FString& SkillId, bool bOwned);
};
