#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AudioManager.generated.h"

UCLASS()
class KAVERIMONSOONSPIRE_API AAudioManager : public AActor
{
	GENERATED_BODY()

public:
	AAudioManager();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* ShootSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* Shoot2Sfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* JumpSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* DashSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* HitSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* EnemyHitSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* DieSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* CoinSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* PowerUpSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* ChestOpenSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* BossAlertSfx;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* HubMusic;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* BossMusic;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Audio")
	class USoundBase* FinalMusic;

	// Plays one of the sounds below if the map has an audio manager, for example Play(this, &AAudioManager::PlayJump)
	static void Play(const UObject* WorldContext, void (AAudioManager::*Sound)());

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlaySfx(class USoundBase* Clip, float Volume = 0.5f, float Pitch = 1.0f);

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayShoot() { PlaySfx(ShootSfx, 0.4f, 1.0f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayShoot2() { PlaySfx(Shoot2Sfx, 0.3f, 1.2f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayJump() { PlaySfx(JumpSfx, 0.3f, 1.0f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayDash() { PlaySfx(DashSfx, 0.5f, 0.8f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayHit() { PlaySfx(HitSfx, 0.4f, 1.0f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayEnemyHit() { PlaySfx(EnemyHitSfx, 0.3f, 0.8f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayDie() { PlaySfx(DieSfx, 0.6f, 0.7f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayCoin() { PlaySfx(CoinSfx, 0.3f, 1.5f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayPowerUp() { PlaySfx(PowerUpSfx, 0.4f, 1.2f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayChestOpen() { PlaySfx(ChestOpenSfx, 0.5f, 1.0f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayBossAlert() { PlaySfx(BossAlertSfx, 0.7f, 1.0f); }

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void PlayMusic(class USoundBase* Clip);

	UFUNCTION(BlueprintCallable, Category = "Audio")
	void StopMusic();

private:
	UPROPERTY(Transient)
	class UAudioComponent* Music = nullptr;
};
