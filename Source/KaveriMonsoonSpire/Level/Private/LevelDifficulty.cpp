#include "LevelDifficulty.h"
#include "EnemyAI.h"
#include "KaveriBoss.h"
#include "LevelRegions.h"

FLevelDifficulty FLevelDifficulty::Of(int32 LevelIndex)
{
	const float Level = FMath::Max(LevelIndex, 0);
	const float Way = FMath::Clamp(Level / FMath::Max(LevelRegions::Num() - 1, 1), 0.0f, 1.0f); // 0 at the first level, 1 at the last
	const auto Rise = [Way](float Last) { return 1.0f + (Last - 1.0f) * Way; };

	FLevelDifficulty D;
	D.Rooms = 4 + FMath::FloorToInt(Level / 8.0f); // 10 at the end
	D.ExtraEnemies = FMath::FloorToInt(Level / 6.0f); // 8 at the end
	D.EnemyHealth = Rise(4.0f);
	D.EnemySpeed = Rise(1.5f);
	D.ShotRate = Rise(1.6f);
	D.ShotSpeed = Rise(1.5f);
	D.BossHealth = Rise(2.2f);
	D.BossRate = Rise(1.5f);
	D.TrapRate = Rise(1.5f);
	D.Raindrops = 1 + FMath::FloorToInt(Level / 10.0f);
	return D;
}

void FLevelDifficulty::ApplyTo(ACharacter& Enemy) const
{
	if (AEnemyBase* Base = Cast<AEnemyBase>(&Enemy))
	{
		Base->MaxHp = FMath::Max(1, FMath::RoundToInt(Base->MaxHp * EnemyHealth));
		Base->RaindropValue *= Raindrops;
	}
	if (AEnemyAI* Shooter = Cast<AEnemyAI>(&Enemy))
	{
		Shooter->MoveSpeed *= EnemySpeed;
		Shooter->ShootInterval /= ShotRate;
		Shooter->BulletSpeed *= ShotSpeed;
	}
	if (AKaveriBoss* Boss = Cast<AKaveriBoss>(&Enemy))
	{
		Boss->MaxHealth = FMath::RoundToInt(Boss->MaxHealth * BossHealth);
		Boss->MoveSpeed *= EnemySpeed;
		Boss->MinTimeBetweenAttacks /= BossRate;
		Boss->MaxTimeBetweenAttacks /= BossRate;
		for (TArray<FBossAttackPattern>* Attacks : { &Boss->Phase1Attacks, &Boss->Phase2Attacks, &Boss->Phase3Attacks, &Boss->EnragedAttacks })
		{
			for (FBossAttackPattern& Attack : *Attacks)
			{
				Attack.Cooldown /= BossRate;
				Attack.ProjectileSpeed *= FMath::Sqrt(ShotSpeed); // they are quick to begin with
			}
		}
	}
}
