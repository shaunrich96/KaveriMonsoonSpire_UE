#include "PlayerStats.h"

void UPlayerStats::ApplySkill(const FString& SkillId)
{
	if (SkillId == TEXT("blade"))
		MeleeDamageBonus += 1.0f;
	else if (SkillId == TEXT("rapid"))
		FireRateBonus += 0.2f;
	else if (SkillId == TEXT("iron"))
	{
		MaxHp += 2;
		CurrentHp += 2;
	}
	else if (SkillId == TEXT("step"))
		MoveSpeed *= 1.2f;
	else if (SkillId == TEXT("pierce"))
		bPiercingShots = true;
	else if (SkillId == TEXT("spread"))
		ExtraProjectiles += 1;
	else if (SkillId == TEXT("shield"))
	{
		bHasStartingShield = true;
		RestoreStartingShield();
	}
	else if (SkillId == TEXT("arch"))
		DamageBonusPercent += 30;
}

void UPlayerStats::RestoreStartingShield()
{
	bStartingShieldReady = bHasStartingShield;
}

int32 UPlayerStats::GetWeaponDamage(float WeaponDamage, bool bIsMelee) const
{
	// Enemy health is whole numbers, so the percentage rounds up. Rounding down would lose it on small hits
	const int32 Base = FMath::FloorToInt(WeaponDamage + ExtraDamage + (bIsMelee ? MeleeDamageBonus : 0.0f));
	return (Base * (100 + DamageBonusPercent) + 99) / 100;
}

void UPlayerStats::ResetRunModifiers()
{
	ExtraMoveSpeed = 0.0f;
	ExtraDamage = 0.0f;
	ExtraProjectiles = 0;
	bRapidFireActive = false;
	bSpreadShotActive = false;
	bShieldActive = false;
}

float UPlayerStats::GetMoveSpeed() const
{
	return MoveSpeed + ExtraMoveSpeed;
}

float UPlayerStats::GetMoveSpeedMultiplier() const
{
	const float NormalSpeed = GetDefault<UPlayerStats>()->MoveSpeed;
	return NormalSpeed > 0.0f ? GetMoveSpeed() / NormalSpeed : 1.0f;
}

float UPlayerStats::GetEffectiveDamage() const
{
	return Damage + ExtraDamage;
}

float UPlayerStats::GetFireRateMultiplier() const
{
	// Multiplies the wait between shots, so firing 20% faster divides it by 1.2
	float Mult = 1.0f / (1.0f + FireRateBonus);
	if (bRapidFireActive)
		Mult *= 0.6f;
	return Mult;
}
