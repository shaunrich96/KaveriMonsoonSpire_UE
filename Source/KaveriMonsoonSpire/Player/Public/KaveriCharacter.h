#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "PlayerStats.h"
#include "PowerUp.h"
#include "KaveriCharacter.generated.h"

class UCameraComponent;
class UPaperFlipbook;
class UPaperFlipbookComponent;
class USpringArmComponent;
class UWeaponSystem;
struct FWeaponMove;

UENUM(BlueprintType)
enum class EKaveriAnim : uint8
{
	Idle,
	Sprint,
	JumpRise,
	JumpApex,
	JumpFall,
	JumpLand,
	JumpSummersaultForward,
	JumpSummersaultBackward,
	Attack,
	Dash,
	Hurt,
	Turn,
	Impaled,
	Crouch,
	CrouchWalk,
	CrouchAttack
};

USTRUCT(BlueprintType)
struct FKaveriPalette
{
	GENERATED_BODY()

	// Skin tone - warm brown (South Indian)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor Skin = FLinearColor(0.55f, 0.38f, 0.28f, 1.0f);      // #8C6148
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor SkinShadow = FLinearColor(0.42f, 0.28f, 0.18f, 1.0f); // #6B472E
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor SkinHighlight = FLinearColor(0.68f, 0.48f, 0.35f, 1.0f); // #AD7A59

	// Hair - vibrant pink
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor Hair = FLinearColor(0.96f, 0.26f, 0.63f, 1.0f);       // #F542A0
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor HairShadow = FLinearColor(0.72f, 0.18f, 0.45f, 1.0f);  // #B82E73
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor HairHighlight = FLinearColor(1.0f, 0.5f, 0.75f, 1.0f);  // #FF80BF

	// Clothing - Jasmine-like blue silks with gold accents
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor SilkBlue = FLinearColor(0.22f, 0.47f, 0.87f, 1.0f);    // #3978DE
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor SilkBlueShadow = FLinearColor(0.12f, 0.28f, 0.58f, 1.0f); // #1E4794
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor SilkBlueHighlight = FLinearColor(0.4f, 0.62f, 0.94f, 1.0f); // #669FF0
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor Gold = FLinearColor(0.96f, 0.76f, 0.15f, 1.0f);        // #F5C226
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor GoldShadow = FLinearColor(0.72f, 0.56f, 0.08f, 1.0f);   // #B88F15

	// Veena-Blade - wooden/gold
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor VeenaWood = FLinearColor(0.6f, 0.35f, 0.15f, 1.0f);     // #995A26
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor VeenaGold = FLinearColor(0.9f, 0.75f, 0.2f, 1.0f);      // #E6BF33

	// Effects
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor MonsoonBlue = FLinearColor(0.18f, 0.77f, 0.71f, 1.0f);  // #2EC4B6
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FLinearColor MonsoonPink = FLinearColor(0.96f, 0.42f, 0.74f, 1.0f);  // #F56ABD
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

	// Trail behind her while she sprints
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TArray<UPaperFlipbookComponent*> AfterImages;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	USpringArmComponent* CameraBoom;

	// Her running legs, shown under the upper half of an attack on the run
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	UPaperFlipbookComponent* Legs;

	// Light that gathers round her while attack is held
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	UPaperFlipbookComponent* ChargeGlow;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	UCameraComponent* SideCamera;

	// One flipbook per animation. Defaults to the assets made by Art/Kaveri/import_to_unreal.py
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animation")
	TMap<EKaveriAnim, TSoftObjectPtr<UPaperFlipbook>> Flipbooks;

	// Kaveri's color palette (from reference: South Indian female, brown skin, pink hair, blue Jasmine-like silks)
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance", meta = (DisplayName = "Kaveri Color Palette"))
	FKaveriPalette Palette;

	// World units per sprite pixel. She is about 293 px tall, so 0.6 fills the default capsule
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animation")
	float SpritePixelScale = 0.6f;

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

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void Die();

