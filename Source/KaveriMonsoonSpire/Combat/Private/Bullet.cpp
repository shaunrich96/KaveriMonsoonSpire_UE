#include "Bullet.h"
#include "EnemyBase.h"
#include "LevelTiles.h"
#include "KaveriEnemy.h"
#include "KaveriCharacter.h"
#include "Components/CapsuleComponent.h"
#include "Components/SphereComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "PaperSpriteComponent.h"
#include "Engine/DamageEvents.h"
#include "GameFramework/ProjectileMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "UObject/ConstructorHelpers.h"

ABullet::ABullet()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;

	SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = SceneRoot;

	CollisionComponent = CreateDefaultSubobject<USphereComponent>(TEXT("Collision"));
	CollisionComponent->SetupAttachment(RootComponent);
	CollisionComponent->SetSphereRadius(8.0f);
	// Built-in profile. "Projectile" only exists in Unreal's template projects
	CollisionComponent->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	CollisionComponent->OnComponentBeginOverlap.AddDynamic(this, &ABullet::OnOverlapBegin);

	// The collision sphere is what moves, so the picture has to hang off it
	SpriteComponent = CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("Sprite"));
	SpriteComponent->SetupAttachment(CollisionComponent);

	MovementComponent = CreateDefaultSubobject<UProjectileMovementComponent>(TEXT("Movement"));
	MovementComponent->UpdatedComponent = CollisionComponent;
	MovementComponent->InitialSpeed = 0.0f;
	MovementComponent->MaxSpeed = 0.0f;
	MovementComponent->bRotationFollowsVelocity = true;
	MovementComponent->bShouldBounce = false;
	MovementComponent->ProjectileGravityScale = 0.0f;

	static ConstructorHelpers::FObjectFinder<UMaterialInterface> GlowMaterial(TEXT("/Engine/EngineMaterials/EmissiveMeshMaterial.EmissiveMeshMaterial"));
	OrbMaterial = GlowMaterial.Object;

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
	BulletOwner = InOwner;
	Color = InColor;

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

void ABullet::AddOrb(UStaticMesh* Mesh, float Scale)
{
	if (!Mesh)
		return;

	UStaticMeshComponent* Orb = NewObject<UStaticMeshComponent>(this);
	Orb->SetStaticMesh(Mesh);
	Orb->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Orb->SetupAttachment(CollisionComponent);
	Orb->SetRelativeScale3D(FVector(Scale));
	if (UMaterialInstanceDynamic* Glow = UMaterialInstanceDynamic::Create(OrbMaterial, this))
	{
		Glow->SetVectorParameterValue(TEXT("Color"), Color);
		Orb->SetMaterial(0, Glow);
	}
	Orb->RegisterComponent();
}

void ABullet::OnOverlapBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (!OtherActor || OtherActor == GetOwner())
		return;

	if (BulletOwner == TEXT("Player"))
	{
		// Only the body counts: a boss also carries a large arena trigger
		AKaveriEnemy* KaveriEnemy = Cast<AKaveriEnemy>(OtherActor);
		const bool bHitBody = KaveriEnemy && OtherComp == KaveriEnemy->GetCapsuleComponent();

		if (bHitBody || OtherActor->IsA<AEnemyBase>() || OtherActor->IsA<ALevelProp>())
		{
			OtherActor->TakeDamage(FMath::FloorToInt(Damage), FDamageEvent(), nullptr, this);
			if (!bPierces)
			{
				ReturnToPool();
			}
		}
	}
	else if (BulletOwner == TEXT("Enemy"))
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
