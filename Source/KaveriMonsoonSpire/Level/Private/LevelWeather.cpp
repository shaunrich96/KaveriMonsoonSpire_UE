#include "LevelWeather.h"
#include "WeatherKinds.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "PaperGroupedSpriteComponent.h"
#include "PaperSprite.h"
#include "PlaceholderShape.h"

// A little more than the camera shows, also in a 4:3 window
static const FVector2D ViewSize(1640.0, 1240.0);

static constexpr float SplashTime = 0.28f;
static constexpr int32 SplashFrames = 4;
static constexpr float BoltTime = 0.45f;
static constexpr int32 BoltPictures = 4;
static constexpr float WhitePixel = 8.0f; // the size of the plain white picture

ALevelWeather::ALevelWeather()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork; // after the camera has moved

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	// See LevelBackdrop.cpp for what stands where. The order is needed because Unreal can't tell which of two wide see-through pictures is in front
	Sky = MakePlane(TEXT("Sky"), -500.0f, -5);
	Shade = MakePlane(TEXT("Shade"), -190.0f, -1);
	Back = MakePlane(TEXT("Back"), -100.0f, -1);
	Front = MakePlane(TEXT("Front"), 60.0f, 0);
}

UPaperGroupedSpriteComponent* ALevelWeather::MakePlane(const TCHAR* Name, float Y, int32 Order)
{
	UPaperGroupedSpriteComponent* Plane = CreateDefaultSubobject<UPaperGroupedSpriteComponent>(Name);
	Plane->SetupAttachment(RootComponent);
	Plane->SetRelativeLocation(FVector(0.0f, Y, 0.0f));
	Plane->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Plane->SetGenerateOverlapEvents(false);
	Plane->SetCanEverAffectNavigation(false);
	Plane->SetCastShadow(false);
	Plane->SetTranslucentSortPriority(Order);
	return Plane;
}

UPaperSprite* ALevelWeather::Find(const TCHAR* Name, int32 Frame)
{
	const FName Key(*FString::Printf(TEXT("Weather_%s_%02d"), Name, Frame));
	if (const TObjectPtr<UPaperSprite>* Known = Art.Find(Key))
		return *Known;

	const FString Package = FString::Printf(TEXT("/Game/Weather/Frames/%s"), *Key.ToString());
	UPaperSprite* Sprite = FPackageName::DoesPackageExist(Package) ? LoadObject<UPaperSprite>(nullptr, *FString::Printf(TEXT("%s.%s"), *Package, *Key.ToString())) : nullptr;
	Art.Add(Key, Sprite);
	return Sprite;
}

void ALevelWeather::Begin(FName Region)
{
	SeeThrough = LoadObject<UMaterialInterface>(nullptr, TEXT("/Paper2D/TranslucentUnlitSpriteMaterial.TranslucentUnlitSpriteMaterial"));
	Spells = LevelWeathers::Of(Region);
	Sheets.Reset();
	Splashes.Reset();
	Current = Spells.Num() > 0 ? FMath::RandRange(0, Spells.Num() - 1) : 0;
	Phase = EWeatherPhase::Calm;
	TimeLeft = FirstCalm;
	Build = 0.0f;
	BoltAge = BoltTime;
	bHasView = false;

	for (int32 i = 0; i < Spells.Num(); ++i)
	{
		const TArray<FWeatherLayer>& Layers = GetWeatherKind(Spells[i].Kind).Layers;
		for (int32 j = 0; j < Layers.Num(); ++j)
		{
			FVector2D Largest = FVector2D::ZeroVector;
			for (int32 Frame = 0; Frame < Layers[j].Pictures; ++Frame)
			{
				if (const UPaperSprite* Sprite = Find(Layers[j].Picture, Frame))
				{
					Largest = FVector2D::Max(Largest, PlaceholderShape::PictureSize(Sprite));
				}
			}
			if (Largest.X <= 0.0)
				continue;

			FSheet& Sheet = Sheets.AddDefaulted_GetRef();
			Sheet.Spell = i;
			Sheet.Layer = j;
			Sheet.Area = ViewSize + Largest + FVector2D(2.0f * Layers[j].Sway);
			for (int32 k = 0; k < Layers[j].Count; ++k)
			{
				// Large ones are spread evenly, or they would leave holes
				const double Along = (k + FMath::FRand()) / Layers[j].Count;
				Sheet.Drops.Add({ FVector2D(Along, FMath::FRand()) * Sheet.Area, FMath::FRand() });
			}
		}
	}
}