	// She falls onto the spikes of a pit, whose floor is at this height, and dies whatever protects her
	void Impale(float FloorHeight);

	UFUNCTION(BlueprintPure, Category = "Combat")
	bool IsDead() const { return bIsDead; }

	// Puts her at the start of a level, standing still
	void StartLevelAt(const FVector& Location);

	// The camera shows nothing left or right of these, and stays above the floor when she falls into a pit.
	// Without them it follows her everywhere
	void SetCameraBounds(float Left, float Right, float FloorTop);

	virtual void CalcCamera(float DeltaTime, struct FMinimalViewInfo& OutResult) override;

	virtual void OnStartCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust) override;
	virtual void OnEndCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust) override;

	// How far the camera looks above her, so the ground doesn't fill half the screen
	static constexpr float CameraRise = 130.0f;

	// Falling out of the level counts as dying, unless she has already won it
	virtual void FellOutOfWorld(const class UDamageType& DamageType) override;

	UFUNCTION(BlueprintCallable, Category = "Movement")
	void Dash();

	UFUNCTION(BlueprintCallable, Category = "Combat")
	bool CanShoot() const;

	UFUNCTION(BlueprintCallable, Category = "Input")
	void OnJumpPressed();

	UFUNCTION(BlueprintCallable, Category = "Input")
	void OnJumpReleased();

	UFUNCTION(BlueprintCallable, Category = "Input")
	void OnDashPressed();

	UFUNCTION(BlueprintCallable, Category = "Input")
	void OnDashReleased();

	// She ducks for as long as it is held, on the ground
	UFUNCTION(BlueprintCallable, Category = "Input")
	void OnCrouchPressed();

	UFUNCTION(BlueprintCallable, Category = "Input")
	void OnCrouchReleased();

	// Holding dash makes her run on, faster, when the dash is over
	UFUNCTION(BlueprintPure, Category = "Movement")
	bool IsSprinting() const { return bSprinting; }

	UFUNCTION(BlueprintCallable, Category = "Input")
	void OnAttackPressed();

	UFUNCTION(BlueprintCallable, Category = "Input")
	void OnAttackReleased();

	// How long attack must be held for the weapon's special attack
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float ChargeTime = 0.6f;

	// 0 when attack isn't held, 1 when letting go will release the special attack
	UFUNCTION(BlueprintPure, Category = "Combat")
	float GetCharge() const;

	// In the middle of a somersault
	bool IsSpinning() const;

	// The attack she is in the middle of, or null
	const FWeaponMove* GetCurrentMove() const { return Move; }

	// Called by the weapon system: the old weapon's attack is cut short
	void OnWeaponChanged();

	// Switches to a weapon by its place in the loadout, counted from 0
	UFUNCTION(BlueprintCallable, Category = "Input")
	void SelectWeapon(int32 Index);

	// Right stick direction: X along the level, Y up. Zero while the stick is at rest
	UFUNCTION(BlueprintPure, Category = "Combat")
	FVector2D GetAimDirection() const;

	// The timer lives here because the pickup is destroyed as soon as it is collected.
	// Picking up the same kind again restarts its time; it does not stack
	UFUNCTION(BlueprintCallable, Category = "Stats")
	void StartTimedPowerUp(EPowerUpType Type, float Duration);

	// How much of a power-up's time is left: 1 when just picked up, 0 when it isn't in effect
	UFUNCTION(BlueprintPure, Category = "Stats")
	float GetPowerUpShare(EPowerUpType Type) const;

	UFUNCTION(BlueprintCallable, Category = "Stats")
	int32 GetCurrentHp() const { return Stats ? Stats->CurrentHp : 0; }

	UFUNCTION(BlueprintCallable, Category = "Stats")
	int32 GetMaxHp() const { return Stats ? Stats->MaxHp : 0; }

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

	// How far the right stick must move before it counts as aiming
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float AimDeadZone = 0.3f;

	// Fluid movement parameters
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fluid Movement")
	float GroundAcceleration = 4200.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fluid Movement")
	float GroundDeceleration = 4800.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fluid Movement")
	float AirAcceleration = 1800.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fluid Movement")
	float AirDeceleration = 1800.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fluid Movement")
	float TurnAroundThreshold = 0.3f; // Input direction change threshold for turn animation

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fluid Movement")
	float MaxTurnSpeed = 1800.0f; // Degrees per second for instant turn

	// How fast the ground passes under her feet when the run is played as drawn. Faster or slower,
	// the run is played faster or slower too, so that her feet don't slide
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fluid Movement")
	float DrawnRunSpeed = 330.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Fluid Movement")
	float CrouchSpeed = 130.0f;

	// Jump buffering & coyote time
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Jumping")
	float CoyoteTime = 0.1f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Jumping")
	float JumpBufferTime = 0.15f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Jumping")
	float VariableJumpHoldTime = 0.2f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Jumping")
	float MinJumpVelocity = 400.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Jumping")
	float MaxJumpVelocity = 1300.0f; // rises about 370; the lowest platforms are 300 above the floor

	// A second jump in the air, from wherever she is. It rises further than the first, and she somersaults
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Jumping")
	float DoubleJumpVelocity = 1400.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Jumping")
	float SummersaultTime = 0.6f;

	// Landing recovery
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landing")
	float LandingLagTime = 0.1f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landing")
	float HardLandingVelocityThreshold = 2000.0f; // above the speed she lands at after a double jump

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landing")
	float HardLandingLagTime = 0.25f;

	// A bump under the lowest platforms takes 0.18, a plain jump over 1
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Landing")
	float ShortestAirTimeForLag = 0.25f;

	// How far she can jump above the camera's resting height before it follows
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera")
	float CameraRoomAbove = 150.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera")
	float CameraRoomBelow = 60.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Camera")
	float CameraFollowSpeed = 8.0f;

	// Dash parameters
	// Every dash covers this much in this time, either way, on the ground and in the air.
	// Only faster movement (the Speed Up pickup and the Monsoon Step skill) makes it longer
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	float DashDistance = 400.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	float DashDuration = 0.25f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	float DashCooldownDuration = 0.5f;

	// After a dash she has to touch the ground before the next one
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	bool bAllowAirDash = true;

	// How far ahead of her a dash breaks walls and pots
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	float DashBreakReach = 60.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	bool bDashCancelIntoAttack = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	bool bDashThroughEnemies = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	float DashInvulnDuration = 0.2f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	float DashTrailSpawnRate = 0.02f;

	// Times her normal speed. Her dash is over three times as fast
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Dash")
	float SprintSpeed = 1.5f;

