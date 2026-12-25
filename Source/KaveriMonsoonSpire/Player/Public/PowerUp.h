#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PlayerStats.h"
#include "PowerUp.generated.h"

UENUM(BlueprintType)
enum class EPowerUpType : uint8
{
	Heal,
	RapidFire,
	SpreadShot,
	DamageUp,
	Shield,
	SpeedUp,
	Coin
};

UCLASS()
class KAVERIMONSOONSPIRE_API APowerUp : public AActor
{
	GENERATED_BODY()

public:
	APowerUp();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "PowerUp")
	EPowerUpType PowerUpType = EPowerUpType::Coin;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "PowerUp")
	int32 Value = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "PowerUp")
	float Duration = 6.0f;

	// Plain shape shown while a Blueprint gives it no picture of its own
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "PowerUp")
	class UStaticMeshComponent* Placeholder;

	// Its own picture for each kind, from Art/UI
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "PowerUp")
	class UPaperFlipbookComponent* Sprite;

	// "Raindrop", "Heal", "RapidFire" and so on, as in the names of the art
	static FString GetArtName(EPowerUpType Type);

	// Null until Art/import_to_unreal.py has been run
	static class UPaperFlipbook* LoadArt(const FString& Name);

protected:
	virtual void BeginPlay() override;

	UFUNCTION()
	void OnOverlapBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

private:
	void Apply(class AKaveriCharacter* Player);
	void ShowMessage(const FString& Text, float Seconds) const;
	FLinearColor GetColor() const;
};
