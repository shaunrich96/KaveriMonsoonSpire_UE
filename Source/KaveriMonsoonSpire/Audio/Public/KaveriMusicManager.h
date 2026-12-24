#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "KaveriMusicManager.generated.h"

class USoundWave;
class USoundBase;
class UAudioComponent;
class USoundMix;

UENUM(BlueprintType)
enum class EMusicState : uint8
{
	Menu,
	Hub,
	Level_Temple,
	Level_Bazaar,
	Level_Jungle,
	Level_Aqueduct,
	Level_Grove,
	Level_Library,
	Level_Mine,
	Level_Palace,
	Level_Spire,
	Level_Core,
	Boss_Phase1,
	Boss_Phase2,
	Boss_Phase3,
	Boss_Enraged,
	Boss_Victory,
	GameOver,
	Victory,
	Credits
};

UENUM(BlueprintType)
enum class EInstrumentType : uint8
{
	ElectricSitar,
	Tabla,
	Mridangam,
	Veena,
	Flute,
	Sitar,
	Tanpura,
	Ghatam,
	Kanjira,
	Morsing,
	SynthBass,
	SynthLead,
	ChipTuneArp,
	ChipTuneBass,
	ChipTuneLead,
	ChipTuneNoise,
	MetalGuitar,
	MetalBass,
	MetalDrums,
	OrchestralStrings,
	OrchestralBrass,
	Choir
};

USTRUCT(BlueprintType)
struct FInstrumentLayer
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	EInstrumentType InstrumentType = EInstrumentType::ElectricSitar;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	USoundWave* SoundWave = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	UAudioComponent* AudioComponent = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Volume = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Pitch = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bLoop = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float FadeInTime = 2.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float FadeOutTime = 2.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bIsActive = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float CurrentVolume = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float TargetVolume = 0.0f;
};

USTRUCT(BlueprintType)
struct FMusicTrack
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	EMusicState MusicState = EMusicState::Menu;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString TrackName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TArray<FInstrumentLayer> Layers;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float BaseTempo = 120.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float IntroDuration = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bHasIntro = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float LoopStartTime = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float LoopEndTime = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bLoop = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	USoundMix* SoundMix = nullptr;
};

UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriMusicManager : public AActor
{
	GENERATED_BODY()

public:
	AKaveriMusicManager();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	TArray<FMusicTrack> MusicTracks;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	EMusicState CurrentMusicState = EMusicState::Menu;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	EMusicState PreviousMusicState = EMusicState::Menu;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	float MasterVolume = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	float MusicVolume = 0.8f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	float SFXVolume = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	float CrossfadeDuration = 3.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	bool bEnableDynamicLayers = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	bool bEnableAdaptiveMusic = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	float CombatIntensity = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	float ExplorationIntensity = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Music")
	bool bIsTransitioning = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Music")
	float TransitionProgress = 0.0f;

	UFUNCTION(BlueprintCallable, Category = "Music")
	void SetMusicState(EMusicState NewState);

	UFUNCTION(BlueprintCallable, Category = "Music")
	void SetMasterVolume(float Volume);

	UFUNCTION(BlueprintCallable, Category = "Music")
	void SetMusicVolume(float Volume);

	UFUNCTION(BlueprintCallable, Category = "Music")
	void SetSFXVolume(float Volume);

	UFUNCTION(BlueprintCallable, Category = "Music")
	void SetCombatIntensity(float Intensity);

	UFUNCTION(BlueprintCallable, Category = "Music")
	void SetExplorationIntensity(float Intensity);

	UFUNCTION(BlueprintCallable, Category = "Music")
	void PlaySoundEffect(USoundBase* Sound, FVector Location, float Volume = 1.0f, float Pitch = 1.0f);

	UFUNCTION(BlueprintCallable, Category = "Music")
	void PlaySoundEffect2D(USoundBase* Sound, float Volume = 1.0f, float Pitch = 1.0f);

	UFUNCTION(BlueprintCallable, Category = "Music")
	void StopAllMusic();

	UFUNCTION(BlueprintCallable, Category = "Music")
	void PauseMusic();

	UFUNCTION(BlueprintCallable, Category = "Music")
	void ResumeMusic();

	UFUNCTION(BlueprintCallable, Category = "Music")
	void TriggerStinger(USoundBase* Stinger);

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	// What the game last asked for, so a track set by hand is kept until the game moves on
	EMusicState FollowedMusicState = EMusicState::Menu;

	void UpdateMusic(float DeltaSeconds);
	void TransitionToState(EMusicState NewState);
	void FollowGameState();
	void UpdateAdaptiveMusic(float DeltaSeconds);
	void FadeInLayer(FInstrumentLayer& Layer, float DeltaSeconds);
	void FadeOutLayer(FInstrumentLayer& Layer, float DeltaSeconds);
	void ActivateTrack(FMusicTrack& Track);
	void DeactivateTrack(FMusicTrack& Track);
	void UpdateLayerVolumes(float DeltaSeconds);
	void ApplyCombatIntensity();
	void ApplyExplorationIntensity();
	void CrossfadeTracks(float DeltaSeconds);

	FMusicTrack* GetTrack(EMusicState State);
	void InitializeDefaultTracks();
	void InitializeAudioComponents();
};
