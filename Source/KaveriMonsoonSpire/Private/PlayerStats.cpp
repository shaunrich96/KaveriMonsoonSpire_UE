#include "PlayerStats.h"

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
	float Mult = 1.0f;
	if (bRapidFireActive)
		Mult *= 0.6f;
	return Mult;
}
