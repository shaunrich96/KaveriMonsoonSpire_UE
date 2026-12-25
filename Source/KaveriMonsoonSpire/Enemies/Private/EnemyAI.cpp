#include "EnemyAI.h"
#include "Bullet.h"
#include "KaveriCharacter.h"
#include "Kismet/GameplayStatics.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "PaperSpriteComponent.h"
#include "PlaceholderShape.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

AEnemyAI::AEnemyAI()
{
	PrimaryActorTick.bCanEverTick = true;

	EnemyBulletClass = ABullet::StaticClass();
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	DefaultBulletMesh = SphereMesh.Object;

	GetCharacterMovement()->bCanWalkOffLedges = false;

	// A little behind Kaveri, so she is never hidden
	Sprite = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Sprite"));
	Sprite->SetupAttachment(GetRootComponent());
	Sprite->SetRelativeLocation(FVector(0.0f, -3.0f, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
	Sprite->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Sprite->SetGenerateOverlapEvents(false);

	auto AddFlipbooks = [this](const TCHAR* Enemy, std::initializer_list<const TCHAR*> Anims)
	{
		for (const TCHAR* Anim : Anims)
		{
			const FString Name = FString::Printf(TEXT("%s_%s"), Enemy, Anim);
			const FString Path = FString::Printf(TEXT("/Game/Enemies/Flipbooks/FB_%s.FB_%s"), *Name, *Name);
			Flipbooks.Add(FName(*Name), TSoftObjectPtr<UPaperFlipbook>(FSoftObjectPath(Path)));
		}
	};
	AddFlipbooks(TEXT("Imp"), { TEXT("Idle"), TEXT("Move"), TEXT("Attack"), TEXT("Hit"), TEXT("Defeat") });
	AddFlipbooks(TEXT("Guard"), { TEXT("Idle"), TEXT("Move"), TEXT("Attack"), TEXT("Hit"), TEXT("Defeat") });
	AddFlipbooks(TEXT("Spirit"), { TEXT("Idle"), TEXT("Attack"), TEXT("Hit"), TEXT("Defeat") });
	AddFlipbooks(TEXT("Cultist"), { TEXT("Idle"), TEXT("Attack"), TEXT("Hit"), TEXT("Defeat") });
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
	LoadFlipbooks(); // first, because the plain shape hides if there is a picture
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
	if (IsStunned())
	{
		ShootTimer = 0.0f; // it has to start its attack over
		AttackTimeLeft = 0.0f;
	}
	else
	{
		ShootTimer += DeltaSeconds;
	}
	UpdateAnim(DeltaSeconds);
}

void AEnemyAI::LoadFlipbooks()
{
	if (PlaceholderShape::HasArt(this, Placeholder))
		return;

	const FString Enemy = StaticEnum<EEnemyType>()->GetNameStringByValue(static_cast<int64>(EnemyType));
	for (const EEnemyAnim Anim : { EEnemyAnim::Idle, EEnemyAnim::Move, EEnemyAnim::Attack, EEnemyAnim::Hit, EEnemyAnim::Defeat })
	{
		const FName Name(*(Enemy + TEXT("_") + StaticEnum<EEnemyAnim>()->GetNameStringByValue(static_cast<int64>(Anim))));
		const TSoftObjectPtr<UPaperFlipbook>* Path = Flipbooks.Find(Name);
		if (UPaperFlipbook* Flipbook = Path ? Path->LoadSynchronous() : nullptr)
		{
			LoadedFlipbooks.Add(Anim, Flipbook);
		}
	}

	Sprite->SetRelativeScale3D(FVector(SpritePixelScale));
	if (EnemyType == EEnemyType::Spirit)
	{
		PlaceholderShape::MakeSeeThrough(Sprite); // thin smoke and hair
	}
	PlayAnim(EEnemyAnim::Idle);
}

void AEnemyAI::PlayAnim(EEnemyAnim Anim)
{
	CurrentAnim = Anim;

	UPaperFlipbook* const* Found = LoadedFlipbooks.Find(Anim);
	if (!Found && Anim == EEnemyAnim::Move)
	{
		Found = LoadedFlipbooks.Find(EEnemyAnim::Idle);
	}
	if (!Found)
		return;

	const bool bLoops = Anim == EEnemyAnim::Idle || Anim == EEnemyAnim::Move;
	if (Sprite->GetFlipbook() != *Found || !bLoops)
	{
		Sprite->SetFlipbook(*Found);
		Sprite->SetLooping(bLoops);
		Sprite->PlayFromStart();
	}
}

void AEnemyAI::UpdateAnim(float DeltaSeconds)
{
	const bool bWasAttacking = IsAttacking();
	AttackTimeLeft = FMath::Max(0.0f, AttackTimeLeft - DeltaSeconds);
	const bool bShotIsNear = ShootTimer >= ShootInterval - AttackLeadTime && ShootTimer < ShootInterval;
	if (!bWasAttacking && bShotIsNear && Player)
	{
		AttackTimeLeft = AttackTime;
		PlayAnim(EEnemyAnim::Attack);
	}

	const float Speed = GetVelocity().X;
	const bool bWalking = EnemyType != EEnemyType::Spirit && FMath::Abs(Speed) > 10.0f;
	const bool bBusy = IsAttacking() || (CurrentAnim == EEnemyAnim::Hit && Sprite->IsPlaying());
	if (!bBusy)
	{
		PlayAnim(bWalking ? EEnemyAnim::Move : EEnemyAnim::Idle);
	}

	// Drawn facing left. It looks where it walks, and at her when it stands or attacks
	float Facing = 0.0f;
	if (bWalking && !IsAttacking())
		Facing = Speed;
	else if (Player)
		Facing = Player->GetActorLocation().X - GetActorLocation().X;
	if (FMath::Abs(Facing) > 5.0f)
	{
		Sprite->SetRelativeRotation(FRotator(0.0f, Facing > 0.0f ? 180.0f : 0.0f, 0.0f));
	}
}

float AEnemyAI::TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	const bool bWasDead = bIsDead;
	const float Taken = Super::TakeDamage(Amount, DamageEvent, EventInstigator, DamageCauser);
	if (bWasDead)
		return Taken;

	if (!bIsDead)
	{
		PlayAnim(EEnemyAnim::Hit);
	}
	else if (LoadedFlipbooks.Contains(EEnemyAnim::Defeat))
	{
		PlayAnim(EEnemyAnim::Defeat);
		SetLifeSpan(Sprite->GetFlipbookLength());
	}
	return Taken;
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
	// It stands still to attack
	if (IsAttacking())
	{
		BlockedTime = 0.0f;
		return;
	}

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
			Bullet->AddOrb(DefaultBulletMesh, 0.3f);
		}
	}
}

void AEnemyAI::FlipSprite()
{
	if (UPaperSpriteComponent* OwnPicture = FindComponentByClass<UPaperSpriteComponent>())
	{
		OwnPicture->SetRelativeScale3D(Direction < 0 ? FVector(-1.0f, 1.0f, 1.0f) : FVector(1.0f, 1.0f, 1.0f));
	}
}
