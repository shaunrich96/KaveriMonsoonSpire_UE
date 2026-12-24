#include "BossBase.h"
#include "KaveriGameMode.h"
#include "Engine/DamageEvents.h"
#include "Engine/World.h"

ABossBase::ABossBase()
{
	PrimaryActorTick.bCanEverTick = true;
	MaxHp = 40;
}

void ABossBase::BeginPlay()
{
	Super::BeginPlay();

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->SetBossAlive(true);
	}
}

void ABossBase::TakeBossDamage(int32 Amount)
{
	TakeDamage(Amount, FDamageEvent(), nullptr, this);
}

float ABossBase::TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	const float Taken = Super::TakeDamage(Amount, DamageEvent, EventInstigator, DamageCauser);

	// Checked here because her weapons deal their damage straight to this function
	const float HpPercent = (float)CurrentHp / (float)FMath::Max(1, MaxHp);
	if (!bIsDead && HpPercent <= PhaseTransitionHealth && CurrentPhase == 1)
	{
		CurrentPhase = 2;
		OnPhaseTransition();
	}
	return Taken;
}

void ABossBase::OnPhaseTransition()
{
	// Override in derived boss classes for new attack patterns
}
