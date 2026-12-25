#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "EnemyBase.generated.h"

UENUM(BlueprintType)
enum class EEnemyType : uint8
{
	Imp,
	Guard,
	Spirit,
	Cultist,
	Boss
};

UCLASS()
class KAVERIMONSOONSPIRE_API AEnemyBase : public ACharacter
{
	GENERATED_BODY()

public:
	AEnemyBase();

	// Plain shape shown while a Blueprint gives it no picture of its own
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	class UStaticMeshComponent* Placeholder;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stats")
	EEnemyType EnemyType = EEnemyType::Imp;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stats")
	int32 MaxHp = 1;

	UPROPERTY(BlueprintReadWrite, Category = "Stats")
	int32 CurrentHp = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	int32 RaindropValue = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float KnockbackResistance = 0.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	int32 ContactDamage = 1;

	// Chance to drop an item when beaten, 0 to 1
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float ItemDropChance = 0.12f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float ContactKnockback = 400.0f;

	UPROPERTY()
	bool bIsDead = false;

	virtual float TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

	// Walking into her, or her walking into it, hurts her
	virtual void NotifyHit(UPrimitiveComponent* MyComp, AActor* Other, UPrimitiveComponent* OtherComp, bool bSelfMoved, FVector HitLocation, FVector HitNormal, FVector NormalImpulse, const FHitResult& Hit) override;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void ApplyKnockback(FVector Force);

	// It stands dazed for a while, without moving or attacking
	UFUNCTION(BlueprintCallable, Category = "Combat")
	void Stun(float Seconds) { StunTimeLeft = FMath::Max(StunTimeLeft, Seconds); }

	UFUNCTION(BlueprintCallable, Category = "Combat")
	bool IsStunned() const { return StunTimeLeft > 0.0f; }

	UFUNCTION(BlueprintCallable, Category = "Combat")
	int32 GetCurrentHp() const { return CurrentHp; }

	UFUNCTION(BlueprintCallable, Category = "Combat")
	int32 GetMaxHp() const { return MaxHp; }

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	virtual void UpdateAI();
	virtual FLinearColor GetPlaceholderColor() const;

protected:
	FTimerHandle AI_TimerHandle;
	float StunTimeLeft = 0.0f;
};
