#include "KaveriMusicManager.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundMix.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "TimerManager.h"

AKaveriMusicManager::AKaveriMusicManager()
{
	PrimaryActorTick.bCanEverTick = true;

	// Initialize default music tracks
	InitializeDefaultTracks();
}

void AKaveriMusicManager::BeginPlay()
{
	Super::BeginPlay();

	InitializeAudioComponents();
	SetMusicState(EMusicState::Menu);
}

void AKaveriMusicManager::InitializeDefaultTracks()
{
	// Define all music tracks with their instrument layers
	// Each track represents a game state with layered instrumentation

	// ==================== MENU ====================
	FMusicTrack MenuTrack;
	MenuTrack.MusicState = EMusicState::Menu;
	MenuTrack.TrackName = TEXT("Monsoon Temple Gates");
	MenuTrack.BaseTempo = 90.0f;
	MenuTrack.bLoop = true;
	MenuTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.6f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.5f, 1.0f, true, 4.0f, 4.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.3f, 0.5f, true, 5.0f, 5.0f},
		{EInstrumentType::ChipTuneArp, nullptr, nullptr, 0.3f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.4f, 0.8f, true, 3.0f, 3.0f}
	};
	MusicTracks.Add(MenuTrack);

	// ==================== HUB ====================
	FMusicTrack HubTrack;
	HubTrack.MusicState = EMusicState::Hub;
	HubTrack.TrackName = TEXT("Temple Courtyard");
	HubTrack.BaseTempo = 100.0f;
	HubTrack.bLoop = true;
	HubTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.6f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Mridangam, nullptr, nullptr, 0.3f, 1.0f, true, 4.0f, 4.0f},
		{EInstrumentType::Flute, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ChipTuneBass, nullptr, nullptr, 0.35f, 0.9f, true, 3.0f, 3.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.3f, 0.8f, true, 3.0f, 3.0f}
	};
	MusicTracks.Add(HubTrack);

	// ==================== LEVEL: TEMPLE ====================
	FMusicTrack TempleTrack;
	TempleTrack.MusicState = EMusicState::Level_Temple;
	TempleTrack.TrackName = TEXT("Sacred Steps");
	TempleTrack.BaseTempo = 110.0f;
	TempleTrack.bLoop = true;
	TempleTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.4f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Mridangam, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Ghatam, nullptr, nullptr, 0.3f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.4f, 1.2f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 0.3f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ChipTuneBass, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(TempleTrack);

	// ==================== LEVEL: BAZAAR ====================
	FMusicTrack BazaarTrack;
	BazaarTrack.MusicState = EMusicState::Level_Bazaar;
	BazaarTrack.TrackName = TEXT("Spice Market Rhythms");
	BazaarTrack.BaseTempo = 120.0f;
	BazaarTrack.bLoop = true;
	BazaarTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.35f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.65f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Kanjira, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Morsing, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ChipTuneArp, nullptr, nullptr, 0.5f, 1.3f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthLead, nullptr, nullptr, 0.4f, 1.1f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalBass, nullptr, nullptr, 0.45f, 1.0f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(BazaarTrack);

	// ==================== LEVEL: JUNGLE ====================
	FMusicTrack JungleTrack;
	JungleTrack.MusicState = EMusicState::Level_Jungle;
	JungleTrack.TrackName = TEXT("Monsoon Canopy");
	JungleTrack.BaseTempo = 105.0f;
	JungleTrack.bLoop = true;
	JungleTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.4f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Flute, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Mridangam, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.25f, 1.0f, true, 4.0f, 4.0f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.45f, 1.1f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(JungleTrack);

	// ==================== LEVEL: AQUEDUCT ====================
	FMusicTrack AqueductTrack;
	AqueductTrack.MusicState = EMusicState::Level_Aqueduct;
	AqueductTrack.TrackName = TEXT("Flooded Ruins");
	AqueductTrack.BaseTempo = 95.0f;
	AqueductTrack.bLoop = true;
	AqueductTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.5f, 0.8f, true, 3.0f, 3.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.4f, 0.9f, true, 3.0f, 3.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.6f, 0.7f, true, 3.0f, 3.0f},
		{EInstrumentType::ChipTuneNoise, nullptr, nullptr, 0.3f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 0.35f, 0.8f, true, 3.0f, 3.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.3f, 1.0f, true, 4.0f, 4.0f}
	};
	MusicTracks.Add(AqueductTrack);

	// ==================== LEVEL: GROVE ====================
	FMusicTrack GroveTrack;
	GroveTrack.MusicState = EMusicState::Level_Grove;
	GroveTrack.TrackName = TEXT("Coconut Grove Serenade");
	GroveTrack.BaseTempo = 100.0f;
	GroveTrack.bLoop = true;
	GroveTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.45f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.55f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Mridangam, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Ghatam, nullptr, nullptr, 0.35f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Flute, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ChipTuneArp, nullptr, nullptr, 0.4f, 1.1f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.45f, 0.9f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(GroveTrack);

	// ==================== LEVEL: LIBRARY ====================
	FMusicTrack LibraryTrack;
	LibraryTrack.MusicState = EMusicState::Level_Library;
	LibraryTrack.TrackName = TEXT("Dusty Archives");
	LibraryTrack.BaseTempo = 90.0f;
	LibraryTrack.bLoop = true;
	LibraryTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.5f, 0.7f, true, 3.0f, 3.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.4f, 0.8f, true, 3.0f, 3.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.3f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Veena, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.5f, 0.8f, true, 3.0f, 3.0f},
		{EInstrumentType::ChipTuneNoise, nullptr, nullptr, 0.25f, 1.0f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(LibraryTrack);

	// ==================== LEVEL: MINE ====================
	FMusicTrack MineTrack;
	MineTrack.MusicState = EMusicState::Level_Mine;
	MineTrack.TrackName = TEXT("Deep Spice Veins");
	MineTrack.BaseTempo = 115.0f;
	MineTrack.bLoop = true;
	MineTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.3f, 0.6f, true, 3.0f, 3.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalBass, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalDrums, nullptr, nullptr, 0.8f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ChipTuneBass, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.5f, 1.2f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(MineTrack);

	// ==================== LEVEL: PALACE ====================
	FMusicTrack PalaceTrack;
	PalaceTrack.MusicState = EMusicState::Level_Palace;
	PalaceTrack.TrackName = TEXT("Monsoon Palace Court");
	PalaceTrack.BaseTempo = 100.0f;
	PalaceTrack.bLoop = true;
	PalaceTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Veena, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Flute, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.3f, 1.0f, true, 4.0f, 4.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.4f, 0.9f, true, 2.0f, 2.0f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.35f, 1.1f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(PalaceTrack);

	// ==================== LEVEL: SPIRE ====================
	FMusicTrack SpireTrack;
	SpireTrack.MusicState = EMusicState::Level_Spire;
	SpireTrack.TrackName = TEXT("Eclipse Spire Ascent");
	SpireTrack.BaseTempo = 110.0f;
	SpireTrack.bLoop = true;
	SpireTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.4f, 0.7f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalBass, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalDrums, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::OrchestralBrass, nullptr, nullptr, 0.3f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.25f, 1.0f, true, 4.0f, 4.0f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.4f, 1.3f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthLead, nullptr, nullptr, 0.35f, 1.1f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(SpireTrack);

	// ==================== LEVEL: CORE ====================
	FMusicTrack CoreTrack;
	CoreTrack.MusicState = EMusicState::Level_Core;
	CoreTrack.TrackName = TEXT("Eclipse Core - Heart of Drought");
	CoreTrack.BaseTempo = 120.0f;
	CoreTrack.bLoop = true;
	CoreTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.3f, 0.5f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.8f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.8f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 0.8f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalBass, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::MetalDrums, nullptr, nullptr, 0.9f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.4f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::OrchestralBrass, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.3f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.5f, 1.4f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthLead, nullptr, nullptr, 0.4f, 1.2f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ChipTuneBass, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ChipTuneNoise, nullptr, nullptr, 0.3f, 1.0f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(CoreTrack);

	// ==================== BOSS PHASES ====================
	FMusicTrack BossPhase1Track;
	BossPhase1Track.MusicState = EMusicState::Boss_Phase1;
	BossPhase1Track.TrackName = TEXT("Guardian's Challenge");
	BossPhase1Track.BaseTempo = 130.0f;
	BossPhase1Track.bLoop = true;
	BossPhase1Track.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.3f, 0.6f, true, 1.0f, 1.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.8f, 1.0f, true, 1.0f, 1.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.8f, 1.0f, true, 1.0f, 1.0f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 0.7f, 1.0f, true, 1.0f, 1.0f},
		{EInstrumentType::MetalBass, nullptr, nullptr, 0.6f, 1.0f, true, 1.0f, 1.0f},
		{EInstrumentType::MetalDrums, nullptr, nullptr, 0.8f, 1.0f, true, 1.0f, 1.0f},
		{EInstrumentType::OrchestralBrass, nullptr, nullptr, 0.4f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthLead, nullptr, nullptr, 0.5f, 1.2f, true, 1.0f, 1.0f}
	};
	MusicTracks.Add(BossPhase1Track);

	FMusicTrack BossPhase2Track;
	BossPhase2Track.MusicState = EMusicState::Boss_Phase2;
	BossPhase2Track.TrackName = TEXT("Rising Tempest");
	BossPhase2Track.BaseTempo = 145.0f;
	BossPhase2Track.bLoop = true;
	BossPhase2Track.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.2f, 0.5f, true, 0.5f, 0.5f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.9f, 1.0f, true, 0.5f, 0.5f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.9f, 1.0f, true, 0.5f, 0.5f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 0.8f, 1.0f, true, 0.5f, 0.5f},
		{EInstrumentType::MetalBass, nullptr, nullptr, 0.7f, 1.0f, true, 0.5f, 0.5f},
		{EInstrumentType::MetalDrums, nullptr, nullptr, 0.9f, 1.0f, true, 0.5f, 0.5f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.4f, 1.0f, true, 1.0f, 1.0f},
		{EInstrumentType::OrchestralBrass, nullptr, nullptr, 0.5f, 1.0f, true, 0.5f, 0.5f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.3f, 1.0f, true, 1.0f, 1.0f},
		{EInstrumentType::SynthLead, nullptr, nullptr, 0.6f, 1.3f, true, 0.5f, 0.5f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.5f, 1.4f, true, 0.5f, 0.5f}
	};
	MusicTracks.Add(BossPhase2Track);

	FMusicTrack BossPhase3Track;
	BossPhase3Track.MusicState = EMusicState::Boss_Phase3;
	BossPhase3Track.TrackName = TEXT("Eclipse Unleashed");
	BossPhase3Track.BaseTempo = 160.0f;
	BossPhase3Track.bLoop = true;
	BossPhase3Track.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.1f, 0.4f, true, 0.3f, 0.3f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 1.0f, 1.0f, true, 0.3f, 0.3f},
		{EInstrumentType::Tabla, nullptr, nullptr, 1.0f, 1.0f, true, 0.3f, 0.3f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 0.9f, 1.0f, true, 0.3f, 0.3f},
		{EInstrumentType::MetalBass, nullptr, nullptr, 0.8f, 1.0f, true, 0.3f, 0.3f},
		{EInstrumentType::MetalDrums, nullptr, nullptr, 1.0f, 1.0f, true, 0.3f, 0.3f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.5f, 1.0f, true, 0.5f, 0.5f},
		{EInstrumentType::OrchestralBrass, nullptr, nullptr, 0.6f, 1.0f, true, 0.3f, 0.3f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.4f, 1.0f, true, 0.5f, 0.5f},
		{EInstrumentType::SynthLead, nullptr, nullptr, 0.7f, 1.4f, true, 0.3f, 0.3f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.6f, 1.5f, true, 0.3f, 0.3f},
		{EInstrumentType::ChipTuneNoise, nullptr, nullptr, 0.4f, 1.0f, true, 0.5f, 0.5f}
	};
	MusicTracks.Add(BossPhase3Track);

	FMusicTrack BossEnragedTrack;
	BossEnragedTrack.MusicState = EMusicState::Boss_Enraged;
	BossEnragedTrack.TrackName = TEXT("Drought Asura's Wrath");
	BossEnragedTrack.BaseTempo = 180.0f;
	BossEnragedTrack.bLoop = true;
	BossEnragedTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.05f, 0.3f, true, 0.1f, 0.1f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 1.0f, 1.0f, true, 0.1f, 0.1f},
		{EInstrumentType::Tabla, nullptr, nullptr, 1.0f, 1.0f, true, 0.1f, 0.1f},
		{EInstrumentType::MetalGuitar, nullptr, nullptr, 1.0f, 1.0f, true, 0.1f, 0.1f},
		{EInstrumentType::MetalBass, nullptr, nullptr, 1.0f, 1.0f, true, 0.1f, 0.1f},
		{EInstrumentType::MetalDrums, nullptr, nullptr, 1.0f, 1.0f, true, 0.1f, 0.1f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.6f, 1.0f, true, 0.2f, 0.2f},
		{EInstrumentType::OrchestralBrass, nullptr, nullptr, 0.7f, 1.0f, true, 0.1f, 0.1f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.5f, 1.0f, true, 0.2f, 0.2f},
		{EInstrumentType::SynthLead, nullptr, nullptr, 0.8f, 1.5f, true, 0.1f, 0.1f},
		{EInstrumentType::ChipTuneLead, nullptr, nullptr, 0.7f, 1.6f, true, 0.1f, 0.1f},
		{EInstrumentType::ChipTuneNoise, nullptr, nullptr, 0.5f, 1.0f, true, 0.2f, 0.2f},
		{EInstrumentType::ChipTuneBass, nullptr, nullptr, 0.6f, 1.0f, true, 0.2f, 0.2f}
	};
	MusicTracks.Add(BossEnragedTrack);

	FMusicTrack BossVictoryTrack;
	BossVictoryTrack.MusicState = EMusicState::Boss_Victory;
	BossVictoryTrack.TrackName = TEXT("Monsoon Restored");
	BossVictoryTrack.BaseTempo = 95.0f;
	BossVictoryTrack.bLoop = true;
	BossVictoryTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Flute, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Mridangam, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.4f, 0.9f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(BossVictoryTrack);

	// ==================== GAME OVER / VICTORY / CREDITS ====================
	FMusicTrack GameOverTrack;
	GameOverTrack.MusicState = EMusicState::GameOver;
	GameOverTrack.TrackName = TEXT("Drought Prevails");
	GameOverTrack.BaseTempo = 60.0f;
	GameOverTrack.bLoop = true;
	GameOverTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.5f, 0.5f, true, 5.0f, 5.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.3f, 0.5f, true, 5.0f, 5.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.4f, 0.6f, true, 5.0f, 5.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.3f, 0.5f, true, 5.0f, 5.0f}
	};
	MusicTracks.Add(GameOverTrack);

	FMusicTrack VictoryTrack;
	VictoryTrack.MusicState = EMusicState::Victory;
	VictoryTrack.TrackName = TEXT("Eternal Monsoon");
	VictoryTrack.BaseTempo = 100.0f;
	VictoryTrack.bLoop = true;
	VictoryTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.8f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.7f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Flute, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::Veena, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.6f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.5f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::OrchestralBrass, nullptr, nullptr, 0.4f, 1.0f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.4f, 0.9f, true, 2.0f, 2.0f},
		{EInstrumentType::SynthLead, nullptr, nullptr, 0.3f, 1.1f, true, 2.0f, 2.0f}
	};
	MusicTracks.Add(VictoryTrack);

	FMusicTrack CreditsTrack;
	CreditsTrack.MusicState = EMusicState::Credits;
	CreditsTrack.TrackName = TEXT("Eternal Rains");
	CreditsTrack.BaseTempo = 85.0f;
	CreditsTrack.bLoop = true;
	CreditsTrack.Layers = {
		{EInstrumentType::Tanpura, nullptr, nullptr, 0.7f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::ElectricSitar, nullptr, nullptr, 0.6f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Tabla, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Veena, nullptr, nullptr, 0.5f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Flute, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::Choir, nullptr, nullptr, 0.4f, 1.0f, true, 4.0f, 4.0f},
		{EInstrumentType::OrchestralStrings, nullptr, nullptr, 0.4f, 1.0f, true, 3.0f, 3.0f},
		{EInstrumentType::SynthBass, nullptr, nullptr, 0.35f, 0.8f, true, 3.0f, 3.0f}
	};
	MusicTracks.Add(CreditsTrack);
}

