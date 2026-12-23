#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "KaveriEnemy.generated.h"

class AKaveriCharacter;
class UPaperFlipbookComponent;
class UAttributeComponent;

UENUM(BlueprintType)
enum class EEnemyType : uint8
{
	Basic,
	Flying,
	Heavy,
	Ranged,
	Magic,
	MiniBoss
};

UENUM(BlueprintType)
enum class EEnemyState : uint8
{
	Idle,
	Patrol,
	Chase,
	Attack,
	Stunned,
	Knockback,
	Dead
};

UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriEnemy : public ACharacter
{
	GENERATED_BODY()

public:
	AKaveriEnemy();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	UPaperFlipbookComponent* Sprite;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	class UAttributeComponent* Attributes;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	EEnemyType EnemyType = EEnemyType::Basic;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	EEnemyState CurrentState = EEnemyState::Idle;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	int32 MaxHealth = 100;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	int32 CurrentHealth = 100;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float MoveSpeed = 200.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float ChaseRange = 800.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float AttackRange = 150.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float AttackCooldown = 1.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	int32 AttackDamage = 10;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float KnockbackResistance = 0.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	int32 ExperienceReward = 10;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	int32 CurrencyReward = 5;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	TArray<TSubclassOf<class AActor>> LootTable;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float PatrolRadius = 300.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float StunDuration = 1.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	bool bIsStunned = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	bool bIsKnockedBack = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	float KnockbackTimer = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	AKaveriCharacter* TargetPlayer = nullptr;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	FVector PatrolStartPosition;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	FVector PatrolEndPosition;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	bool bPatrolDirection = true;

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void TakeDamage(int32 Damage, FVector KnockbackDirection, float KnockbackForce);

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void Stun(float Duration);

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void Knockback(FVector Direction, float Force, float Duration);

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void Die();

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void SetState(EEnemyState NewState);

	UFUNCTION(BlueprintPure, Category = "Enemy")
	bool IsDead() const { return CurrentHealth <= 0; }

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void ApplyDamageEffect(float DamageMultiplier);

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

private:
	void UpdateState(float DeltaSeconds);
	void UpdateIdle(float DeltaSeconds);
	void UpdatePatrol(float DeltaSeconds);
	void UpdateChase(float DeltaSeconds);
	void UpdateAttack(float DeltaSeconds);
	void UpdateStunned(float DeltaSeconds);
	void UpdateKnockback(float DeltaSeconds);
	void UpdateDead(float DeltaSeconds);

	void MoveTowardsTarget(float DeltaSeconds);
	void PatrolMovement(float DeltaSeconds);
	void AttemptAttack();
	void OnAttackHit();

	FTimerHandle AttackCooldownTimer;
	float AttackTimer = 0.0f;
	FVector LastKnownPlayerPosition;

	void OnDeath();
	void SpawnLoot();
	void ApplyVisualDamageFeedback();
};
