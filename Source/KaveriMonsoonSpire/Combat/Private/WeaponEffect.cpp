#include "WeaponEffect.h"
#include "Engine/World.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"

AWeaponEffect::AWeaponEffect()
{
	Sprite = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Sprite"));
	RootComponent = Sprite;
	Sprite->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Sprite->SetGenerateOverlapEvents(false);
	Sprite->SetLooping(false);
}

AWeaponEffect* AWeaponEffect::Play(UWorld* World, UPaperFlipbook* Flipbook, const FVector& Location, float Scale, AActor* Follow)
{
	if (!World || !Flipbook)
		return nullptr;

	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	const FVector InFront(Location.X, Location.Y + 6.0f, Location.Z); // the camera looks along -Y
	AWeaponEffect* Effect = World->SpawnActor<AWeaponEffect>(InFront, FRotator::ZeroRotator, Params);
	if (Effect)
	{
		Effect->Sprite->SetFlipbook(Flipbook);
		Effect->Sprite->SetWorldScale3D(FVector(Scale));
		Effect->Sprite->PlayFromStart();
		Effect->SetLifeSpan(FMath::Max(0.05f, Flipbook->GetTotalDuration()));
		if (Follow)
		{
			Effect->AttachToActor(Follow, FAttachmentTransformRules::KeepWorldTransform);
		}
	}
	return Effect;
}
