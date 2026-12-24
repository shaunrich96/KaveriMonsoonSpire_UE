#include "EnemyAI.h"
#include "Bullet.h"
#include "KaveriCharacter.h"
#include "Kismet/GameplayStatics.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "PaperSpriteComponent.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

AEnemyAI::AEnemyAI()
{
	PrimaryActorTick.bCanEverTick = true;

	EnemyBulletClass = ABullet::StaticClass();
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	DefaultBulletMesh = SphereMesh.Object;

	GetCharacterMovement()->bCanWalkOffLedges = false;
}

FLinearColor AEnemyAI::GetPlaceholderColor() const
{
	switch (EnemyType)
	{
	case EEnemyType::Imp:
		return FLinearColor(0.85f, 0.25f, 0.1f, 1.0f);
	case EEnemyType::Guard:
		return FLinearColor(0.5f, 0.45f, 0.3f, 1.0f);
	case EEnemyType::Spirit:
		return FLinearColor(0.4f, 0.75f, 0.85f, 1.0f);
	case EEnemyType::Cultist:
		return FLinearColor(0.45f, 0.15f, 0.55f, 1.0f);
	default:
		return Super::GetPlaceholderColor();
	}
}

void AEnemyAI::BeginPlay()
{
	Super::BeginPlay();
	StartPosition = GetActorLocation();
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	if (EnemyType == EEnemyType::Spirit)
	{
		GetCharacterMovement()->GravityScale = 0.0f; // it floats
	}

	if (!Player)
	{
		if (AKaveriCharacter* PC = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
		{
			Player = PC;
		}
	}

	if (!FirePoint)
	{
		FirePoint = FindComponentByClass<USceneComponent>();
		if (!FirePoint)
			FirePoint = GetRootComponent();
	}
}

void AEnemyAI::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (bIsDead)
		return;

	// The base class Tick already runs UpdateAI
	ShootTimer += DeltaSeconds;
}

void AEnemyAI::UpdateAI()
{
	switch (EnemyType)
	{
	case EEnemyType::Imp:
		ImpBehavior();
		break;
	case EEnemyType::Guard:
		GuardBehavior();
		break;
	case EEnemyType::Spirit:
		SpiritBehavior();
		break;
	case EEnemyType::Cultist:
		CultistBehavior();
		break;
	default:
		break;
	}
}

void AEnemyAI::Patrol(float DeltaSeconds)
{
	// Set from the side it is on, not flipped, so one long frame can't leave it turning back and forth outside its range
	const float Offset = GetActorLocation().X - StartPosition.X;
	int32 NewDirection = Direction;
	if (Offset > PatrolDistance)
		NewDirection = -1;
	else if (Offset < -PatrolDistance)
		NewDirection = 1;

	// Also turn at walls and ledges, where it stops
	BlockedTime = FMath::Abs(GetVelocity().X) < 5.0f ? BlockedTime + DeltaSeconds : 0.0f;
	if (BlockedTime > 0.25f)
	{
		NewDirection = -Direction;
		BlockedTime = 0.0f;
	}

	if (NewDirection != Direction)
	{
		Direction = NewDirection;
		FlipSprite();
	}
	AddMovementInput(FVector(1.0f, 0.0f, 0.0f), Direction);
}

void AEnemyAI::ImpBehavior()
{
	Patrol(GetWorld()->GetDeltaSeconds());

	if (ShootTimer >= ShootInterval && Player)
	{
		ShootAtPlayer();
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::GuardBehavior()
{
	Patrol(GetWorld()->GetDeltaSeconds());

	if (ShootTimer >= ShootInterval && Player)
	{
		ShootAtPlayer();
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::SpiritBehavior()
{
	float Time = GetWorld()->GetTimeSeconds();
	float OffsetX = FMath::Sin(Time * 2.0f) * 80.0f;
	float OffsetZ = FMath::Cos(Time * 1.5f) * 40.0f;
	SetActorLocation(StartPosition + FVector(OffsetX, 0.0f, OffsetZ));

	if (ShootTimer >= ShootInterval)
	{
		ShootRadial(8);
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::CultistBehavior()
{
	if (ShootTimer >= ShootInterval && Player)
	{
		ShootBurst(3);
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::ShootAtPlayer()
{
	if (!EnemyBulletClass || !FirePoint || !Player)
		return;

	FVector Dir = (Player->GetActorLocation() - FirePoint->GetComponentLocation()).GetSafeNormal();
	SpawnBullet(Dir);
}

void AEnemyAI::ShootRadial(int32 Count)
{
	if (!EnemyBulletClass || !FirePoint)
		return;

	for (int32 i = 0; i < Count; ++i)
	{
		// Pitch, not yaw: shots must stay in the side-on play plane
		float Angle = (360.0f / Count) * i;
		FRotator Rot(Angle, 0.0f, 0.0f);
		FVector Dir = Rot.RotateVector(FVector(1.0f, 0.0f, 0.0f));
		SpawnBullet(Dir);
	}
}

void AEnemyAI::ShootBurst(int32 Count)
{
	if (!EnemyBulletClass || !FirePoint || !Player)
		return;

	FVector BaseDir = (Player->GetActorLocation() - FirePoint->GetComponentLocation()).GetSafeNormal();
	float BaseAngle = FMath::Atan2(BaseDir.Z, BaseDir.X) * 180.0f / PI;

	for (int32 i = 0; i < Count; ++i)
	{
		float Angle = BaseAngle + (i - 1) * 12.0f;
		FRotator Rot(Angle, 0.0f, 0.0f);
		FVector Dir = Rot.RotateVector(FVector(1.0f, 0.0f, 0.0f));
		SpawnBullet(Dir);
	}
}

void AEnemyAI::SpawnBullet(FVector Dir)
{
	if (!EnemyBulletClass || !GetWorld())
		return;

	FVector SpawnLoc = FirePoint ? FirePoint->GetComponentLocation() : GetActorLocation();

	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = this;
	SpawnParams.Instigator = GetInstigator();

	ABullet* Bullet = GetWorld()->SpawnActor<ABullet>(EnemyBulletClass, SpawnLoc, Dir.Rotation(), SpawnParams);
	if (Bullet)
	{
		Bullet->Initialize(Dir, BulletSpeed, BulletDamage, false, FLinearColor::Red, TEXT("Enemy"));
		if (EnemyBulletClass == ABullet::StaticClass())
		{
			Bullet->AddOrb(DefaultBulletMesh, 0.2f);
		}
	}
}

void AEnemyAI::FlipSprite()
{
	if (UPaperSpriteComponent* Sprite = FindComponentByClass<UPaperSpriteComponent>())
	{
		Sprite->SetRelativeScale3D(Direction < 0 ? FVector(-1.0f, 1.0f, 1.0f) : FVector(1.0f, 1.0f, 1.0f));
	}
}
