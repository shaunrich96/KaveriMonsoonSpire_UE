#include "EnemyAI.h"
#include "Bullet.h"
#include "KaveriCharacter.h"
#include "Kismet/GameplayStatics.h"
#include "Components/SceneComponent.h"
#include "PaperSpriteComponent.h"
#include "Engine/World.h"

AEnemyAI::AEnemyAI()
{
	PrimaryActorTick.bCanEverTick = true;
}

void AEnemyAI::BeginPlay()
{
	Super::BeginPlay();
	StartPosition = GetActorLocation();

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

void AEnemyAI::ImpBehavior()
{
	FVector NewLoc = GetActorLocation();
	NewLoc.X += MoveSpeed * Direction * GetWorld()->DeltaTimeSeconds;
	SetActorLocation(NewLoc);

	if (FMath::Abs(NewLoc.X - StartPosition.X) > PatrolDistance)
	{
		Direction *= -1;
		FlipSprite();
	}

	if (ShootTimer >= ShootInterval && Player)
	{
		ShootAtPlayer();
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::GuardBehavior()
{
	FVector NewLoc = GetActorLocation();
	NewLoc.X += MoveSpeed * Direction * GetWorld()->DeltaTimeSeconds;
	SetActorLocation(NewLoc);

	if (FMath::Abs(NewLoc.X - StartPosition.X) > PatrolDistance)
	{
		Direction *= -1;
		FlipSprite();
	}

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
	}
}

void AEnemyAI::FlipSprite()
{
	if (UPaperSpriteComponent* Sprite = FindComponentByClass<UPaperSpriteComponent>())
	{
		Sprite->SetRelativeScale3D(Direction < 0 ? FVector(-1.0f, 1.0f, 1.0f) : FVector(1.0f, 1.0f, 1.0f));
	}
}
