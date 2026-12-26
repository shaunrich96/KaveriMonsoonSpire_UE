#include "LevelTraps.h"
#include "AudioManager.h"
#include "KaveriCharacter.h"
#include "PlaceholderShape.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"

namespace
{
	// Behind the blocks' pictures, which are 10 behind her, so that spikes can hide in them
	constexpr float SpikesY = -12.0f;
	constexpr float ShaftY = -14.0f;
	constexpr float FrontSpikesY = 12.0f; // in front of her

	// Of a pit, seen from the middle of the block that is missing there
	constexpr float FloorHeight = -150.0f;

	// Those that go on by themselves are heard only close by, or a level with many would never be quiet
	constexpr float HeardFrom = 650.0f;
	constexpr float HeardVolume = 0.6f;

	AKaveriCharacter* FindKaveri(const UObject* Context)
	{
		return Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(Context, 0));
	}
}

ALevelTrap::ALevelTrap()
{
	PrimaryActorTick.bCanEverTick = true;

	Color = FLinearColor(0.75f, 0.16f, 0.12f, 1.0f);
	Pictures.Empty();
	Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	HurtBox = CreateDefaultSubobject<UBoxComponent>(TEXT("HurtBox"));
	HurtBox->SetupAttachment(RootComponent);
	HurtBox->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	HurtBox->SetCollisionObjectType(ECC_WorldDynamic);
	HurtBox->SetCollisionResponseToAllChannels(ECR_Ignore);
	HurtBox->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
}

void ALevelTrap::SetHurtBox(const FVector& Place, float HalfWidth, float HalfHeight)
{
	HurtBox->SetRelativeLocation(Place);
	HurtBox->SetBoxExtent(FVector(HalfWidth, 40.0f, HalfHeight));
}

void ALevelTrap::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	Clock += DeltaSeconds;

	AKaveriCharacter* Kaveri = FindKaveri(this);
	if (Kaveri && !Kaveri->IsDead() && IsDangerous() && HurtBox->IsOverlappingActor(Kaveri))
	{
		Touch(Kaveri);
	}
}

void ALevelTrap::Touch(AKaveriCharacter* Kaveri)
{
	Kaveri->TakeKaveriDamage(Damage);
}

UPaperSpriteComponent* ALevelTrap::AddPicture(const TCHAR* Name, const FVector& Place)
{
	UPaperSprite* Art = PlaceholderShape::InRegion(PlaceholderShape::LevelPicture(Name), Region);
	if (!Art)
		return nullptr;

	UPaperSpriteComponent* Component = NewObject<UPaperSpriteComponent>(this);
	Component->SetupAttachment(RootComponent);
	Component->SetRelativeLocation(Place);
	Component->SetSprite(Art);
	Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Component->SetGenerateOverlapEvents(false);
	Component->RegisterComponent();
	return Component;
}

// --- Spikes ---

ASpikes::ASpikes()
{
	PlaceholderShape::Setup(Shape, TEXT("Cone"), FVector(0.9f, 0.4f, 0.9f));
	Shape->SetRelativeLocation(FVector(0.0f, 0.0f, -5.0f));
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Spikes")) };
	Picture->SetRelativeLocation(FVector(0.0f, SpikesY, -50.0f));

	// Narrower and lower than they look, so that a close jump is forgiven
	SetHurtBox(FVector(0.0f, 0.0f, -20.0f), 32.0f, 30.0f);
}

void ASpikes::Tick(float DeltaSeconds)
{
	if (bComesAndGoes)
	{
		const float Now = FMath::Fmod(Clock, InTime + WarningTime + OutTime);
		const float Wanted = Now < InTime ? 0.0f : Now < InTime + WarningTime ? 0.22f : 1.0f;
		if (Out < 0.5f && Wanted == 1.0f && !bHeard)
		{
			AAudioManager::PlayAt(this, TEXT("TrapSpikes"), GetActorLocation(), HeardVolume, HeardFrom);
		}
		bHeard = Wanted == 1.0f;
		Out = FMath::FInterpConstantTo(Out, Wanted, DeltaSeconds, 9.0f);

		const float Sink = -115.0f * (1.0f - Out);
		Picture->SetRelativeLocation(FVector(0.0f, SpikesY, -50.0f + Sink));
		Shape->SetRelativeLocation(FVector(0.0f, 0.0f, -5.0f + Sink));
	}
	Super::Tick(DeltaSeconds);
}

