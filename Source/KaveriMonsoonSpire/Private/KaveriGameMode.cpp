#include "KaveriGameMode.h"
#include "KaveriCharacter.h"
#include "KaveriHUD.h"
#include "KaveriSaveGame.h"
#include "LevelLoader.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"

static const TCHAR* SaveSlotName = TEXT("KaveriSave");
static const int32 SaveUserIndex = 0;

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

void AKaveriGameMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// Covers quitting and changing maps, so raindrops picked up since the last save are kept
	SaveProgress();

	Super::EndPlay(EndPlayReason);
}

void AKaveriGameMode::LoadProgress()
{
	SaveData = Cast<UKaveriSaveGame>(UGameplayStatics::LoadGameFromSlot(SaveSlotName, SaveUserIndex));
	if (!SaveData)
	{
		// First time playing
		SaveData = Cast<UKaveriSaveGame>(UGameplayStatics::CreateSaveGameObject(UKaveriSaveGame::StaticClass()));
	}

	if (SaveData)
	{
		Raindrops = SaveData->Raindrops;
		MaxLevelUnlocked = SaveData->MaxLevelUnlocked;
	}
}

bool AKaveriGameMode::SaveProgress()
{
	if (!SaveData)
		return false;

	SaveData->Raindrops = Raindrops;
	SaveData->MaxLevelUnlocked = MaxLevelUnlocked;

	if (!UGameplayStatics::SaveGameToSlot(SaveData, SaveSlotName, SaveUserIndex))
	{
		UE_LOG(LogTemp, Warning, TEXT("Could not write save slot %s"), SaveSlotName);
		return false;
	}
	return true;
}

bool AKaveriGameMode::IsSkillOwned(const FString& SkillId) const
{
	return SaveData && SaveData->IsSkillOwned(SkillId);
}

bool AKaveriGameMode::PurchaseSkill(const FString& SkillId, int32 Cost)
{
	if (!SaveData || IsSkillOwned(SkillId) || !CanAfford(Cost))
		return false;

	SpendRaindrops(Cost);
	SaveData->SetSkillOwned(SkillId, true);

	if (!SaveProgress())
	{
		// Never charge for a skill that wasn't recorded
		AddRaindrops(Cost);
		SaveData->SetSkillOwned(SkillId, false);
		return false;
	}
	return true;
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
		SaveProgress();
	}
}

void AKaveriGameMode::SetGameState(EGameState NewState)
{
	// A boss beaten by a shot already in the air doesn't undo her death
	if (CurrentGameState == EGameState::GameOver && NewState == EGameState::LevelEnd)
		return;

	CurrentGameState = NewState;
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

	// Before anything in the map starts, because Kaveri reads her skills in BeginPlay
	LoadProgress();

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
