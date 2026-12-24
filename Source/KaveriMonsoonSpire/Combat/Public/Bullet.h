#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Bullet.generated.h"

class UPaperSpriteComponent;
class UProjectileMovementComponent;
class USphereComponent;
class UMaterialInterface;
class UStaticMesh;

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

	void ReturnToPool();
};
