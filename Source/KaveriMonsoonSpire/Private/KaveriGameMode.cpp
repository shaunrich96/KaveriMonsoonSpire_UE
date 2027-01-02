#include "KaveriGameMode.h"
#include "AudioManager.h"
#include "KaveriCharacter.h"
#include "KaveriHUD.h"
#include "KaveriMusicManager.h"
#include "KaveriSaveGame.h"
#include "LevelGenerator.h"
#include "LevelLoader.h"
#include "LevelRegions.h"
#include "Components/LightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "TimerManager.h"

FString AKaveriGameMode::SaveSlotName = TEXT("KaveriSave");
bool AKaveriGameMode::bSkipTitle = false;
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

	// A map can have its own, with other volumes
	for (UClass* Class : { AAudioManager::StaticClass(), AKaveriMusicManager::StaticClass() })
	{
		if (!UGameplayStatics::GetActorOfClass(this, Class))
		{
			GetWorld()->SpawnActor(Class);
		}
	}

	for (int32 First = 0; First < TotalLevels; First += LevelsPerSanctum)
	{
		const int32 Last = FMath::Min(First + LevelsPerSanctum, TotalLevels - 1) - 1;
		SanctumLevels.Add(FMath::RandRange(First, FMath::Max(First, Last)));
	}

	const bool bBlank = IsBlankMap();
	if (bBlank)
	{
		FurnishBlankMap();
	}

	if (bIsRetry || bBlank)
	{
		// Next tick, once everything else in the map has started
		// Read here and not where the variable is made: a packaged game makes those before it has its command line, and stops with an error
		const bool bStartsAtOnce = bIsRetry || bSkipTitle || FParse::Param(FCommandLine::Get(), TEXT("SkipTitle"));
		GetWorldTimerManager().SetTimerForNextTick(this, bWakesInCourtyard ? &AKaveriGameMode::OpenCourtyard : bStartsAtOnce ? &AKaveriGameMode::StartLevel : &AKaveriGameMode::OpenTitle);
	}
}

bool AKaveriGameMode::IsBlankMap() const
{
	// Play In Editor adds a prefix to the name
	return UWorld::RemovePIEPrefix(GetWorld()->GetOutermost()->GetName()) == TEXT("/Engine/Maps/Entry");
}

void AKaveriGameMode::FurnishBlankMap()
{
	GetWorld()->SpawnActor<ALevelGenerator>();
	GetWorld()->SpawnActor<ALevelLoader>();

	// Kaveri's sprites light themselves, but the plain blocks would be black. The camera looks along -Y, and so does this
	if (ADirectionalLight* Light = GetWorld()->SpawnActor<ADirectionalLight>(FVector::ZeroVector, FRotator(-12.0f, -75.0f, 0.0f)))
	{
		Light->SetMobility(EComponentMobility::Movable);
		Light->GetLightComponent()->SetIntensity(3.5f); // keeps the blocks darker than Kaveri
		Light->GetLightComponent()->SetCastShadows(false);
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
	LoadedSlotName = SaveSlotName;
	SaveData = Cast<UKaveriSaveGame>(UGameplayStatics::LoadGameFromSlot(LoadedSlotName, SaveUserIndex));
	if (!SaveData)
	{
		// First time playing
		SaveData = Cast<UKaveriSaveGame>(UGameplayStatics::CreateSaveGameObject(UKaveriSaveGame::StaticClass()));
	}

	if (SaveData)
	{
		Raindrops = SaveData->Raindrops;
		MaxLevelUnlocked = SaveData->MaxLevelUnlocked;
		if (SaveData->Lives > 0)
		{
			Lives = FMath::Min(SaveData->Lives, StartingLives);
			CheckpointLevel = FMath::Clamp(SaveData->CheckpointLevel, 0, TotalLevels - 1);
		}
		else
		{
			ForgetClimb();
		}
		CurrentLevelIndex = CheckpointLevel;
	}
}

void AKaveriGameMode::ForgetClimb()
{
	Lives = StartingLives;
	CheckpointLevel = 0;
}

void AKaveriGameMode::ReachCheckpointOf(int32 LevelIndex)
{
	const int32 Reached = FMath::Min(LevelIndex, TotalLevels - 1) / LevelsPerCheckpoint * LevelsPerCheckpoint;
	if (Reached > CheckpointLevel)
	{
		CheckpointLevel = Reached;
		bTellOfCheckpoint = true;
		SaveProgress();
	}
}

bool AKaveriGameMode::SaveProgress()
{
	if (!SaveData)
		return false;

	SaveData->Raindrops = Raindrops;
	SaveData->MaxLevelUnlocked = MaxLevelUnlocked;
	SaveData->CheckpointLevel = CheckpointLevel;
	SaveData->Lives = Lives; // none after the last death, so the next game is a new climb

	if (!UGameplayStatics::SaveGameToSlot(SaveData, LoadedSlotName, SaveUserIndex))
	{
		UE_LOG(LogTemp, Warning, TEXT("Could not write save slot %s"), *LoadedSlotName);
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
	// The index counts from 0 and the unlocked level from 1, so the next level is two up
	MaxLevelUnlocked = FMath::Max(MaxLevelUnlocked, FMath::Min(CurrentLevelIndex + 2, TotalLevels));
	SaveProgress();
}

void AKaveriGameMode::SetGameState(EGameState NewState)
{
	// A boss beaten by a shot already in the air doesn't undo her death
	if (CurrentGameState == EGameState::GameOver && NewState == EGameState::LevelEnd)
		return;

	// Winning the last level wins the game
	if (NewState == EGameState::LevelEnd && CurrentLevelIndex >= TotalLevels - 1)
	{
		NewState = EGameState::Victory;
		if (SaveData)
		{
			SaveData->bReachedTheTop = true; // written with the rest when the map closes
		}
		ForgetClimb();
	}

	if (NewState != CurrentGameState && (NewState == EGameState::LevelEnd || NewState == EGameState::Victory))
	{
		WinTime = GetWorld()->GetTimeSeconds();
	}

	if (NewState == EGameState::LevelEnd)
	{
		// The level is won, so she has got to the next one even if the player quits here
		ReachCheckpointOf(CurrentLevelIndex + 1);
	}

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
			HUD->ShowTitle(NewState);
		}
	}
}

