#pragma once

#include "CoreMinimal.h"
#include "KaveriEnemy.h"
#include "KaveriBoss.generated.h"

class UPaperFlipbookComponent;
class UAttributeComponent;
class UParticleSystemComponent;
class USceneComponent;

UENUM(BlueprintType)
enum class EBossPhase : uint8
{
	Phase1,
	Phase2,
	Phase3,
	Enraged,
	Defeated
};

USTRUCT(BlueprintType)
struct FBossAttackPattern
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString AttackName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Cooldown = 5.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Duration = 3.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Damage = 20.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Range = 500.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bRequiresLineOfSight = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TSubclassOf<class AActor> ProjectileClass;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FVector ProjectileOffset;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 ProjectileCount = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float ProjectileSpread = 15.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float ProjectileSpeed = 800.0f;
};

UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriBoss : public AKaveriEnemy
{
	GENERATED_BODY()

public:
	AKaveriBoss();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Boss")
	USphereComponent* ArenaBoundary;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Boss")
	UParticleSystemComponent* PhaseTransitionEffect;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	EBossPhase CurrentPhase = EBossPhase::Phase1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	TArray<FBossAttackPattern> Phase1Attacks;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	TArray<FBossAttackPattern> Phase2Attacks;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	TArray<FBossAttackPattern> Phase3Attacks;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	TArray<FBossAttackPattern> EnragedAttacks;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float Phase2HealthThreshold = 0.66f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float Phase3HealthThreshold = 0.33f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float EnragedHealthThreshold = 0.15f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float PhaseTransitionTime = 3.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	bool bInvulnerableDuringTransition = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	TArray<FVector> TeleportPositions;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float MinTimeBetweenAttacks = 2.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float MaxTimeBetweenAttacks = 5.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	bool bCanTeleport = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float TeleportCooldown = 8.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float TeleportRange = 1000.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Boss")
	int32 CurrentAttackIndex = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Boss")
	float AttackTimer = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Boss")
	float TeleportTimer = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Boss")
	bool bIsTransitioning = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadWrite, Category = "Boss")
	float TransitionTimer = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	FString BossName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	FString BossTitle;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	FString BossLore;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	int32 BossLevel = 1;

	UFUNCTION(BlueprintCallable, Category = "Boss")
	void TransitionToNextPhase();

	UFUNCTION(BlueprintCallable, Category = "Boss")
	void ExecuteAttack(const FBossAttackPattern& Attack);

	UFUNCTION(BlueprintCallable, Category = "Boss")
	void TeleportToRandomPosition();

	UFUNCTION(BlueprintCallable, Category = "Boss")
	void EnterEnragedState();

	UFUNCTION(BlueprintCallable, Category = "Boss")
	void OnPlayerEnteredArena(AKaveriCharacter* Player);

	UFUNCTION(BlueprintCallable, Category = "Boss")
	void OnPlayerLeftArena(AKaveriCharacter* Player);

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void BeginPlay() override;

private:
	void UpdateBoss(float DeltaSeconds);
	void UpdatePhaseTransitions(float DeltaSeconds);
	void SelectNextAttack();
	void PerformAttack(const FBossAttackPattern& Attack);
	void SpawnProjectiles(const FBossAttackPattern& Attack);
	void UpdatePhaseTransition(float DeltaSeconds);
	void CheckPhaseTransition();
	void StartPhaseTransition(EBossPhase NextPhase);
	void CompletePhaseTransition();
	void SpawnPhaseTransitionEffects();
	void OnPhaseTransitionComplete();
};
