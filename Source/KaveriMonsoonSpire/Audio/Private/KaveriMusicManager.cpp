#include "KaveriMusicManager.h"
#include "KaveriBoss.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "AudioThread.h"
#include "Components/AudioComponent.h"
#include "EngineUtils.h"
#include "EnemyBase.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogKaveriMusic, Log, All);

namespace
{
	// One for each group of ten levels. Each has a second part, _Fight, with the drums
	const TCHAR* const LevelTracks[] = { TEXT("DryLands"), TEXT("WaterCountry"), TEXT("Hills"), TEXT("FestivalTown"), TEXT("Eclipse") };
	const TCHAR* const OtherTracks[] = { TEXT("Title"), TEXT("Story"), TEXT("Boss"), TEXT("LastBoss"), TEXT("LevelClear"), TEXT("GameOver"), TEXT("Victory") };
	const FName LevelClear(TEXT("LevelClear")); // plays once, over the piece of the level

	constexpr int32 LevelsPerGroup = 10;
	constexpr int32 LastGateLevel = 44; // Mayasura on level 45, and after it Vritra
	constexpr float Silent = 0.0001f;   // a sound at 0 can be dropped, and would no longer be in step

	FName FightPart(FName Track)
	{
		return FName(Track.ToString() + TEXT("_Fight"));
	}

	bool HasFightPart(FName Track)
	{
		for (const TCHAR* Name : LevelTracks)
		{
			if (Track == Name)
				return true;
		}
		return false;
	}
}

AKaveriMusicManager::AKaveriMusicManager()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

FName AKaveriMusicManager::GetLevelTrack(int32 LevelIndex)
{
	return LevelTracks[FMath::Clamp(LevelIndex / LevelsPerGroup, 0, UE_ARRAY_COUNT(LevelTracks) - 1)];
}

FName AKaveriMusicManager::GetBossTrack(int32 LevelIndex)
{
	return LevelIndex >= LastGateLevel ? TEXT("LastBoss") : TEXT("Boss");
}

TArray<FName> AKaveriMusicManager::GetNames()
{
	TArray<FName> Names;
	for (const TCHAR* Name : LevelTracks)
	{
		Names.Add(Name);
		Names.Add(FightPart(Name));
	}
	for (const TCHAR* Name : OtherTracks)
	{
		Names.Add(Name);
	}
	return Names;
}

FString AKaveriMusicManager::GetPath(FName Name)
{
	return FString::Printf(TEXT("/Game/Sound/Music/%s.%s"), *Name.ToString(), *Name.ToString());
}

void AKaveriMusicManager::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const AKaveriGameMode* GM = GetWorld()->GetAuthGameMode<AKaveriGameMode>();
	if (!GM)
		return;

	const FName Wanted = GetWantedTrack();
	if (!Wanted.IsNone() && Wanted != Track)
	{
		ChangeTrack(Wanted);
	}

	const bool bWon = GM->CurrentGameState == EGameState::LevelEnd;
	if (bWon && !bLevelWasWon)
	{
		PlayJingle();
	}
	bLevelWasWon = bWon;

	if (!GetWorld()->IsPaused())
	{
		JingleTimeLeft -= DeltaSeconds;
		FightTimeLeft -= DeltaSeconds;
		LookAgain -= DeltaSeconds;
		if (LookAgain <= 0.0f)
		{
			LookAgain = 0.2f;
			if (GM->CurrentGameState == EGameState::Playing && IsEnemyNear())
			{
				FightTimeLeft = CalmDownTime;
			}
		}
		if (bWon)
		{
			FightTimeLeft = 0.0f;
		}
	}
	UpdateVolumes(DeltaSeconds);
}

FName AKaveriMusicManager::GetWantedTrack() const
{
	const AKaveriGameMode* GM = GetWorld()->GetAuthGameMode<AKaveriGameMode>();
	switch (GM->CurrentGameState)
	{
	case EGameState::Title:
	case EGameState::Hub:
		return TEXT("Title");
	case EGameState::Story:
		return TEXT("Story");
	case EGameState::GameOver:
		return TEXT("GameOver");
	case EGameState::Victory:
		return TEXT("Victory");
	case EGameState::Playing:
		if (GM->Place == EClimbPlace::Sanctum)
			return TEXT("Title"); // the piece for rain, as calm as in the courtyard

		for (TActorIterator<AKaveriBoss> It(GetWorld()); It; ++It)
		{
			if (It->IsFightActive())
				return GetBossTrack(GM->CurrentLevelIndex);
		}
		return GetLevelTrack(GM->CurrentLevelIndex);
	case EGameState::LevelEnd:
		return GetLevelTrack(GM->CurrentLevelIndex);
	default:
		return NAME_None; // paused, or about to start: what is playing goes on
	}
}

