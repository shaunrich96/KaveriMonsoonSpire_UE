#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WeaponSystem.generated.h"

UENUM(BlueprintType)
enum class EWeaponType : uint8
{
	VeenaBlade,
	ThunderBow,
	MonsoonGourd,
	TempleBell,
	LotusShuriken
};

USTRUCT(BlueprintType)
struct FWeaponData
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString WeaponName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	EWeaponType Type = EWeaponType::VeenaBlade;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TSubclassOf<class ABullet> BulletClass;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Damage = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float FireRate = 0.15f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float BulletSpeed = 1000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 ProjectileCount = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float SpreadAngle = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bPierces = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bIsMelee = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float MeleeRange = 120.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FLinearColor BulletColor = FLinearColor::White;
};

UCLASS(ClassGroup=(Custom), meta=(BlueprintSpawnableComponent))
class KAVERIMONSOONSPIRE_API UWeaponSystem : public UActorComponent
{
	GENERATED_BODY()

public:
	UWeaponSystem();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapons")
	TArray<FWeaponData> Weapons;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapons")
	EWeaponType CurrentWeapon = EWeaponType::VeenaBlade;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	AActor* FirePoint;

	UPROPERTY()
	class AKaveriCharacter* PlayerCharacter;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void TryShoot();

	UFUNCTION(BlueprintCallable, Category = "Combat")
	FWeaponData GetWeaponData(EWeaponType Type) const;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	EWeaponType GetCurrentWeapon() const { return CurrentWeapon; }

	UFUNCTION(BlueprintCallable, Category = "Combat")
	FString GetCurrentWeaponName() const;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	bool CanFire() const;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void SwitchWeapon(int32 Direction);

	UFUNCTION(BlueprintCallable, Category = "Combat")
	bool CanUnlockWeapon(EWeaponType Type) const;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	float NextFireTime = 0.0f;
	float NextWeaponSwitchTime = 0.0f;

	void FireBullet(const FWeaponData& Weapon, float AngleOffset, const FVector2D& OverrideAimDir);
	void PerformMeleeAttack(const FWeaponData& Weapon, const FVector2D& OverrideAimDir);
};
