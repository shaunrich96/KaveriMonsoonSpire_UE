#include "EnemyAI.h"
#include "AudioManager.h"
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

const FName AEnemyAI::SummonedTag(TEXT("Summoned"));

namespace
{
	// The enemies of levels 11 to 50. What the levels add to make them harder comes on top of these numbers
	struct FEnemyKind
	{
		EEnemyType Type;
		float Radius;
		float HalfHeight;
		int32 Hp;
		int32 Raindrops;
		float MoveSpeed;
		float ShootInterval;
		float BulletSpeed;
		FVector2D Muzzle;     // where its shots leave, ahead of its middle and above it
		bool bFloats = false;
		bool bPasses = false; // she isn't stopped by its body, only hurt
	};

	const FEnemyKind Kinds[] = {
		{ EEnemyType::JalaPishacha, 38.0f, 56.0f, 2, 2, 130.0f, 2.2f, 400.0f, FVector2D(50.0f, 8.0f) },
		{ EEnemyType::Naga, 34.0f, 88.0f, 2, 2, 120.0f, 2.0f, 420.0f, FVector2D(76.0f, 20.0f) },
		{ EEnemyType::Gandabherunda, 46.0f, 46.0f, 1, 2, 150.0f, 2.6f, 400.0f, FVector2D::ZeroVector, true, true },
		{ EEnemyType::Nagini, 40.0f, 90.0f, 2, 2, 0.0f, 2.0f, 420.0f, FVector2D(56.0f, 52.0f) },
		{ EEnemyType::Mahisha, 46.0f, 84.0f, 3, 3, 140.0f, 2.4f, 400.0f, FVector2D::ZeroVector, false, true },
		{ EEnemyType::Churel, 34.0f, 88.0f, 2, 3, 130.0f, 1.9f, 420.0f, FVector2D(44.0f, 76.0f), true, true },
		{ EEnemyType::Bhuta, 40.0f, 72.0f, 3, 3, 90.0f, 2.2f, 420.0f, FVector2D(50.0f, -30.0f) },
		{ EEnemyType::Yali, 56.0f, 78.0f, 3, 3, 150.0f, 2.0f, 400.0f, FVector2D::ZeroVector, false, true },
		{ EEnemyType::Kuttichathan, 30.0f, 54.0f, 1, 2, 130.0f, 1.5f, 400.0f, FVector2D::ZeroVector, false, true },
		{ EEnemyType::Nishachara, 42.0f, 42.0f, 2, 3, 190.0f, 1.8f, 400.0f, FVector2D(0.0f, -30.0f), true, true },
		{ EEnemyType::Maricha, 36.0f, 92.0f, 2, 3, 0.0f, 2.2f, 460.0f, FVector2D(54.0f, 24.0f) },
		{ EEnemyType::Raktabija, 44.0f, 100.0f, 4, 4, 80.0f, 2.2f, 430.0f, FVector2D(80.0f, 10.0f) },
		{ EEnemyType::Raktabindu, 30.0f, 52.0f, 1, 1, 190.0f, 1.5f, 400.0f, FVector2D::ZeroVector, false, true },
	};

	const FEnemyKind* FindKind(EEnemyType Type)
	{
		for (const FEnemyKind& Kind : Kinds)
		{
			if (Kind.Type == Type)
				return &Kind;
		}
		return nullptr; // one of the first four, whose numbers are the defaults
	}
}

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
	for (const TCHAR* Walker : { TEXT("JalaPishacha"), TEXT("Naga"), TEXT("Mahisha"), TEXT("Yali"), TEXT("Bhuta"), TEXT("Kuttichathan"), TEXT("Raktabija"), TEXT("Raktabindu") })
	{
		AddFlipbooks(Walker, { TEXT("Idle"), TEXT("Move"), TEXT("Attack"), TEXT("Hit"), TEXT("Defeat") });
	}
	for (const TCHAR* Other : { TEXT("Gandabherunda"), TEXT("Nagini"), TEXT("Churel"), TEXT("Nishachara"), TEXT("Maricha") })
	{
		AddFlipbooks(Other, { TEXT("Idle"), TEXT("Attack"), TEXT("Hit"), TEXT("Defeat") });
	}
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
	case EEnemyType::JalaPishacha:
	case EEnemyType::Naga:
	case EEnemyType::Gandabherunda:
		return FLinearColor(0.1f, 0.5f, 0.7f, 1.0f);
	case EEnemyType::Nagini:
	case EEnemyType::Mahisha:
	case EEnemyType::Churel:
		return FLinearColor(0.2f, 0.55f, 0.25f, 1.0f);
	case EEnemyType::Bhuta:
	case EEnemyType::Yali:
	case EEnemyType::Kuttichathan:
		return FLinearColor(0.8f, 0.55f, 0.15f, 1.0f);
	case EEnemyType::Nishachara:
	case EEnemyType::Maricha:
	case EEnemyType::Raktabija:
	case EEnemyType::Raktabindu:
		return FLinearColor(0.35f, 0.12f, 0.6f, 1.0f);
	default:
		return Super::GetPlaceholderColor();
	}
}

