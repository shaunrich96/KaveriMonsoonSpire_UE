#include "Bullet.h"
#include "EnemyBase.h"
#include "KaveriCharacter.h"
#include "Components/SphereComponent.h"
#include "Components/SceneComponent.h"
#include "PaperSpriteComponent.h"
#include "GameFramework/ProjectileMovementComponent.h"
#include "Kismet/GameplayStatics.h"

ABullet::ABullet()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;

	SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = SceneRoot;

	SpriteComponent = CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("Sprite"));
	SpriteComponent->SetupAttachment(RootComponent);

	CollisionComponent = CreateDefaultSubobject<USphereComponent>(TEXT("Collision"));
	CollisionComponent->SetupAttachment(RootComponent);
	CollisionComponent->SetSphereRadius(8.0f);
	CollisionComponent->SetCollisionProfileName(TEXT("Projectile"));
	CollisionComponent->OnComponentBeginOverlap.AddDynamic(this, &ABullet::OnOverlapBegin);

	MovementComponent = CreateDefaultSubobject<UProjectileMovementComponent>(TEXT("Movement"));
	MovementComponent->SetupAttachment(RootComponent);
	MovementComponent->UpdatedComponent = CollisionComponent;
	MovementComponent->InitialSpeed = 0.0f;
	MovementComponent->MaxSpeed = 0.0f;
	MovementComponent->bRotationFollowsVelocity = true;
	MovementComponent->bShouldBounce = false;
	MovementComponent->ProjectileGravityScale = 0.0f;

	SetLifeSpan(2.0f);
}

void ABullet::BeginPlay()
{
	Super::BeginPlay();

	if (MovementComponent)
	{
		MovementComponent->Velocity = Direction * Speed;
	}
}

void ABullet::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	Timer += DeltaSeconds;
	if (Timer >= Lifetime)
	{
		ReturnToPool();
	}
}

void ABullet::Initialize(FVector InDir, float InSpeed, float InDmg, bool bInPierces, FLinearColor InColor, FString InOwner)
{
	Direction = InDir;
	Speed = InSpeed;
	Damage = InDmg;
	bPierces = bInPierces;
	Owner = InOwner;

	if (SpriteComponent)
	{
		SpriteComponent->SetSpriteColor(FColor(
			FMath::RoundToInt(InColor.R * 255.0f),
			FMath::RoundToInt(InColor.G * 255.0f),
			FMath::RoundToInt(InColor.B * 255.0f)
		));
	}

	if (MovementComponent)
	{
		MovementComponent->Velocity = Direction * Speed;
	}
}

void ABullet::OnOverlapBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (!OtherActor || OtherActor == GetOwner())
		return;

	if (Owner == TEXT("Player"))
	{
		if (AEnemyBase* Enemy = Cast<AEnemyBase>(OtherActor))
		{
			Enemy->TakeDamage(FMath::FloorToInt(Damage), FDamageEvent(), nullptr, this);
			if (!bPierces)
			{
				ReturnToPool();
			}
		}
	}
	else if (Owner == TEXT("Enemy"))
	{
		if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(OtherActor))
		{
			Player->TakeKaveriDamage(1);
			ReturnToPool();
		}
	}
}

void ABullet::ReturnToPool()
{
	Destroy();
}
