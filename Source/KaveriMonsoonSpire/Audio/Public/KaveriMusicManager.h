#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "KaveriMusicManager.generated.h"

class UAudioComponent;
class USoundBase;

// A piece that is playing, or fading out after another one took over
USTRUCT()
struct FMusicDeck
{
	GENERATED_BODY()

	FName Track;

	UPROPERTY()
	UAudioComponent* Calm = nullptr;

	// The drums for a fight, in step with the calm part. Null for pieces that have none
	UPROPERTY()
	UAudioComponent* Fight = nullptr;

	float Volume = 0.0f;
	float FightVolume = 0.0f;
};

// Plays the music in /Game/Sound/Music. It follows the game by itself: the title, the story, each group of ten levels,
// the bosses and the end screens have a piece of their own. The game mode places one in every map
UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriMusicManager : public AActor
{
	GENERATED_BODY()

public:
	AKaveriMusicManager();

	// How loud the music is beside the effects
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music", meta = (ClampMin = "0"))
	float MusicVolume = 0.6f;

	// Of that, while the game is paused
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music", meta = (ClampMin = "0", ClampMax = "1"))
	float PausedVolume = 0.45f;

	// Seconds for one piece to give way to the next
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music", meta = (ClampMin = "0.01"))
	float FadeTime = 1.5f;

	// The drums come in when an enemy is this close, and leave some seconds after the last one is gone
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	float FightRange = 750.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	float CalmDownTime = 3.0f;

	// The piece that is playing, such as "Title" or "DryLands". Also known without sound hardware
	FName GetTrack() const { return Track; }
	bool IsFighting() const { return FightTimeLeft > 0.0f; }

	// The piece for a level, counted from 0, before its boss is in sight
	static FName GetLevelTrack(int32 LevelIndex);
	static FName GetBossTrack(int32 LevelIndex);

	// Every piece, with "_Fight" for the drums
	static TArray<FName> GetNames();
	static FString GetPath(FName Name);

	virtual void Tick(float DeltaSeconds) override;

private:
	FName Track;
	float FightTimeLeft = 0.0f;
	float LookAgain = 0.0f;
	float JingleTimeLeft = 0.0f;
	bool bLevelWasWon = false;

	UPROPERTY(Transient)
	TArray<FMusicDeck> Decks; // the last one is the piece that is playing

	FName GetWantedTrack() const;
	bool IsEnemyNear() const;
	void ChangeTrack(FName NewTrack);
	void PlayJingle();
	UAudioComponent* StartPart(FName Name);
	void UpdateVolumes(float DeltaSeconds);
};
