#include "AudioManager.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"

DEFINE_LOG_CATEGORY_STATIC(LogKaveriSound, Log, All);

namespace
{
	struct FSoundEntry
	{
		const TCHAR* Name;
		int32 Takes = 1; // above 1 the files end in _1, _2 and so on
	};

	const FSoundEntry Entries[] = {
		// Weapons
		{ TEXT("BladeA") }, { TEXT("BladeB") }, { TEXT("BladeC") }, { TEXT("BladeAir") }, { TEXT("BladeHeld") },
		{ TEXT("BowShot"), 3 }, { TEXT("BowHeld") },
		{ TEXT("GourdPour"), 3 }, { TEXT("GourdHeld") },
		{ TEXT("BellSlam") }, { TEXT("BellHeld") },
		{ TEXT("LotusFling"), 3 }, { TEXT("LotusRing") }, { TEXT("LotusHeld") },
		{ TEXT("ChargeReady") },
		{ TEXT("SwitchBlade") }, { TEXT("SwitchBow") }, { TEXT("SwitchGourd") }, { TEXT("SwitchBell") }, { TEXT("SwitchLotus") },
		// Kaveri
		{ TEXT("Step"), 4 }, { TEXT("Jump") }, { TEXT("DoubleJump") }, { TEXT("Land"), 2 }, { TEXT("Dash") },
		{ TEXT("Hurt") }, { TEXT("Die") }, { TEXT("Impaled") },
		// What she finds
		{ TEXT("Raindrop"), 3 }, { TEXT("Heal") }, { TEXT("PowerUp") }, { TEXT("ChestOpen") }, { TEXT("PotBreak"), 3 }, { TEXT("WallBreak") }, { TEXT("DoorOpen") },
		// Enemies and bosses
		{ TEXT("EnemyHit"), 3 }, { TEXT("EnemyDie"), 2 }, { TEXT("EnemySwing"), 2 },
		{ TEXT("ShotMagic"), 2 }, { TEXT("ShotFire"), 2 }, { TEXT("ShotWater"), 2 }, { TEXT("ShotStone"), 2 }, { TEXT("ShotBlocked"), 2 },
		{ TEXT("BossAlert") }, { TEXT("BossRoar") }, { TEXT("BossSlam"), 2 }, { TEXT("BossHit"), 3 }, { TEXT("BossDie") },
		// Traps
		{ TEXT("TrapWarn") }, { TEXT("TrapSpikes") }, { TEXT("TrapFire") },
		// Menus
		{ TEXT("MenuMove") }, { TEXT("MenuChoose") }, { TEXT("MenuRefuse") }, { TEXT("SkillBought") }, { TEXT("Pause") },
	};
}

AAudioManager::AAudioManager()
{
	PrimaryActorTick.bCanEverTick = false;
}

TArray<FName> AAudioManager::GetNames()
{
	TArray<FName> Names;
	for (const FSoundEntry& Entry : Entries)
	{
		Names.Add(Entry.Name);
	}
	return Names;
}

TArray<FString> AAudioManager::GetPaths(FName Name)
{
	TArray<FString> Paths;
	for (const FSoundEntry& Entry : Entries)
	{
		if (Name != Entry.Name)
			continue;

		for (int32 Take = 1; Take <= Entry.Takes; ++Take)
		{
			const FString File = Entry.Takes > 1 ? FString::Printf(TEXT("%s_%d"), Entry.Name, Take) : FString(Entry.Name);
			Paths.Add(FString::Printf(TEXT("/Game/Sound/Effects/%s.%s"), *File, *File));
		}
	}
	return Paths;
}

void AAudioManager::BeginPlay()
{
	Super::BeginPlay();

	// All of them now, so that none makes the game stop to load it. Together they are small
	int32 Missing = 0;
	for (const FName Name : GetNames())
	{
		FSoundTakes& Found = Sounds.Add(Name);
		for (const FString& Path : GetPaths(Name))
		{
			if (USoundBase* Sound = Cast<USoundBase>(FSoftObjectPath(Path).TryLoad()))
				Found.Takes.Add(Sound);
			else
				++Missing;
		}
	}
	if (Missing > 0)
	{
		UE_LOG(LogKaveriSound, Warning, TEXT("%d sounds are missing. Run Art/Sound/import_to_unreal.py in the editor."), Missing);
	}
}

void AAudioManager::Play(const UObject* WorldContext, FName Name, float Volume)
{
	if (AAudioManager* Manager = Cast<AAudioManager>(UGameplayStatics::GetActorOfClass(WorldContext, AAudioManager::StaticClass())))
	{
		Manager->PlayNow(Name, Volume);
	}
}

void AAudioManager::PlayAt(const UObject* WorldContext, FName Name, const FVector& Location, float Volume, float Reach)
{
	if (const APawn* Kaveri = UGameplayStatics::GetPlayerPawn(WorldContext, 0))
	{
		// At full volume for the first half of the way
		const float Distance = FVector::Dist(Kaveri->GetActorLocation(), Location);
		Volume *= FMath::Clamp(2.0f - 2.0f * Distance / FMath::Max(Reach, 1.0f), 0.0f, 1.0f);
	}
	if (Volume > 0.0f)
	{
		Play(WorldContext, Name, Volume);
	}
}

void AAudioManager::PlayNow(FName Name, float Volume)
{
	const FSoundTakes* Found = Sounds.Find(Name);
	if (!Found)
	{
		UE_LOG(LogKaveriSound, Warning, TEXT("There is no sound named %s"), *Name.ToString());
		return;
	}

	// Several shots at once are one sound, unless the later one is much closer
	constexpr double Together = 0.04;
	const double Now = GetWorld()->GetRealTimeSeconds();
	FLastPlay& Last = LastPlays.FindOrAdd(Name);
	if (Last.Time >= 0.0 && Now - Last.Time < Together && Volume < Last.Volume * 1.5f)
		return;

	Last.Time = Now;
	Last.Volume = Volume;
	++PlayCounts.FindOrAdd(Name);

	const int32 Count = Found->Takes.Num();
	if (Count == 0)
		return;

	// Not the same take twice in a row
	Last.Take = Count == 1 ? 0 : Last.Take == INDEX_NONE ? FMath::RandHelper(Count) : (Last.Take + 1 + FMath::RandHelper(Count - 1)) % Count;
	USoundBase* Sound = Found->Takes[Last.Take];
	const float Pitch = FMath::FRandRange(0.98f, 1.02f);
	UE_LOG(LogKaveriSound, Verbose, TEXT("Sound %s at %.3f, volume %.3f, pitch %.4f"), *Sound->GetName(), Now, Volume * SoundVolume, Pitch);

	// Menus make their sounds while the game is stopped, and everything else falls silent
	const bool bIsUISound = GetWorld()->IsPaused();
	UGameplayStatics::PlaySound2D(this, Sound, Volume * SoundVolume, Pitch, 0.0f, nullptr, this, bIsUISound);
}
