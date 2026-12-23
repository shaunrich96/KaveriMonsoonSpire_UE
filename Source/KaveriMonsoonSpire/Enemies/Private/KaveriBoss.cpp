#include "KaveriBoss.h"
#include "Bullet.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "KaveriMusicManager.h"
#include "PaperFlipbookComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Particles/ParticleSystemComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "TimerManager.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Particles/ParticleSystem.h"
#include "UObject/ConstructorHelpers.h"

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

	// Default phase attacks
	Phase1Attacks = {
		{TEXT("MeleeCombo"), 4.0f, 2.0f, 1.0f, 200.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 8.0f, 3.0f, 1.0f, 400.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 6.0f, 1.5f, 1.0f, 600.0f, false, nullptr, FVector(0,0,0), 3, 30.0f, 600.0f}
	};

	Phase2Attacks = {
		{TEXT("MeleeCombo"), 3.0f, 2.0f, 1.0f, 250.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 6.0f, 3.0f, 1.0f, 500.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 5.0f, 1.5f, 1.0f, 800.0f, false, nullptr, FVector(0,0,0), 5, 20.0f, 800.0f},
		{TEXT("TeleportStrike"), 7.0f, 2.5f, 1.0f, 300.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f}
	};

	Phase3Attacks = {
		{TEXT("MeleeCombo"), 2.5f, 2.0f, 1.0f, 300.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 5.0f, 3.0f, 1.0f, 600.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 4.0f, 1.5f, 1.0f, 1000.0f, false, nullptr, FVector(0,0,0), 7, 15.0f, 1000.0f},
		{TEXT("TeleportStrike"), 5.0f, 2.5f, 1.0f, 400.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("MeteorRain"), 10.0f, 4.0f, 1.0f, 1500.0f, false, nullptr, FVector(0,0,200), 10, 10.0f, 500.0f}
	};

	EnragedAttacks = {
		{TEXT("MeleeCombo"), 1.5f, 1.5f, 1.0f, 350.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 3.0f, 2.5f, 2.0f, 700.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 3.0f, 1.0f, 1.0f, 1200.0f, false, nullptr, FVector(0,0,0), 9, 10.0f, 1200.0f},
		{TEXT("TeleportStrike"), 3.0f, 2.0f, 2.0f, 500.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("MeteorRain"), 6.0f, 3.0f, 1.0f, 2000.0f, false, nullptr, FVector(0,0,200), 15, 5.0f, 600.0f}
	};

	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	DefaultProjectileMesh = SphereMesh.Object;

	// Boss properties
	BossName = TEXT("Unknown Boss");
	BossTitle = TEXT("The Forgotten");
	BossLevel = 1;
	MaxHealth = 120;
	CurrentHealth = MaxHealth;
	StunChance = 0.0f; // Her fastest weapons would otherwise hold a boss still for good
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
		// The arena stays put while the boss moves around in it
		ArenaBoundary->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	}
	ArenaCenter = GetActorLocation();

	// Initialize boss
	CurrentPhase = EBossPhase::Phase1;
	CurrentAttackIndex = 0;
	AttackTimer = 0.0f;
	TeleportTimer = 0.0f;
	bIsTransitioning = false;
	TransitionTimer = 0.0f;
	NextAttackDelay = MinTimeBetweenAttacks;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
	{
		GM->SetBossAlive(true);
	}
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

	if (bIsStunned || bIsKnockedBack)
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

	if (!TargetPlayer)
	{
		CancelWindup();
		return;
	}

	TeleportTimer += DeltaSeconds;

	// Move to a new spot now and then, but never in the middle of an attack
	if (bCanTeleport && !bWindingUp && TeleportTimer >= TeleportCooldown)
	{
		TeleportToRandomPosition();
	}
}

void AKaveriBoss::UpdateState(float DeltaSeconds)
{
	if (!bIsTransitioning)
	{
		Super::UpdateState(DeltaSeconds);
	}
}

