#pragma once

#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "PlayerStats.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API UPlayerStats : public UObject
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stats")
	int32 MaxHp = 4;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Stats")
	int32 CurrentHp = 4;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement")
	float MoveSpeed = 1.6f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement")
	float JumpForce = 940.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float Damage = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float FireRate = 0.15f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement")
	float DashSpeed = 800.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement")
	float DashDuration = 0.3f;

	UPROPERTY(BlueprintReadWrite, Category = "RuntimeModifiers")
	float ExtraMoveSpeed = 0.0f;

	UPROPERTY(BlueprintReadWrite, Category = "RuntimeModifiers")
	float ExtraDamage = 0.0f;

	UPROPERTY(BlueprintReadWrite, Category = "RuntimeModifiers")
	int32 ExtraProjectiles = 0;

	UPROPERTY(BlueprintReadWrite, Category = "RuntimeModifiers")
	bool bRapidFireActive = false;

	UPROPERTY(BlueprintReadWrite, Category = "RuntimeModifiers")
	bool bSpreadShotActive = false;

	UPROPERTY(BlueprintReadWrite, Category = "RuntimeModifiers")
	bool bShieldActive = false;

	UPROPERTY(BlueprintReadWrite, Category = "RuntimeModifiers")
	float ShieldEndTime = 0.0f;

	// Bought skills. These last, so ResetRunModifiers and expiring power-ups leave them alone
	UPROPERTY(BlueprintReadOnly, Category = "Skills")
	float MeleeDamageBonus = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Skills")
	int32 DamageBonusPercent = 0;

	UPROPERTY(BlueprintReadOnly, Category = "Skills")
	float FireRateBonus = 0.0f;

	UPROPERTY(BlueprintReadOnly, Category = "Skills")
	bool bPiercingShots = false;

	UPROPERTY(BlueprintReadOnly, Category = "Skills")
	bool bHasStartingShield = false;

	// True until the starting shield absorbs its one hit
	UPROPERTY(BlueprintReadOnly, Category = "Skills")
	bool bStartingShieldReady = false;

	// Call once for each owned skill. Weapon unlocks are checked by UWeaponSystem instead
	void ApplySkill(const FString& SkillId);

	// Gives the starting shield back at the start of a run, if she owns it
	UFUNCTION(BlueprintCallable, Category = "Stats")
	void RestoreStartingShield();

	// Whole damage for one hit with a weapon, after skills and power-ups
	UFUNCTION(BlueprintPure, Category = "Stats")
	int32 GetWeaponDamage(float WeaponDamage, bool bIsMelee) const;

	UFUNCTION(BlueprintCallable, Category = "Stats")
	void ResetRunModifiers();

	UFUNCTION(BlueprintCallable, Category = "Stats")
	float GetMoveSpeed() const;

	// GetMoveSpeed compared with the class default, so 1 means normal speed
	UFUNCTION(BlueprintCallable, Category = "Stats")
	float GetMoveSpeedMultiplier() const;

	UFUNCTION(BlueprintCallable, Category = "Stats")
	float GetEffectiveDamage() const;

	UFUNCTION(BlueprintCallable, Category = "Stats")
	float GetFireRateMultiplier() const;
};