void AEnemyAI::BecomeType(EEnemyType Type)
{
	Super::BecomeType(Type);
	bTypeSet = true;
	if (const FEnemyKind* Kind = FindKind(Type))
	{
		MaxHp = CurrentHp = Kind->Hp;
		RaindropValue = Kind->Raindrops;
		MoveSpeed = Kind->MoveSpeed;
		ShootInterval = Kind->ShootInterval;
		BulletSpeed = Kind->BulletSpeed;
	}
}

AEnemyAI* AEnemyAI::Summon(UWorld* World, EEnemyType Type, const FVector& Location, float HealthFactor, float SpeedFactor)
{
	const FTransform Place(Location);
	AEnemyAI* Enemy = World ? World->SpawnActorDeferred<AEnemyAI>(AEnemyAI::StaticClass(), Place, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn) : nullptr;
	if (!Enemy)
		return nullptr;

	Enemy->BecomeType(Type);
	Enemy->MaxHp = FMath::Max(1, FMath::RoundToInt(Enemy->MaxHp * HealthFactor));
	Enemy->MoveSpeed *= SpeedFactor;
	Enemy->Tags.Add(SummonedTag);
	Enemy->FinishSpawning(Place);
	if (!Enemy->GetController())
	{
		Enemy->SpawnDefaultController();
	}
	return Enemy;
}

void AEnemyAI::TakeShape()
{
	const FEnemyKind* Kind = FindKind(EnemyType);
	if (!Kind)
		return;

	// Keep its feet where they are
	UCapsuleComponent* Body = GetCapsuleComponent();
	const float Lower = Body->GetScaledCapsuleHalfHeight() - Kind->HalfHeight;
	Body->SetCapsuleSize(Kind->Radius, Kind->HalfHeight);
	if (!Kind->bFloats)
	{
		AddActorWorldOffset(FVector(0.0f, 0.0f, -Lower));
	}
	if (Kind->bPasses)
	{
		Body->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	}
	GetCharacterMovement()->PerchRadiusThreshold = Kind->Radius;
	Placeholder->SetRelativeScale3D(FVector(Kind->Radius / 50.0f, 0.65f, Kind->HalfHeight / 50.0f));

	const bool bFlies = EnemyType == EEnemyType::Gandabherunda || EnemyType == EEnemyType::Nishachara;
	Sprite->SetRelativeLocation(FVector(0.0f, -3.0f, bFlies ? -48.0f : -Kind->HalfHeight));
}

bool AEnemyAI::Floats() const
{
	const FEnemyKind* Kind = FindKind(EnemyType);
	return EnemyType == EEnemyType::Spirit || (Kind && Kind->bFloats);
}

