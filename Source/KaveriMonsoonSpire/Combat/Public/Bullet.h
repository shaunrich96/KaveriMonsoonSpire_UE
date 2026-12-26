#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Bullet.generated.h"

class UPaperFlipbook;
class UPaperFlipbookComponent;
class UPaperSpriteComponent;
class UProjectileMovementComponent;
class USphereComponent;
class UMaterialInterface;
class UStaticMesh;

UENUM(BlueprintType)
enum class EBulletMotion : uint8
{
	Straight,
	Arc,    // falls, and splashes on whatever it lands on
	Return, // comes back to the one who threw it
	Orbit,  // circles the one who threw it
	Roll,   // along the floor, down steps and into pits
	Weave,  // up and down across its path
	Home    // turns after Kaveri for a while
};

UCLASS()
class KAVERIMONSOONSPIRE_API ABullet : public AActor
{
	GENERATED_BODY()

public:
	ABullet();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Combat")
	USceneComponent* SceneRoot;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Combat")
	UPaperSpriteComponent* SpriteComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Combat")
	USphereComponent* CollisionComponent;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Combat")
	UProjectileMovementComponent* MovementComponent;

	UPROPERTY()
	FVector Direction;

	UPROPERTY()
	float Speed = 1000.0f;

	UPROPERTY()
	float Damage = 1.0f;

	UPROPERTY()
	bool bPierces = false;

	UPROPERTY()
	FString BulletOwner;

	UPROPERTY()
	float Lifetime = 2.0f;

	UPROPERTY()
	float Timer = 0.0f;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void Initialize(FVector InDir, float InSpeed, float InDmg, bool bInPierces, FLinearColor InColor, FString InOwner);

	// Gives it a plain round shape, for shots that have no picture of their own. Call after Initialize, which sets its color
	void AddOrb(UStaticMesh* Mesh, float Scale);

	// Gives it a moving picture. It starts Lift above where the shot really flies, to meet the weapon that fired it, and eases down
	void SetLook(UPaperFlipbook* Flipbook, float Scale, float Lift = 0.0f);

	// Call after Initialize. Size is how far the shot reaches around its middle
	void SetMotion(EBulletMotion InMotion, float InLifetime, float Size = 8.0f);

	// For Orbit: the distance it circles at, and the angle it starts from in degrees
	void SetOrbit(float Radius, float StartAngle);

	// Played where it hits something
	UPROPERTY()
	UPaperFlipbook* HitEffect = nullptr;

	UPROPERTY()
	float HitEffectScale = 0.6f;

	UPROPERTY()
	EBulletMotion Motion = EBulletMotion::Straight;

	// Arcs always do, with their splash. Rolling shots do too
	UPROPERTY()
	bool bStopsAtWalls = false;

	// Kaveri's shots destroy the enemies' shots they touch, except these
	UPROPERTY()
	bool bUnbreakable = false;

	// How far it flies before it fades. A returning shot turns back there instead. 0 means no limit
	UPROPERTY()
	float Range = 0.0f;

	static constexpr float ArcGravityScale = 1.6f;

	// Without a front, its picture stays upright and is only mirrored when it flies left. Call after Initialize
	void SetPointsAhead(bool bPointsAhead);

	// Ends it with its hit effect
	void Break();

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	UFUNCTION()
	void OnOverlapBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);

private:
	// Glows, so a shot shows against a dark background
	UPROPERTY()
	UMaterialInterface* OrbMaterial;

	FLinearColor Color = FLinearColor::White;

	UPROPERTY()
	UPaperFlipbookComponent* Look = nullptr;

	float LookLift = 0.0f;
	float LookDepth = 4.0f; // in front of the characters
	float LookScale = 1.0f;
	FVector Start = FVector::ZeroVector;
	float GetDistanceFlown() const;
	void UpdateRange();

	// What it was already touching when it appeared, before it knew whose shot it was
	TArray<TWeakObjectPtr<UPrimitiveComponent>> TouchedAtStart;
	void Touch(AActor* OtherActor, UPrimitiveComponent* OtherComp);
	bool bComingBack = false;
	float OrbitRadius = 0.0f;
	float OrbitAngle = 0.0f;

	void UpdateReturn(float DeltaSeconds);
	void UpdateOrbit(float DeltaSeconds);
	void UpdateRoll(float DeltaSeconds);
	bool IsOnSpikes() const;
	void UpdateHome(float DeltaSeconds);

	// Where it was a frame ago, so that fast shots can't jump past each other
	FVector LastLocation = FVector::ZeroVector;
	void DestroyEnemyShots();
	bool HasLanded(const FVector& From) const;
	void PlayHitEffect(const FVector& Location);

	void ReturnToPool();

	// Her shots end at the edge of the screen, so nothing is hit out of sight
	bool HasLeftScreen() const;
};