bool AKaveriGameMode::IsPausedState(EGameState State)
{
	return State == EGameState::Paused || State == EGameState::SkillTree || IsTitleState(State);
}

bool AKaveriGameMode::IsTitleState(EGameState State)
{
	return State == EGameState::Title || State == EGameState::Story;
}

void AKaveriGameMode::OpenTitle()
{
	SetGameState(EGameState::Title);
}

void AKaveriGameMode::BeginClimb()
{
	if (CurrentGameState != EGameState::Title)
		return;

	if (SaveData && !SaveData->bStorySeen)
	{
		bClimbAfterStory = true;
		SetGameState(EGameState::Story);
		return;
	}
	OpenCourtyard();
}

void AKaveriGameMode::ReplayStory()
{
	if (CurrentGameState == EGameState::Title)
	{
		bClimbAfterStory = false;
		SetGameState(EGameState::Story);
	}
}

void AKaveriGameMode::EndStory()
{
	if (CurrentGameState != EGameState::Story)
		return;

	if (SaveData && !SaveData->bStorySeen)
	{
		SaveData->bStorySeen = true;
		SaveProgress();
	}

	if (bClimbAfterStory)
	{
		OpenCourtyard();
	}
	else
	{
		OpenTitle();
	}
}

bool AKaveriGameMode::CanPause() const
{
	// Maps without a level loader or menu stay in Menu while she is playable
	return CurrentGameState == EGameState::Playing || CurrentGameState == EGameState::Hub || CurrentGameState == EGameState::Menu;
}

void AKaveriGameMode::TogglePause()
{
	if (IsTitleState(CurrentGameState))
		return;

	if (IsPausedState(CurrentGameState))
	{
		SetGameState(StateBeforePause);
	}
	else if (CanPause())
	{
		SetGameState(EGameState::Paused);
	}
	else
	{
		return;
	}
	AAudioManager::Play(this, TEXT("Pause"));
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
	else if (CurrentGameState == EGameState::GameOver)
	{
		RestInCourtyard(); // the place to look at her skills after a defeat
	}
	else
	{
		return;
	}
	AAudioManager::Play(this, TEXT("Pause"));
}

void AKaveriGameMode::CompleteLevel()
{
	if (bIsBossAlive || HasWon() || CurrentGameState == EGameState::GameOver)
		return;

	AAudioManager::Play(this, TEXT("DoorOpen"));
	UnlockNextLevel();
	SetGameState(EGameState::LevelEnd);
}

bool AKaveriGameMode::HasWon() const
{
	return CurrentGameState == EGameState::LevelEnd || CurrentGameState == EGameState::Victory;
}

bool AKaveriGameMode::CanContinue() const
{
	return HasWon() && !bReloadRequested && GetWorld()->GetTimeSeconds() - WinTime >= ContinueDelay;
}

void AKaveriGameMode::ContinueAfterWin()
{
	if (!CanContinue())
		return;

	if (CurrentGameState == EGameState::Victory)
	{
		ReloadMap(0, true);
		return;
	}

	if (ALevelLoader* Loader = GetLoader())
	{
		if (bSanctumFound)
		{
			Loader->LoadSanctum();
		}
		else
		{
			Loader->NextLevel();
		}
	}
	else
	{
		UE_LOG(LogTemp, Warning, TEXT("Can't go to the next level: there is no level loader in this map."));
	}
}

void AKaveriGameMode::HandlePlayerDeath()
{
	if (CurrentGameState == EGameState::GameOver)
		return;

	GameOverTime = GetWorld()->GetTimeSeconds();
	SetGameState(EGameState::GameOver);

	// Every death costs a life and the raindrops she hasn't spent, and the last life ends the climb. Skills are kept
	Raindrops = 0;
	Lives = FMath::Max(0, Lives - 1);
	if (Lives == 0)
	{
		CheckpointLevel = 0;
	}
	SaveProgress(); // now, so quitting doesn't undo it
}

