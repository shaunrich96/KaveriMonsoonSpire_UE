#include "KaveriGameMode.h"
#include "KaveriCharacter.h"
#include "KaveriHUD.h"
#include "LevelLoader.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

AKaveriGameMode::AKaveriGameMode()
{
	DefaultPawnClass = AKaveriCharacter::StaticClass();
	HUDClass = AKaveriHUD::StaticClass();

	CurrentLevelIndex = 0;
	MaxLevelUnlocked = 1;
	Raindrops = 0;
	bIsBossAlive = false;
	CurrentGameState = EGameState::Menu;
}

void AKaveriGameMode::BeginPlay()
{
	Super::BeginPlay();

	if (bIsRetry)
	{
		// Next tick, once everything else in the map has started
		GetWorldTimerManager().SetTimerForNextTick(this, &AKaveriGameMode::StartRetriedLevel);
	}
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
	// A boss beaten by a shot already in the air doesn't undo her death
	if (CurrentGameState == EGameState::GameOver && NewState == EGameState::LevelEnd)
		return;

	const bool bWasPaused = IsPausedState(CurrentGameState);
	const bool bNowPaused = IsPausedState(NewState);
	if (bNowPaused && !bWasPaused)
	{
		StateBeforePause = CurrentGameState;
	}

	CurrentGameState = NewState;

	if (bNowPaused != bWasPaused)
	{
		UGameplayStatics::SetGamePaused(this, bNowPaused);
	}

	if (const APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		if (AKaveriHUD* HUD = Cast<AKaveriHUD>(PC->GetHUD()))
		{
			HUD->ShowSkillTree(NewState == EGameState::SkillTree);
		}
	}
}

bool AKaveriGameMode::IsPausedState(EGameState State)
{
	return State == EGameState::Paused || State == EGameState::SkillTree;
}

bool AKaveriGameMode::CanPause() const
{
	// Maps without a level loader or menu stay in Menu while she is playable
	return CurrentGameState == EGameState::Playing || CurrentGameState == EGameState::Hub || CurrentGameState == EGameState::Menu;
}

void AKaveriGameMode::TogglePause()
{
	if (IsPausedState(CurrentGameState))
	{
		SetGameState(StateBeforePause);
	}
	else if (CanPause())
	{
		SetGameState(EGameState::Paused);
	}
}

void AKaveriGameMode::ToggleSkillTree()
{
	if (CurrentGameState == EGameState::SkillTree)
	{
		SetGameState(StateBeforePause);
	}
	else if (CanPause())
	{
		SetGameState(EGameState::SkillTree);
	}
}

void AKaveriGameMode::HandlePlayerDeath()
{
	GameOverTime = GetWorld()->GetTimeSeconds();
	SetGameState(EGameState::GameOver);
}

bool AKaveriGameMode::CanRetry() const
{
	return CurrentGameState == EGameState::GameOver && !bRetryRequested && GetWorld()->GetTimeSeconds() - GameOverTime >= RetryDelay;
}

void AKaveriGameMode::RetryLevel()
{
	if (!CanRetry())
		return;

	bRetryRequested = true;

	// Reloading makes a new game mode, so progress travels in the map options
	const FString Options = FString::Printf(TEXT("Retry=1?Level=%d?MaxLevel=%d?Raindrops=%d"), CurrentLevelIndex, MaxLevelUnlocked, Raindrops);
	UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)), true, Options);
}

void AKaveriGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);

	bIsRetry = UGameplayStatics::GetIntOption(Options, TEXT("Retry"), 0) != 0;
	if (bIsRetry)
	{
		CurrentLevelIndex = UGameplayStatics::GetIntOption(Options, TEXT("Level"), CurrentLevelIndex);
		MaxLevelUnlocked = UGameplayStatics::GetIntOption(Options, TEXT("MaxLevel"), MaxLevelUnlocked);
		Raindrops = UGameplayStatics::GetIntOption(Options, TEXT("Raindrops"), Raindrops);
	}
}

void AKaveriGameMode::StartRetriedLevel()
{
	SetGameState(EGameState::Playing);

	// Maps with a level loader build their level again; hand-made maps are already in place
	if (ALevelLoader* Loader = Cast<ALevelLoader>(UGameplayStatics::GetActorOfClass(GetWorld(), ALevelLoader::StaticClass())))
	{
		Loader->LoadLevel(CurrentLevelIndex);
	}
}
