#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "KaveriGameMode.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AKaveriGameMode();

	// Current level index (0-based)
	UPROPERTY(BlueprintReadWrite, Category = "Game")
	int32 CurrentLevelIndex;

	// Maximum level permanently unlocked
	UPROPERTY(BlueprintReadWrite, Category = "Game")
	int32 MaxLevelUnlocked;

	// Total levels in the game
	UPROPERTY(EditDefaultsOnly, Category = "Game")
	int32 TotalLevels = 10;

	// Raindrop currency
	UPROPERTY(BlueprintReadWrite, Category = "Currency")
	int32 Raindrops = 0;

	// Is a boss currently alive in this level?
	UPROPERTY(BlueprintReadWrite, Category = "Combat")
	bool bIsBossAlive = false;

	// Current game state
	UPROPERTY(BlueprintReadWrite, Category = "Game")
	TEnumAsByte<EGameState> CurrentGameState;

	UFUNCTION(BlueprintCallable, Category = "Currency")
	void AddRaindrops(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "Currency")
	bool CanAfford(int32 Cost) const;

	UFUNCTION(BlueprintCallable, Category = "Currency")
	void SpendRaindrops(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "Game")
	void SetBossAlive(bool bAlive);

	UFUNCTION(BlueprintCallable, Category = "Game")
	void UnlockNextLevel();

	UFUNCTION(BlueprintCallable, Category = "Game")
	void SetGameState(TEnumAsByte<EGameState> NewState);

protected:
	virtual void BeginPlay() override;
};

UENUM(BlueprintType)
enum class EGameState : uint8
{
	Menu,
	Hub,
	Playing,
	Paused,
	SkillTree,
	LevelEnd,
	GameOver,
	Victory
};