EWeather ALevelWeather::GetKind() const
{
	return Spells.IsValidIndex(Current) ? Spells[Current].Kind : EWeather::Count;
}

float ALevelWeather::GetAmountOf(int32 Spell) const
{
	return Spell == Current ? FMath::Lerp(Spells[Spell].Least, 1.0f, FMath::SmoothStep(0.0f, 1.0f, Build)) : Spells[Spell].Least;
}

float ALevelWeather::GetAmount(EWeather Kind) const
{
	const int32 Spell = Spells.IndexOfByPredicate([Kind](const FWeatherSpell& S) { return S.Kind == Kind; });
	return Spell == INDEX_NONE ? 0.0f : GetAmountOf(Spell);
}

int32 ALevelWeather::CountSprites() const
{
	return Sky->GetInstanceCount() + Shade->GetInstanceCount() + Back->GetInstanceCount() + Front->GetInstanceCount();
}

int32 ALevelWeather::CountSprites(EWeather Kind) const
{
	int32 Count = 0;
	for (const FSheet& Sheet : Sheets)
	{
		if (Spells[Sheet.Spell].Kind == Kind)
		{
			Count += Sheet.Drawn;
		}
	}
	return Count;
}

void ALevelWeather::NextPhase()
{
	switch (Phase)
	{
	case EWeatherPhase::Calm:
		Phase = EWeatherPhase::Rising;
		TimeLeft = ChangeTime;
		break;
	case EWeatherPhase::Rising:
		Phase = EWeatherPhase::Full;
		TimeLeft = FMath::FRandRange(FullTime.X, FullTime.Y);
		NextBolt = 1.0f;
		break;
	case EWeatherPhase::Full:
		Phase = EWeatherPhase::Easing;
		TimeLeft = ChangeTime;
		break;
	case EWeatherPhase::Easing:
		Phase = EWeatherPhase::Calm;
		TimeLeft = FMath::FRandRange(CalmTime.X, CalmTime.Y);
		Current = (Current + 1) % Spells.Num();
		break;
	}
}

void ALevelWeather::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
	if (!Camera || Spells.Num() == 0)
		return;

	Clock += DeltaSeconds;
	TimeLeft -= DeltaSeconds;
	if (TimeLeft <= 0.0f)
	{
		NextPhase();
	}
	const float Goal = Phase == EWeatherPhase::Rising || Phase == EWeatherPhase::Full ? 1.0f : 0.0f;
	Build = FMath::FInterpConstantTo(Build, Goal, DeltaSeconds, 1.0f / FMath::Max(ChangeTime, 0.01f));

	const FVector2D View(Camera->GetCameraLocation().X, Camera->GetCameraLocation().Z);
	UPaperGroupedSpriteComponent* const Planes[] = { Sky, Shade, Back, Front };
	for (UPaperGroupedSpriteComponent* Plane : Planes)
	{
		Plane->ClearInstances();
	}
	MoveDrops(View, DeltaSeconds);
	DrawShade(View);
	UpdateLightning(View, DeltaSeconds);
	UpdateSplashes(View, DeltaSeconds);
	for (UPaperGroupedSpriteComponent* Plane : Planes)
	{
		Plane->UpdateBounds();
	}
	LastView = View;
	bHasView = true;
}

void ALevelWeather::Draw(UPaperGroupedSpriteComponent* Plane, UPaperSprite* Sprite, const FVector2D& Place, const FLinearColor& Color, float Angle, const FVector2D& Size)
{
	if (Sprite && Color.A > 0.004f)
	{
		Plane->AddInstanceWithMaterial(FTransform(FRotator(Angle, 0.0f, 0.0f), FVector(Place.X, 0.0, Place.Y), FVector(Size.X, 1.0, Size.Y)), Sprite, SeeThrough, false, Color);
	}
}

bool ALevelWeather::FindGround(const FVector2D& From, float Depth, double& OutZ) const
{
	FHitResult Hit;
	const FVector Start(From.X, 0.0, From.Y);
	if (!GetWorld()->LineTraceSingleByChannel(Hit, Start, Start - FVector(0.0, 0.0, Depth), ECC_Visibility) || Hit.bStartPenetrating)
		return false;

	OutZ = Hit.ImpactPoint.Z;
	return true;
}

