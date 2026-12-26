#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "AudioManager.h"
#include "Bullet.h"
#include "EnemyAI.h"
#include "EnemyShot.h"
#include "EngineUtils.h"
#include "KaveriBosses.h"
#include "KaveriMusicManager.h"
#include "LevelLoader.h"
#include "LevelTiles.h"
#include "PowerUp.h"
#include "Sound/SoundWave.h"
#include "WeaponMoves.h"
#include "WeaponSystem.h"
#include "Engine/DamageEvents.h"

using KaveriPlayTests::FPlay;

namespace
{
	int32 Heard(const TCHAR* Name)
	{
		const AAudioManager* Sounds = Cast<AAudioManager>(UGameplayStatics::GetActorOfClass(FPlay::World(), AAudioManager::StaticClass()));
		return Sounds ? Sounds->GetPlayCount(Name) : 0;
	}

	AKaveriMusicManager* Music()
	{
		return Cast<AKaveriMusicManager>(UGameplayStatics::GetActorOfClass(FPlay::World(), AKaveriMusicManager::StaticClass()));
	}

	void UntilHeard(FPlay& P, const TCHAR* Name)
	{
		P.Until(*(FString(TEXT("this sound is heard: ")) + Name), 2.0f, [Name]() { return Heard(Name) > 0; });
	}