void AEnemyAI::BeginPlay()
{
	if (!bTypeSet)
	{
		BecomeType(EnemyType); // placed by hand, or by something that only set the type
	}
	TakeShape();

	// Two pictures at the same depth cut black holes into each other where they overlap
	static int32 Turn = 0;
	Sprite->AddRelativeLocation(FVector(0.0f, -0.2f * (Turn++ % 12), 0.0f));
	LoadFlipbooks(); // first, because the plain shape hides if there is a picture
	Super::BeginPlay();
	StartPosition = GetActorLocation();
	ShotArt = FEnemyShot::LoadArt();
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	if (Floats())
	{
		GetCharacterMovement()->GravityScale = 0.0f;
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
		ActionTimeLeft = 0.0f;
		GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
		Sprite->SetRelativeScale3D(FVector(SpritePixelScale));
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
	Sprite->SetPlayRate(1.0f);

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
		Sprite->SetPlayRate(1.0f);
		PlayAnim(EEnemyAnim::Attack);
	}

	const float Speed = GetVelocity().X;
	const bool bWalking = !Floats() && FMath::Abs(Speed) > 10.0f;
	const bool bBusy = IsAttacking() || (CurrentAnim == EEnemyAnim::Hit && Sprite->IsPlaying());
	if (!bBusy)
	{
		PlayAnim(bWalking ? EEnemyAnim::Move : EEnemyAnim::Idle);
		// Its feet don't slide, however fast the level makes it
		if (bWalking && LoadedFlipbooks.Contains(EEnemyAnim::Move))
		{
			Sprite->SetPlayRate(FMath::Clamp(FMath::Abs(Speed) / DrawnMoveSpeed, 0.4f, 3.0f));
		}
	}

	// Drawn facing left. It looks where it walks, and at her when it stands or attacks
	float Facing = 0.0f;
	if (ActionTimeLeft > 0.0f && EnemyType != EEnemyType::Kuttichathan)
		Facing = ActionWay * 100.0f; // it looks where it rushes
	else if (bWalking && !IsAttacking())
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

	if (bIsDead && EnemyType == EEnemyType::Raktabija && !FellIntoPit())
	{
		const float Speed = MoveSpeed / FindKind(EEnemyType::Raktabija)->MoveSpeed;
		for (const float Side : { -55.0f, 55.0f })
		{
			Summon(GetWorld(), EEnemyType::Raktabindu, GetActorLocation() + FVector(Side, 0.0f, 0.0f), MaxHp / 4.0f, Speed);
		}
	}
	Sprite->SetPlayRate(1.0f);
	Sprite->SetRelativeScale3D(FVector(SpritePixelScale));

	if (!bIsDead)
	{
		// A rush goes on. Anything else is interrupted for the eye only
		if (ActionTimeLeft <= 0.0f)
		{
			PlayAnim(EEnemyAnim::Hit);
		}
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
	case EEnemyType::JalaPishacha:
		JalaPishachaBehavior();
		break;
	case EEnemyType::Naga:
		NagaBehavior();
		break;
	case EEnemyType::Gandabherunda:
		GandabherundaBehavior();
		break;
	case EEnemyType::Nagini:
		NaginiBehavior();
		break;
	case EEnemyType::Mahisha:
		MahishaBehavior();
		break;
	case EEnemyType::Churel:
		ChurelBehavior();
		break;
	case EEnemyType::Bhuta:
		BhutaBehavior();
		break;
	case EEnemyType::Yali:
	case EEnemyType::Raktabindu:
		LeaperBehavior();
		break;
	case EEnemyType::Kuttichathan:
		KuttichathanBehavior();
		break;
	case EEnemyType::Nishachara:
		NishacharaBehavior();
		break;
	case EEnemyType::Maricha:
		MarichaBehavior();
		break;
	case EEnemyType::Raktabija:
		RaktabijaBehavior();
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
	default:
		if (const FEnemyKind* Kind = FindKind(EnemyType))
		{
			Offset = Kind->Muzzle;
		}
		break;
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
		AAudioManager::PlayAt(this, FEnemyShot::GetSound(Kind), GetActorLocation());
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

// ---- The enemies of levels 11 to 50

float AEnemyAI::GetWayToHer() const
{
	return Player && Player->GetActorLocation().X < GetActorLocation().X ? -1.0f : 1.0f;
}

bool AEnemyAI::IsOnHerFloor() const
{
	return Player && FMath::Abs(Player->GetActorLocation().Z - GetActorLocation().Z) < 160.0f;
}

void AEnemyAI::WaitForReach(bool bCanReach)
{
	// An attack that can't reach her isn't begun
	if (!bCanReach && !IsAttacking())
	{
		ShootTimer = FMath::Min(ShootTimer, ShootInterval - AttackLeadTime - 0.1f);
	}
}

bool AEnemyAI::HasFloorAt(float X, float Z) const
{
	FHitResult Hit;
	return GetWorld()->LineTraceSingleByChannel(Hit, FVector(X, GetActorLocation().Y, Z), FVector(X, GetActorLocation().Y, Z - 260.0f), ECC_Visibility, FCollisionQueryParams(SCENE_QUERY_STAT(EnemyLanding), false, this))
		&& !Hit.bStartPenetrating && !Cast<ASpikePit>(Hit.GetActor());
}

void AEnemyAI::HurtOnTouch()
{
	AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(Player);
	if (!Kaveri || ContactDamage <= 0)
		return;

	// Its body is smaller than its picture, to be fair to her
	const UCapsuleComponent* Mine = GetCapsuleComponent();
	const UCapsuleComponent* Hers = Kaveri->GetCapsuleComponent();
	const FVector Away = Kaveri->GetActorLocation() - GetActorLocation();
	if (FMath::Abs(Away.X) < Mine->GetScaledCapsuleRadius() + Hers->GetScaledCapsuleRadius() - 8.0f
		&& FMath::Abs(Away.Z) < Mine->GetScaledCapsuleHalfHeight() + Hers->GetScaledCapsuleHalfHeight() - 8.0f)
	{
		Kaveri->TakeKaveriDamage(ContactDamage);
	}
}

void AEnemyAI::JalaPishachaBehavior()
{
	Patrol(GetWorld()->GetDeltaSeconds());

	if (ShootTimer >= ShootInterval && Player)
	{
		// Three slow bubbles that spread out, with room to jump between them
		for (const float Angle : { 4.0f, 26.0f, 48.0f })
		{
			const float Radians = FMath::DegreesToRadians(Angle);
			SpawnBullet(EEnemyShot::Bubble, FVector(GetWayToHer() * FMath::Cos(Radians), 0.0f, FMath::Sin(Radians)) * BulletSpeed * 0.6f);
		}
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::NagaBehavior()
{
	Patrol(GetWorld()->GetDeltaSeconds());

	if (ShootTimer >= ShootInterval && Player)
	{
		SpawnBullet(EEnemyShot::Harpoon, (Player->GetActorLocation() - GetMuzzle()).GetSafeNormal() * BulletSpeed * 1.8f);
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::GandabherundaBehavior()
{
	constexpr float Height = 210.0f;
	const float DeltaSeconds = GetWorld()->GetDeltaSeconds();
	if (ActionTimeLeft > 0.0f)
	{
		// Down to where she was and up again on the other side
		ActionTimeLeft -= DeltaSeconds;
		const float Way = 1.0f - FMath::Max(0.0f, ActionTimeLeft) / ActionTime;
		FVector Place = FMath::Lerp(ActionFrom, ActionTo, Way);
		Place.Z = ActionFrom.Z + (ActionTo.Z - ActionFrom.Z) * 4.0f * Way * (1.0f - Way);
		SetActorLocation(Place);
	}
	else
	{
		const float Time = GetWorld()->GetTimeSeconds();
		const FVector Home = StartPosition + FVector(FMath::Sin(Time * 1.3f) * 130.0f, 0.0f, Height + FMath::Cos(Time * 2.1f) * 18.0f);
		SetActorLocation(FMath::VInterpConstantTo(GetActorLocation(), Home, DeltaSeconds, MoveSpeed * 2.0f));
	}
	HurtOnTouch();

	const FVector ToHer = Player ? Player->GetActorLocation() - GetActorLocation() : FVector::ZeroVector;
	WaitForReach(Player && ActionTimeLeft <= 0.0f && FMath::Abs(ToHer.X) < 750.0f && ToHer.Z < 0.0f && ToHer.Z > -600.0f);
	if (ShootTimer >= ShootInterval && Player)
	{
		ActionFrom = GetActorLocation();
		ActionTo = FVector(ActionFrom.X + 2.0f * ToHer.X, ActionFrom.Y, Player->GetActorLocation().Z);
		ActionWay = GetWayToHer();
		ActionTime = ActionTimeLeft = FMath::Clamp(2.0f * ToHer.Size2D() / (MoveSpeed * 5.0f), 0.8f, 1.5f);
		AttackTimeLeft = FMath::Max(AttackTimeLeft, ActionTime * 0.6f);
		AAudioManager::PlayAt(this, TEXT("EnemySwing"), ActionFrom);
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::NaginiBehavior()
{
	if (ShootTimer >= ShootInterval && Player)
	{
		// One at her and one behind her
		const FVector Target = Player->GetActorLocation();
		SpawnBullet(EEnemyShot::Venom, FEnemyShot::GetLobVelocity(GetWorld(), GetMuzzle(), Target, BulletSpeed));
		SpawnBullet(EEnemyShot::Venom, FEnemyShot::GetLobVelocity(GetWorld(), GetMuzzle(), Target + FVector(GetWayToHer() * 170.0f, 0.0f, 0.0f), BulletSpeed * 1.15f));
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::MahishaBehavior()
{
	const float DeltaSeconds = GetWorld()->GetDeltaSeconds();
	HurtOnTouch();
	if (ActionTimeLeft > 0.0f)
	{
		ActionTimeLeft -= DeltaSeconds;
		AddMovementInput(FVector(1.0f, 0.0f, 0.0f), ActionWay);
		const bool bBlocked = ActionTime - ActionTimeLeft > 0.25f && FMath::Abs(GetVelocity().X) < 40.0f;
		if (bBlocked || ActionTimeLeft <= 0.0f || !HasFloorAhead(FMath::RoundToInt(ActionWay)))
		{
			ActionTimeLeft = 0.0f;
			GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
			if (bBlocked)
			{
				Stun(0.9f); // it ran into a wall
			}
		}
		return;
	}

	Patrol(DeltaSeconds);
	WaitForReach(IsOnHerFloor() && FMath::Abs(Player->GetActorLocation().X - GetActorLocation().X) < 800.0f);
	if (ShootTimer >= ShootInterval && Player)
	{
		ActionWay = GetWayToHer();
		ActionTime = ActionTimeLeft = 1.1f;
		AttackTimeLeft = 0.0f; // the run is drawn as a walk, only faster
		GetCharacterMovement()->MaxWalkSpeed = MoveSpeed * 4.2f;
		AAudioManager::PlayAt(this, TEXT("EnemySwing"), GetActorLocation());
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::ChurelBehavior()
{
	constexpr float Leash = 900.0f;
	const float DeltaSeconds = GetWorld()->GetDeltaSeconds();
	const float Bob = FMath::Sin(GetWorld()->GetTimeSeconds() * 2.2f) * 14.0f;

	// Drifts after her through walls and over pits, but not far from where it lives
	FVector Goal = StartPosition;
	if (Player && FMath::Abs(Player->GetActorLocation().X - StartPosition.X) < Leash)
	{
		Goal = Player->GetActorLocation() - FVector(GetWayToHer() * 130.0f, 0.0f, 0.0f);
	}
	if (!IsAttacking())
	{
		SetActorLocation(FMath::VInterpConstantTo(GetActorLocation(), Goal + FVector(0.0f, 0.0f, Bob), DeltaSeconds, MoveSpeed));
	}
	HurtOnTouch();

	WaitForReach(Player && FVector::Dist(Player->GetActorLocation(), GetActorLocation()) < 330.0f);
	if (ShootTimer >= ShootInterval && Player)
	{
		const FVector ToHer = Player->GetActorLocation() - GetMuzzle();
		const float Aim = FMath::RadiansToDegrees(FMath::Atan2(ToHer.Z, ToHer.X));
		for (int32 i = -2; i <= 2; ++i)
		{
			SpawnBullet(EEnemyShot::Flame, FRotator(Aim + i * 11.0f, 0.0f, 0.0f).RotateVector(FVector::ForwardVector) * BulletSpeed * (1.3f - 0.1f * FMath::Abs(i)));
		}
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::BhutaBehavior()
{
	Patrol(GetWorld()->GetDeltaSeconds());

	WaitForReach(IsOnHerFloor());
	if (ShootTimer >= ShootInterval && Player)
	{
		// The beat runs along the floor to both sides. Jump over it
		SpawnBullet(EEnemyShot::Beat, FVector(-BulletSpeed, 0.0f, 0.0f));
		SpawnBullet(EEnemyShot::Beat, FVector(BulletSpeed, 0.0f, 0.0f));
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::LeaperBehavior()
{
	HurtOnTouch();
	const bool bOnGround = GetCharacterMovement()->IsMovingOnGround();
	if (bOnGround)
	{
		ActionTimeLeft = 0.0f;
		Patrol(GetWorld()->GetDeltaSeconds());
	}

	const FVector ToHer = Player ? Player->GetActorLocation() - GetActorLocation() : FVector::ZeroVector;
	WaitForReach(Player && bOnGround && FMath::Abs(ToHer.X) < 650.0f && FMath::Abs(ToHer.Z) < 330.0f);
	if (ShootTimer >= ShootInterval && Player)
	{
		if (bOnGround)
		{
			LeapAtHer();
		}
		ShootTimer = 0.0f;
	}
}

void AEnemyAI::LeapAtHer()
{
	constexpr float Time = 0.75f;
	const FVector Here = GetActorLocation();
	const FVector Target = Player->GetActorLocation();
	const float Way = GetWayToHer();

	// As far as it can go towards her without landing in a pit
	for (float Far = FMath::Min(FMath::Abs(Target.X - Here.X) + 60.0f, 560.0f); Far > 90.0f; Far -= 50.0f)
	{
		const float X = Here.X + Way * Far;
		const float Top = FMath::Max(Here.Z, Target.Z) + 20.0f;
		if (!HasFloorAt(X, Top) || !HasFloorAt(X - Way * GetCapsuleComponent()->GetScaledCapsuleRadius(), Top))
			continue;

		const float Gravity = -GetWorld()->GetGravityZ() * GetCharacterMovement()->GravityScale;
		const float Rise = FMath::Max(0.0f, Target.Z - Here.Z);
		ActionWay = Way;
		ActionTime = ActionTimeLeft = Time; // until it lands
		LaunchCharacter(FVector(Way * Far / Time, 0.0f, 0.5f * Gravity * Time + Rise / Time), true, true);
		AAudioManager::PlayAt(this, TEXT("EnemySwing"), Here);
		return;
	}
}

void AEnemyAI::KuttichathanBehavior()
{
	constexpr float FuseTime = 0.65f;
	ShootTimer = 0.0f; // it has no shot, only itself
	const float DeltaSeconds = GetWorld()->GetDeltaSeconds();
	if (ActionTimeLeft > 0.0f)
	{
		ActionTimeLeft -= DeltaSeconds;
		if (ActionTimeLeft <= 0.0f)
		{
			Burst();
		}
		return;
	}

	const float Distance = Player ? FMath::Abs(Player->GetActorLocation().X - GetActorLocation().X) : MAX_flt;
	if (!IsOnHerFloor() || Distance > 650.0f)
	{
		GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
		Patrol(DeltaSeconds);
		return;
	}

	if (Distance < 130.0f)
	{
		ActionTime = ActionTimeLeft = FuseTime;
		AttackTimeLeft = FuseTime + 0.1f;
		AAudioManager::PlayAt(this, TEXT("TrapWarn"), GetActorLocation());
		PlayAnim(EEnemyAnim::Attack);
		Sprite->SetPlayRate(0.35f / FuseTime); // it is drawn at its brightest when it bursts
		return;
	}

	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed * 2.4f;
	if (HasFloorAhead(FMath::RoundToInt(GetWayToHer())))
	{
		AddMovementInput(FVector(1.0f, 0.0f, 0.0f), GetWayToHer());
	}
}

void AEnemyAI::Burst()
{
	constexpr float Reach = 185.0f;
	FEnemyShot::PlayEffect(GetWorld(), TEXT("BigBurst"), GetActorLocation());
	AAudioManager::PlayAt(this, TEXT("ShotFire"), GetActorLocation());
	if (AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(Player))
	{
		if (FVector::Dist(Kaveri->GetActorLocation(), GetActorLocation()) < Reach)
		{
			Kaveri->TakeKaveriDamage(FMath::RoundToInt(BulletDamage));
		}
	}
	RaindropValue = 0; // it wasn't beaten
	ItemDropChance = 0.0f;
	TakeDamage(CurrentHp, FDamageEvent(), nullptr, nullptr);
}

void AEnemyAI::NishacharaBehavior()
{
	constexpr float Leash = 900.0f;
	const float Time = GetWorld()->GetTimeSeconds();
	FVector Goal = StartPosition;
	if (Player && FMath::Abs(Player->GetActorLocation().X - StartPosition.X) < Leash)
	{
		Goal.X = Player->GetActorLocation().X; // back and forth over her head
	}
	Goal += FVector(FMath::Sin(Time * 1.2f) * 260.0f, 0.0f, 240.0f + FMath::Sin(Time * 3.1f) * 22.0f);
	SetActorLocation(FMath::VInterpConstantTo(GetActorLocation(), Goal, GetWorld()->GetDeltaSeconds(), MoveSpeed * 1.5f));
	HurtOnTouch();

	WaitForReach(Player && FMath::Abs(Player->GetActorLocation().X - GetActorLocation().X) < 300.0f);
	if (ShootTimer >= ShootInterval && Player)
	{
		for (const float Drift : { -110.0f, 0.0f, 110.0f })
		{
			SpawnBullet(EEnemyShot::Dust, FVector(Drift, 0.0f, 60.0f));
		}
		ShootTimer = 0.0f;
	}
}

bool AEnemyAI::FindBlinkPlace(FVector& Place) const
{
	const UCapsuleComponent* Body = GetCapsuleComponent();
	const FCollisionShape Shape = FCollisionShape::MakeCapsule(Body->GetScaledCapsuleRadius(), Body->GetScaledCapsuleHalfHeight());
	for (const float Far : { 330.0f, 260.0f, 420.0f })
	{
		// The other side of her
		const FVector Spot(Player->GetActorLocation().X + GetWayToHer() * Far, GetActorLocation().Y, Player->GetActorLocation().Z);
		FHitResult Floor;
		const FCollisionQueryParams Params(SCENE_QUERY_STAT(MarichaBlink), false, this);
		if (FMath::Abs(Spot.X - StartPosition.X) > 900.0f || !HasFloorAt(Spot.X - 40.0f, Spot.Z) || !HasFloorAt(Spot.X + 40.0f, Spot.Z)
			|| !GetWorld()->LineTraceSingleByChannel(Floor, Spot, Spot - FVector(0.0f, 0.0f, 260.0f), ECC_Visibility, Params))
			continue;

		Place = FVector(Spot.X, Spot.Y, Floor.ImpactPoint.Z + Body->GetScaledCapsuleHalfHeight() + 3.0f);
		if (!GetWorld()->OverlapBlockingTestByChannel(Place, FQuat::Identity, ECC_Pawn, Shape, Params))
			return true;
	}
	return false;
}

void AEnemyAI::MarichaBehavior()
{
	constexpr float FoldTime = 0.36f;
	if (ActionTimeLeft > 0.0f)
	{
		// It turns edge-on like a card, and unfolds somewhere else: Maricha was never where he seemed to be
		const float Before = ActionTimeLeft;
		ActionTimeLeft = FMath::Max(0.0f, ActionTimeLeft - GetWorld()->GetDeltaSeconds());
		if (Before > FoldTime * 0.5f && ActionTimeLeft <= FoldTime * 0.5f)
		{
			SetActorLocation(ActionTo, false, nullptr, ETeleportType::TeleportPhysics);
		}
		const float Width = FMath::Abs(ActionTimeLeft / FoldTime * 2.0f - 1.0f);
		Sprite->SetRelativeScale3D(FVector(FMath::Max(0.06f, Width), 1.0f, 1.0f) * SpritePixelScale);
		return;
	}

	if (!bBlinked && ShootTimer >= ShootInterval * 0.4f && Player)
	{
		bBlinked = true;
		if (FVector::Dist(Player->GetActorLocation(), GetActorLocation()) < 900.0f && FindBlinkPlace(ActionTo))
		{
			ActionTime = ActionTimeLeft = FoldTime;
			AAudioManager::PlayAt(this, TEXT("ShotMagic"), GetActorLocation());
			ActionWay = GetWayToHer();
		}
	}

	if (ShootTimer >= ShootInterval && Player)
	{
		const FVector ToHer = Player->GetActorLocation() - GetMuzzle();
		const float Aim = FMath::RadiansToDegrees(FMath::Atan2(ToHer.Z, ToHer.X));
		for (const float Angle : { -8.0f, 8.0f })
		{
			SpawnBullet(EEnemyShot::Knife, FRotator(Aim + Angle, 0.0f, 0.0f).RotateVector(FVector::ForwardVector) * BulletSpeed * 1.1f);
		}
		ShootTimer = 0.0f;
		bBlinked = false;
	}
}

void AEnemyAI::RaktabijaBehavior()
{
	constexpr float ArmLength = 215.0f;
	Patrol(GetWorld()->GetDeltaSeconds());

	if (ShootTimer >= ShootInterval && Player)
	{
		if (IsOnHerFloor() && FMath::Abs(Player->GetActorLocation().X - GetActorLocation().X) < ArmLength)
		{
			if (AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(Player))
			{
				AAudioManager::PlayAt(this, TEXT("EnemySwing"), GetActorLocation());
				Kaveri->TakeKaveriDamage(FMath::RoundToInt(BulletDamage));
			}
		}
		else
		{
			SpawnBullet(EEnemyShot::Boulder, FEnemyShot::GetLobVelocity(GetWorld(), GetMuzzle(), Player->GetActorLocation(), BulletSpeed));
		}
		ShootTimer = 0.0f;
	}
}
