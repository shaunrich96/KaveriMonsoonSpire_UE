#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WeaponEffect.generated.h"

class UPaperFlipbook;
class UPaperFlipbookComponent;

// Plays a flipbook once, in front of the characters, and disappears
UCLASS()
class KAVERIMONSOONSPIRE_API AWeaponEffect : public AActor
{
	GENERATED_BODY()

public:
	AWeaponEffect();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Combat")
	UPaperFlipbookComponent* Sprite;

	// Does nothing without a flipbook. Follow keeps it at the same place beside that actor
	static AWeaponEffect* Play(UWorld* World, UPaperFlipbook* Flipbook, const FVector& Location, float Scale, AActor* Follow = nullptr);
};