	void UntilTrack(FPlay& P, const TCHAR* Name)
	{
		P.Until(*(FString(TEXT("this music plays: ")) + Name), 2.0f, [Name]() { return Music() && Music()->GetTrack() == Name; });
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSoundFilesTest, "Kaveri.Play.SoundFiles", KaveriPlayTests::Flags)
bool FKaveriSoundFilesTest::RunTest(const FString& Parameters)
{
	const auto Load = [this](const FString& Path)
	{
		const USoundWave* Wave = Cast<USoundWave>(FSoftObjectPath(Path).TryLoad());
		TestNotNull(Path + TEXT(" is imported"), Wave);
		return Wave;
	};

	const TArray<FName> Names = AAudioManager::GetNames();
	for (const FName Name : Names)
	{
		for (const FString& Path : AAudioManager::GetPaths(Name))
		{
			if (const USoundWave* Wave = Load(Path))
				TestFalse(Path + TEXT(" plays once"), Wave->bLooping);
		}
	}
	for (const FName Name : AKaveriMusicManager::GetNames())
	{
		if (const USoundWave* Wave = Load(AKaveriMusicManager::GetPath(Name)))
			TestEqual(Name.ToString() + TEXT(" goes on until something else plays"), Wave->bLooping != 0, Name != TEXT("LevelClear"));
	}

	// The drums must be exactly as long as what they accompany
	for (int32 Level = 0; Level < 50; Level += 10)
	{
		const FName Track = AKaveriMusicManager::GetLevelTrack(Level);
		const USoundWave* Calm = Load(AKaveriMusicManager::GetPath(Track));
		const USoundWave* Fight = Load(AKaveriMusicManager::GetPath(FName(Track.ToString() + TEXT("_Fight"))));
		if (Calm && Fight)
			TestEqual(Track.ToString() + TEXT(" has drums of the same length"), Fight->GetDuration(), Calm->GetDuration(), 0.0001f);
	}

	// Every move and every shot asks for a sound that exists
	for (const EWeaponType Weapon : TEnumRange<EWeaponType>())
	{
		for (int32 Combo = 0; Combo < 3; ++Combo)
		{
			for (const bool bInAir : { false, true })
			{
				for (const bool bHeld : { false, true })
				{
					const FName Sound = UWeaponSystem::GetSound(Weapon, FWeaponMove::Pick(Weapon, Combo, bInAir, bHeld));
					TestTrue(Sound.ToString() + TEXT(" is known"), Names.Contains(Sound));
				}
			}
		}
		TestTrue(TEXT("Switching has a sound"), Names.Contains(FName(TEXT("Switch") + UWeaponSystem::GetArtName(Weapon))));
	}
	for (int32 Kind = 0; Kind <= static_cast<int32>(EEnemyShot::Pillar); ++Kind)
	{
		TestTrue(TEXT("The shot has a sound"), Names.Contains(FEnemyShot::GetSound(static_cast<EEnemyShot>(Kind))));
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSoundsOfKaveriTest, "Kaveri.Play.SoundsOfKaveri", KaveriPlayTests::Flags)
bool FKaveriSoundsOfKaveriTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Press(EKeys::D);
	P->Wait(1.0f);
	P->Release(EKeys::D);
	P->Do([this]() { TestTrue(TEXT("Two or more steps in a second of running"), Heard(TEXT("Step")) >= 2 && Heard(TEXT("Step")) <= 8); });
	P->Wait(0.3f);
	P->Tap(EKeys::SpaceBar);
	UntilHeard(*P, TEXT("Jump"));
	P->Tap(EKeys::SpaceBar);
	UntilHeard(*P, TEXT("DoubleJump"));
	P->Do([this]() { TestEqual(TEXT("The second jump has a sound of its own"), Heard(TEXT("Jump")), 1); });
	P->Until(TEXT("she lands"), 3.0f, []() { return FPlay::OnGround(); });
	UntilHeard(*P, TEXT("Land"));
	P->Tap(EKeys::LeftShift);
	UntilHeard(*P, TEXT("Dash"));
	P->Wait(0.8f);

	P->Tap(EKeys::Z);
	UntilHeard(*P, TEXT("BladeA"));
	P->Wait(1.0f);
	P->Press(EKeys::Z);
	UntilHeard(*P, TEXT("ChargeReady"));
	P->Wait(0.5f);
	P->Do([this]() { TestEqual(TEXT("The charge is announced once"), Heard(TEXT("ChargeReady")), 1); });
	P->Release(EKeys::Z);
	UntilHeard(*P, TEXT("BladeHeld"));

	P->Tap(EKeys::Two);
	UntilHeard(*P, TEXT("MenuRefuse"));
	P->OwnSkill(TEXT("wbow"));
	P->Tap(EKeys::Two);
	UntilHeard(*P, TEXT("SwitchBow"));
	P->Wait(1.2f);
	P->Tap(EKeys::Z);
	UntilHeard(*P, TEXT("BowShot"));

	P->Do([]()
	{
		FPlay::Kaveri()->TakeKaveriDamage(1);
	});
	UntilHeard(*P, TEXT("Hurt"));
	P->Do([this]()
	{
		TestEqual(TEXT("A hit isn't a death"), Heard(TEXT("Die")), 0);
		FPlay::Kaveri()->Die();
	});
	UntilHeard(*P, TEXT("Die"));
	UntilTrack(*P, TEXT("GameOver"));
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSoundsOfThingsTest, "Kaveri.Play.SoundsOfThings", KaveriPlayTests::Flags)
bool FKaveriSoundsOfThingsTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([]()
	{
		const FVector Here = FPlay::Kaveri()->GetActorLocation();
		for (const auto& Thing : { TPair<UClass*, float>(APot::StaticClass(), 300.0f), TPair<UClass*, float>(ABreakableWall::StaticClass(), 500.0f) })
		{
			FPlay::World()->SpawnActor<AActor>(Thing.Key, Here + FVector(Thing.Value, 0.0f, 0.0f), FRotator::ZeroRotator)->TakeDamage(1.0f, FDamageEvent(), nullptr, nullptr);
		}
		for (const EPowerUpType Type : { EPowerUpType::Coin, EPowerUpType::Heal, EPowerUpType::Shield })
		{
			const FTransform Place(Here);
			APowerUp* Item = FPlay::World()->SpawnActorDeferred<APowerUp>(APowerUp::StaticClass(), Place);
			Item->PowerUpType = Type;
			Item->FinishSpawning(Place);
		}
	});
	for (const TCHAR* Name : { TEXT("PotBreak"), TEXT("WallBreak"), TEXT("Raindrop"), TEXT("Heal"), TEXT("PowerUp") })
	{
		UntilHeard(*P, Name);
	}
	P->Do([this]()
	{
		TestEqual(TEXT("An item makes one sound"), Heard(TEXT("PowerUp")), 1);
		FPlay::Kaveri()->TakeKaveriDamage(1);
		TestEqual(TEXT("The shield takes the hit"), Heard(TEXT("ShotBlocked")), 1);
	});

