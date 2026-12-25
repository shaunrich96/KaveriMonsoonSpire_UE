#include "LevelBackdrop.h"
#include "Camera/PlayerCameraManager.h"
#include "KaveriCharacter.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"
#include "PlaceholderShape.h"

// The camera looks along -Y, so -Y is further away
static constexpr float FarY = -600.0f;
static constexpr float NearY = -300.0f;
static constexpr float StoneY = -20.0f;

// Heights of the camera while she stands on the floor, and of the far picture's middle at that moment
static constexpr float RestingCameraZ = 138.0f + AKaveriCharacter::CameraRise;
static constexpr float RestingFarZ = 340.0f;

ALevelBackdrop::ALevelBackdrop()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork; // after the camera has moved

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	Pillars = CreateDefaultSubobject<USceneComponent>(TEXT("Pillars"));
	Pillars->SetupAttachment(RootComponent);

	FarPicture = PlaceholderShape::LevelPicture(TEXT("Far"));
	NearPicture = PlaceholderShape::LevelPicture(TEXT("Near"));
	StonePicture = PlaceholderShape::LevelPicture(TEXT("Mass"));
}

void ALevelBackdrop::Build(float LevelLength, float TileSize)
{
	Length = LevelLength;

	if (UPaperSprite* Picture = FarPicture.LoadSynchronous())
	{
		Far = AddPicture(Picture, RootComponent, FVector(0.0f, FarY, RestingFarZ), false);
	}

	if (UPaperSprite* Picture = NearPicture.LoadSynchronous())
	{
		const float Width = Picture->GetSourceSize().X;
		// Past both ends, and further at the start by as much as the camera will drag them along
		for (float X = -1000.0f - NearParallax * Length; X < Length + 1000.0f + Width; X += Width)
		{
			AddPicture(Picture, Pillars, FVector(X, NearY, 0.0f), true);
		}
	}

	if (UPaperSprite* Picture = StonePicture.LoadSynchronous())
	{
		// It starts behind the end walls, so it also fills the space under them
		const FVector2D Size = Picture->GetSourceSize();
		const float LeftX = -0.5f * TileSize - Size.X / 2.0f;
		const float RightX = Length - 0.5f * TileSize + Size.X / 2.0f;
		for (const float X : { LeftX, RightX })
		{
			for (int32 i = 0; i < 3; ++i)
			{
				AddPicture(Picture, RootComponent, FVector(X, StoneY, -4.5f * TileSize + (i + 0.5f) * Size.Y), false);
			}
		}
	}

	FollowCamera();
}

UPaperSpriteComponent* ALevelBackdrop::AddPicture(UPaperSprite* Picture, USceneComponent* Parent, const FVector& Location, bool bSeeThrough)
{
	UPaperSpriteComponent* Component = NewObject<UPaperSpriteComponent>(this);
	Component->SetupAttachment(Parent);
	Component->SetRelativeLocation(Location);
	Component->SetSprite(Picture);
	Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Component->SetGenerateOverlapEvents(false);
	if (bSeeThrough)
	{
		PlaceholderShape::MakeSeeThrough(Component);
	}
	Component->RegisterComponent();
	return Component;
}

void ALevelBackdrop::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	FollowCamera();
}

void ALevelBackdrop::FollowCamera()
{
	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Camera)
		return;

	const FVector View = Camera->GetCameraLocation();
	Pillars->SetRelativeLocation(FVector(View.X * NearParallax, 0.0f, 0.0f));

	if (Far)
	{
		// The picture is wider than the view. Its spare width is used up from one end of the level to the other
		const float Spare = 380.0f;
		const float Along = Length > 0.0f ? FMath::Clamp(View.X / Length, 0.0, 1.0) : 0.5f;
		const float Rise = View.Z - RestingCameraZ;
		Far->SetRelativeLocation(FVector(View.X + Spare * (1.0f - 2.0f * Along), FarY, RestingFarZ + Rise * (Rise > 0.0f ? 0.88f : 1.0f)));
	}
}