void AKaveriMusicManager::InitializeAudioComponents()
{
	for (FMusicTrack& Track : MusicTracks)
	{
		for (FInstrumentLayer& Layer : Track.Layers)
		{
			if (Layer.SoundWave)
			{
				Layer.AudioComponent = NewObject<UAudioComponent>(this);
				Layer.AudioComponent->SetSound(Layer.SoundWave);
				Layer.AudioComponent->bAutoActivate = false;
				Layer.AudioComponent->bLoop = Layer.bLoop;
				Layer.AudioComponent->VolumeMultiplier = 0.0f;
				Layer.AudioComponent->PitchMultiplier = Layer.Pitch;
				Layer.AudioComponent->RegisterComponent();
			}
		}
	}
}

void AKaveriMusicManager::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	UpdateMusic(DeltaSeconds);
}

void AKaveriMusicManager::UpdateMusic(float DeltaSeconds)
{
	if (bIsTransitioning)
	{
		CrossfadeTracks(DeltaSeconds);
	}

	UpdateLayers(DeltaSeconds);
	UpdateAdaptiveMusic(DeltaSeconds);
	UpdateLayerVolumes(DeltaSeconds);
}

void AKaveriMusicManager::SetMusicState(EMusicState NewState)
{
	if (NewState == CurrentMusicState)
		return;

	PreviousMusicState = CurrentMusicState;
	CurrentMusicState = NewState;
	bIsTransitioning = true;
	TransitionProgress = 0.0f;
}

