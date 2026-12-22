#pragma once

#include "CoreMinimal.h"
#include "EnemyBase.h"
#include "EnemyAI.generated.h"

class ABullet;

UCLASS()
class KAVERIMONSOONSPIRE_API AEnemyAI : public AEnemyBase
{
	GENERATED_BODY()

public:
	AEnemyAI();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement")
	float MoveSpeed = 160.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement")
	float PatrolDistance = 300.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float ShootInterval = 1.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	TSubclassOf<ABullet> EnemyBulletClass;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float BulletSpeed = 400.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float BulletDamage = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	class AActor* Player;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	class USceneComponent* FirePoint;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void UpdateAI() override;

private:
	FVector StartPosition;
	float ShootTimer = 0.0f;
	int32 Direction = 1;

	void ImpBehavior();
	void GuardBehavior();
	void SpiritBehavior();
	void CultistBehavior();
	void ShootAtPlayer();
	void ShootRadial(int32 Count);
	void ShootBurst(int32 Count);
	void SpawnBullet(FVector Direction);
	void FlipSprite();
};
