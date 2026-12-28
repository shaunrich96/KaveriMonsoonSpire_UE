#pragma once

#include "CoreMinimal.h"
#include "EnemyBase.h"
#include "EnemyAI.generated.h"

class ABullet;
enum class EEnemyShot : uint8;
class UPaperFlipbook;
class UPaperFlipbookComponent;

UENUM(BlueprintType)
enum class EEnemyAnim : uint8
{
	Idle,
	Move,
	Attack,
	Hit,
	Defeat
};

UCLASS()
class KAVERIMONSOONSPIRE_API AEnemyAI : public AEnemyBase
{
	GENERATED_BODY()

public:
	AEnemyAI();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement")
	float MoveSpeed = 160.0f;

	// Every walk, of enemies and bosses, is drawn for this speed, in units a second. SPEED in Art/Enemies/source/figure/speeds.py must match
	static constexpr float DrawnMoveSpeed = 200.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement")
	float PatrolDistance = 300.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float ShootInterval = 1.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	TSubclassOf<ABullet> EnemyBulletClass;

	// Look of the plain shot, used until EnemyBulletClass is set to a Blueprint
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	class UStaticMesh* DefaultBulletMesh = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float BulletSpeed = 400.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float BulletDamage = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	class AActor* Player;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	class USceneComponent* FirePoint;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Animation")
	UPaperFlipbookComponent* Sprite;

	// Named after the enemy and the move, such as Imp_Attack. An enemy without a move of its own keeps standing.
	// Not used by Blueprints that have a picture of their own
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation")
	TMap<FName, TSoftObjectPtr<UPaperFlipbook>> Flipbooks;

	// The sprites are drawn larger than they show, like Kaveri's
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation")
	float SpritePixelScale = 0.6f;

	// It stops and begins its attack move this long before the shot leaves. In Art/Enemies/source/figure/moves.py it leaves on frame 7 of 20 a second
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation")
	float AttackLeadTime = 0.35f;

	// The whole attack move, before and after the shot
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Animation")
	float AttackTime = 0.7f;

	UFUNCTION(BlueprintPure, Category = "Animation")
	EEnemyAnim GetAnim() const { return CurrentAnim; }

	virtual void BecomeType(EEnemyType Type) override;

	// For enemies that appear during play, such as a boss's helpers. Clearing a level removes them by this tag
	static const FName SummonedTag;
	static AEnemyAI* Summon(UWorld* World, EEnemyType Type, const FVector& Location, float HealthFactor = 1.0f, float SpeedFactor = 1.0f);

	virtual float TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void UpdateAI() override;
	virtual FLinearColor GetPlaceholderColor() const override;

private:
	FVector StartPosition;
	float ShootTimer = 0.0f;
	int32 Direction = 1;
	float BlockedTime = 0.0f;
	float AttackTimeLeft = 0.0f;
	EEnemyAnim CurrentAnim = EEnemyAnim::Idle;

	UPROPERTY(Transient)
	TMap<EEnemyAnim, UPaperFlipbook*> LoadedFlipbooks;

	void LoadFlipbooks();
	void PlayAnim(EEnemyAnim Anim);
	void UpdateAnim(float DeltaSeconds);
	bool IsAttacking() const { return AttackTimeLeft > 0.0f; }

	void Patrol(float DeltaSeconds);
	bool HasFloorAhead(int32 Way) const;
	bool FellIntoPit() const;
	void TakeShape();
	bool Floats() const;
	void WaitForReach(bool bCanReach);
	float GetWayToHer() const;
	bool IsOnHerFloor() const;
	bool HasFloorAt(float X, float Z) const;
	void HurtOnTouch();

	void JalaPishachaBehavior();
	void NagaBehavior();
	void GandabherundaBehavior();
	void NaginiBehavior();
	void MahishaBehavior();
	void ChurelBehavior();
	void BhutaBehavior();
	void LeaperBehavior();
	void KuttichathanBehavior();
	void NishacharaBehavior();
	void MarichaBehavior();
	void RaktabijaBehavior();
	void LeapAtHer();
	void Burst();
	bool FindBlinkPlace(FVector& Place) const;

	// How long a charge, a dive or a fuse still lasts
	float ActionTimeLeft = 0.0f;
	float ActionTime = 0.0f;
	float ActionWay = 1.0f;
	FVector ActionFrom = FVector::ZeroVector;
	FVector ActionTo = FVector::ZeroVector;
	bool bBlinked = false;
	bool bTypeSet = false;

	void ImpBehavior();
	void GuardBehavior();
	void SpiritBehavior();
	void CultistBehavior();
	void ThrowEmber();
	void SlamMace();
	void ShootRadial(int32 Count);
	void ShootHoming(int32 Count);
	void ShootBurst(int32 Count);
	ABullet* SpawnBullet(EEnemyShot Kind, const FVector& Velocity);
	FVector GetMuzzle() const;

	// So that an enemy with two attacks can take turns
	int32 AttackCount = 0;

	UPROPERTY(Transient)
	TArray<UPaperFlipbook*> ShotArt;
	void FlipSprite();
};
