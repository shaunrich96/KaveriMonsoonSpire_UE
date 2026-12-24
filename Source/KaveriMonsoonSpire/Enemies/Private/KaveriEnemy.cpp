#include "KaveriEnemy.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "PaperFlipbookComponent.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"
#include "Engine/DamageEvents.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

AKaveriEnemy::AKaveriEnemy()
{
	PrimaryActorTick.bCanEverTick = true;

	// Setup capsule
	GetCapsuleComponent()->SetCollisionProfileName(TEXT("Pawn"));
	GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);

	// Character movement
	GetCharacterMovement()->GravityScale = 2.0f;
	GetCharacterMovement()->AirControl = 0.3f;
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	GetCharacterMovement()->MaxAcceleration = 2000.0f;
	GetCharacterMovement()->BrakingDecelerationWalking = 3000.0f;

	// Side-on movement
	GetCharacterMovement()->SetPlaneConstraintEnabled(true);
	GetCharacterMovement()->SetPlaneConstraintNormal(FVector(0.0f, 1.0f, 0.0f));
	GetCharacterMovement()->bOrientRotationToMovement = false;
	bUseControllerRotationYaw = false;

	// Sprite
	Sprite = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Sprite"));
	Sprite->SetupAttachment(GetRootComponent());
	Sprite->SetRelativeLocation(FVector(0.0f, 0.0f, -90.0f));
	Sprite->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Placeholder, about the size of the default capsule
	Placeholder = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Placeholder"));
	Placeholder->SetupAttachment(GetRootComponent());
	Placeholder->SetRelativeScale3D(FVector(0.65f, 0.65f, 1.75f));
	Placeholder->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Placeholder->SetGenerateOverlapEvents(false);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> PlaceholderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> PlaceholderBase(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	Placeholder->SetStaticMesh(PlaceholderMesh.Object);
	Placeholder->SetMaterial(0, PlaceholderBase.Object);

	CurrentHealth = MaxHealth;
}

void AKaveriEnemy::BeginPlay()
{
	Super::BeginPlay();

	Placeholder->SetVisibility(Sprite->GetFlipbook() == nullptr);
	PlaceholderMaterial = Placeholder->CreateDynamicMaterialInstance(0);

	CurrentHealth = MaxHealth;
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	PatrolStartPosition = GetActorLocation();
	PatrolEndPosition = PatrolStartPosition + FVector(PatrolRadius * (bPatrolDirection ? 1.0f : -1.0f), 0.0f, 0.0f);

	// Find player
	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
	{
		TargetPlayer = Player;
	}
}

void AKaveriEnemy::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (CurrentHealth <= 0)
	{
		SetState(EEnemyState::Dead);
		return;
	}

	// Leave her alone once she is down
	if (TargetPlayer && TargetPlayer->IsDead())
	{
		TargetPlayer = nullptr;
		SetState(EEnemyState::Idle);
	}

	if (bIsStunned)
	{
		UpdateStunned(DeltaSeconds);
		return;
	}

	if (bIsKnockedBack)
	{
		UpdateKnockback(DeltaSeconds);
		return;
	}

	UpdateState(DeltaSeconds);

	// Face player
	if (TargetPlayer)
	{
		FVector DirectionToPlayer = (TargetPlayer->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
		if (FMath::Abs(DirectionToPlayer.X) > 0.1f)
		{
			// Sprites are drawn facing right, like Kaveri's
			Sprite->SetRelativeRotation(FRotator(0.0f, DirectionToPlayer.X > 0.0f ? 0.0f : 180.0f, 0.0f));
		}
	}
}

void AKaveriEnemy::UpdateState(float DeltaSeconds)
{
	switch (CurrentState)
	{
	case EEnemyState::Idle:
		UpdateIdle(DeltaSeconds);
		break;
	case EEnemyState::Patrol:
		UpdatePatrol(DeltaSeconds);
		break;
	case EEnemyState::Chase:
		UpdateChase(DeltaSeconds);
		break;
	case EEnemyState::Attack:
		UpdateAttack(DeltaSeconds);
		break;
	case EEnemyState::Stunned:
		UpdateStunned(DeltaSeconds);
		break;
	case EEnemyState::Knockback:
		UpdateKnockback(DeltaSeconds);
		break;
	case EEnemyState::Dead:
		UpdateDead(DeltaSeconds);
		break;
	}
}