void AKaveriMusicManager::TransitionToState(EMusicState NewState)
{
	FMusicTrack* NewTrack = GetTrack(NewState);
	FMusicTrack* OldTrack = GetTrack(PreviousMusicState);

	if (NewTrack)
	{
		ActivateTrack(*NewTrack);
	}

	if (OldTrack)
	{
		DeactivateTrack(*OldTrack);
	}
}

void AKaveriMusicManager::UpdateLayers(float DeltaSeconds)
{
	for (FMusicTrack& Track : MusicTracks)
	{
		for (FInstrumentLayer& Layer : Track.Layers)
		{
			if (Layer.bIsActive && Layer.AudioComponent)
			{
				// Update layer volume towards target
				if (FMath::Abs(Layer.CurrentVolume - Layer.TargetVolume) > 0.01f)
				{
					float Direction = Layer.TargetVolume > Layer.CurrentVolume ? 1.0f : -1.0f;
					float FadeSpeed = Direction > 0 ? (1.0f / Layer.FadeInTime) : (1.0f / Layer.FadeOutTime);
					Layer.CurrentVolume = FMath::Clamp(Layer.CurrentVolume + Direction * FadeSpeed * DeltaSeconds, 0.0f, Layer.TargetVolume);
					Layer.AudioComponent->VolumeMultiplier = Layer.CurrentVolume * Layer.Volume * MusicVolume * MasterVolume;
				}
			}
		}
	}
}

