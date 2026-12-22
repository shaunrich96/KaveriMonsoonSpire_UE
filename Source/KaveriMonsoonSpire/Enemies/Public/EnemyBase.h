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

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float ContactKnockback = 400.0f;

	UPROPERTY()
	bool bIsDead = false;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void TakeDamage(int32 Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser);

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void ApplyKnockback(FVector Force);

	UFUNCTION(BlueprintCallable, Category = "Combat")
	int32 GetCurrentHp() const { return CurrentHp; }

	UFUNCTION(BlueprintCallable, Category = "Combat")
	int32 GetMaxHp() const { return MaxHp; }

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	virtual void UpdateAI();

protected:
	FTimerHandle AI_TimerHandle;
};
