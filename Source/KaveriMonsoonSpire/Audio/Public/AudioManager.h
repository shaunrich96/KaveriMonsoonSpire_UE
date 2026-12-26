#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AudioManager.generated.h"

class USoundBase;

USTRUCT()
struct FSoundTakes
{
	GENERATED_BODY()

	UPROPERTY()
	TArray<USoundBase*> Takes;
};

// Plays the sound effects in /Game/Sound/Effects by name. The game mode places one in every map.
// To add a sound: make it in Art/Sound/source/effects.py and add its name to the list in AudioManager.cpp
UCLASS()
class KAVERIMONSOONSPIRE_API AAudioManager : public AActor
{
	GENERATED_BODY()

public:
	AAudioManager();

	// How loud all effects are together
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio", meta = (ClampMin = "0"))
	float SoundVolume = 1.0f;

	// Heard the same wherever it happens. Volume 1 is as loud as it was made
	static void Play(const UObject* WorldContext, FName Name, float Volume = 1.0f);

	// Gets quieter with the distance from Kaveri and is silent beyond Reach, which is 1200 for what happens on the screen
	static void PlayAt(const UObject* WorldContext, FName Name, const FVector& Location, float Volume = 1.0f, float Reach = 1200.0f);

	// How often a sound was played since the map was loaded. Also counts without sound hardware
	int32 GetPlayCount(FName Name) const { return PlayCounts.FindRef(Name); }

	// Every sound the game knows, and the files of one of them: several that take turns, or one
	static TArray<FName> GetNames();
	static TArray<FString> GetPaths(FName Name);

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(Transient)
	TMap<FName, FSoundTakes> Sounds;

	struct FLastPlay
	{
		double Time = -1.0;
		float Volume = 0.0f;
		int32 Take = INDEX_NONE;
	};
	TMap<FName, FLastPlay> LastPlays;
	TMap<FName, int32> PlayCounts;

	void PlayNow(FName Name, float Volume);
};