void AKaveriMusicManager::UpdateAdaptiveMusic(float DeltaSeconds)
{
	if (!bEnableAdaptiveMusic)
		return;

	FMusicTrack* CurrentTrack = GetTrack(CurrentMusicState);
	if (!CurrentTrack)
		return;

	// Adjust layer volumes based on combat intensity
	for (FInstrumentLayer& Layer : CurrentTrack->Layers)
	{
		float IntensityMultiplier = 1.0f;

		switch (Layer.InstrumentType)
		{
		case EInstrumentType::MetalGuitar:
		case EInstrumentType::MetalBass:
		case EInstrumentType::MetalDrums:
		case EInstrumentType::ChipTuneLead:
		case EInstrumentType::ChipTuneBass:
		case EInstrumentType::ChipTuneNoise:
			IntensityMultiplier = FMath::Lerp(0.2f, 1.0f, CombatIntensity);
			break;

		case EInstrumentType::OrchestralStrings:
		case EInstrumentType::OrchestralBrass:
		case EInstrumentType::Choir:
		case EInstrumentType::SynthLead:
		case EInstrumentType::SynthBass:
			IntensityMultiplier = FMath::Lerp(0.3f, 1.0f, CombatIntensity * 0.8f + ExplorationIntensity * 0.2f);
			break;

		case EInstrumentType::ElectricSitar:
		case EInstrumentType::Tabla:
		case EInstrumentType::Mridangam:
		case EInstrumentType::Flute:
		case EInstrumentType::Veena:
			IntensityMultiplier = FMath::Lerp(0.5f, 1.0f, ExplorationIntensity * 0.8f + CombatIntensity * 0.2f);
			break;

		case EInstrumentType::Tanpura:
		case EInstrumentType::Flute:
		case EInstrumentType::Veena:
			IntensityMultiplier = FMath::Lerp(0.6f, 1.0f, ExplorationIntensity);
			break;

		default:
			IntensityMultiplier = 1.0f;
			break;
		}

		Layer.TargetVolume = Layer.Volume * IntensityMultiplier;
	}
}

