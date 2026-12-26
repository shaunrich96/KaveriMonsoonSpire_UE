#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "KaveriEnemy.generated.h"

class AKaveriCharacter;
class UMaterialInstanceDynamic;
class UPaperFlipbookComponent;
class UStaticMeshComponent;

UENUM(BlueprintType)
enum class EKaveriEnemyType : uint8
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

	// Plain shape shown while the sprite has no flipbook, so unfinished enemies can still be seen
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	UStaticMeshComponent* Placeholder;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	EKaveriEnemyType EnemyType = EKaveriEnemyType::Basic;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	EEnemyState CurrentState = EEnemyState::Idle;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	int32 MaxHealth = 5;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Enemy")
	int32 CurrentHealth = 5;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float MoveSpeed = 200.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float ChaseRange = 800.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float AttackRange = 150.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float AttackCooldown = 1.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	int32 AttackDamage = 1;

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

	// Chance that a hit stuns, 0 to 1
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	float StunChance = 0.3f;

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

	// Two of the sounds listed in AudioManager.cpp
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	FName HitSound = TEXT("EnemyHit");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Enemy")
	FName DefeatSound = TEXT("EnemyDie");

	// Unreal damage entry point: weapons and bullets call this
	virtual float TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	virtual void ApplyHit(int32 Damage, FVector KnockbackDirection, float KnockbackForce);

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void Stun(float Duration);

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void Knockback(FVector Direction, float Force, float Duration);

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	virtual void Die();

	UFUNCTION(BlueprintCallable, Category = "Enemy")
	void SetState(EEnemyState NewState);

	UFUNCTION(BlueprintPure, Category = "Enemy")
	bool IsDead() const { return CurrentHealth <= 0; }

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	virtual void MoveTowardsTarget(float DeltaSeconds);
	float GetDistanceToTarget() const;
	void SetBodyColor(const FLinearColor& Color);

	virtual void UpdateState(float DeltaSeconds);
	virtual void UpdateAttack(float DeltaSeconds);

private:
	void UpdateIdle(float DeltaSeconds);
	void UpdatePatrol(float DeltaSeconds);
	void UpdateChase(float DeltaSeconds);
	void UpdateStunned(float DeltaSeconds);
	void UpdateKnockback(float DeltaSeconds);
	void UpdateDead(float DeltaSeconds);

	void PatrolMovement(float DeltaSeconds);
	void AttemptAttack();
	void OnAttackHit();

	UPROPERTY(Transient)
	UMaterialInstanceDynamic* PlaceholderMaterial = nullptr;

	FTimerHandle StunTimer;
	FTimerHandle DamageFlashTimer;
	float AttackTimer = 0.0f;
	FVector LastKnownPlayerPosition;

	void OnDeath();
	void SpawnLoot();
	void ApplyVisualDamageFeedback();
};
