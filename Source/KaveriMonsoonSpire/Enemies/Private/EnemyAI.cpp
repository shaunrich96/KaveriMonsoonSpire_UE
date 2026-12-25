#include "EnemyAI.h"
#include "Bullet.h"
#include "EnemyShot.h"
#include "LevelTraps.h"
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
#include "Engine/DamageEvents.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

AEnemyAI::AEnemyAI()
{
	PrimaryActorTick.bCanEverTick = true;

	EnemyBulletClass = ABullet::StaticClass();
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	DefaultBulletMesh = SphereMesh.Object;

	GetCharacterMovement()->bCanWalkOffLedges = false;
	// Unreal lets a character stand with only its side on a ledge, which looks like hanging in the air. Pushed that far, it falls
	GetCharacterMovement()->PerchRadiusThreshold = GetCapsuleComponent()->GetUnscaledCapsuleRadius();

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
	ShotArt = FEnemyShot::LoadArt();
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

	if (FellIntoPit())
	{
		TakeDamage(CurrentHp, FDamageEvent(), nullptr, nullptr);
		return;
	}

	// The base class Tick already runs UpdateAI
	if (IsStunned())
	{
		ShootTimer = 0.0f; // it has to start its attack over
		AttackTimeLeft = 0.0f;
	}
	else
	{
		ShootTimer += DeltaSeconds;

		// She has to be able to see an attack coming, so it waits until it is on the screen
		if (FEnemyShot::GetDistanceOffScreen(this, GetActorLocation().X) > 0.0f)
		{
			ShootTimer = FMath::Min(ShootTimer, ShootInterval * 0.5f);
		}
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

	// Turn before its feet leave the floor
	if (GetCharacterMovement()->IsMovingOnGround() && !HasFloorAhead(NewDirection))
	{
		NewDirection = -NewDirection;
		if (!HasFloorAhead(NewDirection))
			return; // no room to walk at all
	}

	// Also turn at walls, where it stops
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

bool AEnemyAI::HasFloorAhead(int32 Way) const
{
	const UCapsuleComponent* Body = GetCapsuleComponent();
	const FVector Ahead = GetActorLocation() + FVector(Way * Body->GetScaledCapsuleRadius(), 0.0f, 0.0f);
	const float Down = Body->GetScaledCapsuleHalfHeight() + GetCharacterMovement()->MaxStepHeight;
	FHitResult Hit;
	return GetWorld()->LineTraceSingleByChannel(Hit, Ahead, Ahead - FVector(0.0f, 0.0f, Down), ECC_Pawn, FCollisionQueryParams(SCENE_QUERY_STAT(EnemyFloor), false, this));
}

bool AEnemyAI::FellIntoPit() const
{
	return GetCharacterMovement()->IsMovingOnGround() && Cast<ASpikePit>(GetCharacterMovement()->CurrentFloor.HitResult.GetActor());
}

void AEnemyAI::ImpBehavior()
{
	Patrol(GetWorld()->GetDeltaSeconds());

	if (ShootTimer >= ShootInterval && Player)
	{
		ThrowEmber();
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::GuardBehavior()
{
	Patrol(GetWorld()->GetDeltaSeconds());

	if (ShootTimer >= ShootInterval && Player)
	{
		SlamMace();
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
		if (++AttackCount % 2 == 1)
			ShootRadial(8);
		else
			ShootHoming(3);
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

void AEnemyAI::ThrowEmber()
{
	SpawnBullet(EEnemyShot::Ember, FEnemyShot::GetLobVelocity(GetWorld(), GetMuzzle(), Player->GetActorLocation(), BulletSpeed));
}

void AEnemyAI::SlamMace()
{
	// The blow sends a wheel rolling at her. If she is on another floor, it knocks a rock loose instead
	const FVector ToHer = Player->GetActorLocation() - GetActorLocation();
	if (FMath::Abs(ToHer.Z) < 150.0f)
		SpawnBullet(EEnemyShot::Wheel, FVector(ToHer.X < 0.0f ? -1.0f : 1.0f, 0.0f, 0.0f) * BulletSpeed * 0.85f);
	else
		SpawnBullet(EEnemyShot::Boulder, FEnemyShot::GetLobVelocity(GetWorld(), GetMuzzle(), Player->GetActorLocation(), BulletSpeed));
}

void AEnemyAI::ShootRadial(int32 Count)
{
	for (int32 i = 0; i < Count; ++i)
	{
		// Pitch, not yaw: shots must stay in the side-on play plane
		SpawnBullet(EEnemyShot::Wisp, FRotator(360.0f / Count * i, 0.0f, 0.0f).RotateVector(FVector::ForwardVector) * BulletSpeed);
	}
}

void AEnemyAI::ShootHoming(int32 Count)
{
	// They rise from it in a fan before they turn after her
	for (int32 i = 0; i < Count; ++i)
	{
		const float Angle = 90.0f + (i - (Count - 1) / 2.0f) * 45.0f;
		if (ABullet* Wisp = SpawnBullet(EEnemyShot::Wisp, FRotator(Angle, 0.0f, 0.0f).RotateVector(FVector::ForwardVector) * BulletSpeed * 0.7f))
		{
			Wisp->SetMotion(EBulletMotion::Home, 3.5f, 12.0f);
		}
	}
}

void AEnemyAI::ShootBurst(int32 Count)
{
	const FVector ToHer = Player->GetActorLocation() - GetMuzzle();
	const float BaseAngle = FMath::RadiansToDegrees(FMath::Atan2(ToHer.Z, ToHer.X));

	for (int32 i = 0; i < Count; ++i)
	{
		const float Angle = BaseAngle + (i - (Count - 1) / 2.0f) * 12.0f;
		SpawnBullet(EEnemyShot::Eclipse, FRotator(Angle, 0.0f, 0.0f).RotateVector(FVector::ForwardVector) * BulletSpeed);
	}
}

FVector AEnemyAI::GetMuzzle() const
{
	if (FirePoint && FirePoint != GetRootComponent())
		return FirePoint->GetComponentLocation(); // set in a Blueprint

	// Where the attack picture has the hand, the mace, the heart and the lamp staff: ahead of its middle, and above it
	FVector2D Offset = FVector2D::ZeroVector;
	switch (EnemyType)
	{
	case EEnemyType::Imp: Offset = FVector2D(64.0f, -27.0f); break;
	case EEnemyType::Guard: Offset = FVector2D(95.0f, -46.0f); break;
	case EEnemyType::Spirit: Offset = FVector2D(11.0f, 61.0f); break;
	case EEnemyType::Cultist: Offset = FVector2D(-28.0f, 88.0f); break;
	default: break;
	}

	// Never past her, or she could stand inside its reach unharmed
	const float ToHer = Player ? Player->GetActorLocation().X - GetActorLocation().X : 0.0f;
	return GetActorLocation() + FVector(FMath::Min(Offset.X, FMath::Abs(ToHer)) * (ToHer > 0.0f ? 1.0f : -1.0f), 0.0f, Offset.Y);
}

ABullet* AEnemyAI::SpawnBullet(EEnemyShot Kind, const FVector& Velocity)
{
	if (!EnemyBulletClass || !GetWorld())
		return nullptr;

	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = this;
	SpawnParams.Instigator = GetInstigator();

	const FVector Dir = Velocity.GetSafeNormal();
	ABullet* Bullet = GetWorld()->SpawnActor<ABullet>(EnemyBulletClass, GetMuzzle(), Dir.Rotation(), SpawnParams);
	if (Bullet)
	{
		Bullet->Initialize(Dir, Velocity.Size(), BulletDamage, false, FLinearColor::Red, TEXT("Enemy"));
		if (EnemyBulletClass == ABullet::StaticClass() && !FEnemyShot::Dress(Bullet, Kind))
		{
			Bullet->AddOrb(DefaultBulletMesh, 0.3f);
		}
	}
	return Bullet;
}

void AEnemyAI::FlipSprite()
{
	if (UPaperSpriteComponent* OwnPicture = FindComponentByClass<UPaperSpriteComponent>())
	{
		OwnPicture->SetRelativeScale3D(Direction < 0 ? FVector(-1.0f, 1.0f, 1.0f) : FVector(1.0f, 1.0f, 1.0f));
	}
}