void AKaveriMusicManager::ApplyCombatIntensity()
{
	if (CombatIntensity > 0.5f)
	{
		// Boost combat layers
		FMusicTrack* CurrentTrack = GetTrack(CurrentMusicState);
		if (CurrentTrack)
		{
			for (FInstrumentLayer& Layer : CurrentTrack->Layers)
			{
				if (Layer.InstrumentType == EInstrumentType::MetalGuitar ||
					Layer.InstrumentType == EInstrumentType::MetalBass ||
					Layer.InstrumentType == EInstrumentType::MetalDrums)
				{
					Layer.TargetVolume = Layer.Volume * FMath::Lerp(0.3f, 1.0f, CombatIntensity);
				}
			}
		}
	}
}

void AKaveriMusicManager::ApplyExplorationIntensity()
{
	if (ExplorationIntensity > 0.5f)
	{
		FMusicTrack* CurrentTrack = GetTrack(CurrentMusicState);
		if (CurrentTrack)
		{
			for (FInstrumentLayer& Layer : CurrentTrack->Layers)
			{
				if (Layer.InstrumentType == EInstrumentType::Flute ||
					Layer.InstrumentType == EInstrumentType::Veena ||
					Layer.InstrumentType == EInstrumentType::Choir)
				{
					Layer.TargetVolume = Layer.Volume * FMath::Lerp(0.3f, 1.0f, ExplorationIntensity);
				}
			}
		}
	}
}