// --- Pits ---

ASpikePit::ASpikePit()
{
	// The floor of the pit, whose top is two blocks below the level's floor
	PlaceholderShape::Setup(Shape, TEXT("Cube"), FVector::OneVector);
	Shape->SetRelativeLocation(FVector(0.0f, 0.0f, -200.0f));
	Shape->SetCollisionProfileName(TEXT("BlockAllDynamic"));

	Pictures = { PlaceholderShape::LevelPicture(TEXT("Pit")) };
	Picture->SetRelativeLocation(FVector(0.0f, ShaftY, 50.0f));
	SetHurtBox(FVector(0.0f, 0.0f, -115.0f), 50.0f, 35.0f);
}

void ASpikePit::BeginPlay()
{
	Super::BeginPlay();
	AddPicture(TEXT("Spikes"), FVector(0.0f, SpikesY, FloorHeight));
	if (UPaperSpriteComponent* Front = AddPicture(TEXT("Spikes"), FVector(0.0f, FrontSpikesY, FloorHeight)))
	{
		// Turned round, so that the two rows don't look the same
		Front->SetRelativeRotation(FRotator(0.0f, 180.0f, 0.0f));
		Front->SetRelativeScale3D(FVector(1.0f, 1.0f, 0.75f));
	}
}

void ASpikePit::Touch(AKaveriCharacter* Kaveri)
{
	Kaveri->Impale(GetActorLocation().Z + FloorHeight);
}

// --- Blade ---

ASwingingBlade::ASwingingBlade()
{
	PlaceholderShape::Setup(Shape, TEXT("Sphere"), FVector(1.3f, 0.3f, 1.3f));
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Blade")) };
	SetHurtBox(FVector::ZeroVector, 48.0f, 48.0f);
}

void ASwingingBlade::BeginPlay()
{
	Super::BeginPlay();

	for (float Along = 0.0f; Along < Length - 60.0f; Along += 48.0f)
	{
		if (UPaperSpriteComponent* Link = AddPicture(TEXT("Chain"), FVector::ZeroVector))
		{
			Links.Add(Link);
		}
	}
	Hang();
}

void ASwingingBlade::Tick(float DeltaSeconds)
{
	Hang();
	Super::Tick(DeltaSeconds);
}

void ASwingingBlade::Hang()
{
	const float Degrees = Swing * FMath::Sin(2.0f * PI * Clock / Period);
	const float Angle = FMath::DegreesToRadians(Degrees);
	const FVector Down(FMath::Sin(Angle), 0.0f, -FMath::Cos(Angle));
	const FRotator Tilt(Degrees, 0.0f, 0.0f);

	for (int32 i = 0; i < Links.Num(); ++i)
	{
		Links[i]->SetRelativeLocationAndRotation(Down * (i * 48.0f) + FVector(0.0f, -9.0f, 0.0f), Tilt);
	}
	Picture->SetRelativeLocationAndRotation(Down * Length + FVector(0.0f, -8.0f, 0.0f), Tilt);
	Shape->SetRelativeLocation(Down * Length);
	HurtBox->SetRelativeLocation(Down * Length);
}

// --- Fire ---

AFireJet::AFireJet()
{
	PlaceholderShape::Setup(Shape, TEXT("Cylinder"), FVector(0.6f, 0.4f, 0.4f));
	Shape->SetRelativeLocation(FVector(0.0f, 0.0f, -30.0f));
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Jet")) };
	Picture->SetRelativeLocation(FVector(0.0f, -8.0f, -50.0f));
	SetHurtBox(FVector(0.0f, 0.0f, 85.0f), 20.0f, 110.0f);
}

