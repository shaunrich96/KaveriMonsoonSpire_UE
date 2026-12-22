#include "EnemyBase.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "GameFramework/CharacterMovementComponent.h"

AEnemyBase::AEnemyBase()
{
	PrimaryActorTick.bCanEverTick = true;

	GetCharacterMovement()->GravityScale = 2.0f;
	GetCharacterMovement()->MaxWalkSpeed = 160.0f;
	GetCharacterMovement()->AirControl = 0.3f;

	bIsDead = false;
}

void AEnemyBase::BeginPlay()
{
	Super::BeginPlay();
	CurrentHp = MaxHp;
}

void AEnemyBase::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (bIsDead)
		return;

	UpdateAI();
}

void AEnemyBase::UpdateAI()
{
	// Override in subclasses or via Blueprint
}

void AEnemyBase::TakeDamage(int32 Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	if (bIsDead)
		return;

	CurrentHp -= Amount;

	if (CurrentHp <= 0)
	{
		bIsDead = true;

		if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
		{
			GM->AddRaindrops(RaindropValue);
		}

		if (ABossBase* Boss = Cast<ABossBase>(this))
		{
			if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
			{
				GM->SetBossAlive(false);
				GM->UnlockNextLevel();
				GM->SetGameState(EGameState::LevelEnd);
			}
		}

		// Drop item chance
		if (FMath::FRand() < 0.12f)
		{
			// Item spawning handled by LevelGenerator/ItemSpawner
		}

		SetLifeSpan(0.5f);
		GetCharacterMovement()->DisableMovement();
	}
}

void AEnemyBase::ApplyKnockback(FVector Force)
{
	if (GetCharacterMovement())
	{
		GetCharacterMovement()->AddImpulse(Force * (1.0f - KnockbackResistance), true);
	}
}
