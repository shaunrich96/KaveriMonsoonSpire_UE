#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ItemSpawner.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API AItemSpawner : public AActor
{
	GENERATED_BODY()

public:
	AItemSpawner();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Items")
	TSubclassOf<AActor> CoinPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Items")
	TSubclassOf<AActor> HeartPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Items")
	TSubclassOf<AActor> PowerupRapidPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Items")
	TSubclassOf<AActor> PowerupSpreadPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Items")
	TSubclassOf<AActor> PowerupDamagePrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Items")
	TSubclassOf<AActor> PowerupShieldPrefab;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Items")
	TSubclassOf<AActor> PowerupSpeedPrefab;

	UFUNCTION(BlueprintCallable, Category = "Items")
	void SpawnItem(FVector Position);

	UFUNCTION(BlueprintCallable, Category = "Items")
	void SpawnCoin(FVector Position);
};
