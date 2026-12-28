#include "LevelTiles.h"
#include "AudioManager.h"
#include "ItemSpawner.h"
#include "KaveriCharacter.h"
#include "PlaceholderShape.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"

// A painted place has this many of each, which make one long floor or wall when they stand side by side in order.
// The places drawn in code have two or three that go together in any order
static constexpr int32 PicturesInARow = 5;

static TArray<TSoftObjectPtr<UPaperSprite>> NumberedPictures(const TCHAR* Name)
{
	TArray<TSoftObjectPtr<UPaperSprite>> Found;
	for (int32 i = 1; i <= PicturesInARow; ++i)
	{
		Found.Add(PlaceholderShape::LevelPicture(*FString::Printf(TEXT("%s%d"), Name, i)));
	}
	return Found;
}

ALevelTile::ALevelTile()
{
	PrimaryActorTick.bCanEverTick = false;

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	Shape = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Shape"));
	Shape->SetupAttachment(RootComponent);
	PlaceholderShape::Setup(Shape, TEXT("Cube"), FVector::OneVector);
	Shape->SetCollisionProfileName(TEXT("BlockAllDynamic"));

	// Just behind her and the enemies, so nobody's feet or hair sink into a block
	Picture = CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("Picture"));
	Picture->SetupAttachment(RootComponent);
	Picture->SetRelativeLocation(FVector(0.0f, -10.0f, 0.0f));
	Picture->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Picture->SetGenerateOverlapEvents(false);

	Pictures = NumberedPictures(TEXT("Floor"));
	GroundPictures = NumberedPictures(TEXT("Ground"));
	RelicPictures = NumberedPictures(TEXT("Relic"));
}

void ALevelTile::BeginPlay()
{
	Super::BeginPlay();
	PlaceholderShape::SetColor(Shape, Color);

	if (UPaperSprite* Art = PickPicture(Pictures))
	{
		Picture->SetSprite(Art);
		Shape->SetVisibility(false); // still solid
	}
}

UPaperSprite* ALevelTile::PickPicture(const TArray<TSoftObjectPtr<UPaperSprite>>& From) const
{
	if (From.Num() == 0)
		return nullptr;

	int32 Count = From.Num();
	while (Count > 1 && !PlaceholderShape::IsDrawnFor(From[Count - 1], Region))
	{
		--Count;
	}

	const FIntVector Place(GetActorLocation() / 100.0f);
	if (Count < PicturesInARow)
		return PlaceholderShape::InRegion(From[GetTypeHash(Place) % Count], Region);

	// Each row starts elsewhere, so that the joints of a wall don't line up
	const int32 Along = FMath::RoundToInt(GetActorLocation().X / 100.0f) + 2 * FMath::RoundToInt(GetActorLocation().Z / 100.0f);
	return PlaceholderShape::InRegion(From[(Along % Count + Count) % Count], Region);
}

void ALevelTile::PlacePictureAtFoot(float Behind)
{
	Picture->SetRelativeLocation(FVector(0.0f, -Behind, -50.0f));
}

void ALevelTile::ShowGround()
{
	constexpr int32 BlocksToARelic = 7;
	const bool bRelic = GetTypeHash(FMath::RoundToInt(GetActorLocation().X / 100.0f) * 31) % BlocksToARelic == 0;
	UPaperSprite* Art = PickPicture(bRelic ? RelicPictures : GroundPictures);
	if (!Art)
		return;

	UPaperSpriteComponent* Ground = NewObject<UPaperSpriteComponent>(this);
	Ground->SetupAttachment(RootComponent);
	Ground->SetRelativeLocation(FVector(0.0f, -10.0f, -50.0f));
	Ground->SetSprite(Art);
	Ground->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Ground->SetGenerateOverlapEvents(false);
	Ground->RegisterComponent();
}

ALevelWall::ALevelWall()
{
	Pictures = NumberedPictures(TEXT("Wall"));
}

ALevelLedge::ALevelLedge()
{
	Pictures = NumberedPictures(TEXT("Ledge"));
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
		Open();
	}
}

void ALevelProp::Open()
{
	if (bOpened)
		return;
	bOpened = true;
	AAudioManager::PlayAt(this, OpenSound, GetActorLocation());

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
	OpenSound = TEXT("WallBreak");
	bBreakable = true;
	Shape->SetGenerateOverlapEvents(true); // or her shots fly through it
	Color = FLinearColor(0.45f, 0.25f, 0.12f, 1.0f);
	Pictures = { PlaceholderShape::LevelPicture(TEXT("BreakableWall")) };
}

APot::APot()
{
	bBreakable = true;
	Drop = ELevelPropDrop::Coin;
	Color = FLinearColor(0.7f, 0.3f, 0.12f, 1.0f);
	PlaceholderShape::Setup(Shape, TEXT("Cylinder"), FVector::OneVector);
	PlaceBehind(FVector(0.5f, 0.5f, 0.95f)); // tall enough for an arrow to hit
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Pot")) };
	PlacePictureAtFoot(25.0f);
}

AChest::AChest()
{
	OpenSound = TEXT("ChestOpen");
	bOpensOnTouch = true;
	Drop = ELevelPropDrop::RandomItem;
	Color = FLinearColor(0.9f, 0.65f, 0.1f, 1.0f);
	PlaceBehind(FVector(0.8f, 0.5f, 0.6f));
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Chest")) };
	PlacePictureAtFoot(25.0f);
}

AExitDoor::AExitDoor()
{
	Color = FLinearColor(0.1f, 0.55f, 0.5f, 1.0f);
	Shape->SetRelativeScale3D(FVector(1.0f, 0.2f, 2.2f));
	Shape->SetRelativeLocation(FVector(0.0f, -50.0f, 60.0f));
	Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Door")) };
	PlacePictureAtFoot(30.0f);
}
