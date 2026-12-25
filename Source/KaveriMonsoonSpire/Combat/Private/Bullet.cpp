#include "Bullet.h"
#include "EnemyBase.h"
#include "LevelTiles.h"
#include "WeaponEffect.h"
#include "KaveriEnemy.h"
#include "KaveriCharacter.h"
#include "Components/CapsuleComponent.h"
#include "Components/SphereComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Engine/World.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "PaperSpriteComponent.h"
#include "Camera/PlayerCameraManager.h"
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
		return;
	}

	// What circles her stays, also where she stands close to the edge of the screen at the end of a level
	if (BulletOwner == TEXT("Player") && Motion != EBulletMotion::Orbit && HasLeftScreen())
	{
		ReturnToPool();
		return;
	}

	if (Look && LookLift > 0.0f)
	{
		LookLift = FMath::Max(0.0f, LookLift - 160.0f * DeltaSeconds);
		Look->SetWorldLocation(CollisionComponent->GetComponentLocation() + FVector(0.0f, 4.0f, LookLift));
	}

	if (Motion == EBulletMotion::Return)
	{
		UpdateReturn(DeltaSeconds);
	}
	else if (Motion == EBulletMotion::Orbit)
	{
		UpdateOrbit(DeltaSeconds);
	}
	else if (Motion == EBulletMotion::Arc)
	{
		const FVector Here = CollisionComponent->GetComponentLocation();
		if (HasLanded(Here - MovementComponent->Velocity * DeltaSeconds))
		{
			PlayHitEffect(Here);
			ReturnToPool();
		}
	}
}

void ABullet::SetLook(UPaperFlipbook* Flipbook, float Scale, float Lift)
{
	if (!Flipbook)
		return;

	Look = NewObject<UPaperFlipbookComponent>(this);
	Look->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Look->SetGenerateOverlapEvents(false);
	Look->SetupAttachment(CollisionComponent);
	Look->SetFlipbook(Flipbook);
	Look->SetRelativeScale3D(FVector(Scale));
	Look->RegisterComponent();
	LookLift = Lift;
	Look->SetWorldLocation(CollisionComponent->GetComponentLocation() + FVector(0.0f, 4.0f, Lift)); // in front of the characters
}

void ABullet::SetMotion(EBulletMotion InMotion, float InLifetime, float Size)
{
	Motion = InMotion;
	Lifetime = InLifetime;
	SetLifeSpan(InLifetime + 0.5f);
	CollisionComponent->SetSphereRadius(Size);

	if (Motion == EBulletMotion::Arc)
	{
		MovementComponent->ProjectileGravityScale = 1.6f;
	}
	else if (Motion == EBulletMotion::Orbit)
	{
		MovementComponent->StopMovementImmediately();
		MovementComponent->Deactivate();
	}
}

void ABullet::SetOrbit(float Radius, float StartAngle)
{
	OrbitRadius = Radius;
	OrbitAngle = StartAngle;
	UpdateOrbit(0.0f);
}

void ABullet::UpdateOrbit(float DeltaSeconds)
{
	if (!GetOwner())
	{
		ReturnToPool();
		return;
	}

	// A little above her middle, so that the lowest one clears the floor
	OrbitAngle += 300.0f * DeltaSeconds;
	const float Radians = FMath::DegreesToRadians(OrbitAngle);
	CollisionComponent->SetWorldLocation(GetOwner()->GetActorLocation() + FVector(0.0f, 0.0f, 28.0f) + OrbitRadius * FVector(FMath::Cos(Radians), 0.0f, -FMath::Sin(Radians)));
}

void ABullet::UpdateReturn(float DeltaSeconds)
{
	constexpr float OutwardTime = 0.32f;
	bComingBack |= Timer >= OutwardTime;
	if (!bComingBack || !GetOwner())
		return;

	const FVector ToOwner = GetOwner()->GetActorLocation() - CollisionComponent->GetComponentLocation();
	if (ToOwner.Size() < 50.0f)
	{
		ReturnToPool(); // caught
		return;
	}
	MovementComponent->Velocity = FMath::VInterpConstantTo(MovementComponent->Velocity, ToOwner.GetSafeNormal() * Speed, DeltaSeconds, Speed * 9.0f);
}

bool ABullet::HasLeftScreen() const
{
	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Camera)
		return false;

	const FMinimalViewInfo& View = Camera->GetCameraCacheView();
	constexpr float Margin = 40.0f; // about half an enemy: enough of it must be in view
	return View.ProjectionMode == ECameraProjectionMode::Orthographic
		&& FMath::Abs(CollisionComponent->GetComponentLocation().X - View.Location.X) > View.OrthoWidth * 0.5f - Margin;
}

bool ABullet::HasLanded(const FVector& From) const
{
	FCollisionQueryParams Params(SCENE_QUERY_STAT(BulletLanding), false, this);
	Params.AddIgnoredActor(GetOwner());
	FHitResult Hit;
	return GetWorld()->LineTraceSingleByChannel(Hit, From, CollisionComponent->GetComponentLocation(), ECC_Visibility, Params)
		&& !Cast<ALevelProp>(Hit.GetActor()); // a pot takes the hit itself
}

void ABullet::PlayHitEffect(const FVector& Location)
{
	AWeaponEffect::Play(GetWorld(), HitEffect, Location, 0.6f);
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
			PlayHitEffect(CollisionComponent->GetComponentLocation());
			if (!bPierces)
			{
				if (Motion == EBulletMotion::Return)
				{
					// Spent, but it still flies back to her hand
					CollisionComponent->SetCollisionEnabled(ECollisionEnabled::NoCollision);
					bComingBack = true;
				}
				else
				{
					ReturnToPool();
				}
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