private:
	// Flipbooks kept loaded while she is in play
	UPROPERTY(Transient)
	TMap<EKaveriAnim, UPaperFlipbook*> LoadedFlipbooks;

	// The attack in progress
	const FWeaponMove* Move = nullptr;
	float MovePosition = 0.0f; // seconds into its flipbook
	float MoveRate = 1.0f; // faster while Rapid Fire lasts
	float MoveBonus = 0.0f; // extra damage of a switch strike
	bool bMoveLanded = false;
	float StridePosition = 0.0f; // seconds into the running legs' flipbook
	float StrideLift = 0.0f; // how far her hips are above their middle height
	bool bPlunging = false; // riding the bell down

	bool bAttackQueued = false; // attack was pressed before the last one was over
	bool bAttackHeld = false;
	bool bSpecialQueued = false; // let go while fully charged
	float HeldSeconds = 0.0f;
	int32 Combo = 0; // attacks in an unbroken row
	float ComboEnds = 0.0f;

	bool bIsDead = false;
	EKaveriAnim Defeat = EKaveriAnim::Hurt; // how she dies
	float DeathTimer = 0.0f; // seconds since she died

	TMap<EPowerUpType, FTimerHandle> PowerUpTimers; // one for each timed power-up in effect
	FVector2D AimInput = FVector2D::ZeroVector;
	float BaseWalkSpeed = 0.0f; // walk speed before power-ups and skills

	FTimerHandle JumpTimerHandle;
	bool bWasInAir = false;

	// Jiggle physics for idle animation
	float IdleJiggleTimer = 0.0f;
	float HairJiggleOffset = 0.0f;
	float ClothJiggleOffset = 0.0f;

	// Breast jiggle physics (spring-damper system)
	float BreastJiggleOffset = 0.0f;
	float BreastJiggleVelocity = 0.0f;
	float HairJiggleVelocity = 0.0f;

	// Idle gesture state
	float IdleGestureTimer = 0.0f;
	int32 IdleGesturePhase = 0; // 0=breathing, 1=hair flip, 2=hand on waist, 3=breathing
	float GestureBlendAlpha = 0.0f;

	// Fluid movement state
	float CoyoteTimer = 0.0f;
	float JumpBufferTimer = 0.0f;
	bool bJumpInputHeld = false;
	bool bJumpReleased = false;
	bool bIsTurning = false;
	float TurnTimer = 0.0f;
	float TurnDuration = 0.15f;
	float LastInputDirection = 0.0f;
	float LandingLagTimer = 0.0f;
	float AirTime = 0.0f;
	float StepWay = 0.0f; // seconds of the running animation since her last footstep

	float CameraLeft = 0.0f;
	float CameraRight = 0.0f;
	float CameraLowest = -UE_BIG_NUMBER;
	float CameraHeight = 0.0f; // follows her smoothly
	float CameraRestHeight = 0.0f; // hers when she last stood on something
	bool bSnapCamera = true;
	bool bIsInLandingLag = false;

	// Double jump state
	bool bLeftGroundByJump = false;
	bool bDoubleJumpUsed = false;
	bool bIsSummersaulting = false; // for as long as she spins
	bool bSummersaultForward = false;
	float SummersaultSeconds = 0.0f;

	bool bCrouchHeld = false;

	// Dash state
	bool bDashReady = true; // she has touched the ground since the last one
	uint16 DashMotion = 0; // the movement that carries her, in the movement component
	float DashSeconds = 0.0f;
	bool bDashHeld = false;
	bool bDashAsked = false;
	bool bSprinting = false;
	float MoveInput = 0.0f; // left and right keys or stick, this frame
	float DashWay = 1.0f; // 1 to the right, -1 to the left
	bool bPassesEnemies = false;

	float DashCooldownTimer = 0.0f;

	bool HasWonLevel() const;
	void EndDash();
	void UpdateDash(float DeltaSeconds);
	void BreakAhead();
	void SetPassesEnemies(bool bPasses);
	void UpdateSprint();
	void UpdateCrouch();
	void DoubleJump();
	float GetRunRate() const;
	void UpdateSteps(float Speed);
	void Die(bool bImpaled);
	void PutSpriteAtFeet();
	void ShowAfterImages(bool bShow);
	void MoveRight(float Value);
	void AimX(float Value);
	void AimY(float Value);
	void NextWeapon();
	void PreviousWeapon();
	void OnPausePressed();
	void OnSkillTreePressed();
	void EndTimedPowerUp(EPowerUpType Type);
	void UpdateAnimation();
	void StartMove(bool bSpecial);
	void EndMove();
	void UpdateMove(float DeltaSeconds);
	void UpdateCharge(float DeltaSeconds);
	void ShowMove();
	bool IsAttackingOnTheRun() const;
	void ShowRunningLegs(UPaperFlipbook* LegsArt);
	bool CanStartMove() const;
	UPaperFlipbook* GetMoveFlipbook(const FWeaponMove& InMove) const;
	float GetChargeTime() const;
	void UpdateIdleJiggle(float DeltaSeconds);
	void UpdateFluidMovement(float DeltaSeconds);
	void HandleJumpBuffer(float DeltaSeconds);
	void HandleCoyoteTime(float DeltaSeconds);
	void HandleLandingLag(float DeltaSeconds);
	void HandleTurnAround(float DeltaSeconds);
	void PlayAnim(EKaveriAnim NewAnim);
	void UpdateDeath(float DeltaSeconds);
};
