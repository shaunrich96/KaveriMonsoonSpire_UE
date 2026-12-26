#include "LevelTiles.h"
#include "AudioManager.h"
#include "ItemSpawner.h"
#include "KaveriCharacter.h"
#include "PlaceholderShape.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"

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

	Pictures = { PlaceholderShape::LevelPicture(TEXT("Floor1")), PlaceholderShape::LevelPicture(TEXT("Floor2")), PlaceholderShape::LevelPicture(TEXT("Floor3")) };
	GroundPictures = { PlaceholderShape::LevelPicture(TEXT("Ground1")), PlaceholderShape::LevelPicture(TEXT("Ground2")), PlaceholderShape::LevelPicture(TEXT("Ground3")) };
	RelicPictures = { PlaceholderShape::LevelPicture(TEXT("Relic1")), PlaceholderShape::LevelPicture(TEXT("Relic2")), PlaceholderShape::LevelPicture(TEXT("Relic3")) };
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

	const FIntVector Place(GetActorLocation() / 100.0f);
	return PlaceholderShape::InRegion(From[GetTypeHash(Place) % From.Num()], Region);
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
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Wall1")), PlaceholderShape::LevelPicture(TEXT("Wall2")), PlaceholderShape::LevelPicture(TEXT("Wall3")) };
}

ALevelLedge::ALevelLedge()
{
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Ledge1")), PlaceholderShape::LevelPicture(TEXT("Ledge2")) };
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
