#pragma once

#include "CoreMinimal.h"
#include "EnemyBase.h"
#include "BossBase.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API ABossBase : public AEnemyBase
{
	GENERATED_BODY()

public:
	ABossBase();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	int32 BossNumber = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	int32 MaxHp = 40;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float PhaseTransitionHealth = 0.5f;

	UPROPERTY(BlueprintReadWrite, Category = "Boss")
	int32 CurrentPhase = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Arena")
	class AActor* ArenaLeft;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Arena")
	class AActor* ArenaRight;

protected:
	virtual void BeginPlay() override;

	UFUNCTION(BlueprintCallable, Category = "Boss")
	void TakeBossDamage(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "Boss")
	virtual void OnPhaseTransition();
};