void AKaveriBoss::UpdateAttack(float DeltaSeconds)
{
	if (!TargetPlayer)
	{
		CancelWindup();
		SetState(EEnemyState::Idle);
		return;
	}

	if (bWindingUp)
	{
		Sprite->SetSpriteColor(AttackWarningColor);
		WindupTimer -= DeltaSeconds;
		if (WindupTimer <= 0.0f)
		{
			const FBossAttackPattern Attack = PendingAttack;
			CancelWindup();
			PerformAttack(Attack);
		}
		return;
	}

	const float Distance = GetDistanceToTarget();
	if (Distance > AttackRange * 1.2f)
	{
		SetState(EEnemyState::Chase);
		return;
	}

	// Close in between attacks, so the short-range ones get used too
	if (Distance > 150.0f)
	{
		MoveTowardsTarget(DeltaSeconds);
	}

	AttackTimer += DeltaSeconds;
	if (AttackTimer >= NextAttackDelay)
	{
		SelectNextAttack();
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

void AKaveriBoss::TransitionToNextPhase()
{
	switch (CurrentPhase)
	{
	case EBossPhase::Phase1:
		StartPhaseTransition(EBossPhase::Phase2);
		break;
	case EBossPhase::Phase2:
		StartPhaseTransition(EBossPhase::Phase3);
		break;
	case EBossPhase::Phase3:
		EnterEnragedState();
		break;
	default:
		break;
	}
}

void AKaveriBoss::StartPhaseTransition(EBossPhase NextPhase)
{
	if (bIsTransitioning)
		return;

	CancelWindup();
	bIsTransitioning = true;
	bIsStunned = true;
	CurrentPhase = NextPhase;
	TransitionTimer = 0.0f;
	SetPhaseMusic();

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
	SetState(TargetPlayer ? EEnemyState::Chase : EEnemyState::Idle);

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

const TArray<FBossAttackPattern>& AKaveriBoss::GetPhaseAttacks() const
{
	switch (CurrentPhase)
	{
	case EBossPhase::Phase2:
		return Phase2Attacks;
	case EBossPhase::Phase3:
		return Phase3Attacks;
	case EBossPhase::Enraged:
		return EnragedAttacks;
	default:
		return Phase1Attacks;
	}
}

void AKaveriBoss::SelectNextAttack()
{
	const TArray<FBossAttackPattern>& Attacks = GetPhaseAttacks();
	const float Distance = GetDistanceToTarget();

	// Take the next attack in the list that can reach her from here
	for (int32 Step = 0; Step < Attacks.Num(); ++Step)
	{
		const int32 Index = (CurrentAttackIndex + Step) % Attacks.Num();
		const FBossAttackPattern& Attack = Attacks[Index];
		const bool bTeleports = Attack.AttackName.Contains(TEXT("TeleportStrike"));

		if (!bTeleports && Distance > Attack.Range)
			continue;

		CurrentAttackIndex = (Index + 1) % Attacks.Num();
		AttackTimer = 0.0f;
		NextAttackDelay = FMath::Clamp(Attack.Cooldown, MinTimeBetweenAttacks, MaxTimeBetweenAttacks);

		if (bTeleports)
		{
			TeleportBesideTarget(FMath::Min(Attack.Range * 0.5f, 150.0f));
		}

		PendingAttack = Attack;
		bWindingUp = true;
		WindupTimer = AttackWindupTime;
		return;
	}
}

void AKaveriBoss::CancelWindup()
{
	if (bWindingUp)
	{
		bWindingUp = false;
		Sprite->SetSpriteColor(FLinearColor::White);
	}
}

void AKaveriBoss::HitTarget(const FBossAttackPattern& Attack, bool bGroundOnly)
{
	if (!TargetPlayer || GetDistanceToTarget() > Attack.Range)
		return;

	// Jumping clears attacks that run along the ground
	if (bGroundOnly && TargetPlayer->GetCharacterMovement()->IsFalling())
		return;

	TargetPlayer->TakeKaveriDamage(FMath::FloorToInt(Attack.Damage));
}

void AKaveriBoss::ExecuteAttack(const FBossAttackPattern& Attack)
{
	PerformAttack(Attack);
}

void AKaveriBoss::PerformAttack(const FBossAttackPattern& Attack)
{
	if (Attack.AttackName.Contains(TEXT("Melee")) || Attack.AttackName.Contains(TEXT("TeleportStrike")))
	{
		HitTarget(Attack, false);
	}
	else if (Attack.AttackName.Contains(TEXT("GroundSlam")))
	{
		HitTarget(Attack, true);
	}
	else if (Attack.AttackName.Contains(TEXT("Shockwave")) || Attack.AttackName.Contains(TEXT("MeteorRain")))
	{
		SpawnProjectiles(Attack);
	}
}

void AKaveriBoss::SpawnProjectiles(const FBossAttackPattern& Attack)
{
	if (!GetWorld() || !TargetPlayer)
		return;

	const bool bFromAbove = Attack.AttackName.Contains(TEXT("MeteorRain"));
	const bool bUseDefault = !Attack.ProjectileClass;
	const TSubclassOf<AActor> ShotClass = bUseDefault ? TSubclassOf<AActor>(ABullet::StaticClass()) : Attack.ProjectileClass;
	const FVector TargetLocation = TargetPlayer->GetActorLocation();

	for (int32 i = 0; i < Attack.ProjectileCount; ++i)
	{
		const float FromMiddle = i - (Attack.ProjectileCount - 1) / 2.0f;
		FVector SpawnLocation;
		FVector Direction;

		if (bFromAbove)
		{
			// Falls around where she stood, at uneven heights so there are gaps to run through
			SpawnLocation = TargetLocation + FVector(FromMiddle * 150.0f, 0.0f, 400.0f + Attack.ProjectileOffset.Z + FMath::FRandRange(0.0f, 300.0f));
			Direction = FVector(0.0f, 0.0f, -1.0f);
		}
		else
		{
			// Fans out up and down, because the game is played side-on
			SpawnLocation = GetActorLocation() + Attack.ProjectileOffset;
			Direction = (TargetLocation - SpawnLocation).GetSafeNormal();
			Direction = Direction.RotateAngleAxis(FromMiddle * Attack.ProjectileSpread, FVector(0.0f, 1.0f, 0.0f));
		}

		FActorSpawnParameters SpawnParams;
		SpawnParams.Owner = this;
		SpawnParams.Instigator = GetInstigator();
		SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

		AActor* Projectile = GetWorld()->SpawnActor<AActor>(ShotClass, SpawnLocation, Direction.Rotation(), SpawnParams);

		if (ABullet* Bullet = Cast<ABullet>(Projectile))
		{
			Bullet->Initialize(Direction, Attack.ProjectileSpeed, Attack.Damage, false, FLinearColor::Red, TEXT("Enemy"));

			if (bUseDefault && DefaultProjectileMesh)
			{
				UStaticMeshComponent* Orb = NewObject<UStaticMeshComponent>(Bullet);
				Orb->SetStaticMesh(DefaultProjectileMesh);
				Orb->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				Orb->SetupAttachment(Bullet->CollisionComponent);
				Orb->SetRelativeScale3D(FVector(0.25f, 0.25f, 0.25f));
				Orb->RegisterComponent();
			}
		}
		else if (Projectile)
		{
			if (UPrimitiveComponent* RootComp = Cast<UPrimitiveComponent>(Projectile->GetRootComponent()))
			{
				RootComp->SetPhysicsLinearVelocity(Direction * Attack.ProjectileSpeed);
			}
		}
	}
}

void AKaveriBoss::TeleportToRandomPosition()
{
	// TeleportTo keeps the boss where it is if the new spot is inside something solid
	if (TeleportPositions.Num() == 0)
	{
		// Reappear within reach of her, on either side, without leaving the arena
		FVector NewLocation = ArenaCenter;
		if (TargetPlayer)
		{
			const float Side = FMath::FRand() < 0.5f ? -1.0f : 1.0f;
			NewLocation.X = TargetPlayer->GetActorLocation().X + Side * FMath::FRandRange(0.25f, 0.75f) * AttackRange;
		}
		NewLocation.X = FMath::Clamp(NewLocation.X, ArenaCenter.X - TeleportRange, ArenaCenter.X + TeleportRange);
		TeleportTo(NewLocation, GetActorRotation());
	}
	else
	{
		TeleportTo(TeleportPositions[FMath::RandRange(0, TeleportPositions.Num() - 1)], GetActorRotation());
	}

	TeleportTimer = 0.0f;
}

void AKaveriBoss::TeleportBesideTarget(float Distance)
{
	const FVector TargetLocation = TargetPlayer->GetActorLocation();
	const float Side = GetActorLocation().X < TargetLocation.X ? 1.0f : -1.0f;

	// Lands behind her, or in front of her if there is no room
	if (!TeleportTo(TargetLocation + FVector(Side * Distance, 0.0f, 0.0f), GetActorRotation()))
	{
		TeleportTo(TargetLocation - FVector(Side * Distance, 0.0f, 0.0f), GetActorRotation());
	}
}

void AKaveriBoss::SetPhaseMusic() const
{
	AKaveriMusicManager* Music = Cast<AKaveriMusicManager>(UGameplayStatics::GetActorOfClass(GetWorld(), AKaveriMusicManager::StaticClass()));
	if (!Music)
		return;

	switch (CurrentPhase)
	{
	case EBossPhase::Phase2:
		Music->SetMusicState(EMusicState::Boss_Phase2);
		break;
	case EBossPhase::Phase3:
		Music->SetMusicState(EMusicState::Boss_Phase3);
		break;
	case EBossPhase::Enraged:
		Music->SetMusicState(EMusicState::Boss_Enraged);
		break;
	default:
		break;
	}
}

void AKaveriBoss::EnterEnragedState()
{
	if (CurrentPhase == EBossPhase::Enraged)
		return;

	CancelWindup();
	CurrentPhase = EBossPhase::Enraged;
	bIsTransitioning = true;
	bIsStunned = true;
	TransitionTimer = 0.0f;
	SetPhaseMusic();

	// Increase stats
	MoveSpeed *= 1.3f;
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	AttackDamage = FMath::FloorToInt(AttackDamage * 1.5f);

	SpawnPhaseTransitionEffects();
}

void AKaveriBoss::OnPlayerEnteredArena(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(OtherActor))
	{
		TargetPlayer = Player;
		SetState(EEnemyState::Chase);
	}
}

void AKaveriBoss::OnPlayerLeftArena(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex)
{
	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(OtherActor))
	{
		if (Player == TargetPlayer)
		{
			TargetPlayer = nullptr;
			CancelWindup();
			SetState(EEnemyState::Idle);
		}
	}
}

void AKaveriBoss::ApplyHit(int32 Damage, FVector KnockbackDirection, float KnockbackForce)
{
	if (bIsTransitioning && bInvulnerableDuringTransition)
		return;

	Super::ApplyHit(Damage, KnockbackDirection, KnockbackForce);
}

void AKaveriBoss::Die()
{
	CancelWindup();
	CurrentPhase = EBossPhase::Defeated;
	Super::Die();

	// Boss death logic
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
	{
		GM->SetBossAlive(false);
		GM->UnlockNextLevel();
		GM->SetGameState(EGameState::LevelEnd);
	}

	// Could spawn boss death effects, loot, etc.
}