	// An enemy far away is silent, one close by is not
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 3000.0f, false);
	P->Do([this, P]()
	{
		P->Enemy->ApplyHit(1, FVector::ZeroVector, 0.0f);
		TestEqual(TEXT("Too far to hear"), Heard(TEXT("EnemyHit")), 0);
	});
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 400.0f, false);
	P->Do([P]() { P->Enemy->ApplyHit(1, FVector::ZeroVector, 0.0f); });
	UntilHeard(*P, TEXT("EnemyHit"));
	P->Do([P]() { P->Enemy->ApplyHit(100, FVector::ZeroVector, 0.0f); });
	UntilHeard(*P, TEXT("EnemyDie"));

	P->Tap(EKeys::Escape);
	UntilHeard(*P, TEXT("Pause"));
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriMusicTest, "Kaveri.Play.Music", KaveriPlayTests::Flags)
bool FKaveriMusicTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	UntilTrack(*P, TEXT("DryLands"));
	P->Until(TEXT("the music is calm"), 6.0f, []() { return !Music()->IsFighting(); });
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 500.0f, false);
	P->Until(TEXT("the drums come in"), 1.0f, []() { return Music()->IsFighting(); });
	P->Do([P]() { P->Enemy->ApplyHit(100, FVector::ZeroVector, 0.0f); });
	P->Until(TEXT("the drums leave after the fight"), 5.0f, []() { return !Music()->IsFighting(); });

	// Every group of levels has its own music
	const TCHAR* const Tracks[] = { TEXT("DryLands"), TEXT("WaterCountry"), TEXT("Hills"), TEXT("FestivalTown"), TEXT("Eclipse") };
	for (int32 Group = 0; Group < 5; ++Group)
	{
		P->Do([this, Group, Name = Tracks[Group]]()
		{
			TestEqual(TEXT("The first level of the group"), AKaveriMusicManager::GetLevelTrack(Group * 10), FName(Name));
			TestEqual(TEXT("The last level of the group"), AKaveriMusicManager::GetLevelTrack(Group * 10 + 9), FName(Name));
			FPlay::Game()->CurrentLevelIndex = Group * 10;
		});
		UntilTrack(*P, Tracks[Group]);
	}

	P->Do([]() { FPlay::Game()->SetGameState(EGameState::Paused); });
	P->Wait(0.3f);
	P->Do([this]()
	{
		TestEqual(TEXT("A pause doesn't change the music"), Music()->GetTrack(), FName(TEXT("Eclipse")));
		FPlay::Game()->SetGameState(EGameState::Playing);
	});

	// The quiet places share the music of the title
	P->Do([]() { FPlay::Game()->Place = EClimbPlace::Sanctum; });
	UntilTrack(*P, TEXT("Title"));
	P->Do([]() { FPlay::Game()->Place = EClimbPlace::Level; });
	UntilTrack(*P, TEXT("Eclipse"));
	P->Do([]() { FPlay::Game()->SetGameState(EGameState::Hub); });
	UntilTrack(*P, TEXT("Title"));
	P->Do([]() { FPlay::Game()->SetGameState(EGameState::Playing); });

	// A boss's music waits until its fight begins
	P->Do([]() { FPlay::Game()->CurrentLevelIndex = 2; });
	UntilTrack(*P, TEXT("DryLands"));
	P->SpawnEnemy(AKaveriBoss::StaticClass(), 4000.0f, false);
	P->Wait(0.5f);
	P->Do([this, P]()
	{
		TestEqual(TEXT("The boss is out of sight"), Music()->GetTrack(), FName(TEXT("DryLands")));
		TestEqual(TEXT("It hasn't been announced"), Heard(TEXT("BossAlert")), 0);
		P->Enemy->SetActorLocation(FPlay::Kaveri()->GetActorLocation() + FVector(500.0f, 0.0f, 80.0f));
		P->Enemy->SetActorTickEnabled(true);
	});
	UntilHeard(*P, TEXT("BossAlert"));
	UntilTrack(*P, TEXT("Boss"));
	P->Do([this, P]()
	{
		TestEqual(TEXT("The last two bosses have their own"), AKaveriMusicManager::GetBossTrack(49), FName(TEXT("LastBoss")));
		P->Enemy->ApplyHit(100000, FVector::ZeroVector, 0.0f);
		TestEqual(TEXT("Its end is heard"), Heard(TEXT("BossDie")), 1);
	});
	UntilTrack(*P, TEXT("DryLands"));
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriMenuSoundsTest, "Kaveri.Play.MenuSounds", KaveriPlayTests::Flags)
bool FKaveriMenuSoundsTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->ExpectNewMap();
	P->Do([]()
	{
		AKaveriGameMode::bSkipTitle = false;
		UGameplayStatics::OpenLevel(FPlay::World(), TEXT("/Engine/Maps/Entry"));
	});
	P->UntilNewMap();
	P->Do([]() { AKaveriGameMode::bSkipTitle = true; });
	UntilTrack(*P, TEXT("Title"));
	P->Tap(EKeys::Down);
	UntilHeard(*P, TEXT("MenuMove"));
	P->Tap(EKeys::Enter);
	UntilHeard(*P, TEXT("MenuChoose"));
	UntilTrack(*P, TEXT("Story"));
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
