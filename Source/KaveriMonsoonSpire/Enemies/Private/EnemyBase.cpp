#include "EnemyBase.h"
#include "BossBase.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "AudioManager.h"
#include "ItemSpawner.h"
#include "PlaceholderShape.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Engine/DamageEvents.h"
#include "Engine/World.h"

AEnemyBase::AEnemyBase()
{
	PrimaryActorTick.bCanEverTick = true;

	GetCharacterMovement()->GravityScale = 2.0f;
	GetCharacterMovement()->MaxWalkSpeed = 160.0f;
	GetCharacterMovement()->AirControl = 0.3f;

	// Side-on movement
	GetCharacterMovement()->SetPlaneConstraintEnabled(true);
	GetCharacterMovement()->SetPlaneConstraintNormal(FVector(0.0f, 1.0f, 0.0f));
	bUseControllerRotationYaw = false;

	// About the size of the default capsule
	Placeholder = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Placeholder"));
	Placeholder->SetupAttachment(GetRootComponent());
	PlaceholderShape::Setup(Placeholder, TEXT("Cylinder"), FVector(0.65f, 0.65f, 1.75f));

	bIsDead = false;
}

void AEnemyBase::BeginPlay()
{
	Super::BeginPlay();
	CurrentHp = MaxHp;

	Placeholder->SetVisibility(!PlaceholderShape::HasArt(this, Placeholder));
	PlaceholderShape::SetColor(Placeholder, GetPlaceholderColor());
}

FLinearColor AEnemyBase::GetPlaceholderColor() const
{
	return FLinearColor(0.7f, 0.7f, 0.7f, 1.0f);
}

void AEnemyBase::NotifyHit(UPrimitiveComponent* MyComp, AActor* Other, UPrimitiveComponent* OtherComp, bool bSelfMoved, FVector HitLocation, FVector HitNormal, FVector NormalImpulse, const FHitResult& Hit)
{
	Super::NotifyHit(MyComp, Other, OtherComp, bSelfMoved, HitLocation, HitNormal, NormalImpulse, Hit);

	if (bIsDead || ContactDamage <= 0)
		return;

	if (AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(Other))
	{
		Kaveri->TakeKaveriDamage(ContactDamage); // knocks her back too
	}
}

void AEnemyBase::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (bIsDead)
		return;

	if (IsStunned())
	{
		StunTimeLeft -= DeltaSeconds;
		return;
	}

	UpdateAI();
}

void AEnemyBase::UpdateAI()
{
	// Override in subclasses or via Blueprint
}

float AEnemyBase::TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	if (bIsDead)
		return 0.0f;

	Super::TakeDamage(Amount, DamageEvent, EventInstigator, DamageCauser);
	CurrentHp -= FMath::FloorToInt(Amount);
	AAudioManager::PlayAt(this, CurrentHp > 0 ? TEXT("EnemyHit") : TEXT("EnemyDie"), GetActorLocation());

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

		if (FMath::FRand() < ItemDropChance)
		{
			if (AItemSpawner* Items = AItemSpawner::Get(GetWorld()))
				Items->SpawnItem(GetActorLocation());
		}

		// Shots and Kaveri pass through it from now on
		GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		SetLifeSpan(0.5f);
		GetCharacterMovement()->DisableMovement();
	}

	return Amount;
}

void AEnemyBase::ApplyKnockback(FVector Force)
{
	if (GetCharacterMovement())
	{
		GetCharacterMovement()->AddImpulse(Force * (1.0f - KnockbackResistance), true);
	}
}