void AKaveriMusicManager::CrossfadeTracks(float DeltaSeconds)
{
	TransitionProgress += DeltaSeconds / CrossfadeDuration;

	if (TransitionProgress >= 1.0f)
	{
		bIsTransitioning = false;
		TransitionProgress = 1.0f;

		// Fully deactivate old track
		FMusicTrack* OldTrack = GetTrack(PreviousMusicState);
		if (OldTrack)
		{
			DeactivateTrack(*OldTrack);
		}
	}
	else
	{
		float Alpha = FMath::Clamp(TransitionProgress, 0.0f, 1.0f);
		Alpha = FMath::SmoothStep(0.0f, 1.0f, Alpha); // Smooth easing

		// Crossfade volumes
		FMusicTrack* NewTrack = GetTrack(CurrentMusicState);
		FMusicTrack* OldTrack = GetTrack(PreviousMusicState);

		if (NewTrack && OldTrack)
		{
			for (FInstrumentLayer& NewLayer : NewTrack->Layers)
			{
				if (NewLayer.AudioComponent)
				{
					NewLayer.TargetVolume = NewLayer.Volume * Alpha;
				}
			}

			for (FInstrumentLayer& OldLayer : OldTrack->Layers)
			{
				if (OldLayer.AudioComponent)
				{
					OldLayer.TargetVolume = OldLayer.Volume * (1.0f - Alpha);
				}
			}
		}
	}
}

