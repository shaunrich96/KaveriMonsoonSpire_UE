#include "KaveriGameMode.h"
#include "KaveriCharacter.h"

AKaveriGameMode::AKaveriGameMode()
{
	DefaultPawnClass = AKaveriCharacter::StaticClass();

	CurrentLevelIndex = 0;
	MaxLevelUnlocked = 1;
	Raindrops = 0;
	bIsBossAlive = false;
	CurrentGameState = EGameState::Menu;
}

void AKaveriGameMode::BeginPlay()
{
	Super::BeginPlay();
}

void AKaveriGameMode::AddRaindrops(int32 Amount)
{
	Raindrops += Amount;
}

bool AKaveriGameMode::CanAfford(int32 Cost) const
{
	return Raindrops >= Cost;
}

void AKaveriGameMode::SpendRaindrops(int32 Amount)
{
	Raindrops -= Amount;
}

void AKaveriGameMode::SetBossAlive(bool bAlive)
{
	bIsBossAlive = bAlive;
}

void AKaveriGameMode::UnlockNextLevel()
{
	if (CurrentLevelIndex + 1 > MaxLevelUnlocked)
	{
		MaxLevelUnlocked = CurrentLevelIndex + 1;
		if (MaxLevelUnlocked > TotalLevels)
			MaxLevelUnlocked = TotalLevels;
	}
}

void AKaveriGameMode::SetGameState(EGameState NewState)
{
	CurrentGameState = NewState;
}
