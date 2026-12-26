#include "LevelLoader.h"
#include "KaveriGameMode.h"
#include "AudioManager.h"
#include "KaveriCharacter.h"
#include "LevelGenerator.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"

ALevelLoader::ALevelLoader()
{
	PrimaryActorTick.bCanEverTick = false;
}

void ALevelLoader::LoadLevel(int32 Index)
{
	Load(EClimbPlace::Level, Index);
}

void ALevelLoader::LoadHub()
{
	Load(EClimbPlace::Courtyard, 0);
}

void ALevelLoader::LoadSanctum()
{
	if (const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		Load(EClimbPlace::Sanctum, GM->CurrentLevelIndex);
	}
}

void ALevelLoader::Load(EClimbPlace Place, int32 Index)
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		ALevelGenerator* Generator = Cast<ALevelGenerator>(UGameplayStatics::GetActorOfClass(GetWorld(), ALevelGenerator::StaticClass()));
		if (!Generator)
		{
			UE_LOG(LogTemp, Warning, TEXT("Can't load level %d: there is no level generator in this map."), Index + 1);
			return;
		}

		Index = FMath::Clamp(Index, 0, GM->TotalLevels - 1);
		GM->CurrentLevelIndex = Index;
		GM->EnterPlace(Place);
		Generator->LevelIndex = Index;
		Generator->Place = Place;

		if (Generator->IsBossLevel())
		{
			AAudioManager::Play(this, &AAudioManager::PlayBossAlert);
		}

		// Move her first: every level's exit is in the same place, and she may still be standing in it
		AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0));
		if (Player)
		{
			Player->StartLevelAt(Generator->GetPlayerStartPosition());
		}

		Generator->GenerateLevel();

		// Levels differ in length, so this is known only now
		if (Player)
		{
			Player->SetCameraBounds(Generator->GetLeftEdge(), Generator->GetRightEdge(), 0.5f * Generator->TileSize);
		}

		GM->SetGameState(Place == EClimbPlace::Courtyard ? EGameState::Hub : EGameState::Playing);
	}
}

void ALevelLoader::NextLevel()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		if (GM->CurrentLevelIndex + 1 >= GM->TotalLevels)
		{
			GM->SetGameState(EGameState::Victory);
			return;
		}

		LoadLevel(GM->CurrentLevelIndex + 1);
	}
}

void ALevelLoader::RestartLevel()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		LoadLevel(GM->CurrentLevelIndex);
	}
}
