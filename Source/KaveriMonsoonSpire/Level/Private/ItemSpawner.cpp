#include "ItemSpawner.h"
#include "Kismet/GameplayStatics.h"
#include "KaveriGameMode.h"
#include "Engine/World.h"

AItemSpawner::AItemSpawner()
{
	PrimaryActorTick.bCanEverTick = false;
}

AItemSpawner* AItemSpawner::Get(UWorld* World)
{
	if (!World)
		return nullptr;

	AItemSpawner* Items = Cast<AItemSpawner>(UGameplayStatics::GetActorOfClass(World, AItemSpawner::StaticClass()));
	return Items ? Items : World->SpawnActor<AItemSpawner>();
}

void AItemSpawner::SpawnItem(FVector Position)
{
	const float R = FMath::FRand();

	if (R < 0.15f) Drop(HeartPrefab, EPowerUpType::Heal, Position);
	else if (R < 0.25f) Drop(PowerupRapidPrefab, EPowerUpType::RapidFire, Position);
	else if (R < 0.35f) Drop(PowerupSpreadPrefab, EPowerUpType::SpreadShot, Position);
	else if (R < 0.45f) Drop(PowerupDamagePrefab, EPowerUpType::DamageUp, Position);
	else if (R < 0.55f) Drop(PowerupShieldPrefab, EPowerUpType::Shield, Position);
	else if (R < 0.65f) Drop(PowerupSpeedPrefab, EPowerUpType::SpeedUp, Position);
	else Drop(CoinPrefab, EPowerUpType::Coin, Position);

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->AddRaindrops(10);
	}
}

void AItemSpawner::SpawnCoin(FVector Position)
{
	Drop(CoinPrefab, EPowerUpType::Coin, Position);
}

void AItemSpawner::Drop(TSubclassOf<AActor> Prefab, EPowerUpType Type, const FVector& Position)
{
	const FTransform Transform(Position);
	AActor* Item = nullptr;

	if (Prefab)
	{
		Item = GetWorld()->SpawnActor<AActor>(Prefab, Transform);
	}
	else if (APowerUp* PowerUp = GetWorld()->SpawnActorDeferred<APowerUp>(APowerUp::StaticClass(), Transform, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn))
	{
		PowerUp->PowerUpType = Type;
		PowerUp->FinishSpawning(Transform);
		Item = PowerUp;
	}

	// It is already gone if she was standing right there
	if (IsValid(Item))
	{
		DroppedItems.Add(Item);
	}
}

void AItemSpawner::ClearItems()
{
	for (const TWeakObjectPtr<AActor>& Item : DroppedItems)
	{
		if (Item.IsValid())
			Item->Destroy();
	}
	DroppedItems.Empty();
}
