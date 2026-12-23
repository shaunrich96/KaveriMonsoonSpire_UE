#include "KaveriBoss.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "Components/SphereComponent.h"
#include "Particles/ParticleSystemComponent.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Particles/ParticleSystem.h"

AKaveriBoss::AKaveriBoss()
{
	PrimaryActorTick.bCanEverTick = true;

	// Arena boundary
	ArenaBoundary = CreateDefaultSubobject<USphereComponent>(TEXT("ArenaBoundary"));
	ArenaBoundary->SetupAttachment(GetRootComponent());
	ArenaBoundary->SetSphereRadius(1500.0f);
	ArenaBoundary->SetCollisionProfileName(TEXT("Trigger"));
	ArenaBoundary->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	ArenaBoundary->OnComponentBeginOverlap.AddDynamic(this, &AKaveriBoss::OnPlayerEnteredArena);
	ArenaBoundary->OnComponentEndOverlap.AddDynamic(this, &AKaveriBoss::OnPlayerLeftArena);

	// Phase transition effect
	PhaseTransitionEffect = CreateDefaultSubobject<UParticleSystemComponent>(TEXT("PhaseTransitionEffect"));
	PhaseTransitionEffect->SetupAttachment(GetRootComponent());
	PhaseTransitionEffect->bAutoActivate = false;

	// Boss stats
	MaxHealth = 2000;
	CurrentHealth = MaxHealth;
	MoveSpeed = 150.0f;
	ChaseRange = 2000.0f;
	AttackRange = 800.0f;

	// Default phase attacks
	Phase1Attacks = {
		{TEXT("MeleeCombo"), 4.0f, 2.0f, 25.0f, 200.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 8.0f, 3.0f, 40.0f, 400.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 6.0f, 1.5f, 20.0f, 600.0f, false, nullptr, FVector(0,0,0), 3, 30.0f, 600.0f}
	};

	Phase2Attacks = {
		{TEXT("MeleeCombo"), 3.0f, 2.0f, 30.0f, 250.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 6.0f, 3.0f, 50.0f, 500.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 5.0f, 1.5f, 25.0f, 800.0f, false, nullptr, FVector(0,0,0), 5, 20.0f, 800.0f},
		{TEXT("TeleportStrike"), 7.0f, 2.5f, 35.0f, 300.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f}
	};

	Phase3Attacks = {
		{TEXT("MeleeCombo"), 2.5f, 2.0f, 40.0f, 300.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 5.0f, 3.0f, 60.0f, 600.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 4.0f, 1.5f, 30.0f, 1000.0f, false, nullptr, FVector(0,0,0), 7, 15.0f, 1000.0f},
		{TEXT("TeleportStrike"), 5.0f, 2.5f, 45.0f, 400.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("MeteorRain"), 10.0f, 4.0f, 30.0f, 1500.0f, false, nullptr, FVector(0,0,200), 10, 10.0f, 500.0f}
	};

	EnragedAttacks = {
		{TEXT("MeleeCombo"), 1.5f, 1.5f, 50.0f, 350.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 3.0f, 2.5f, 75.0f, 700.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 3.0f, 1.0f, 40.0f, 1200.0f, false, nullptr, FVector(0,0,0), 9, 10.0f, 1200.0f},
		{TEXT("TeleportStrike"), 3.0f, 2.0f, 60.0f, 500.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("MeteorRain"), 6.0f, 3.0f, 40.0f, 2000.0f, false, nullptr, FVector(0,0,200), 15, 5.0f, 600.0f}
	};

	// Boss properties
	BossName = TEXT("Unknown Boss");
	BossTitle = TEXT("The Forgotten");
	BossLevel = 1;
	MaxHealth = 2000;
	CurrentHealth = 2000;
	MoveSpeed = 150.0f;
	ChaseRange = 2000.0f;
	AttackRange = 800.0f;
	TeleportCooldown = 8.0f;
	TeleportRange = 1000.0f;
}

void AKaveriBoss::BeginPlay()
{
	Super::BeginPlay();

	// Set up arena boundary
	if (ArenaBoundary)
	{
		ArenaBoundary->SetSphereRadius(1500.0f);
	}

	// Initialize boss
	CurrentPhase = EBossPhase::Phase1;
	CurrentAttackIndex = 0;
	AttackTimer = 0.0f;
	TeleportTimer = 0.0f;
	bIsTransitioning = false;
	TransitionTimer = 0.0f;
}

void AKaveriBoss::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (CurrentHealth <= 0)
	{
		return;
	}

	if (bIsTransitioning)
	{
		UpdatePhaseTransition(DeltaSeconds);
		return;
	}

	if (bIsStunned || bIsKnockedBack || bIsSummersaulting)
	{
		return;
	}

	UpdateBoss(DeltaSeconds);
}