void AFireJet::BeginPlay()
{
	Super::BeginPlay();

	for (const TCHAR* Name : { TEXT("Flame1"), TEXT("Flame2"), TEXT("Flame3"), TEXT("Flame4") })
	{
		if (UPaperSpriteComponent* Flame = AddPicture(Name, FVector(0.0f, -9.0f, -14.0f)))
		{
			Flame->SetVisibility(false);
			Flames.Add(Flame);
		}
	}
}

bool AFireJet::IsDangerous() const
{
	// Not in its first and last moments, when the flame is still small
	const float Burning = FMath::Fmod(Clock, RestTime + WarningTime + BurnTime) - RestTime - WarningTime;
	return Burning > 0.08f && Burning < BurnTime - 0.08f;
}

void AFireJet::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const float Now = FMath::Fmod(Clock, RestTime + WarningTime + BurnTime);
	const float Height = Now < RestTime ? 0.0f : Now < RestTime + WarningTime ? 0.2f : 1.0f;
	if (Height == 1.0f && !bHeard)
	{
		AAudioManager::PlayAt(this, TEXT("TrapFire"), GetActorLocation(), HeardVolume, HeardFrom);
	}
	bHeard = Height == 1.0f;
	const int32 Shown = static_cast<int32>(Clock * 12.0f) % 4;
	for (int32 i = 0; i < Flames.Num(); ++i)
	{
		Flames[i]->SetVisibility(Height > 0.0f && i == Shown);
		Flames[i]->SetRelativeScale3D(FVector(FMath::Max(Height, 0.4f), 1.0f, FMath::Max(Height, 0.01f)));
	}
	if (Flames.Num() == 0)
	{
		Shape->SetRelativeScale3D(FVector(0.6f, 0.4f, 0.4f + 2.2f * Height));
		Shape->SetRelativeLocation(FVector(0.0f, 0.0f, -30.0f + 110.0f * Height));
	}
}

// --- Falling weight ---

AFallingWeight::AFallingWeight()
{
	// It carries her, so it moves before she does
	PrimaryActorTick.TickGroup = TG_PrePhysics;

	PlaceholderShape::Setup(Shape, TEXT("Cube"), FVector(1.4f, 1.0f, 1.2f));
	Shape->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Crusher")) };
	Picture->SetRelativeLocation(FVector(0.0f, -7.0f, 0.0f));
	SetHurtBox(FVector::ZeroVector, 60.0f, 50.0f);
}

void AFallingWeight::Enter(EPhase NewPhase)
{
	Phase = NewPhase;
	Seconds = 0.0f;
}

void AFallingWeight::Tick(float DeltaSeconds)
{
	Seconds += DeltaSeconds;
	float Shake = 0.0f;

	switch (Phase)
	{
	case EPhase::Hanging:
		if (const AKaveriCharacter* Kaveri = FindKaveri(this))
		{
			const FVector Away = Kaveri->GetActorLocation() - GetActorLocation();
			if (FMath::Abs(Away.X) < Reach && Away.Z < 0.0f && Away.Z > -Drop - 100.0f)
			{
				Enter(EPhase::Shaking);
				AAudioManager::PlayAt(this, TEXT("TrapWarn"), GetActorLocation());
			}
		}
		break;
	case EPhase::Shaking:
		Shake = 5.0f * FMath::Sin(Seconds * 70.0f);
		if (Seconds >= ShakeTime)
		{
			Enter(EPhase::Falling);
		}
		break;
	case EPhase::Falling:
		Fallen = FMath::Min(Drop, 0.5f * 3600.0f * Seconds * Seconds);
		if (Fallen >= Drop)
		{
			Enter(EPhase::Lying);
			AAudioManager::PlayAt(this, TEXT("BossSlam"), GetActorLocation() - FVector(0.0f, 0.0f, Fallen), 0.7f);
		}
		break;
	case EPhase::Lying:
		if (Seconds >= 0.6f)
		{
			Enter(EPhase::Rising);
		}
		break;
	case EPhase::Rising:
		Fallen = FMath::Max(0.0f, Fallen - 260.0f * DeltaSeconds);
		if (Fallen <= 0.0f)
		{
			Enter(EPhase::Hanging);
		}
		break;
	}

	Picture->SetRelativeLocation(FVector(Shake, -7.0f, -Fallen));
	LetGo();
	Shape->SetRelativeLocation(FVector(0.0f, 0.0f, -Fallen));
	HurtBox->SetRelativeLocation(FVector(0.0f, 0.0f, -Fallen));

	Super::Tick(DeltaSeconds);
}

