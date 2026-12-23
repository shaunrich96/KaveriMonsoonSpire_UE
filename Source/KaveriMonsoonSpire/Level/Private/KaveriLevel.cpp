#include "KaveriLevel.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"

AKaveriLevel::AKaveriLevel()
{
	PrimaryActorTick.bCanEverTick = false;
}

void AKaveriLevel::BeginPlay()
{
	Super::BeginPlay();

	if (LevelData.Segments.Num() > 0)
	{
		GenerateLevel();
	}
}

void AKaveriLevel::GenerateLevel()
{
	if (LevelData.Segments.Num() == 0)
		return;

	for (int32 i = 0; i < LevelData.Segments.Num(); ++i)
	{
		SpawnSegment(LevelData.Segments[i], i);
	}

	SetupSegmentConnections();
}

void AKaveriLevel::SpawnSegment(const FLevelSegment& Segment, int32 Index)
{
	if (!Segment.RoomBlueprint || !GetWorld())
		return;

	FTransform SpawnTransform;
	SpawnTransform.SetLocation(GetActorLocation() + Segment.RelativePosition);
	SpawnTransform.SetRotation(Segment.RelativeRotation.Quaternion());

	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = this;
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

	AActor* SpawnedActor = GetWorld()->SpawnActor<AActor>(Segment.RoomBlueprint, SpawnTransform, SpawnParams);
	
	if (SpawnedActor)
	{
		SpawnedActor->SetActorLabel(FString::Printf(TEXT("Segment_%d_%s"), Index, *Segment.RoomType.ToString()));
		SpawnedSegments.Add(SpawnedActor);

		// Tag the segment for easy identification
		SpawnedActor->Tags.Add(FString::Printf(TEXT("Segment_%d"), Index));
		SpawnedActor->Tags.Add(Segment.RoomType.ToString());
	}
}

void AKaveriLevel::SetupSegmentConnections()
{
	// Could add logic to connect segments with doors, corridors, etc.
}

void AKaveriLevel::LoadNextSegment()
{
	if (CurrentSegmentIndex < LevelData.Segments.Num() - 1)
	{
		CurrentSegmentIndex++;
		// Could trigger camera transition, load new enemies, etc.
	}
}

void AKaveriLevel::SpawnBoss()
{
	if (!LevelData.BossClass || !GetWorld() || bBossDefeated)
		return;

	FTransform BossTransform;
	BossTransform.SetLocation(GetActorLocation() + LevelData.BossPosition);

	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = this;
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

	CurrentBoss = GetWorld()->SpawnActor<AActor>(LevelData.BossClass, BossTransform, SpawnParams);

	if (CurrentBoss)
	{
		CurrentBoss->SetActorLabel("Boss_" + LevelData.LevelName);
		
		// Notify game mode
		if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
		{
			GM->SetBossAlive(true);
		}
	}
}

void AKaveriLevel::OnBossDefeated()
{
	bBossDefeated = true;
	bLevelComplete = true;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
	{
		GM->SetBossAlive(false);
		GM->UnlockNextLevel();
		GM->SetState(EGameState::LevelEnd);
	}
}

void AKaveriLevel::CompleteLevel()
{
	bLevelComplete = true;
}

FVector AKaveriLevel::GetPlayerStartPosition() const
{
	if (LevelData.Segments.Num() > 0)
	{
		return GetActorLocation() + LevelData.Segments[0].RelativePosition + FVector(100.0f, 0.0f, 100.0f);
	}
	return GetActorLocation() + FVector(100.0f, 0.0f, 100.0f);
}

FVector AKaveriLevel::GetLevelExitPosition() const
{
	if (LevelData.Segments.Num() > 0)
	{
		const FLevelSegment& LastSegment = LevelData.Segments.Last();
		return GetActorLocation() + LastSegment.RelativePosition + FVector(LastSegment.Width - 100.0f, 0.0f, 100.0f);
	}
	return GetActorLocation() + FVector(1000.0f, 0.0f, 100.0f);
}