void AKaveriBoss::UpdateBoss(float DeltaSeconds)
{
	UpdatePhaseTransitions(DeltaSeconds);

	if (bIsTransitioning)
		return;

	AttackTimer += DeltaSeconds;
	TeleportTimer += DeltaSeconds;

	// Check for teleport
	if (bCanTeleport && TeleportTimer >= TeleportCooldown)
	{
		TeleportToRandomPosition();
		TeleportTimer = 0.0f;
	}

	// Select and execute attacks
	AttackTimer += DeltaSeconds;

	if (CurrentState == EEnemyState::Chase)
	{
		const float HorizontalSpeed = FMath::Abs(GetVelocity().X);
		if (FMath::Abs(GetVelocity().X) > 10.0f)
		{
			// Moving towards player
			MoveTowardsTarget(GetWorld()->GetDeltaSeconds());
		}
		else
		{
			// Close enough to attack
			if (TargetPlayer && FVector::Dist(GetActorLocation(), TargetPlayer->GetActorLocation()) <= AttackRange)
			{
				SelectNextAttack();
			}
			else
			{
				MoveTowardsTarget(GetWorld()->GetDeltaSeconds());
			}
		}
	}
}

void AKaveriBoss::UpdatePhaseTransitions(float DeltaSeconds)
{
	float HealthPercent = (float)CurrentHealth / (float)MaxHealth;

	if (CurrentPhase == EBossPhase::Phase1 && HealthPercent <= Phase2HealthThreshold)
	{
		StartPhaseTransition(EBossPhase::Phase2);
	}
	else if (CurrentPhase == EBossPhase::Phase2 && HealthPercent <= Phase3HealthThreshold)
	{
		StartPhaseTransition(EBossPhase::Phase3);
	}
	else if (CurrentPhase == EBossPhase::Phase3 && HealthPercent <= EnragedHealthThreshold)
	{
		EnterEnragedState();
	}
}

void AKaveriBoss::StartPhaseTransition(EBossPhase NextPhase)
{
	if (bIsTransitioning)
		return;

	bIsTransitioning = true;
	bIsStunned = true;
	CurrentPhase = NextPhase;
	TransitionTimer = 0.0f;
	bInvulnerableDuringTransition = true;
	InvulnTimer = PhaseTransitionTime;

	SpawnPhaseTransitionEffects();

	// Could trigger phase transition animation/sound here
}

void AKaveriBoss::UpdatePhaseTransition(float DeltaSeconds)
{
	TransitionTimer += DeltaSeconds;

	if (TransitionTimer >= PhaseTransitionTime)
	{
		CompletePhaseTransition();
	}
}

void AKaveriBoss::CompletePhaseTransition()
{
	bIsTransitioning = false;
	bIsStunned = false;
	bInvulnerableDuringTransition = false;

	// Update attack patterns based on new phase
	CurrentAttackIndex = 0;
	AttackTimer = 0.0f;

	// Could trigger phase-specific effects here
}

void AKaveriBoss::SpawnPhaseTransitionEffects()
{
	if (PhaseTransitionEffect)
	{
		PhaseTransitionEffect->ActivateSystem();
	}

	// Could spawn screen shake, sound, visual effects here
}

void AKaveriBoss::SelectNextAttack()
{
	TArray<FBossAttackPattern>* CurrentAttacks = &Phase1Attacks;

	switch (CurrentPhase)
	{
	case EBossPhase::Phase1:
		CurrentAttacks = &Phase1Attacks;
		break;
	case EBossPhase::Phase2:
		CurrentAttacks = &Phase2Attacks;
		break;
	case EBossPhase::Phase3:
		CurrentAttacks = &Phase3Attacks;
		break;
	case EBossPhase::Enraged:
		CurrentAttacks = &EnragedAttacks;
		break;
	}

	if (CurrentAttacks->Num() > 0)
	{
		CurrentAttackIndex = (CurrentAttackIndex + 1) % CurrentAttacks->Num();
		PerformAttack((*CurrentAttacks)[CurrentAttackIndex]);
	}
}

