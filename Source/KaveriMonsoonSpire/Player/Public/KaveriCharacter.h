#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "PlayerStats.h"
#include "KaveriCharacter.generated.h"

class UCameraComponent;
class UPaperFlipbook;
class UPaperFlipbookComponent;
class USpringArmComponent;
class UWeaponSystem;

UENUM(BlueprintType)
enum class EKaveriAnim : uint8
{
	Idle,
	Sprint,
	JumpRise,
	JumpApex,
	JumpFall,
	JumpLand
};

UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AKaveriCharacter();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	UWeaponSystem* WeaponSystem;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	UPaperFlipbookComponent* Sprite;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	USpringArmComponent* CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	UCameraComponent* SideCamera;

	// One flipbook per animation. Defaults to the assets made by Art/Kaveri/import_to_unreal.py
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animation")
	TMap<EKaveriAnim, TSoftObjectPtr<UPaperFlipbook>> Flipbooks;

	// World units per sprite pixel. She is about 100 px tall, so 1.75 fills the default capsule
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animation")
	float SpriteScale = 1.75f;

	UPROPERTY(BlueprintReadOnly, Category = "Animation")
	EKaveriAnim CurrentAnim = EKaveriAnim::Idle;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Stats")
	UPlayerStats* Stats;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Input")
	class UEnhancedInputLocalPlayerSubsystem* InputSubsystem;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float InvulnDuration = 1.5f;

	UPROPERTY(BlueprintReadWrite, Category = "Combat")
	float InvulnTimer = 0.0f;

	UPROPERTY(BlueprintReadWrite, Category = "Movement")
	bool bIsDashing = false;

	UPROPERTY(BlueprintReadWrite, Category = "Combat")
	bool bFacingRight = true;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void TakeKaveriDamage(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void Heal(int32 Amount);

	UFUNCTION(BlueprintCallable, Category = "Movement")
	void Dash();

	UFUNCTION(BlueprintCallable, Category = "Combat")
	bool CanShoot() const;

	UFUNCTION(BlueprintCallable, Category = "Stats")
	int32 GetCurrentHp() const { return Stats ? Stats->CurrentHp : 0; }

	UFUNCTION(BlueprintCallable, Category = "Stats")
	int32 GetMaxHp() const { return Stats ? Stats->MaxHp : 0; }

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

private:
	// Flipbooks kept loaded while she is in play
	UPROPERTY(Transient)
	TMap<EKaveriAnim, UPaperFlipbook*> LoadedFlipbooks;

	FTimerHandle DashTimerHandle;
	bool bWasInAir = false;

	void EndDash();
	void MoveRight(float Value);
	void UpdateAnimation();
	void PlayAnim(EKaveriAnim NewAnim);
	float DashCooldownTimer = 0.0f;
	float DashCooldownDuration = 1.0f;
};
