#include "EnemyShot.h"
#include "Bullet.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "PaperFlipbook.h"

namespace
{
	struct FShotLook
	{
		const TCHAR* Art;
		const TCHAR* Break;
		EBulletMotion Motion;
		float Lifetime;
		float Size;
		bool bPointsAhead; // it has a front and a tail
		bool bPassesWalls;
	};

	// In the order of EEnemyShot
	const FShotLook Looks[] = {
		{ TEXT("Ember"), TEXT("EmberBreak"), EBulletMotion::Arc, 3.0f, 12.0f, true, false },
		{ TEXT("Boulder"), TEXT("StoneBreak"), EBulletMotion::Arc, 3.0f, 17.0f, false, false },
		{ TEXT("Wheel"), TEXT("WheelBreak"), EBulletMotion::Roll, 4.0f, 41.0f, false, false },
		{ TEXT("Wisp"), TEXT("WispBreak"), EBulletMotion::Straight, 2.2f, 12.0f, true, true },
		{ TEXT("Eclipse"), TEXT("EclipseBreak"), EBulletMotion::Weave, 2.4f, 14.0f, false, false },
		{ TEXT("Leaf"), TEXT("LeafBreak"), EBulletMotion::Straight, 2.4f, 11.0f, true, false },
	};

	// The pictures are drawn at twice their size, with the enemies' pixels
	constexpr float PictureScale = 0.45f;

	UPaperFlipbook* FindArt(const TCHAR* Name)
	{
		const FString Path = FString::Printf(TEXT("/Game/Enemies/Flipbooks/FB_Shot_%s.FB_Shot_%s"), Name, Name);
		return Cast<UPaperFlipbook>(FSoftObjectPath(Path).TryLoad());
	}
}

bool FEnemyShot::Dress(ABullet* Bullet, EEnemyShot Kind)
{
	const FShotLook& Look = Looks[static_cast<int32>(Kind)];
	Bullet->SetMotion(Look.Motion, Look.Lifetime, Look.Size);
	Bullet->SetPointsAhead(Look.bPointsAhead);
	Bullet->bStopsAtWalls = !Look.bPassesWalls;
	Bullet->HitEffect = FindArt(Look.Break);
	Bullet->HitEffectScale = PictureScale;

	UPaperFlipbook* Picture = FindArt(Look.Art);
	Bullet->SetLook(Picture, PictureScale);
	return Picture != nullptr;
}

FVector FEnemyShot::GetLobVelocity(const UWorld* World, const FVector& From, const FVector& Target, float Speed)
{
	// Far targets aren't reached: it falls short instead of flying off like a cannonball
	const float Time = FMath::Clamp(FMath::Abs(Target.X - From.X) / Speed, 0.5f, 0.95f);
	const float Across = FMath::Clamp((Target.X - From.X) / Time, -1.4f * Speed, 1.4f * Speed);
	const float Up = FMath::Clamp((Target.Z - From.Z) / Time - 0.5f * World->GetGravityZ() * ABullet::ArcGravityScale * Time, 0.0f, 1400.0f);
	return FVector(Across, 0.0f, Up);
}

float FEnemyShot::GetDistanceOffScreen(const UObject* Context, float X)
{
	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(Context, 0);
	if (!Camera || Camera->GetCameraCacheView().ProjectionMode != ECameraProjectionMode::Orthographic)
		return 0.0f;

	const FMinimalViewInfo& View = Camera->GetCameraCacheView();
	return FMath::Max(0.0f, FMath::Abs(X - View.Location.X) - View.OrthoWidth * 0.5f);
}

TArray<UPaperFlipbook*> FEnemyShot::LoadArt()
{
	TArray<UPaperFlipbook*> Art;
	for (const FShotLook& Look : Looks)
	{
		for (const TCHAR* Name : { Look.Art, Look.Break })
		{
			if (UPaperFlipbook* Flipbook = FindArt(Name))
			{
				Art.AddUnique(Flipbook);
			}
		}
	}
	return Art;
}