bool AKaveriGameMode::CanRetry() const
{
	return CurrentGameState == EGameState::GameOver && !bReloadRequested && GetWorld()->GetTimeSeconds() - GameOverTime >= RetryDelay;
}

void AKaveriGameMode::RetryLevel()
{
	if (!CanRetry())
		return;

	ReloadMap(CheckpointLevel);
}

void AKaveriGameMode::RestInCourtyard()
{
	if (CanRetry())
	{
		ReloadMap(0, true);
	}
}

void AKaveriGameMode::EnterPlace(EClimbPlace NewPlace)
{
	Place = NewPlace;
	bSanctumFound = false;

	AKaveriHUD* HUD = nullptr;
	if (const APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		HUD = Cast<AKaveriHUD>(PC->GetHUD());
	}
	if (Place == EClimbPlace::Level)
	{
		ReachCheckpointOf(CurrentLevelIndex);
		if (bTellOfCheckpoint && HUD)
		{
			HUD->ShowMessage(TEXT("Checkpoint reached"), 6.0f);
		}
		bTellOfCheckpoint = false;
	}
	else if (Place == EClimbPlace::Courtyard && CheckpointLevel > 0 && HUD)
	{
		HUD->ShowMessage(FString::Printf(TEXT("The door leads to level %d"), CheckpointLevel + 1), 8.0f);
	}
}

bool AKaveriGameMode::HidesSanctum(int32 LevelIndex) const
{
	return SanctumLevels.Contains(LevelIndex);
}

bool AKaveriGameMode::HasOpenedGate(int32 Gate) const
{
	// The last gate has no level behind it that could be unlocked
	const int32 GateLevel = LevelRegions::GetGateLevel(Gate);
	return GateLevel < TotalLevels ? MaxLevelUnlocked > GateLevel : SaveData && SaveData->bReachedTheTop;
}

void AKaveriGameMode::ReachExit()
{
	if (Place == EClimbPlace::Level)
	{
		CompleteLevel();
		return;
	}
	AAudioManager::Play(this, TEXT("DoorOpen"));
	// Next tick, because the place can't be taken down while its door is being touched
	GetWorldTimerManager().SetTimerForNextTick(this, &AKaveriGameMode::LeaveQuietPlace);
}

void AKaveriGameMode::LeaveQuietPlace()
{
	ALevelLoader* Loader = GetLoader();
	if (!Loader)
		return;

	if (Place == EClimbPlace::Courtyard)
	{
		Loader->LoadLevel(CheckpointLevel);
	}
	else if (Place == EClimbPlace::Sanctum)
	{
		Loader->NextLevel();
	}
}

ALevelLoader* AKaveriGameMode::GetLoader() const
{
	return Cast<ALevelLoader>(UGameplayStatics::GetActorOfClass(GetWorld(), ALevelLoader::StaticClass()));
}

void AKaveriGameMode::ReloadMap(int32 LevelIndex, bool bCourtyard)
{
	bReloadRequested = true;

	// Reloading makes a new game mode, so progress travels in the map options
	const FString Options = FString::Printf(TEXT("Retry=1?Level=%d?MaxLevel=%d?Raindrops=%d?Courtyard=%d?Lives=%d?Checkpoint=%d"),
		LevelIndex, MaxLevelUnlocked, Raindrops, bCourtyard ? 1 : 0, Lives > 0 ? Lives : StartingLives, CheckpointLevel);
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
		bWakesInCourtyard = UGameplayStatics::GetIntOption(Options, TEXT("Courtyard"), 0) != 0;
		CurrentLevelIndex = UGameplayStatics::GetIntOption(Options, TEXT("Level"), CurrentLevelIndex);
		MaxLevelUnlocked = UGameplayStatics::GetIntOption(Options, TEXT("MaxLevel"), MaxLevelUnlocked);
		Raindrops = UGameplayStatics::GetIntOption(Options, TEXT("Raindrops"), Raindrops);
		Lives = UGameplayStatics::GetIntOption(Options, TEXT("Lives"), Lives);
		CheckpointLevel = UGameplayStatics::GetIntOption(Options, TEXT("Checkpoint"), CheckpointLevel);
	}
}

void AKaveriGameMode::OpenCourtyard()
{
	ALevelLoader* Loader = GetLoader();
	if (!Loader)
	{
		StartLevel(); // a hand-made map has no courtyard
		return;
	}
	SetGameState(EGameState::Hub);
	Loader->LoadHub();
}

void AKaveriGameMode::StartLevel()
{
	SetGameState(EGameState::Playing);

	// Maps with a level loader build their level again; hand-made maps are already in place
	if (ALevelLoader* Loader = GetLoader())
	{
		Loader->LoadLevel(CurrentLevelIndex);
	}
}
