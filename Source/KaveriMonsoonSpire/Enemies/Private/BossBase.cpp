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

	float HpPercent = (float)CurrentHp / (float)MaxHp;
	if (HpPercent <= PhaseTransitionHealth && CurrentPhase == 1)
	{
		CurrentPhase = 2;
		OnPhaseTransition();
	}
}

void ABossBase::OnPhaseTransition()
{
	// Override in derived boss classes for new attack patterns
}
