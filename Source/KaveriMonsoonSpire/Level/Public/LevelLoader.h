#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelLoader.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API ALevelLoader : public AActor
{
	GENERATED_BODY()

public:
	ALevelLoader();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Levels")
	FString HubSceneName = TEXT("Hub");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Levels")
	FString LevelSceneName = TEXT("Level");

	UFUNCTION(BlueprintCallable, Category = "Level")
	void LoadLevel(int32 Index);

	UFUNCTION(BlueprintCallable, Category = "Level")
	void LoadHub();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void NextLevel();

	UFUNCTION(BlueprintCallable, Category = "Level")
	void RestartLevel();
};
