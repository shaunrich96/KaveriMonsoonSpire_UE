#include "LevelBackdrop.h"
#include "LevelRegions.h"
#include "LevelWeather.h"
#include "Camera/PlayerCameraManager.h"
#include "KaveriCharacter.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"
#include "PlaceholderShape.h"

// The camera looks along -Y, so -Y is further away
static constexpr float FarY = -600.0f;
static constexpr float MidY = -450.0f;
static constexpr float NearY = -300.0f;
static constexpr float StoryY = -200.0f;
static constexpr float StoneY = -20.0f;

// Heights of the camera while she stands on the floor, and of the far picture's middle at that moment
static constexpr float RestingCameraZ = 138.0f + AKaveriCharacter::CameraRise;
static constexpr float RestingFarZ = 340.0f;

// The space the motes drift in, a little more than the view
static const FVector2D MoteArea(1900.0, 1200.0);

ALevelBackdrop::ALevelBackdrop()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork; // after the camera has moved

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	Pillars = CreateDefaultSubobject<USceneComponent>(TEXT("Pillars"));
	Pillars->SetupAttachment(RootComponent);

	Middle = CreateDefaultSubobject<USceneComponent>(TEXT("Middle"));
	Middle->SetupAttachment(RootComponent);

	FarPicture = PlaceholderShape::LevelPicture(TEXT("Far"));
	NearPicture = PlaceholderShape::LevelPicture(TEXT("Near"));
	MidPicture = PlaceholderShape::LevelPicture(TEXT("Mid"));
	StonePicture = PlaceholderShape::LevelPicture(TEXT("Mass"));
	MotePicture = PlaceholderShape::LevelPicture(TEXT("Mote"));
	StoryPictures = { PlaceholderShape::LevelPicture(TEXT("Story1")), PlaceholderShape::LevelPicture(TEXT("Story2")), PlaceholderShape::LevelPicture(TEXT("Story3")) };
	OpenGatePicture = PlaceholderShape::LevelPicture(TEXT("OpenGate"));
}

void ALevelBackdrop::Build(const FLevelRegion& Region, float LevelLength, float TileSize)
{
	Length = LevelLength;

	if (UPaperSprite* Picture = PlaceholderShape::InRegion(FarPicture, Region.Name))
	{
		Far = AddPicture(Picture, RootComponent, FVector(0.0f, FarY, RestingFarZ), false);
	}

	AddRow(MidPicture, Region.Name, Middle, MidY, MidParallax, -4);
	AddRow(NearPicture, Region.Name, Pillars, NearY, NearParallax, -3);

	if (UPaperSprite* Picture = PlaceholderShape::InRegion(StonePicture, Region.Name))
	{
		// It starts behind the end walls, so it also fills the space under them
		const FVector2D Size = PlaceholderShape::PictureSize(Picture);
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

	// Specks that fall as fast as rain are left to the weather, where there is any
	const bool bRainsAnyway = Region.MoteSpeed.Y < -500.0 && LevelWeathers::BringsRain(Region.Name);
	if (UPaperSprite* Picture = bRainsAnyway ? nullptr : PlaceholderShape::InRegion(MotePicture, Region.Name))
	{
		MoteSpeed = Region.MoteSpeed;
		for (int32 i = 0; i < Region.Motes; ++i)
		{
			// One in three passes in front of her
			const FVector Place(FMath::FRand() * MoteArea.X, i % 3 ? NearY + 50.0f : 60.0f, FMath::FRand() * MoteArea.Y);
			Motes.Add(AddPicture(Picture, RootComponent, Place, true));
		}
	}

	FollowCamera();
}

void ALevelBackdrop::SetHighest(float Height)
{
	// The picture is this much higher than the view on its upper side, and has to last until the top of the level
	constexpr float Spare = 300.0f;
	RiseShare = FMath::Min(0.12f, Spare / FMath::Max(1.0f, Height));
}

void ALevelBackdrop::AddStory(const FLevelRegion& Region, TConstArrayView<FVector> Places, bool bFollowsGate)
{
	if (UPaperSprite* Gate = bFollowsGate ? PlaceholderShape::InRegion(OpenGatePicture, Region.Name) : nullptr)
	{
		AddPicture(Gate, RootComponent, FVector(120.0f, StoryY, 50.0f), true)->SetTranslucentSortPriority(-2);
	}
	for (int32 i = 0; i < Places.Num() && StoryPictures.Num() > 0; ++i)
	{
		if (UPaperSprite* Picture = PlaceholderShape::InRegion(StoryPictures[i % StoryPictures.Num()], Region.Name))
		{
			AddPicture(Picture, RootComponent, Places[i] + FVector(0.0f, StoryY, 0.0f), true)->SetTranslucentSortPriority(-2);
		}
	}
}

void ALevelBackdrop::AddRow(const TSoftObjectPtr<UPaperSprite>& Picture, FName Region, USceneComponent* Parent, float Y, float Parallax, int32 Order)
{
	if (UPaperSprite* Art = PlaceholderShape::InRegion(Picture, Region))
	{
		const float Width = PlaceholderShape::PictureSize(Art).X;
		// Past both ends, and further at the start by as much as the camera will drag them along
		for (float X = -1000.0f - Parallax * Length; X < Length + 1000.0f + Width; X += Width)
		{
			// Unreal can't tell from their middles which of two wide see-through pictures is in front
			AddPicture(Art, Parent, FVector(X, Y, 0.0f), true)->SetTranslucentSortPriority(Order);
		}
	}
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
	DriftMotes(DeltaSeconds);
}

void ALevelBackdrop::DriftMotes(float DeltaSeconds)
{
	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Camera)
		return;

	// What leaves the view on one side comes back on the other
	const FVector Corner = Camera->GetCameraLocation() - FVector(MoteArea.X, 0.0f, MoteArea.Y) / 2.0f;
	const auto Wrap = [](double Value, double Size) { return Value - Size * FMath::FloorToDouble(Value / Size); };
	for (int32 i = 0; i < Motes.Num(); ++i)
	{
		FVector Place = Motes[i]->GetRelativeLocation();
		const double Pace = 0.75 + 0.1 * (i % 6);
		Place.X = Corner.X + Wrap(Place.X + MoteSpeed.X * Pace * DeltaSeconds - Corner.X, MoteArea.X);
		Place.Z = Corner.Z + Wrap(Place.Z + MoteSpeed.Y * Pace * DeltaSeconds - Corner.Z, MoteArea.Y);
		Motes[i]->SetRelativeLocation(Place);
	}
}

void ALevelBackdrop::FollowCamera()
{
	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Camera)
		return;

	const FVector View = Camera->GetCameraLocation();
	Pillars->SetRelativeLocation(FVector(View.X * NearParallax, 0.0f, 0.0f));
	Middle->SetRelativeLocation(FVector(View.X * MidParallax, 0.0f, 0.0f));

	if (Far)
	{
		// The picture is wider than the view. Its spare width is used up from one end of the level to the other
		const float Spare = 380.0f;
		const float Along = Length > 0.0f ? FMath::Clamp(View.X / Length, 0.0, 1.0) : 0.5f;
		const float Rise = View.Z - RestingCameraZ;
		Far->SetRelativeLocation(FVector(View.X + Spare * (1.0f - 2.0f * Along), FarY, RestingFarZ + Rise * (Rise > 0.0f ? 1.0f - RiseShare : 1.0f)));
	}
}
