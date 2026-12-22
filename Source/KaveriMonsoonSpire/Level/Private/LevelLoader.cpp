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
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->CurrentLevelIndex = Index;
		bool bIsBoss = (Index + 1) % 3 == 0 || Index == GM->TotalLevels - 1;

		if (bIsBoss)
		{
			if (AAudioManager* AM = Cast<AAudioManager>(UGameplayStatics::GetActorOfClass(GetWorld(), AAudioManager::StaticClass())))
			{
				AM->PlayBossAlert();
			}
		}

		if (ALevelGenerator* Generator = Cast<ALevelGenerator>(UGameplayStatics::GetActorOfClass(GetWorld(), ALevelGenerator::StaticClass())))
		{
			Generator->LevelIndex = Index;
			Generator->GenerateLevel();

			if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
			{
				Player->SetActorLocation(Generator->GetPlayerStartPosition());
			}

			GM->SetGameState(EGameState::Playing);
		}
	}
}

void ALevelLoader::LoadHub()
{
	UGameplayStatics::OpenLevel(this, FName(*HubSceneName));
}

void ALevelLoader::NextLevel()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->CurrentLevelIndex++;
		LoadLevel(GM->CurrentLevelIndex);
	}
}

void ALevelLoader::RestartLevel()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		LoadLevel(GM->CurrentLevelIndex);
	}
}