void ALevelWeather::MoveDrops(const FVector2D& View, float DeltaSeconds)
{
	// The wind comes and goes
	const float Gust = 1.0f + 0.25f * FMath::Sin(0.7f * Clock) + 0.15f * FMath::Sin(1.9f * Clock);
	const FVector2D ViewMove = bHasView ? View - LastView : FVector2D::ZeroVector;

	for (FSheet& Sheet : Sheets)
	{
		const FWeatherSpell& Spell = Spells[Sheet.Spell];
		const FWeatherLayer& Layer = GetWeatherKind(Spell.Kind).Layers[Sheet.Layer];
		const float Amount = GetAmountOf(Sheet.Spell);
		const bool bSky = Layer.Depth == EWeatherDepth::Sky;
		const FVector2D Speed(Layer.Speed.X * Gust, Layer.Speed.Y);
		const FVector2D Corner = View - Sheet.Area / 2.0;
		UPaperGroupedSpriteComponent* Plane = bSky ? Sky : Layer.Depth == EWeatherDepth::Back ? Back : Front;

		Sheet.Drawn = 0;
		for (int32 i = 0; i < Sheet.Drops.Num(); ++i)
		{
			FDrop& Drop = Sheet.Drops[i];
			Drop.Place += Speed * (0.8 + 0.4 * Drop.Seed) * DeltaSeconds;
			if (bSky)
			{
				Drop.Place += ViewMove * FVector2D(0.9, 1.0); // so far away that it hardly moves
			}

			// What leaves the view on one side comes back on the other
			const FVector2D Turns((Drop.Place.X - Corner.X) / Sheet.Area.X, (Drop.Place.Y - Corner.Y) / Sheet.Area.Y);
			const bool bCameBack = Turns.X < 0.0 || Turns.X >= 1.0;
			Drop.Place.X -= FMath::FloorToDouble(Turns.X) * Sheet.Area.X;
			if (!Layer.bHugsGround || !bHasView)
			{
				Drop.Place.Y -= FMath::FloorToDouble(Turns.Y) * Sheet.Area.Y;
			}

			// They come one after the other as the weather builds up, each fading in
			constexpr float Fade = 0.25f;
			const float Shown = FMath::Clamp((Amount * (1.0f + Fade) - float(i) / Sheet.Drops.Num()) / Fade, 0.0f, 1.0f);

			const int32 Frame = Layer.bTumbles ? (i + FMath::FloorToInt(Clock * (6.0f + 4.0f * Drop.Seed))) % Layer.Pictures : i % Layer.Pictures;
			UPaperSprite* Sprite = Find(Layer.Picture, Frame);
			if (!Sprite)
				continue;

			if (Layer.bHugsGround)
			{
				// It glides over steps and into pits
				Drop.LookAgain -= DeltaSeconds;
				if (bCameBack || !bHasView || Drop.LookAgain <= 0.0f)
				{
					Drop.LookAgain = 0.3f + 0.2f * Drop.Seed;
					const double X = FMath::Clamp(Drop.Place.X, View.X - ViewSize.X / 2.0, View.X + ViewSize.X / 2.0);
					if (!FindGround(FVector2D(X, View.Y + 100.0), ViewSize.Y, Drop.Ground) && !FindGround(FVector2D(X, View.Y + 400.0), ViewSize.Y, Drop.Ground))
					{
						Drop.Ground = View.Y - 250.0; // about where the floor is when she stands on it
					}
				}
				const double Height = Drop.Ground + (0.2 + 0.3 * Drop.Seed) * PlaceholderShape::PictureSize(Sprite).Y;
				const bool bOutOfSight = bCameBack || !bHasView || FMath::Abs(Drop.Place.Y - View.Y) > Sheet.Area.Y / 2.0;
				Drop.Place.Y = bOutOfSight ? Height : FMath::FInterpTo(Drop.Place.Y, Height, DeltaSeconds, 2.5);
			}
			if (Shown <= 0.0f)
				continue;

			FVector2D Place = Drop.Place;
			const float Beat = Clock * (0.8f + 0.9f * Drop.Seed) + 40.0f * Drop.Seed;
			Place += Layer.Sway * FVector2D(FMath::Sin(Beat), 0.5 * FMath::Sin(1.7f * Beat));
			if (bSky)
			{
				// Along the top of the view
				Place.Y = View.Y + 300.0 + 130.0 * Drop.Seed;
			}

			if (Layer.bSlants && !bSky && Spell.Kind != EWeather::Drips && IsSheltered && IsSheltered(Place))
				continue;

			FLinearColor Color = Layer.bTinted ? Spell.Tint : FLinearColor::White;
			Color.A = Layer.Opacity * Shown * (Layer.bBlinks ? 0.25f + 0.75f * FMath::Square(FMath::Sin(1.3f * Beat)) : 1.0f);
			const float Angle = Layer.bSlants ? FMath::RadiansToDegrees(FMath::Atan2(Speed.X, -Speed.Y)) : 0.0f;
			Draw(Plane, Sprite, Place, Color, Angle);
			++Sheet.Drawn;
		}
	}
}

