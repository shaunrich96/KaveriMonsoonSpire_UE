#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelPlace.h"
#include "LevelLoader.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API ALevelLoader : public AActor
{
	GENERATED_BODY()

public:
	ALevelLoader();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Levels")
	FString LevelSceneName = TEXT("Level");

	UFUNCTION(BlueprintCallable, Category = "Level")
	void LoadLevel(int32 Index);

	// The temple courtyard, where every climb begins
	UFUNCTION(BlueprintCallable, Category = "Level")
	void LoadHub();

	// The hidden Sanctum behind the level she has just won
	UFUNCTION(BlueprintCallable, Category = "Level")
	void LoadSanctum();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void NextLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void RestartLevel();

private:
	void Load(EClimbPlace Place, int32 Index);
};