void AFallingWeight::LetGo()
{
	// Whoever it comes down on is hurt but not crushed or thrown aside: it turns solid again once they are out of it.
	// Those who stand on top are not in it
	const FVector Middle = GetActorLocation() - FVector(0.0f, 0.0f, Fallen + 10.0f);
	const bool bSomeoneInside = GetWorld()->OverlapAnyTestByObjectType(Middle, FQuat::Identity, FCollisionObjectQueryParams(ECC_Pawn), FCollisionShape::MakeBox(FVector(66.0f, 40.0f, 46.0f)));
	Shape->SetCollisionResponseToChannel(ECC_Pawn, bSomeoneInside ? ECR_Ignore : ECR_Block);
}

// --- Platforms ---

AMovingPlatform::AMovingPlatform()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;

	// Its top is level with the top of a block
	Shape->SetRelativeScale3D(FVector(2.0f, 1.0f, 0.4f));
	Shape->SetRelativeLocation(FVector(0.0f, 0.0f, 30.0f));
	Color = FLinearColor(0.45f, 0.3f, 0.15f, 1.0f);
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Raft")) };
	Picture->SetRelativeLocation(FVector(0.0f, -9.0f, 50.0f));
}

void AMovingPlatform::BeginPlay()
{
	Super::BeginPlay();
	Start = GetActorLocation();
}

void AMovingPlatform::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Travel.IsNearlyZero() || Speed <= 0.0f)
		return;

	Clock += DeltaSeconds;
	const float Way = Travel.Size() / Speed;
	const float Now = FMath::Fmod(Clock, 2.0f * (Way + WaitTime));
	const float There = FMath::Clamp((Now - WaitTime) / Way, 0.0f, 1.0f);
	const float Back = FMath::Clamp((Now - 2.0f * WaitTime - Way) / Way, 0.0f, 1.0f);
	SetActorLocation(Start + Travel * (There - Back));
}

ACrumblingLedge::ACrumblingLedge()
{
	PrimaryActorTick.bCanEverTick = true;

	Shape->SetRelativeScale3D(FVector(1.0f, 1.0f, 0.4f));
	Shape->SetRelativeLocation(FVector(0.0f, 0.0f, 30.0f));
	Color = FLinearColor(0.6f, 0.45f, 0.25f, 1.0f);
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Crumble")) };
	Picture->SetRelativeLocation(FVector(0.0f, -9.0f, 50.0f));
}

void ACrumblingLedge::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (SteppedOn < 0.0f)
	{
		const AKaveriCharacter* Kaveri = FindKaveri(this);
		if (!Kaveri || Kaveri->GetMovementBase() != Shape)
			return;
		SteppedOn = 0.0f;
		AAudioManager::Play(this, TEXT("TrapWarn"), 0.7f);
	}
	SteppedOn += DeltaSeconds;

	float Shake = 0.0f;
	float Fallen = 0.0f;
	bool bThere = true;
	if (SteppedOn < HoldTime)
	{
		Shake = 3.0f * FMath::Sin(SteppedOn * 60.0f);
	}
	else if (SteppedOn < HoldTime + ReturnTime)
	{
		bThere = false;
		Fallen = 0.5f * 1800.0f * FMath::Square(SteppedOn - HoldTime);
	}
	else
	{
		SteppedOn = -1.0f;
	}

	Shape->SetCollisionEnabled(bThere ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	const bool bVisible = Fallen < 700.0f;
	Picture->SetVisibility(bVisible);
	Picture->SetRelativeLocation(FVector(Shake, -9.0f, 50.0f - Fallen));
	if (!Picture->GetSprite())
	{
		Shape->SetVisibility(bThere);
	}
}