void AKaveriMusicManager::ActivateTrack(const FMusicTrack& Track)
{
	for (const FInstrumentLayer& Layer : Track.Layers)
	{
		if (Layer.AudioComponent && Layer.SoundWave)
		{
			Layer.AudioComponent->SetSound(Layer.SoundWave);
			Layer.AudioComponent->SetVolumeMultiplier(0.0f);
			Layer.AudioComponent->SetPitchMultiplier(Layer.Pitch);
			Layer.AudioComponent->bLoop = Layer.bLoop;
			Layer.AudioComponent->Play();
			// Layer.AudioComponent->FadeIn(Layer.FadeInTime, Layer.Volume * MusicVolume * MasterVolume, Layer.Pitch);
		}
	}
}

void AKaveriMusicManager::DeactivateTrack(const FMusicTrack& Track)
{
	for (const FInstrumentLayer& Layer : Track.Layers)
	{
		if (Layer.AudioComponent && Layer.AudioComponent->IsPlaying())
		{
			Layer.AudioComponent->FadeOut(Layer.FadeOutTime, 0.0f);
		}
	}
}

void AKaveriMusicManager::UpdateLayerVolumes(float DeltaSeconds)
{
	for (FMusicTrack& Track : MusicTracks)
	{
		for (FInstrumentLayer& Layer : Track.Layers)
		{
			if (Layer.AudioComponent && Layer.bIsActive)
			{
				float TargetVol = Layer.TargetVolume * Layer.Volume * MusicVolume * MasterVolume;
				float CurrentVol = Layer.AudioComponent->VolumeMultiplier;

				if (FMath::Abs(CurrentVol - TargetVol) > 0.01f)
				{
					float Direction = TargetVol > CurrentVol ? 1.0f : -1.0f;
					float FadeSpeed = Direction > 0 ? (1.0f / Layer.FadeInTime) : (1.0f / Layer.FadeOutTime);
					float NewVol = FMath::Clamp(CurrentVol + Direction * FadeSpeed * DeltaSeconds, 0.0f, TargetVol);
					Layer.AudioComponent->SetVolumeMultiplier(NewVol);
					Layer.CurrentVolume = NewVol;
				}
			}
		}
	}
}

void AKaveriMusicManager::FadeInLayer(FInstrumentLayer& Layer, float DeltaSeconds)
{
	if (!Layer.AudioComponent || !Layer.bIsActive)
		return;

	Layer.bIsActive = true;
	Layer.TargetVolume = Layer.Volume;
	Layer.CurrentVolume = 0.0f;

	if (Layer.AudioComponent && Layer.SoundWave)
	{
		Layer.AudioComponent->SetSound(Layer.SoundWave);
		Layer.AudioComponent->SetVolumeMultiplier(0.0f);
		Layer.AudioComponent->SetPitchMultiplier(Layer.Pitch);
		Layer.AudioComponent->bLoop = Layer.bLoop;
		Layer.AudioComponent->Play();
	}
}