bool AKaveriMusicManager::IsEnemyNear() const
{
	const APawn* Kaveri = UGameplayStatics::GetPlayerPawn(this, 0);
	if (!Kaveri)
		return false;

	const auto IsNear = [this, Here = Kaveri->GetActorLocation()](const AActor* Enemy)
	{
		const FVector Away = Enemy->GetActorLocation() - Here;
		return FMath::Abs(Away.X) < FightRange && FMath::Abs(Away.Z) < FightRange;
	};
	for (TActorIterator<AEnemyBase> It(GetWorld()); It; ++It)
	{
		if (!It->bIsDead && IsNear(*It))
			return true;
	}
	for (TActorIterator<AKaveriEnemy> It(GetWorld()); It; ++It)
	{
		if (!It->IsDead() && IsNear(*It))
			return true;
	}
	return false;
}

void AKaveriMusicManager::ChangeTrack(FName NewTrack)
{
	UE_LOG(LogKaveriMusic, Verbose, TEXT("Music %s at %.3f"), *NewTrack.ToString(), GetWorld()->GetRealTimeSeconds());
	Track = NewTrack;

	FMusicDeck Deck;
	Deck.Track = NewTrack;
	{
		// Holds the audio thread, so that it sees both parts at once. Otherwise the drums can come in 0.02 seconds late
		FAudioThreadSuspendContext BothAtOnce;
		Deck.Calm = StartPart(NewTrack);
		if (HasFightPart(NewTrack))
		{
			Deck.Fight = StartPart(FightPart(NewTrack));
		}
	}
	if (Decks.IsEmpty())
	{
		Deck.Volume = 1.0f; // nothing to fade over from
	}
	Decks.Add(Deck);
}

UAudioComponent* AKaveriMusicManager::StartPart(FName Name)
{
	USoundBase* Sound = Cast<USoundBase>(FSoftObjectPath(GetPath(Name)).TryLoad());
	if (!Sound)
	{
		UE_LOG(LogKaveriMusic, Warning, TEXT("The music %s is missing. Run Art/Sound/import_to_unreal.py in the editor."), *Name.ToString());
		return nullptr;
	}

	// Null without sound hardware
	UAudioComponent* Part = UGameplayStatics::CreateSound2D(this, Sound, 1.0f, 1.0f, 0.0f, nullptr, false, false);
	if (Part)
	{
		Part->bIsUISound = true; // goes on while the game is paused
		Part->SetVolumeMultiplier(Silent);
		Part->Play();
	}
	return Part;
}

void AKaveriMusicManager::PlayJingle()
{
	UE_LOG(LogKaveriMusic, Verbose, TEXT("Jingle at %.3f"), GetWorld()->GetRealTimeSeconds());
	if (USoundBase* Sound = Cast<USoundBase>(FSoftObjectPath(GetPath(LevelClear)).TryLoad()))
	{
		UGameplayStatics::PlaySound2D(this, Sound, MusicVolume * 1.3f, 1.0f, 0.0f, nullptr, this, true);
		JingleTimeLeft = Sound->GetDuration();
	}
}

void AKaveriMusicManager::UpdateVolumes(float DeltaSeconds)
{
	const auto Toward = [DeltaSeconds](float From, float To, float Seconds) { return FMath::FInterpConstantTo(From, To, DeltaSeconds, 1.0f / Seconds); };
	const float Paused = GetWorld()->IsPaused() && Track != TEXT("Title") && Track != TEXT("Story") ? PausedVolume : 1.0f;

	for (int32 i = Decks.Num() - 1; i >= 0; --i)
	{
		FMusicDeck& Deck = Decks[i];
		const bool bPlaying = i == Decks.Num() - 1;
		const float Wanted = !bPlaying || JingleTimeLeft > 0.0f ? 0.0f : Paused;
		Deck.Volume = Toward(Deck.Volume, Wanted, JingleTimeLeft > 0.0f ? 0.4f : FadeTime);
		Deck.FightVolume = Toward(Deck.FightVolume, IsFighting() ? 1.0f : 0.0f, IsFighting() ? 0.8f : 2.5f);

		if (!bPlaying && Deck.Volume <= 0.0f)
		{
			for (UAudioComponent* Part : { Deck.Calm, Deck.Fight })
			{
				if (Part)
				{
					Part->Stop();
					Part->DestroyComponent();
				}
			}
			Decks.RemoveAt(i);
			continue;
		}

		if (Deck.Calm)
		{
			Deck.Calm->SetVolumeMultiplier(FMath::Max(Silent, MusicVolume * Deck.Volume));
		}
		if (Deck.Fight)
		{
			Deck.Fight->SetVolumeMultiplier(FMath::Max(Silent, MusicVolume * Deck.Volume * Deck.FightVolume));
		}
	}
}
