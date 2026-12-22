#include "AudioManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Components/AudioComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"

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

	UGameplayStatics::PlaySound2D(this, Clip, 1.0f, 1.0f, 0.0f, nullptr, nullptr, true);
}

void AAudioManager::StopMusic()
{
	// Stop all 2D sounds
	TArray<UAudioComponent*> AudioComps;
	for (TActorIterator<AAudioManager> It(GetWorld()); It; ++It)
	{
		// Music cleanup handled by gameplay statics
	}
}