void AKaveriMusicManager::FadeOutLayer(FInstrumentLayer& Layer, float DeltaSeconds)
{
	if (!Layer.AudioComponent)
		return;

	Layer.bIsActive = false;
	Layer.TargetVolume = 0.0f;

	// Fade out handled in UpdateLayerVolumes
}

FMusicTrack* AKaveriMusicManager::GetTrack(EMusicState State)
{
	for (FMusicTrack& Track : MusicTracks)
	{
		if (Track.MusicState == State)
		{
			return &Track;
		}
	}
	return nullptr;
}

void AKaveriMusicManager::SetMusicState(EMusicState NewState)
{
	if (NewState == CurrentMusicState)
		return;

	PreviousMusicState = CurrentMusicState;
	CurrentMusicState = NewState;
	bIsTransitioning = true;
	TransitionProgress = 0.0f;
}

void AKaveriMusicManager::SetMasterVolume(float Volume)
{
	MasterVolume = FMath::Clamp(Volume, 0.0f, 1.0f);
}

void AKaveriMusicManager::SetMusicVolume(float Volume)
{
	MusicVolume = FMath::Clamp(Volume, 0.0f, 1.0f);
}

void AKaveriMusicManager::SetSFXVolume(float Volume)
{
	SFXVolume = FMath::Clamp(Volume, 0.0f, 1.0f);
}

void AKaveriMusicManager::SetCombatIntensity(float Intensity)
{
	CombatIntensity = FMath::Clamp(Intensity, 0.0f, 1.0f);
}

void AKaveriMusicManager::SetExplorationIntensity(float Intensity)
{
	ExplorationIntensity = FMath::Clamp(Intensity, 0.0f, 1.0f);
}

void AKaveriMusicManager::PlaySoundEffect(USoundBase* Sound, FVector Location, float Volume, float Pitch)
{
	if (Sound && GetWorld())
	{
		UGameplayStatics::PlaySoundAtLocation(GetWorld(), Sound, Location, Volume * SFXVolume * MasterVolume, Pitch);
	}
}

void AKaveriMusicManager::PlaySoundEffect2D(USoundBase* Sound, float Volume, float Pitch)
{
	if (Sound)
	{
		UGameplayStatics::PlaySound2D(this, Sound, Volume * SFXVolume * MasterVolume, Pitch);
	}
}

void AKaveriMusicManager::StopAllMusic()
{
	for (FMusicTrack& Track : MusicTracks)
	{
		for (FInstrumentLayer& Layer : Track.Layers)
		{
			if (Layer.AudioComponent && Layer.AudioComponent->IsPlaying())
			{
				Layer.AudioComponent->FadeOut(Layer.FadeOutTime, 0.0f);
			}
		}
	}
}

void AKaveriMusicManager::PauseMusic()
{
	for (FMusicTrack& Track : MusicTracks)
	{
		for (FInstrumentLayer& Layer : Track.Layers)
		{
			if (Layer.AudioComponent && Layer.AudioComponent->IsPlaying())
			{
				Layer.AudioComponent->SetPaused(true);
			}
		}
	}
}

void AKaveriMusicManager::ResumeMusic()
{
	for (FMusicTrack& Track : MusicTracks)
	{
		for (FInstrumentLayer& Layer : Track.Layers)
		{
			if (Layer.AudioComponent && Layer.AudioComponent->IsPaused())
			{
				Layer.AudioComponent->SetPaused(false);
			}
		}
	}
}

void AKaveriMusicManager::TriggerStinger(USoundBase* Stinger)
{
	if (Stinger)
	{
		UGameplayStatics::PlaySound2D(this, Stinger, 0.8f * SFXVolume * MasterVolume, 1.0f);
	}
}
