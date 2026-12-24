#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PowerUp.h"
#include "ItemSpawner.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API AItemSpawner : public AActor
{
	GENERATED_BODY()

public:
	AItemSpawner();

	// The one in the map, or a new one with default settings
	static AItemSpawner* Get(UWorld* World);

	// Leave any of these empty to drop the plain built-in pickup of that kind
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

	// Removes pickups that were never collected
	UFUNCTION(BlueprintCallable, Category = "Items")
	void ClearItems();

private:
	UPROPERTY(Transient)
	TArray<TWeakObjectPtr<AActor>> DroppedItems;

	void Drop(TSubclassOf<AActor> Prefab, EPowerUpType Type, const FVector& Position);
};
