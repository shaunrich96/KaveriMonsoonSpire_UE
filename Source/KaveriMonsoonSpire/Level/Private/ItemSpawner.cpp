#include "ItemSpawner.h"
#include "Kismet/GameplayStatics.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "Engine/World.h"

AItemSpawner::AItemSpawner()
{
	PrimaryActorTick.bCanEverTick = false;
}

void AItemSpawner::SpawnItem(FVector Position)
{
	if (!GetWorld())
		return;

	float R = FMath::FRand();
	TSubclassOf<AActor> Prefab = CoinPrefab;

	if (R < 0.15f) Prefab = HeartPrefab;
	else if (R < 0.25f) Prefab = PowerupRapidPrefab;
	else if (R < 0.35f) Prefab = PowerupSpreadPrefab;
	else if (R < 0.45f) Prefab = PowerupDamagePrefab;
	else if (R < 0.55f) Prefab = PowerupShieldPrefab;
	else if (R < 0.65f) Prefab = PowerupSpeedPrefab;

	if (Prefab)
	{
		GetWorld()->SpawnActor<AActor>(Prefab, Position, FRotator::ZeroRotator);
	}

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->AddRaindrops(10);
	}
}

void AItemSpawner::SpawnCoin(FVector Position)
{
	if (CoinPrefab && GetWorld())
	{
		GetWorld()->SpawnActor<AActor>(CoinPrefab, Position, FRotator::ZeroRotator);
	}
}