void AKaveriBoss::PerformAttack(const FBossAttackPattern& Attack)
{
	// Set attack state
	SetState(EEnemyState::Attack);

	// Execute attack based on type
	if (Attack.AttackName.Contains(TEXT("Melee")))
	{
		// Melee attack
		if (TargetPlayer)
		{
			FVector Direction = (TargetPlayer->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
			FVector KnockbackDir = Direction;
			if (TargetPlayer)
			{
				TargetPlayer->TakeKaveriDamage(FMath::FloorToInt(Attack.Damage));
			}
		}
	}
	else if (Attack.AttackName.Contains(TEXT("GroundSlam")))
	{
		// Ground slam - area damage
		if (GetWorld())
		{
			// Could spawn shockwave particles
			TArray<AActor*> OverlappingActors;
			GetOverlappingActors(OverlappingActors, AKaveriCharacter::StaticClass());
			for (AActor* Actor : OverlappingActors)
			{
				if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(Actor))
				{
					FVector Direction = (Player->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
					Player->TakeKaveriDamage(FMath::FloorToInt(Attack.Damage));
					Player->LaunchCharacter(Direction * 800.0f + FVector(0, 0, 400.0f), true, true);
				}
			}
		}
	}
	else if (Attack.AttackName.Contains(TEXT("Shockwave")) || Attack.AttackName.Contains(TEXT("MeteorRain")))
	{
		// Ranged projectile attacks
		SpawnProjectiles(Attack);
	}
	else if (Attack.AttackName.Contains(TEXT("TeleportStrike")))
	{
		TeleportToRandomPosition();
	}
}

void AKaveriBoss::SpawnProjectiles(const FBossAttackPattern& Attack)
{
	if (!Attack.ProjectileClass || !GetWorld() || !TargetPlayer)
		return;

	for (int32 i = 0; i < Attack.ProjectileCount; ++i)
	{
		FVector SpawnLocation = GetActorLocation() + Attack.ProjectileOffset;
		FVector Direction = (TargetPlayer->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();

		if (Attack.ProjectileCount > 1)
		{
			float AngleOffset = (i - (Attack.ProjectileCount - 1) / 2.0f) * Attack.ProjectileSpread;
			Direction = Direction.RotateAngleAxis(AngleOffset, FVector(0, 0, 1));
		}

		FActorSpawnParameters SpawnParams;
		SpawnParams.Owner = this;
		SpawnParams.Instigator = GetInstigator();

		AActor* Projectile = GetWorld()->SpawnActor<AActor>(Attack.ProjectileClass, GetActorLocation() + Attack.ProjectileOffset, Direction.Rotation(), SpawnParams);

		if (Projectile)
		{
			// Set projectile velocity
			UPrimitiveComponent* RootComp = Cast<UPrimitiveComponent>(Projectile->GetRootComponent());
			if (RootComp)
			{
				RootComp->SetPhysicsLinearVelocity(Direction * Attack.ProjectileSpeed);
			}
		}
	}
}

void AKaveriBoss::TeleportToRandomPosition()
{
	if (TeleportPositions.Num() == 0)
	{
		// Generate random position within arena
		if (ArenaBoundary)
		{
			FVector RandomPos = ArenaBoundary->GetComponentLocation() + FVector(
				FMath::FRandRange(-TeleportRange, TeleportRange),
				0.0f,
				FMath::FRandRange(-TeleportRange, TeleportRange)
			);
			SetActorLocation(RandomPos);
		}
	}
	else
	{
		int32 RandomIndex = FMath::RandRange(0, TeleportPositions.Num() - 1);
		SetActorLocation(TeleportPositions[RandomIndex]);
	}

	TeleportTimer = 0.0f;
}

void AKaveriBoss::EnterEnragedState()
{
	if (CurrentPhase == EBossPhase::Enraged)
		return;

	CurrentPhase = EBossPhase::Enraged;
	bIsTransitioning = true;
	TransitionTimer = 0.0f;
	bInvulnerableDuringTransition = true;
	InvulnTimer = PhaseTransitionTime;

	// Increase stats
	MoveSpeed *= 1.3f;
	AttackDamage = FMath::FloorToInt(AttackDamage * 1.5f);

	SpawnPhaseTransitionEffects();
}

void AKaveriBoss::OnPlayerEnteredArena(AActor* OverlappedActor, AActor* OtherActor)
{
	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(OtherActor))
	{
		TargetPlayer = Player;
		SetState(EEnemyState::Chase);
	}
}

void AKaveriBoss::OnPlayerLeftArena(AActor* OverlappedActor, AActor* OtherActor)
{
	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(OtherActor))
	{
		if (Player == TargetPlayer)
		{
			TargetPlayer = nullptr;
			SetState(EEnemyState::Idle);
		}
	}
}

void AKaveriBoss::TakeDamage(int32 Damage, FVector KnockbackDirection, float KnockbackForce)
{
	if (bInvulnerableDuringTransition)
		return;

	AKaveriEnemy::TakeDamage(Damage, KnockbackDirection, KnockbackForce);
}

void AKaveriBoss::Die()
{
	Super::Die();

	// Boss death logic
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
	{
		GM->SetBossAlive(false);
		GM->UnlockNextLevel();
		GM->SetState(EGameState::LevelEnd);
	}

	// Could spawn boss death effects, loot, etc.
}