void AKaveriEnemy::UpdateIdle(float DeltaSeconds)
{
	if (TargetPlayer)
	{
		float DistanceToPlayer = FVector::Dist(GetActorLocation(), TargetPlayer->GetActorLocation());
		if (DistanceToPlayer <= ChaseRange)
		{
			SetState(EEnemyState::Chase);
			return;
		}
	}

	// Random chance to start patrolling
	if (FMath::FRand() < 0.001f)
	{
		SetState(EEnemyState::Patrol);
	}
}

void AKaveriEnemy::UpdatePatrol(float DeltaSeconds)
{
	PatrolMovement(DeltaSeconds);

	if (TargetPlayer)
	{
		float DistanceToPlayer = FVector::Dist(GetActorLocation(), TargetPlayer->GetActorLocation());
		if (DistanceToPlayer <= ChaseRange)
		{
			SetState(EEnemyState::Chase);
			return;
		}
	}
}

void AKaveriEnemy::UpdateChase(float DeltaSeconds)
{
	if (!TargetPlayer)
	{
		SetState(EEnemyState::Idle);
		return;
	}

	float DistanceToPlayer = FVector::Dist(GetActorLocation(), TargetPlayer->GetActorLocation());

	if (DistanceToPlayer > ChaseRange * 1.5f)
	{
		SetState(EEnemyState::Idle);
		return;
	}

	if (DistanceToPlayer <= AttackRange)
	{
		SetState(EEnemyState::Attack);
		return;
	}

	MoveTowardsTarget(DeltaSeconds);
}

void AKaveriEnemy::UpdateAttack(float DeltaSeconds)
{
	// Go after her again once she is clearly out of reach
	if (!TargetPlayer || GetDistanceToTarget() > AttackRange * 1.2f)
	{
		AttackTimer = 0.0f;
		SetState(EEnemyState::Chase);
		return;
	}

	AttackTimer += DeltaSeconds;

	if (AttackTimer >= AttackCooldown)
	{
		AttemptAttack();
		AttackTimer = 0.0f;
	}
}

void AKaveriEnemy::UpdateStunned(float DeltaSeconds)
{
	// Stun timer handled in Stun function
}

void AKaveriEnemy::UpdateKnockback(float DeltaSeconds)
{
	KnockbackTimer -= DeltaSeconds;
	if (KnockbackTimer <= 0.0f)
	{
		bIsKnockedBack = false;
		SetState(EEnemyState::Idle);
	}
}

void AKaveriEnemy::UpdateDead(float DeltaSeconds)
{
	// Death animation playing
}

