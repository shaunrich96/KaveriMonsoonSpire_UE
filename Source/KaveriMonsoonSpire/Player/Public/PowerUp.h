#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PlayerStats.h"
#include "PowerUp.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API APowerUp : public AActor
{
	GENERATED_BODY()

public:
	APowerUp();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "PowerUp")
	TEnumAsByte<EPowerUpType> PowerUpType = EPowerUpType::Coin;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "PowerUp")
	int32 Value = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "PowerUp")
	float Duration = 6.0f;

protected:
	virtual void BeginPlay() override;

	UFUNCTION()
	void OnOverlapBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

private:
	void Apply(class AKaveriCharacter* Player);
	void ResetRapid();
	void ResetSpread();
	void ResetDamage();
	void ResetSpeed();

	FTimerHandle ResetTimerHandle;
};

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
