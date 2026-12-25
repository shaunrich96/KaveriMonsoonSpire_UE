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
	Orbit   // circles the one who threw it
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
	EBulletMotion Motion = EBulletMotion::Straight;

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
	bool bComingBack = false;
	float OrbitRadius = 0.0f;
	float OrbitAngle = 0.0f;

	void UpdateReturn(float DeltaSeconds);
	void UpdateOrbit(float DeltaSeconds);
	bool HasLanded(const FVector& From) const;
	void PlayHitEffect(const FVector& Location);

	void ReturnToPool();

	// Her shots end at the edge of the screen, so nothing is hit out of sight
	bool HasLeftScreen() const;
};
