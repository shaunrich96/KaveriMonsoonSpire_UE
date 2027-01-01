#pragma once

#include "CoreMinimal.h"
#include "Engine/World.h"
#include "GameFramework/GameModeBase.h"
#include "LevelPlace.h"
#include "KaveriGameMode.generated.h"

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
	Victory,
	Title, // the title screen, with the game stopped behind it
	Story  // the scrolling story
};

class UKaveriSaveGame;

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
	int32 MaxLevelUnlocked; // counts from 1, so 1 means only the first level

	// Total levels in the game
	UPROPERTY(EditDefaultsOnly, Category = "Game")
	int32 TotalLevels = 50;

	// Raindrop currency
	UPROPERTY(BlueprintReadWrite, Category = "Currency")
	int32 Raindrops = 0;

	// How many times she can die in one climb. The last time starts the game anew
	UPROPERTY(EditDefaultsOnly, Category = "Lives")
	int32 StartingLives = 3;

	// Lives left in this climb
	UPROPERTY(BlueprintReadOnly, Category = "Lives")
	int32 Lives = 3;

	// Where she goes back to while she has lives (0-based): the first of every ten levels, once she has got that far in this climb
	UPROPERTY(BlueprintReadOnly, Category = "Lives")
	int32 CheckpointLevel = 0;

	static constexpr int32 LevelsPerCheckpoint = 10;

	// There is a climb to go back to, not just a new one
	UFUNCTION(BlueprintPure, Category = "Lives")
	bool IsClimbUnderway() const { return CheckpointLevel > 0 || Lives < StartingLives; }

	// Is a boss currently alive in this level?
	UPROPERTY(BlueprintReadWrite, Category = "Combat")
	bool bIsBossAlive = false;

	// Current game state
	UPROPERTY(BlueprintReadWrite, Category = "Game")
	EGameState CurrentGameState;

	UFUNCTION(BlueprintCallable, Category = "Currency")
	void AddRaindrops(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "Currency")
	bool CanAfford(int32 Cost) const;

	UFUNCTION(BlueprintCallable, Category = "Currency")
	void SpendRaindrops(int32 Amount);

	UFUNCTION(BlueprintPure, Category = "Skills")
	bool IsSkillOwned(const FString& SkillId) const;

	// Takes the raindrops, records the skill and saves. Changes nothing and returns false if any of that can't be done
	UFUNCTION(BlueprintCallable, Category = "Skills")
	bool PurchaseSkill(const FString& SkillId, int32 Cost);

	// Where the next game loads and saves. The automatic tests use their own, so they never touch a player's progress
	static FString SaveSlotName;

	// Writes raindrops, unlocked levels, owned skills, the checkpoint and the lives to disk
	UFUNCTION(BlueprintCallable, Category = "Save")
	bool SaveProgress();

	UFUNCTION(BlueprintCallable, Category = "Game")
	void SetBossAlive(bool bAlive);

	UFUNCTION(BlueprintCallable, Category = "Game")
	void UnlockNextLevel();

	UFUNCTION(BlueprintCallable, Category = "Game")
	void SetGameState(EGameState NewState);

	// Goes straight into the climb instead of the title screen. The automatic tests set it, and so does -SkipTitle on the command line
	static bool bSkipTitle;

	// Leaves the title screen for the temple courtyard, by way of the story if this player has never seen it
	UFUNCTION(BlueprintCallable, Category = "Game")
	void BeginClimb();

	// Shows the story from the title screen, and comes back to it
	UFUNCTION(BlueprintCallable, Category = "Game")
	void ReplayStory();

	// The story has run out, or was skipped
	UFUNCTION(BlueprintCallable, Category = "Game")
	void EndStory();

	// The title screen or the story covers the game
	static bool IsTitleState(EGameState State);

	// Pauses, or goes back to what was happening before. Also closes the skill tree
	UFUNCTION(BlueprintCallable, Category = "Game")
	void TogglePause();

	// Opens the skill tree with the game stopped, or closes it again
	UFUNCTION(BlueprintCallable, Category = "Game")
	void ToggleSkillTree();

	// Wait before a retry is accepted, so mashing jump doesn't skip the screen
	UPROPERTY(EditDefaultsOnly, Category = "Game")
	float RetryDelay = 1.0f;

	// Costs a life and the raindrops she hasn't spent. The last life also costs the checkpoint
	UFUNCTION(BlueprintCallable, Category = "Game")
	void HandlePlayerDeath();

	UFUNCTION(BlueprintPure, Category = "Game")
	bool CanRetry() const;

	// Seconds since the game over screen came up
	float GetGameOverSeconds() const { return GetWorld()->GetTimeSeconds() - GameOverTime; }

	// Reloads the map at her checkpoint, or at level 1 if that was her last life. She keeps the skills she has bought
	UFUNCTION(BlueprintCallable, Category = "Game")
	void RetryLevel();

	// The same, but she wakes in the temple courtyard and sets out from there when she likes
	UFUNCTION(BlueprintCallable, Category = "Game")
	void RestInCourtyard();

	// The level, the courtyard or a hidden Sanctum
	UPROPERTY(BlueprintReadOnly, Category = "Game")
	EClimbPlace Place = EClimbPlace::Level;

	// Called by the level loader when it builds a place
	void EnterPlace(EClimbPlace NewPlace);

	// Each stretch of five levels hides one spring, in another level every time the map loads. The last level never has it
	UFUNCTION(BlueprintPure, Category = "Game")
	bool HidesSanctum(int32 LevelIndex) const;

	// In this climb or an earlier one. The nine gates count from 1
	UFUNCTION(BlueprintPure, Category = "Game")
	bool HasOpenedGate(int32 Gate) const;

	// She has touched the hidden spring: a Sanctum comes after this level
	UFUNCTION(BlueprintCallable, Category = "Game")
	void FindSanctum() { bSanctumFound = true; }

	UFUNCTION(BlueprintPure, Category = "Game")
	bool HasFoundSanctum() const { return bSanctumFound; }

	// She is at the door at the end: wins a level, starts the climb from the courtyard, or goes on from a Sanctum
	UFUNCTION(BlueprintCallable, Category = "Game")
	void ReachExit();

	// Wait before a level clear is skipped, for the same reason
	UPROPERTY(EditDefaultsOnly, Category = "Game")
	float ContinueDelay = 1.0f;

	// Reaching the exit. Does nothing while a boss is alive
	UFUNCTION(BlueprintCallable, Category = "Game")
	void CompleteLevel();

	// The level or the whole game has been won
	UFUNCTION(BlueprintPure, Category = "Game")
	bool HasWon() const;

	UFUNCTION(BlueprintPure, Category = "Game")
	bool CanContinue() const;

	// Goes on after a win: to a Sanctum she has found, to the next level, or back to the courtyard after the last one
	UFUNCTION(BlueprintCallable, Category = "Game")
	void ContinueAfterWin();

	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	UPROPERTY()
	UKaveriSaveGame* SaveData = nullptr;

	FString LoadedSlotName; // this game keeps saving where it loaded from

	void LoadProgress();

	// A new climb, from level 1 with all her lives
	void ForgetClimb();
	// Moves the checkpoint up if this level (0-based) is in a later stretch of ten, and saves
	void ReachCheckpointOf(int32 LevelIndex);
	bool bTellOfCheckpoint = false; // on the next level's start

	bool bIsRetry = false;
	bool bReloadRequested = false;
	bool bClimbAfterStory = false;
	float GameOverTime = 0.0f;
	float WinTime = 0.0f;
	EGameState StateBeforePause = EGameState::Playing;

	static bool IsPausedState(EGameState State);
	bool CanPause() const;

	// The engine's empty Entry map, which the game starts in. Other maps are left as they were made
	bool IsBlankMap() const;

	// Adds what a map needs before levels can be built in it
	void FurnishBlankMap();

	static constexpr int32 LevelsPerSanctum = 5;
	TArray<int32> SanctumLevels; // which level of each stretch hides the spring
	bool bSanctumFound = false;
	bool bWakesInCourtyard = false;

	void ReloadMap(int32 LevelIndex, bool bCourtyard = false);
	void OpenCourtyard();
	void LeaveQuietPlace();
	class ALevelLoader* GetLoader() const;
	void OpenTitle();
	void StartLevel();
};
