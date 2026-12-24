#include "AudioManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"

AAudioManager::AAudioManager()
{
	PrimaryActorTick.bCanEverTick = false;
}

void AAudioManager::PlaySfx(USoundBase* Clip, float Volume, float Pitch)
{
	if (!Clip || !GetWorld())
		return;

	UGameplayStatics::PlaySoundAtLocation(this, Clip, GetActorLocation(), Volume, Pitch);
}

void AAudioManager::PlayMusic(USoundBase* Clip)
{
	if (!Clip || !GetWorld())
		return;

	// One piece at a time
	StopMusic();
	Music = UGameplayStatics::SpawnSound2D(this, Clip);
}

void AAudioManager::StopMusic()
{
	if (Music)
	{
		Music->Stop();
		Music = nullptr;
	}
}

void AAudioManager::Play(const UObject* WorldContext, void (AAudioManager::*Sound)())
{
	if (AAudioManager* Manager = Cast<AAudioManager>(UGameplayStatics::GetActorOfClass(WorldContext, AAudioManager::StaticClass())))
	{
		(Manager->*Sound)();
	}
}
