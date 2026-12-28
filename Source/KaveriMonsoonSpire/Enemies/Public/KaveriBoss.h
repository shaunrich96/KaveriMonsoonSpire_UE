#pragma once

#include "CoreMinimal.h"
#include "EnemyBase.h"
#include "EnemyShot.h"
#include "KaveriEnemy.h"
#include "KaveriBoss.generated.h"

class AEnemyAI;
class UPaperFlipbook;
class UParticleSystemComponent;
class UPrimitiveComponent;
class USphereComponent;
class UStaticMesh;

UENUM(BlueprintType)
enum class EBossPhase : uint8
{
	Phase1,
	Phase2,
	Phase3,
	Enraged,
	Defeated
};

// The moves every boss is drawn with
UENUM(BlueprintType)
enum class EBossAnim : uint8
{
	Idle,
	Move,	// walking. Those that float have none, and use Idle
	Strike,
	Slam,
	Cast,
	Rage,
	Defeat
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
	FVector ProjectileOffset = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 ProjectileCount = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float ProjectileSpread = 15.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float ProjectileSpeed = 800.0f;

	// Shots can come in several rounds, VolleyDelay seconds apart. VolleyTurn turns each round of a Wheel by so many degrees
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 Volleys = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float VolleyDelay = 0.3f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float VolleyTurn = 0.0f;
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
	float PhaseTransitionTime = 1.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	bool bInvulnerableDuringTransition = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	TArray<FVector> TeleportPositions;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float MinTimeBetweenAttacks = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float MaxTimeBetweenAttacks = 5.0f;

	// Damage for touching its body, except while it changes phase. A dash goes through unhurt
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	int32 ContactDamage = 1;

	// Warning before each special attack, so she has time to dodge. In Art/Enemies/source/figure/moves.py blows land on frame 12 of 20 a second
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	float AttackWindupTime = 0.6f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	FLinearColor AttackWarningColor = FLinearColor(1.0f, 0.8f, 0.2f, 1.0f);

	// Look of the plain shot used by attacks that have no ProjectileClass
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	UStaticMesh* DefaultProjectileMesh = nullptr;

	// What it throws, taken in turn. Shots that run along the floor are always wheels
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	TArray<EEnemyShot> ShotKinds = { EEnemyShot::Ember };

	// What runs along the floor in a GroundWave, and what breaks out of it in an Eruption
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	EEnemyShot WaveKind = EEnemyShot::Wheel;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	EEnemyShot EruptionKind = EEnemyShot::Root;

	// Who comes to help in a Summon
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	EEnemyType SummonType = EEnemyType::Maricha;

	// The colors of the plain shots that stand in for missing art, taken in turn
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Boss")
	TArray<FLinearColor> ShotColors = { FLinearColor::Red };

	// Which drawings it uses: /Game/Bosses/Flipbooks/FB_<ArtName>_<move>. They face left. Without them it is a plain shape
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation")
	FString ArtName;

	// Unreal units for one pixel of the drawings. The same as Kaveri's
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation")
	float SpritePixelScale = 0.6f;

	// How high its drawing floats above the floor
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation")
	float HoverHeight = 0.0f;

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

	// From the moment it is on the screen, or she enters the arena, until the boss is beaten
	UFUNCTION(BlueprintPure, Category = "Boss")
	bool IsFightActive() const { return bFightStarted && CurrentHealth > 0; }

	UFUNCTION(BlueprintPure, Category = "Animation")
	EBossAnim GetAnim() const { return CurrentAnim; }

	UFUNCTION(BlueprintPure, Category = "Animation")
	bool HasAnim(EBossAnim Anim) const { return LoadedFlipbooks.Contains(Anim); }

	// Running or leaping across the arena
	UFUNCTION(BlueprintPure, Category = "Boss")
	bool IsRushing() const { return RushTimeLeft > 0.0f; }

	virtual void ApplyHit(int32 Damage, FVector KnockbackDirection, float KnockbackForce) override;
	virtual void Die() override;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void UpdateState(float DeltaSeconds) override;
	virtual void MoveTowardsTarget(float DeltaSeconds) override;
	virtual void UpdateAttack(float DeltaSeconds) override;

	UFUNCTION()
	void OnPlayerEnteredArena(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);


private:
	FBossAttackPattern PendingAttack;
	bool bWindingUp = false;
	float WindupTimer = 0.0f;
	float NextAttackDelay = 0.0f;
	FVector ArenaCenter;
	bool bFightStarted = false;

	bool IsOnScreen() const;
	void HurtOnTouch();

	FBossAttackPattern VolleyAttack;
	int32 VolleysLeft = 0;
	float VolleyTimer = 0.0f;

	// Charge and Leap
	FBossAttackPattern RushAttack;
	float RushTimeLeft = 0.0f;
	float RushTime = 0.0f;
	float RushTo = 0.0f;
	float RushWay = 1.0f;
	bool bLetsHerThrough = false;

	bool IsTouchingHer(float Margin) const;
	void StartRush(const FBossAttackPattern& Attack);
	void UpdateRush(float DeltaSeconds);
	void StopRush();

	// Where the floor is about to break open
	TArray<FVector> MarkedPlaces;
	void Erupt(const FBossAttackPattern& Attack, int32 Volley);

	TArray<TWeakObjectPtr<AEnemyAI>> Helpers;
	bool HasRoomForHelpers() const;
	void SummonHelpers(const FBossAttackPattern& Attack);

	EBossAnim CurrentAnim = EBossAnim::Idle;

	UPROPERTY(Transient)
	TMap<EBossAnim, UPaperFlipbook*> LoadedFlipbooks;

	UPROPERTY(Transient)
	TArray<UPaperFlipbook*> ShotArt;

	void StandOnFloor();
	void LoadFlipbooks();
	void PlayAnim(EBossAnim Anim);
	void UpdateAnim();
	static EBossAnim GetAttackAnim(const FString& AttackName);
	static bool IsShotAttack(const FString& AttackName);

	void UpdateBoss(float DeltaSeconds);
	void UpdatePhaseTransitions(float DeltaSeconds);
	const TArray<FBossAttackPattern>& GetPhaseAttacks() const;
	void SelectNextAttack();
	void CancelWindup();
	void HitTarget(const FBossAttackPattern& Attack, bool bGroundOnly);
	void TeleportBesideTarget(float Distance);
	void PerformAttack(const FBossAttackPattern& Attack);
	void SpawnProjectiles(const FBossAttackPattern& Attack, int32 Volley = 0);
	void SpawnShot(const FBossAttackPattern& Attack, const FVector& Location, const FVector& Direction, int32 ColorIndex);
	void UpdateVolleys(float DeltaSeconds);
	void UpdatePhaseTransition(float DeltaSeconds);
	void StartPhaseTransition(EBossPhase NextPhase);
	void CompletePhaseTransition();
	void SpawnPhaseTransitionEffects();
};