void AKaveriEnemy::MoveTowardsTarget(float DeltaSeconds)
{
	if (!TargetPlayer) return;

	FVector Direction = (TargetPlayer->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
	AddMovementInput(Direction, 1.0f);
}

float AKaveriEnemy::GetDistanceToTarget() const
{
	return TargetPlayer ? FVector::Dist(GetActorLocation(), TargetPlayer->GetActorLocation()) : 0.0f;
}

void AKaveriEnemy::PatrolMovement(float DeltaSeconds)
{
	FVector CurrentLocation = GetActorLocation();
	FVector TargetPosition = bPatrolDirection ? PatrolEndPosition : PatrolStartPosition;
	
	FVector Direction = (TargetPosition - CurrentLocation).GetSafeNormal2D();
	AddMovementInput(Direction, 1.0f);

	// Check if reached patrol point
	float Distance = FVector::Dist2D(CurrentLocation, TargetPosition);
	if (Distance < 50.0f)
	{
		bPatrolDirection = !bPatrolDirection;
		FVector Temp = PatrolStartPosition;
		PatrolStartPosition = PatrolEndPosition;
		PatrolEndPosition = Temp;
	}
}

void AKaveriEnemy::AttemptAttack()
{
	if (!TargetPlayer) return;

	float DistanceToPlayer = FVector::Dist(GetActorLocation(), TargetPlayer->GetActorLocation());
	if (DistanceToPlayer <= AttackRange)
	{
		OnAttackHit();
	}
}

void AKaveriEnemy::OnAttackHit()
{
	if (TargetPlayer)
	{
		FVector KnockbackDir = (TargetPlayer->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
		TargetPlayer->TakeKaveriDamage(AttackDamage);
	}
}

float AKaveriEnemy::TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	Super::TakeDamage(Amount, DamageEvent, EventInstigator, DamageCauser);

	const int32 HealthBefore = CurrentHealth;
	ApplyHit(FMath::FloorToInt(Amount), FVector::ZeroVector, 0.0f);
	return HealthBefore - CurrentHealth;
}

void AKaveriEnemy::ApplyHit(int32 Damage, FVector KnockbackDirection, float KnockbackForce)
{
	if (CurrentHealth <= 0) return;

	CurrentHealth -= Damage;
	ApplyVisualDamageFeedback();

	// Check for stun
	if (FMath::FRand() < StunChance)
	{
		Stun(StunDuration);
	}

	// Apply knockback
	if (KnockbackForce > 0.0f)
	{
		Knockback(KnockbackDirection, KnockbackForce, 0.3f);
	}

	if (CurrentHealth <= 0)
	{
		Die();
	}
}

void AKaveriEnemy::Stun(float Duration)
{
	bIsStunned = true;
	SetState(EEnemyState::Stunned);
	GetWorldTimerManager().SetTimer(StunTimer, FTimerDelegate::CreateWeakLambda(this, [this]()
	{
		bIsStunned = false;
		SetState(EEnemyState::Idle);
	}), Duration, false);
}

void AKaveriEnemy::Knockback(FVector Direction, float Force, float Duration)
{
	bIsKnockedBack = true;
	KnockbackTimer = Duration;
	LaunchCharacter(Direction * Force, true, true);
	SetState(EEnemyState::Knockback);
}

void AKaveriEnemy::Die()
{
	CurrentHealth = 0;
	SetState(EEnemyState::Dead);

	// Disable collision
	GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetCharacterMovement()->DisableMovement();

	// Award experience and currency
	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
	{
		// Award experience/currency through game mode
		if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
		{
			// Award through game mode
		}
	}

	// Spawn loot
	SpawnLoot();

	// Play death animation
	// Could play death flipbook here

	// Destroy after delay
	SetLifeSpan(2.0f);
}

void AKaveriEnemy::SetState(EEnemyState NewState)
{
	if (CurrentState == NewState) return;

	CurrentState = NewState;

	switch (NewState)
	{
	case EEnemyState::Idle:
		// Could play idle animation
		break;
	case EEnemyState::Patrol:
		// Could play walk animation
		break;
	case EEnemyState::Chase:
		// Could play run animation
		break;
	case EEnemyState::Attack:
		// Could play attack animation
		break;
	case EEnemyState::Stunned:
		// Could play stun animation
		break;
	case EEnemyState::Knockback:
		// Could play knockback animation
		break;
	case EEnemyState::Dead:
		// Could play death animation
		break;
	}
}

void AKaveriEnemy::OnDeath()
{
	// Called when enemy dies
}

void AKaveriEnemy::SpawnLoot()
{
	if (LootTable.Num() > 0)
	{
		for (TSubclassOf<AActor> LootClass : LootTable)
		{
			if (LootClass && GetWorld())
			{
				FActorSpawnParameters SpawnParams;
				SpawnParams.Owner = this;
				GetWorld()->SpawnActor<AActor>(LootClass, GetActorLocation() + FVector(FMath::FRandRange(-50.0f, 50.0f), 0.0f, 50.0f), FRotator::ZeroRotator, SpawnParams);
			}
		}
	}

	// Always drop some currency
	if (CurrencyReward > 0)
	{
		// Spawn currency pickup
	}
}

void AKaveriEnemy::SetBodyColor(const FLinearColor& Color)
{
	Sprite->SetSpriteColor(Color);
	if (PlaceholderMaterial)
	{
		PlaceholderMaterial->SetVectorParameterValue(TEXT("Color"), Color);
	}
}

void AKaveriEnemy::ApplyVisualDamageFeedback()
{
	if (Sprite)
	{
		// Flash red
		SetBodyColor(FLinearColor(1.0f, 0.2f, 0.2f, 1.0f));
		
		// Reset after short delay
		GetWorldTimerManager().SetTimer(DamageFlashTimer, FTimerDelegate::CreateWeakLambda(this, [this]()
		{
			if (Sprite)
			{
				SetBodyColor(FLinearColor::White);
			}
		}), 0.1f, false);
	}
}