void ALevelWeather::DrawShade(const FVector2D& View)
{
	UPaperSprite* White = Find(TEXT("White"), 0);
	const FVector2D Size = ViewSize * 1.5 / WhitePixel;
	for (int32 i = 0; i < Spells.Num(); ++i)
	{
		FLinearColor Color = GetWeatherKind(Spells[i].Kind).Shade;
		Color.A *= GetAmountOf(i);
		Draw(Shade, White, View, Color, 0.0f, Size);

		// Much less over what she plays with, so that it stays easy to see
		Color.A *= 0.2f;
		Draw(Front, White, View, Color, 0.0f, Size);
	}
}

void ALevelWeather::UpdateLightning(const FVector2D& View, float DeltaSeconds)
{
	const float Every = GetWeatherKind(Spells[Current].Kind).BoltEvery;
	if (Every > 0.0f && Phase == EWeatherPhase::Full)
	{
		NextBolt -= DeltaSeconds;
		if (NextBolt <= 0.0f)
		{
			NextBolt = Every * FMath::FRandRange(0.6f, 1.4f);
			BoltAge = 0.0f;
			BoltPicture = FMath::RandRange(0, BoltPictures - 1);
			BoltX = FMath::FRandRange(-650.0f, 650.0f);
		}
	}
	if (BoltAge >= BoltTime)
		return;

	// One flash that fades, never a flicker
	BoltAge += DeltaSeconds;
	const float Left = FMath::Square(FMath::Clamp(1.0f - BoltAge / BoltTime, 0.0f, 1.0f));
	if (UPaperSprite* Bolt = Find(TEXT("Bolt"), BoltPicture))
	{
		Draw(Sky, Bolt, FVector2D(View.X + BoltX, View.Y + 470.0 - PlaceholderShape::PictureSize(Bolt).Y / 2.0), FLinearColor(1.0f, 1.0f, 1.0f, FMath::Min(1.0f, 2.0f * Left)));
	}
	Draw(Shade, Find(TEXT("White"), 0), View, FLinearColor(0.75f, 0.8f, 1.0f, FlashStrength * Left), 0.0f, ViewSize * 1.5 / WhitePixel);
}

void ALevelWeather::UpdateSplashes(const FVector2D& View, float DeltaSeconds)
{
	for (int32 i = Splashes.Num() - 1; i >= 0; --i)
	{
		Splashes[i].Age += DeltaSeconds;
		if (Splashes[i].Age >= SplashTime)
		{
			Splashes.RemoveAtSwap(i);
		}
	}

	float PerSecond = 0.0f;
	for (int32 i = 0; i < Spells.Num(); ++i)
	{
		PerSecond += GetWeatherKind(Spells[i].Kind).SplashesPerSecond * GetAmountOf(i);
	}
	SplashesDue = FMath::Min(SplashesDue + PerSecond * DeltaSeconds, 10.0f);
	for (; SplashesDue >= 1.0f; SplashesDue -= 1.0f)
	{
		// From anywhere in the view, so that the drops reach every floor of a tall level
		const FVector2D From = View + (FVector2D(FMath::FRand(), FMath::FRand()) - FVector2D(0.5, 0.45)) * ViewSize;
		double Ground;
		if (IsSheltered && GetKind() != EWeather::Drips && IsSheltered(From))
			continue;
		if (FindGround(From, ViewSize.Y, Ground))
		{
			// Somewhere on the upper side of the floor, which is drawn a little from above
			Splashes.Add({ FVector2D(From.X, Ground - FMath::FRandRange(0.0, 24.0)) });
		}
	}

	for (const FSplash& Splash : Splashes)
	{
		Draw(Front, Find(TEXT("Splash"), FMath::Min(SplashFrames - 1, FMath::FloorToInt(SplashFrames * Splash.Age / SplashTime))), Splash.Place, FLinearColor::White);
	}
}
