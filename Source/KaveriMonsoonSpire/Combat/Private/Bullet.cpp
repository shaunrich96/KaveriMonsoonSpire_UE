#include "Bullet.h"
#include "AudioManager.h"
#include "EnemyBase.h"
#include "EnemyShot.h"
#include "LevelTiles.h"
#include "LevelTraps.h"
#include "WeaponEffect.h"
#include "KaveriEnemy.h"
#include "KaveriCharacter.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SphereComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Engine/World.h"
#include "EngineUtils.h"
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

	// Two pictures at the same depth cut black holes into each other where they overlap
	static int32 Turn = 0;
	LookDepth += 0.1f * (Turn++ % 8);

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
	Start = LastLocation = CollisionComponent->GetComponentLocation();

	if (MovementComponent)
	{
		MovementComponent->Velocity = Direction * Speed;
	}
}

void ABullet::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	for (const TWeakObjectPtr<UPrimitiveComponent>& Touched : TouchedAtStart)
	{
		if (Touched.IsValid() && !IsActorBeingDestroyed())
			Touch(Touched->GetOwner(), Touched.Get());
	}
	TouchedAtStart.Empty();
	if (IsActorBeingDestroyed())
		return;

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

	// The enemies' shots end out of sight too. The margin is wider than the largest of them
	if (BulletOwner == TEXT("Enemy") && FEnemyShot::GetDistanceOffScreen(this, CollisionComponent->GetComponentLocation().X) > 60.0f)
	{
		ReturnToPool();
		return;
	}

	UpdateRange();
	if (IsActorBeingDestroyed())
		return;

	if (Look)
	{
		// Every frame, because the picture turns with the shot
		LookLift = FMath::Max(0.0f, LookLift - 160.0f * DeltaSeconds);
		Look->SetWorldLocation(CollisionComponent->GetComponentLocation() + FVector(0.0f, LookDepth, LookLift));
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
			Break();
			return;
		}
	}
	else if (Motion == EBulletMotion::Roll)
	{
		UpdateRoll(DeltaSeconds);
	}
	else if (Motion == EBulletMotion::Weave)
	{
		constexpr float Width = 24.0f;
		constexpr float Pace = 8.0f;
		const FVector Across(-Direction.Z, 0.0f, Direction.X);
		MovementComponent->Velocity = Direction * Speed + Across * (Width * Pace * FMath::Cos(Pace * Timer));
	}
	else if (Motion == EBulletMotion::Home)
	{
		UpdateHome(DeltaSeconds);
	}

	if (IsActorBeingDestroyed())
		return;

	if (bStopsAtWalls && HasLanded(LastLocation))
	{
		Break();
		return;
	}

	if (BulletOwner == TEXT("Player"))
	{
		DestroyEnemyShots();
	}
	LastLocation = CollisionComponent->GetComponentLocation();
}

void ABullet::DestroyEnemyShots()
{
	// Forgiving, because two small shots rarely meet head on
	constexpr float Margin = 16.0f;
	const FVector Here = CollisionComponent->GetComponentLocation();

	for (TActorIterator<ABullet> It(GetWorld()); It; ++It)
	{
		ABullet* Shot = *It;
		if (Shot->BulletOwner != TEXT("Enemy") || Shot->bUnbreakable)
			continue;

		// How close they came during this frame, seen from the enemy's shot
		const FVector Before = LastLocation - Shot->LastLocation;
		const FVector Now = Here - Shot->CollisionComponent->GetComponentLocation();
		const float Reach = CollisionComponent->GetScaledSphereRadius() + Shot->CollisionComponent->GetScaledSphereRadius() + Margin;
		if (FMath::PointDistToSegment(FVector::ZeroVector, Before, Now) < Reach)
		{
			AAudioManager::PlayAt(this, TEXT("ShotBlocked"), Here);
			Shot->Break(); // hers flies on
		}
	}
}

void ABullet::UpdateRoll(float DeltaSeconds)
{
	const float Radius = CollisionComponent->GetScaledSphereRadius();
	const float Way = Direction.X < 0.0f ? -1.0f : 1.0f;
	const FVector Here = CollisionComponent->GetComponentLocation();

	FCollisionQueryParams Params(SCENE_QUERY_STAT(BulletRolling), false, this);
	Params.AddIgnoredActor(GetOwner());
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByChannel(Hit, Here, Here + FVector(Way * Radius, 0.0f, 0.0f), ECC_Visibility, Params) && !Cast<ALevelProp>(Hit.GetActor()))
	{
		Break();
		return;
	}
	if (IsOnSpikes())
	{
		Break();
		return;
	}

	FVector Velocity(Way * Speed, 0.0f, MovementComponent->Velocity.Z);
	const float Drop = FMath::Max(12.0f, -Velocity.Z * DeltaSeconds);
	if (Velocity.Z <= 0.0f && GetWorld()->LineTraceSingleByChannel(Hit, Here, Here - FVector(0.0f, 0.0f, Radius + Drop), ECC_Visibility, Params) && !Cast<ALevelProp>(Hit.GetActor()))
	{
		CollisionComponent->SetWorldLocation(FVector(Here.X, Here.Y, Hit.ImpactPoint.Z + Radius));
		Velocity.Z = 0.0f;
	}
	else
	{
		Velocity.Z += GetWorld()->GetGravityZ() * ArcGravityScale * DeltaSeconds;
	}
	MovementComponent->Velocity = Velocity;
}

