#include "LevelTiles.h"
#include "AudioManager.h"
#include "ItemSpawner.h"
#include "KaveriCharacter.h"
#include "PlaceholderShape.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"

ALevelTile::ALevelTile()
{
	PrimaryActorTick.bCanEverTick = false;

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	Shape = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Shape"));
	Shape->SetupAttachment(RootComponent);
	PlaceholderShape::Setup(Shape, TEXT("Cube"), FVector::OneVector);
	Shape->SetCollisionProfileName(TEXT("BlockAllDynamic"));
}

void ALevelTile::BeginPlay()
{
	Super::BeginPlay();
	PlaceholderShape::SetColor(Shape, Color);
}

void ALevelProp::BeginPlay()
{
	Super::BeginPlay();

	if (bOpensOnTouch)
	{
		Shape->OnComponentBeginOverlap.AddDynamic(this, &ALevelProp::OnTouched);
	}
}

void ALevelProp::PlaceBehind(const FVector& Scale)
{
	// Its foot stays on the floor. The camera looks along -Y, so -Y is behind her
	Shape->SetRelativeScale3D(Scale);
	Shape->SetRelativeLocation(FVector(0.0f, -Scale.Y * 50.0f - 1.0f, (Scale.Z - 1.0f) * 50.0f));
	Shape->SetCollisionProfileName(TEXT("OverlapAllDynamic"));
	Shape->SetGenerateOverlapEvents(true);
}

float ALevelProp::TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	Super::TakeDamage(Amount, DamageEvent, EventInstigator, DamageCauser);

	if (!bBreakable || Amount <= 0.0f)
		return 0.0f;

	Open();
	return Amount;
}

void ALevelProp::OnTouched(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (Cast<AKaveriCharacter>(OtherActor))
	{
		AAudioManager::Play(this, &AAudioManager::PlayChestOpen);
		Open();
	}
}

void ALevelProp::Open()
{
	if (bOpened)
		return;
	bOpened = true;

	if (Drop != ELevelPropDrop::Nothing)
	{
		if (AItemSpawner* Items = AItemSpawner::Get(GetWorld()))
		{
			if (Drop == ELevelPropDrop::Coin)
				Items->SpawnCoin(GetActorLocation());
			else
				Items->SpawnItem(GetActorLocation());
		}
	}
	Destroy();
}

ABreakableWall::ABreakableWall()
{
	bBreakable = true;
	Color = FLinearColor(0.45f, 0.25f, 0.12f, 1.0f);
}

APot::APot()
{
	bBreakable = true;
	Drop = ELevelPropDrop::Coin;
	Color = FLinearColor(0.7f, 0.3f, 0.12f, 1.0f);
	PlaceholderShape::Setup(Shape, TEXT("Cylinder"), FVector::OneVector);
	PlaceBehind(FVector(0.5f, 0.5f, 0.95f)); // tall enough for an arrow to hit
}

AChest::AChest()
{
	bOpensOnTouch = true;
	Drop = ELevelPropDrop::RandomItem;
	Color = FLinearColor(0.9f, 0.65f, 0.1f, 1.0f);
	PlaceBehind(FVector(0.8f, 0.5f, 0.6f));
}

AExitDoor::AExitDoor()
{
	Color = FLinearColor(0.1f, 0.55f, 0.5f, 1.0f);
	Shape->SetRelativeScale3D(FVector(1.0f, 0.2f, 2.2f));
	Shape->SetRelativeLocation(FVector(0.0f, -50.0f, 60.0f));
	Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}