bool ABullet::IsOnSpikes() const
{
	const FVector Here = CollisionComponent->GetComponentLocation();
	const float Radius = CollisionComponent->GetScaledSphereRadius();

	// The spikes of a pit stand about this high on its floor
	constexpr float PitSpikes = 60.0f;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(BulletSpikes), false, this);
	Params.AddIgnoredActor(GetOwner());
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByChannel(Hit, Here, Here - FVector(0.0f, 0.0f, Radius + PitSpikes), ECC_Visibility, Params) && Cast<ASpikePit>(Hit.GetActor()))
		return true;

	for (TActorIterator<ASpikes> It(GetWorld()); It; ++It)
	{
		if (It->IsDangerous() && FMath::PointBoxIntersection(Here, It->HurtBox->Bounds.GetBox().ExpandBy(FVector(Radius * 0.7f, 100.0f, Radius * 0.7f))))
			return true;
	}
	return false;
}

void ABullet::UpdateHome(float DeltaSeconds)
{
	constexpr float HomingTime = 2.0f;
	constexpr float DegreesPerSecond = 100.0f; // slow enough to be led past her
	const AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0));
	if (Timer > HomingTime || !Kaveri || Kaveri->IsDead())
		return;

	const FVector ToHer = Kaveri->GetActorLocation() - CollisionComponent->GetComponentLocation();
	const FVector& Velocity = MovementComponent->Velocity;
	const float Heading = FMath::RadiansToDegrees(FMath::Atan2(Velocity.Z, Velocity.X));
	const float Wanted = FMath::RadiansToDegrees(FMath::Atan2(ToHer.Z, ToHer.X));
	const float Turn = FMath::Clamp(FMath::FindDeltaAngleDegrees(Heading, Wanted), -DegreesPerSecond * DeltaSeconds, DegreesPerSecond * DeltaSeconds);
	const float Radians = FMath::DegreesToRadians(Heading + Turn);
	MovementComponent->Velocity = Speed * FVector(FMath::Cos(Radians), 0.0f, FMath::Sin(Radians));
}

void ABullet::SetPointsAhead(bool bPointsAhead)
{
	MovementComponent->bRotationFollowsVelocity = bPointsAhead;
	if (!bPointsAhead)
	{
		CollisionComponent->SetWorldRotation(FRotator(0.0f, Direction.X < 0.0f ? 180.0f : 0.0f, 0.0f));
	}
}

void ABullet::Break()
{
	PlayHitEffect(CollisionComponent->GetComponentLocation());
	ReturnToPool();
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
	LookScale = Scale;
	Look->SetWorldLocation(CollisionComponent->GetComponentLocation() + FVector(0.0f, LookDepth, Lift));
}

void ABullet::SetMotion(EBulletMotion InMotion, float InLifetime, float Size)
{
	Motion = InMotion;
	Lifetime = InLifetime;
	SetLifeSpan(InLifetime + 0.5f);
	CollisionComponent->SetSphereRadius(Size);

	MovementComponent->ProjectileGravityScale = Motion == EBulletMotion::Arc ? ArcGravityScale : 0.0f;
	if (Motion == EBulletMotion::Orbit)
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
	bComingBack |= Timer >= OutwardTime || (Range > 0.0f && GetDistanceFlown() >= Range);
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

float ABullet::GetDistanceFlown() const
{
	const FVector Way = CollisionComponent->GetComponentLocation() - Start;
	return Motion == EBulletMotion::Arc ? FMath::Abs(Way.X) : Way.Size(); // what is poured from high up still reaches the floor
}

void ABullet::UpdateRange()
{
	if (Range <= 0.0f || Motion == EBulletMotion::Return || Motion == EBulletMotion::Orbit)
		return;

	constexpr float FadeOver = 90.0f;
	const float Left = Range - GetDistanceFlown();
	if (Left <= 0.0f)
	{
		ReturnToPool();
	}
	else if (Look)
	{
		Look->SetRelativeScale3D(FVector(LookScale * FMath::Clamp(Left / FadeOver, 0.2f, 1.0f)));
	}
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
	AWeaponEffect::Play(GetWorld(), HitEffect, Location, HitEffectScale);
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
	if (BulletOwner.IsEmpty())
	{
		// Close to her target a shot appears inside it, before Initialize. It counts on the first tick
		TouchedAtStart.Add(OtherComp);
		return;
	}
	Touch(OtherActor, OtherComp);
}

void ABullet::Touch(AActor* OtherActor, UPrimitiveComponent* OtherComp)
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
			Break();
		}
	}
}

void ABullet::ReturnToPool()
{
	Destroy();
}
