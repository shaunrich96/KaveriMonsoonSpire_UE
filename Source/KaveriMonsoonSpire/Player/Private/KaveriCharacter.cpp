#include "KaveriCharacter.h"
#include "AudioManager.h"
#include "KaveriGameMode.h"
#include "LevelTiles.h"
#include "PlaceholderShape.h"
#include "SkillTreeUI.h"
#include "WeaponMoves.h"
#include "WeaponSystem.h"
#include "EnhancedInputSubsystems.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Engine/DamageEvents.h"
#include "Engine/LocalPlayer.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/RootMotionSource.h"
#include "GameFramework/SpringArmComponent.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "TimerManager.h"

namespace
{
	constexpr float ComboWindow = 0.45f; // seconds after an attack in which the next one carries on the row
	constexpr float PlungeSpeed = 1900.0f;
	constexpr float StrideTime = 24.0f / 30.0f; // two steps, in the sprint and in the running legs alike
	constexpr float StrideAhead = 10.0f / 30.0f; // the running legs are this much further on than the same frame of the sprint
	constexpr float PowerUpDamage = 1.0f;
	constexpr float PowerUpMoveSpeed = 0.4f; // a quarter of the normal 1.6
}

AKaveriCharacter::AKaveriCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	// Character movement setup
	GetCharacterMovement()->GravityScale = 2.2f;
	GetCharacterMovement()->JumpZVelocity = MaxJumpVelocity;
	GetCharacterMovement()->AirControl = 0.35f;
	GetCharacterMovement()->MaxWalkSpeed = 480.0f;
	GetCharacterMovement()->MaxAcceleration = GroundAcceleration;
	GetCharacterMovement()->BrakingDecelerationWalking = GroundDeceleration;
	GetCharacterMovement()->BrakingDecelerationFalling = AirDeceleration;
	GetCharacterMovement()->MaxStepHeight = 40.0f;
	// Her rounded lower end would get stuck against the corner of a block when a jump falls just short
	GetCharacterMovement()->bUseFlatBaseForFloorChecks = true;

	GetCharacterMovement()->GetNavAgentPropertiesRef().bCanCrouch = true;
	GetCharacterMovement()->SetCrouchedHalfHeight(58.0f); // as tall as she is drawn
	GetCharacterMovement()->bCanWalkOffLedgesWhenCrouching = true;

	GetCharacterMovement()->SetPlaneConstraintEnabled(true);
	GetCharacterMovement()->SetPlaneConstraintNormal(FVector(0.0f, 1.0f, 0.0f));
	GetCharacterMovement()->bOrientRotationToMovement = false;
	bUseControllerRotationYaw = false;

	WeaponSystem = CreateDefaultSubobject<UWeaponSystem>(TEXT("WeaponSystem"));
	Stats = CreateDefaultSubobject<UPlayerStats>(TEXT("PlayerStats"));

	Sprite = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Sprite"));
	Sprite->SetupAttachment(GetCapsuleComponent());
	Sprite->SetRelativeLocation(FVector(0.0f, 0.0f, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
	Sprite->SetRelativeScale3D(FVector(SpritePixelScale));
	Sprite->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Sprite->SetGenerateOverlapEvents(false);

	Legs = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Legs"));
	Legs->SetupAttachment(GetCapsuleComponent());
	Legs->SetRelativeLocation(FVector(0.0f, -1.0f, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight())); // just behind the rest of her
	Legs->SetRelativeScale3D(FVector(SpritePixelScale));
	Legs->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Legs->SetGenerateOverlapEvents(false);
	Legs->SetVisibility(false);

	ChargeGlow = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("ChargeGlow"));
	ChargeGlow->SetupAttachment(GetCapsuleComponent());
	ChargeGlow->SetRelativeLocation(FVector(0.0f, 5.0f, 0.0f));
	ChargeGlow->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	ChargeGlow->SetGenerateOverlapEvents(false);
	ChargeGlow->SetVisibility(false);

	for (int32 i = 0; i < 2; ++i)
	{
		UPaperFlipbookComponent* Image = CreateDefaultSubobject<UPaperFlipbookComponent>(*FString::Printf(TEXT("AfterImage%d"), i + 1));
		Image->SetupAttachment(Sprite);
		Image->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Image->SetGenerateOverlapEvents(false);
		Image->SetSpriteColor(FLinearColor(0.35f, 0.8f, 1.0f, i == 0 ? 0.35f : 0.18f));
		Image->SetVisibility(false);
		AfterImages.Add(Image);
	}

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(GetCapsuleComponent());
	CameraBoom->SetUsingAbsoluteRotation(true);
	CameraBoom->SetRelativeRotation(FRotator(0.0f, -90.0f, 0.0f));
	CameraBoom->TargetArmLength = 1000.0f;
	CameraBoom->bDoCollisionTest = false;
	CameraBoom->bInheritPitch = false;
	CameraBoom->bInheritYaw = false;
	CameraBoom->bInheritRoll = false;

	SideCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("SideCamera"));
	SideCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	SideCamera->ProjectionMode = ECameraProjectionMode::Orthographic;
	SideCamera->OrthoWidth = 1600.0f;
	// Unreal's default takes the width above as the height, which shows nearly twice as much
	SideCamera->bOverrideAspectRatioAxisConstraint = true;
	SideCamera->SetAspectRatioAxisConstraint(AspectRatio_MaintainXFOV);
	// With automatic planes Unreal centres the picture on her again and ignores CalcCamera
	SideCamera->SetAutoCalculateOrthoPlanes(false);
	SideCamera->SetOrthoNearClipPlane(0.0f);
	SideCamera->SetOrthoFarClipPlane(10000.0f);

	// By default Unreal doubles the brightness and adds a film look, which turns bright colours pale.
	// Without them the art shows in the colours it is drawn in
	FPostProcessSettings& Picture = SideCamera->PostProcessSettings;
	Picture.bOverride_ToneCurveAmount = true;
	Picture.ToneCurveAmount = 0.0f;
	Picture.bOverride_BlueCorrection = true;
	Picture.BlueCorrection = 0.0f;
	Picture.bOverride_ExpandGamut = true;
	Picture.ExpandGamut = 0.0f;
	Picture.bOverride_BloomIntensity = true;
	Picture.BloomIntensity = 0.0f;
	Picture.bOverride_VignetteIntensity = true;
	Picture.VignetteIntensity = 0.0f;

	// Then a little brighter and richer than drawn, to stand out on an OLED screen. 0, 1 and 1 leave the colours alone
	Picture.bOverride_AutoExposureBias = true;
	Picture.AutoExposureBias = 0.35f;
	Picture.bOverride_ColorSaturation = true;
	Picture.ColorSaturation = FVector4(1.0f, 1.0f, 1.0f, 1.25f);
	Picture.bOverride_ColorContrast = true;
	Picture.ColorContrast = FVector4(1.0f, 1.0f, 1.0f, 1.1f);

	auto AddFlipbook = [this](EKaveriAnim Anim, const TCHAR* Name)
	{
		const FString Path = FString::Printf(TEXT("/Game/Kaveri/Flipbooks/%s.%s"), Name, Name);
		Flipbooks.Add(Anim, TSoftObjectPtr<UPaperFlipbook>(FSoftObjectPath(Path)));
	};
	AddFlipbook(EKaveriAnim::Idle, TEXT("FB_Kaveri_Idle"));
	AddFlipbook(EKaveriAnim::Sprint, TEXT("FB_Kaveri_Sprint"));
	AddFlipbook(EKaveriAnim::JumpRise, TEXT("FB_Kaveri_JumpRise"));
	AddFlipbook(EKaveriAnim::JumpApex, TEXT("FB_Kaveri_JumpApex"));
	AddFlipbook(EKaveriAnim::JumpFall, TEXT("FB_Kaveri_JumpFall"));
	AddFlipbook(EKaveriAnim::JumpLand, TEXT("FB_Kaveri_JumpLand"));
	AddFlipbook(EKaveriAnim::JumpSummersaultForward, TEXT("FB_Kaveri_JumpSummersaultForward"));
	AddFlipbook(EKaveriAnim::JumpSummersaultBackward, TEXT("FB_Kaveri_JumpSummersaultBackward"));
	AddFlipbook(EKaveriAnim::Attack, TEXT("FB_Kaveri_Attack"));
	AddFlipbook(EKaveriAnim::Dash, TEXT("FB_Kaveri_Dash"));
	AddFlipbook(EKaveriAnim::Hurt, TEXT("FB_Kaveri_Hurt"));
	AddFlipbook(EKaveriAnim::Impaled, TEXT("FB_Kaveri_Impaled"));
	AddFlipbook(EKaveriAnim::Crouch, TEXT("FB_Kaveri_Crouch"));
	AddFlipbook(EKaveriAnim::CrouchWalk, TEXT("FB_Kaveri_CrouchWalk"));
	AddFlipbook(EKaveriAnim::CrouchAttack, TEXT("FB_Kaveri_CrouchAttack"));
	// Turn has no art yet, so she keeps the animation she was in

	bFacingRight = true;
}

void AKaveriCharacter::BeginPlay()
{
	Super::BeginPlay();

	if (Stats)
	{
		if (const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
		{
			for (const FSkillNodeEntry& Skill : USkillTreeUI::GetDefaultSkills())
			{
				if (GM->IsSkillOwned(Skill.Id))
					Stats->ApplySkill(Skill.Id);
			}
		}
		Stats->CurrentHp = Stats->MaxHp;
	}

	BaseWalkSpeed = GetCharacterMovement()->MaxWalkSpeed;

	Sprite->SetRelativeScale3D(FVector(SpritePixelScale));
	Legs->SetRelativeScale3D(FVector(SpritePixelScale));
	for (const TPair<EKaveriAnim, TSoftObjectPtr<UPaperFlipbook>>& Pair : Flipbooks)
	{
		if (UPaperFlipbook* Flipbook = Pair.Value.LoadSynchronous())
		{
			LoadedFlipbooks.Add(Pair.Key, Flipbook);
		}
		else
		{
			UE_LOG(LogTemp, Warning, TEXT("Missing Kaveri flipbook %s. Run Art/Kaveri/import_to_unreal.py in the editor."), *Pair.Value.ToString());
		}
	}
	PlayAnim(EKaveriAnim::Idle);

	for (UPaperFlipbookComponent* Image : AfterImages)
	{
		PlaceholderShape::MakeSeeThrough(Image);
	}

	if (APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
		{
			InputSubsystem = Subsystem;
		}
	}
}

void AKaveriCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (bIsDead)
	{
		UpdateDeath(DeltaSeconds);
		return;
	}

	if (InvulnTimer > 0.0f)
	{
		InvulnTimer -= DeltaSeconds;
	}

	if (DashCooldownTimer > 0.0f)
	{
		DashCooldownTimer -= DeltaSeconds;
	}

	if (HasWonLevel())
	{
		// Stop at the exit instead of running off the end of the level
		if (bIsDashing)
		{
			EndDash();
		}
		GetCharacterMovement()->Velocity.X = 0.0f;
	}

	if (bDashAsked)
	{
		// Not when the key goes down: a direction pressed in the same moment is only known now
		bDashAsked = false;
		Dash();
	}
	UpdateDash(DeltaSeconds);
	UpdateSprint();
	UpdateCrouch();
	UpdateFluidMovement(DeltaSeconds);
	UpdateCharge(DeltaSeconds);
	UpdateMove(DeltaSeconds);
	UpdateAnimation();
	UpdateIdleJiggle(DeltaSeconds);
	if (CurrentAnim != EKaveriAnim::Idle)
	{
		PutSpriteAtFeet();
	}
}

void AKaveriCharacter::PutSpriteAtFeet()
{
	Sprite->SetRelativeLocation(FVector(0.0f, 0.0f, StrideLift - GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
}

void AKaveriCharacter::UpdateFluidMovement(float DeltaSeconds)
{
	HandleCoyoteTime(DeltaSeconds);
	HandleJumpBuffer(DeltaSeconds);
	HandleLandingLag(DeltaSeconds);
	HandleTurnAround(DeltaSeconds);

	UCharacterMovementComponent* MoveComp = GetCharacterMovement();
	const float InputDirection = GetLastMovementInputVector().X;

	if (Stats)
	{
		// Her feet are planted for the heavier blows
		const float Footing = Move && !MoveComp->IsFalling() ? Move->WalkSpeed : 1.0f;
		MoveComp->MaxWalkSpeed = BaseWalkSpeed * Stats->GetMoveSpeedMultiplier() * Footing * (bSprinting ? SprintSpeed : 1.0f);
		MoveComp->MaxWalkSpeedCrouched = Move ? 0.0f : CrouchSpeed * Stats->GetMoveSpeedMultiplier(); // she kneels to shoot
	}

	if (InputDirection != 0.0f)
	{
		const bool bInAir = MoveComp->IsFalling();
		const float TargetAccel = bInAir ? AirAcceleration : GroundAcceleration;
		MoveComp->MaxAcceleration = FMath::FInterpTo(MoveComp->MaxAcceleration, TargetAccel, DeltaSeconds, 10.0f);
	}
	else
	{
		const bool bInAir = MoveComp->IsFalling();
		MoveComp->BrakingDecelerationWalking = bInAir ? AirDeceleration : GroundDeceleration;
		MoveComp->BrakingDecelerationFalling = AirDeceleration;
	}

	if (bJumpInputHeld && GetCharacterMovement()->IsFalling() && GetVelocity().Z > 0.0f)
	{
		GetCharacterMovement()->GravityScale = bJumpReleased ? 2.5f : 2.2f;
	}
	else
	{
		GetCharacterMovement()->GravityScale = 2.2f;
	}

	if (bIsInLandingLag)
	{
		GetCharacterMovement()->MaxAcceleration = 0.0f;
	}
}

void AKaveriCharacter::HandleCoyoteTime(float DeltaSeconds)
{
	const bool bOnGround = !GetCharacterMovement()->IsFalling();

	if (bOnGround)
	{
		CoyoteTimer = CoyoteTime;
		bLeftGroundByJump = bDoubleJumpUsed = bIsSummersaulting = false;
		bDashReady |= !bIsDashing;
	}
	else
	{
		CoyoteTimer -= DeltaSeconds;
		CoyoteTimer = FMath::Max(0.0f, CoyoteTimer);
	}
}

void AKaveriCharacter::HandleJumpBuffer(float DeltaSeconds)
{
	// Only a press fills the buffer, so one press never gives more than one jump.
	// A press during a dash waits until the dash is over
	if (JumpBufferTimer <= 0.0f || bIsDashing)
		return;

	bool bSecondJump = false;
	const bool bInAir = GetCharacterMovement()->IsFalling();
	const bool bJustSteppedOff = bInAir && CoyoteTimer > 0.0f && !bLeftGroundByJump;
	if (!bInAir && IsCrouched())
	{
		return; // UpdateCrouch lets her stand up first
	}
	if (!bInAir || bJustSteppedOff)
	{
		if (bJustSteppedOff)
		{
			// Unreal refuses a first jump in the air
			GetCharacterMovement()->Velocity.Z = GetCharacterMovement()->JumpZVelocity;
		}
		else
		{
			Jump();
		}
		bLeftGroundByJump = true;
	}
	else if (!bDoubleJumpUsed && !bPlunging)
	{
		bSecondJump = true;
		DoubleJump();
	}
	else
	{
		JumpBufferTimer -= DeltaSeconds;
		return;
	}

	JumpBufferTimer = 0.0f;
	bJumpReleased = false;
	AAudioManager::Play(this, bSecondJump ? TEXT("DoubleJump") : TEXT("Jump"));
	GetWorldTimerManager().SetTimer(JumpTimerHandle, FTimerDelegate::CreateWeakLambda(this, [this]()
	{
		bJumpReleased = true;
	}), VariableJumpHoldTime, false);
}

void AKaveriCharacter::DoubleJump()
{
	FVector& Velocity = GetCharacterMovement()->Velocity;
	Velocity.Z = DoubleJumpVelocity;
	bDoubleJumpUsed = true;
	bIsSummersaulting = true;
	bSummersaultForward = FMath::IsNearlyZero(Velocity.X, 10.0) || (Velocity.X > 0.0) == bFacingRight;
	SummersaultSeconds = 0.0f;
}

void AKaveriCharacter::HandleLandingLag(float DeltaSeconds)
{
	const bool bOnGround = !GetCharacterMovement()->IsFalling();

	if (bWasInAir && bOnGround && AirTime >= ShortestAirTimeForLag)
	{
		AAudioManager::Play(this, TEXT("Land"));
		StepWay = 0.0f;
	}

	// Bumping her head on a low platform brings her straight down again. That is no landing to recover from.
	// Sprinting carries on through a landing
	if (bWasInAir && bOnGround && !bIsInLandingLag && !bSprinting && AirTime >= ShortestAirTimeForLag)
	{
		const float ImpactVelocity = -GetVelocity().Z;

		if (ImpactVelocity > HardLandingVelocityThreshold)
		{
			LandingLagTimer = HardLandingLagTime;
			bIsInLandingLag = true;
			PlayAnim(EKaveriAnim::JumpLand);
		}
		else
		{
			LandingLagTimer = LandingLagTime;
			bIsInLandingLag = true;
			PlayAnim(EKaveriAnim::JumpLand);
		}
	}

	AirTime = bOnGround ? 0.0f : AirTime + DeltaSeconds;

	if (bIsInLandingLag)
	{
		LandingLagTimer -= DeltaSeconds;
		if (LandingLagTimer <= 0.0f)
		{
			bIsInLandingLag = false;
			LandingLagTimer = 0.0f;
		}
	}
}

void AKaveriCharacter::HandleTurnAround(float DeltaSeconds)
{
	const float InputDir = GetLastMovementInputVector().X;

	if (FMath::Abs(InputDir) > TurnAroundThreshold)
	{
		const bool bWantsToFaceRight = InputDir > 0.0f;

		if (bWantsToFaceRight != bFacingRight && FMath::Abs(GetVelocity().X) > 50.0f)
		{
			if (!bIsTurning)
			{
				bIsTurning = true;
				TurnTimer = 0.0f;
			}

			TurnTimer += DeltaSeconds;
			const float TurnProgress = FMath::Clamp(TurnTimer / TurnDuration, 0.0f, 1.0f);

			if (TurnProgress >= 1.0f)
			{
				bFacingRight = !bFacingRight;
				bIsTurning = false;
				TurnTimer = 0.0f;

				LaunchCharacter(FVector(bFacingRight ? 200.0f : -200.0f, 0.0f, 0.0f), true, false);
			}
		}
		else
		{
			bIsTurning = false;
			TurnTimer = 0.0f;
		}
	}
	else
	{
		bIsTurning = false;
		TurnTimer = 0.0f;
	}
}

void AKaveriCharacter::UpdateAnimation()
{
	const FVector Velocity = GetVelocity();
	const float Speed = FMath::Abs(Velocity.X);
	const bool bInAir = GetCharacterMovement()->IsFalling();
	const bool bMoving = Speed > 10.0f;
	float PlayRate = 1.0f;
	const bool bWasOnTheRun = Legs->IsVisible();
	Legs->SetVisibility(false);
	StrideLift = 0.0f;

	SummersaultSeconds += GetWorld()->GetDeltaSeconds();
	bIsSummersaulting &= SummersaultSeconds < SummersaultTime;

	if (Move && !bIsDashing)
	{
		// Let the attack finish before movement takes the sprite back
		ShowMove();
	}
	else if (bIsDashing)
	{
		const bool bHasDash = LoadedFlipbooks.Contains(EKaveriAnim::Dash);
		PlayAnim(bHasDash ? EKaveriAnim::Dash : EKaveriAnim::Sprint);
		PlayRate = bHasDash ? 1.0f : 1.5f;
	}
	else if (bInAir)
	{
		const float JumpSpeed = GetCharacterMovement()->JumpZVelocity;
		const float ApexSpeed = JumpSpeed * 0.3f;

		if (bIsSummersaulting)
		{
			const bool bStarts = CurrentAnim != EKaveriAnim::JumpSummersaultForward && CurrentAnim != EKaveriAnim::JumpSummersaultBackward;
			PlayAnim(bSummersaultForward ? EKaveriAnim::JumpSummersaultForward : EKaveriAnim::JumpSummersaultBackward);
			PlayRate = Sprite->GetFlipbookLength() / FMath::Max(0.01f, SummersaultTime);
			if (bStarts)
			{
				Sprite->SetPlaybackPosition(SummersaultSeconds * PlayRate, false); // an attack may have hidden the start
			}
		}
		else
		{
			// Normal jump phases
			if (Velocity.Z > ApexSpeed)
				PlayAnim(EKaveriAnim::JumpRise);
			else if (Velocity.Z > -ApexSpeed)
				PlayAnim(EKaveriAnim::JumpApex);
			else
				PlayAnim(EKaveriAnim::JumpFall);

			const float SpeedChange = CurrentAnim == EKaveriAnim::JumpApex ? 2.0f * ApexSpeed : JumpSpeed - ApexSpeed;
			const float PhaseTime = SpeedChange / FMath::Max(1.0f, -GetCharacterMovement()->GetGravityZ());
			PlayRate = FMath::Clamp(Sprite->GetFlipbookLength() / FMath::Max(0.01f, PhaseTime), 0.4f, 2.0f);
		}
	}
	else if (bIsInLandingLag)
	{
		// Landing animation plays during lag
	}
	else if (IsCrouched())
	{
		PlayAnim(bMoving ? EKaveriAnim::CrouchWalk : EKaveriAnim::Crouch);
		PlayRate = bMoving ? 2.0f : 1.0f; // her steps are drawn small
	}
	else if (bIsTurning)
	{
		PlayAnim(EKaveriAnim::Turn);
	}
	else if (bMoving)
	{
		PlayAnim(EKaveriAnim::Sprint);
		if (bWasOnTheRun)
		{
			Sprite->SetPlaybackPosition(FMath::Fmod(StridePosition + StrideTime - StrideAhead, StrideTime), false); // carry on in step
		}
		PlayRate = GetRunRate();
	}
	else if (CurrentAnim != EKaveriAnim::Idle)
	{
		PlayAnim(EKaveriAnim::Idle);
	}

	bWasInAir = GetCharacterMovement()->IsFalling();
	Sprite->SetPlayRate(PlayRate);
	UpdateSteps(Speed);

	// Sprinting is her run with the look of her dash: leaning into it, with blue after-images
	const bool bShowSprint = bSprinting && CurrentAnim == EKaveriAnim::Sprint;
	Sprite->SetRelativeRotation(FRotator(bShowSprint ? -14.0f : 0.0f, bFacingRight ? 0.0f : 180.0f, 0.0f));
	ShowAfterImages(bShowSprint);
}

void AKaveriCharacter::UpdateSteps(float Speed)
{
	if (GetCharacterMovement()->IsFalling() || bIsDashing || Speed < 60.0f)
		return;

	// As her feet come down in the running animation, which speeds up with her. Crouched she takes small, soft steps
	StepWay += (IsCrouched() ? 1.0f : GetRunRate()) * GetWorld()->GetDeltaSeconds();
	if (StepWay >= StrideTime * 0.5f)
	{
		StepWay = 0.0f;
		AAudioManager::Play(this, TEXT("Step"), IsCrouched() ? 0.4f : 1.0f);
	}
}

float AKaveriCharacter::GetRunRate() const
{
	return FMath::Clamp(FMath::Abs(GetVelocity().X) / FMath::Max(1.0f, DrawnRunSpeed), 0.5f, 2.5f);
}

void AKaveriCharacter::ShowAfterImages(bool bShow)
{
	for (int32 i = 0; i < AfterImages.Num(); ++i)
	{
		UPaperFlipbookComponent* Image = AfterImages[i];
		Image->SetVisibility(bShow);
		if (!bShow)
			continue;

		if (Image->GetFlipbook() != Sprite->GetFlipbook())
		{
			Image->SetFlipbook(Sprite->GetFlipbook());
			Image->Stop();
		}
		Image->SetPlaybackPosition(Sprite->GetPlaybackPosition(), false);
		// Behind her on the screen too: she is turned round when she faces left, and -Y is away from the camera
		const float Behind = 2.0f * (i + 1);
		Image->SetRelativeLocation(FVector(-42.0f * (i + 1), bFacingRight ? -Behind : Behind, 0.0f));
	}
}

void AKaveriCharacter::UpdateIdleJiggle(float DeltaSeconds)
{
	if (CurrentAnim != EKaveriAnim::Idle) return;

	IdleJiggleTimer += DeltaSeconds;
	IdleGestureTimer += DeltaSeconds;

	// Cycle through idle gestures: breathing (3s) -> hair flip (1.5s) -> breathing (3s) -> hand on waist (2s)
	const float GestureCycleDuration = 9.5f; // 3 + 1.5 + 3 + 2
	float GesturePhase = FMath::Fmod(IdleGestureTimer, GestureCycleDuration);

	if (GesturePhase < 3.0f)
	{
		// Phase 0: Normal breathing (3s)
		IdleGesturePhase = 0;
		GestureBlendAlpha = FMath::Clamp(GesturePhase / 3.0f, 0.0f, 1.0f);
	}
	else if (GesturePhase < 4.5f)
	{
		// Phase 1: Hair flip gesture (1.5s)
		IdleGesturePhase = 1;
		GestureBlendAlpha = FMath::Clamp((GesturePhase - 3.0f) / 1.5f, 0.0f, 1.0f);
	}
	else if (GesturePhase < 7.5f)
	{
		// Phase 2: Breathing again (3s)
		IdleGesturePhase = 0;
		GestureBlendAlpha = FMath::Clamp((GesturePhase - 4.5f) / 3.0f, 0.0f, 1.0f);
	}
	else
	{
		// Phase 3: Hand on waist pose (2s)
		IdleGesturePhase = 2;
		GestureBlendAlpha = FMath::Clamp((GesturePhase - 7.5f) / 2.0f, 0.0f, 1.0f);
	}

	// Breathing cycle (continuous)
	const float BreathCycle = 2.5f;
	const float BreathPhase = FMath::Fmod(IdleJiggleTimer, BreathCycle) / BreathCycle;
	const float BreathAmount = FMath::Sin(BreathPhase * 2.0f * PI) * 0.5f + 0.5f;

	// Hair sway - slower, offset from breathing
	const float HairCycle = 3.2f;
	const float HairPhase = FMath::Fmod(IdleJiggleTimer * 0.8f, HairCycle) / HairCycle;
	HairJiggleOffset = FMath::Sin(HairPhase * 2.0f * PI) * 2.0f;

	// Cloth sway - even slower, delayed
	const float ClothCycle = 3.8f;
	const float ClothPhase = FMath::Fmod(IdleJiggleTimer * 0.6f, ClothCycle) / ClothCycle;
	ClothJiggleOffset = FMath::Sin(ClothPhase * 2.0f * PI) * 1.5f;

	// Breast jiggle physics (spring-damper system) - follows breathing with delay
	const float BreastStiffness = 150.0f;
	const float BreastDamping = 12.0f;
	const float BreastMass = 1.0f;
	
	// Target follows breathing with phase delay
	float BreastTarget = FMath::Sin((BreathPhase + 0.3f) * 2.0f * PI) * 1.5f;
	
	// Spring-damper: F = -k*x - c*v, a = F/m
	float BreastSpringForce = -150.0f * (BreastJiggleOffset - BreastTarget);
	float BreastDampingForce = -12.0f * BreastJiggleVelocity;
	float BreastAcceleration = (BreastSpringForce + BreastDampingForce) / 1.0f;
	BreastJiggleVelocity += BreastAcceleration * DeltaSeconds;
	BreastJiggleOffset += BreastJiggleVelocity * DeltaSeconds;
	BreastJiggleOffset = FMath::Clamp(BreastJiggleOffset, -3.0f, 3.0f);
	BreastJiggleVelocity = FMath::Clamp(BreastJiggleVelocity, -10.0f, 10.0f);

	// Hair jiggle physics (follows breast with delay, softer)
	const float HairStiffness = 80.0f;
	const float HairDamping = 8.0f;
	const float HairMass = 0.5f;
	
	float HairTarget = BreastJiggleOffset * 0.7f;
	float HairSpringForce = -80.0f * (HairJiggleOffset - HairTarget);
	float HairDampingForce = -8.0f * HairJiggleVelocity;
	float HairAcceleration = (HairSpringForce - 8.0f * HairJiggleVelocity) / 0.5f;
	HairJiggleVelocity += HairAcceleration * DeltaSeconds;
	HairJiggleOffset += HairJiggleVelocity * DeltaSeconds;
	HairJiggleOffset = FMath::Clamp(HairJiggleOffset, -3.0f, 3.0f);
	HairJiggleVelocity = FMath::Clamp(HairJiggleVelocity, -10.0f, 10.0f);

	// Apply sprite transforms for breathing bob
	if (Sprite)
	{
		const float BobOffset = BreathAmount * 1.5f;
		FVector CurrentLoc = Sprite->GetRelativeLocation();
		Sprite->SetRelativeLocation(FVector(CurrentLoc.X, CurrentLoc.Y, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() + BreathAmount * 1.5f));
	}
}

void AKaveriCharacter::PlayAnim(EKaveriAnim NewAnim)
{
	UPaperFlipbook* const* Flipbook = LoadedFlipbooks.Find(NewAnim);
	if (Flipbook && (NewAnim != CurrentAnim || Sprite->GetFlipbook() != *Flipbook))
	{
		Sprite->SetFlipbook(*Flipbook);
		Sprite->SetLooping(NewAnim == EKaveriAnim::Idle || NewAnim == EKaveriAnim::Sprint || NewAnim == EKaveriAnim::Crouch || NewAnim == EKaveriAnim::CrouchWalk);
		Sprite->PlayFromStart();
	}
	CurrentAnim = NewAnim;
}

void AKaveriCharacter::MoveRight(float Value)
{
	MoveInput = Value;
	if (Value != 0.0f && !bIsDead && !HasWonLevel())
	{
		bFacingRight = Value > 0.0f;
		AddMovementInput(FVector(1.0f, 0.0f, 0.0f), Value);
	}
}

void AKaveriCharacter::AimX(float Value)
{
	AimInput.X = Value;
}

void AKaveriCharacter::AimY(float Value)
{
	AimInput.Y = Value;
}

FVector2D AKaveriCharacter::GetAimDirection() const
{
	return AimInput.Size() >= AimDeadZone ? AimInput.GetSafeNormal() : FVector2D::ZeroVector;
}

DECLARE_DELEGATE_OneParam(FSelectWeaponDelegate, int32);

void AKaveriCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	PlayerInputComponent->BindAxis(TEXT("MoveRight"), this, &AKaveriCharacter::MoveRight);
	PlayerInputComponent->BindAction(TEXT("Jump"), IE_Pressed, this, &AKaveriCharacter::OnJumpPressed);
	PlayerInputComponent->BindAction(TEXT("Jump"), IE_Released, this, &AKaveriCharacter::OnJumpReleased);
	PlayerInputComponent->BindAction(TEXT("Dash"), IE_Pressed, this, &AKaveriCharacter::OnDashPressed);
	PlayerInputComponent->BindAction(TEXT("Dash"), IE_Released, this, &AKaveriCharacter::OnDashReleased).bExecuteWhenPaused = true; // or she would sprint on by herself
	PlayerInputComponent->BindAction(TEXT("Crouch"), IE_Pressed, this, &AKaveriCharacter::OnCrouchPressed);
	PlayerInputComponent->BindAction(TEXT("Crouch"), IE_Released, this, &AKaveriCharacter::OnCrouchReleased).bExecuteWhenPaused = true;
	PlayerInputComponent->BindAction(TEXT("Shoot"), IE_Pressed, this, &AKaveriCharacter::OnAttackPressed);
	PlayerInputComponent->BindAction(TEXT("Shoot"), IE_Released, this, &AKaveriCharacter::OnAttackReleased).bExecuteWhenPaused = true;

	PlayerInputComponent->BindAxis(TEXT("AimX"), this, &AKaveriCharacter::AimX);
	PlayerInputComponent->BindAxis(TEXT("AimY"), this, &AKaveriCharacter::AimY);

	PlayerInputComponent->BindAction(TEXT("NextWeapon"), IE_Pressed, this, &AKaveriCharacter::NextWeapon);
	PlayerInputComponent->BindAction(TEXT("PreviousWeapon"), IE_Pressed, this, &AKaveriCharacter::PreviousWeapon);
	PlayerInputComponent->BindAction<FSelectWeaponDelegate>(TEXT("Weapon1"), IE_Pressed, this, &AKaveriCharacter::SelectWeapon, 0);
	PlayerInputComponent->BindAction<FSelectWeaponDelegate>(TEXT("Weapon2"), IE_Pressed, this, &AKaveriCharacter::SelectWeapon, 1);
	PlayerInputComponent->BindAction<FSelectWeaponDelegate>(TEXT("Weapon3"), IE_Pressed, this, &AKaveriCharacter::SelectWeapon, 2);
	PlayerInputComponent->BindAction<FSelectWeaponDelegate>(TEXT("Weapon4"), IE_Pressed, this, &AKaveriCharacter::SelectWeapon, 3);
	PlayerInputComponent->BindAction<FSelectWeaponDelegate>(TEXT("Weapon5"), IE_Pressed, this, &AKaveriCharacter::SelectWeapon, 4);

	// These two must also work while the game is paused, or there is no way back
	PlayerInputComponent->BindAction(TEXT("Pause"), IE_Pressed, this, &AKaveriCharacter::OnPausePressed).bExecuteWhenPaused = true;
	PlayerInputComponent->BindAction(TEXT("SkillTree"), IE_Pressed, this, &AKaveriCharacter::OnSkillTreePressed).bExecuteWhenPaused = true;
}

void AKaveriCharacter::OnJumpPressed()
{
	if (bIsDead)
	{
		// On the game over screen, jump starts a new climb
		if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
		{
			GM->RetryLevel();
		}
		return;
	}

	if (HasWonLevel())
	{
		// On the level clear screen, jump means carry on
		if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
		{
			GM->ContinueAfterWin();
		}
		return;
	}

	bJumpInputHeld = true;
	JumpBufferTimer = JumpBufferTime;
}

void AKaveriCharacter::OnJumpReleased()
{
	bJumpReleased = true;
}

void AKaveriCharacter::NextWeapon()
{
	if (!bIsDead && WeaponSystem)
	{
		WeaponSystem->SwitchWeapon(1);
	}
}

void AKaveriCharacter::PreviousWeapon()
{
	if (!bIsDead && WeaponSystem)
	{
		WeaponSystem->SwitchWeapon(-1);
	}
}

void AKaveriCharacter::SelectWeapon(int32 Index)
{
	if (!bIsDead && WeaponSystem)
	{
		WeaponSystem->SelectWeapon(Index);
	}
}

void AKaveriCharacter::OnPausePressed()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->TogglePause();
	}
}

void AKaveriCharacter::OnSkillTreePressed()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->ToggleSkillTree();
	}
}

void AKaveriCharacter::StartTimedPowerUp(EPowerUpType Type, float Duration)
{
	if (!Stats || Duration <= 0.0f)
		return;

	FTimerHandle& Timer = PowerUpTimers.FindOrAdd(Type);
	if (!GetWorldTimerManager().IsTimerActive(Timer))
	{
		switch (Type)
		{
		case EPowerUpType::RapidFire:
			Stats->bRapidFireActive = true;
			break;
		case EPowerUpType::SpreadShot:
			Stats->bSpreadShotActive = true;
			break;
		case EPowerUpType::DamageUp:
			Stats->ExtraDamage += PowerUpDamage;
			break;
		case EPowerUpType::SpeedUp:
			Stats->ExtraMoveSpeed += PowerUpMoveSpeed;
			break;
		default:
			return; // the other kinds have no timer
		}
	}

	GetWorldTimerManager().SetTimer(Timer, FTimerDelegate::CreateUObject(this, &AKaveriCharacter::EndTimedPowerUp, Type), Duration, false);
}

float AKaveriCharacter::GetPowerUpShare(EPowerUpType Type) const
{
	if (Type == EPowerUpType::Shield)
	{
		const float Left = Stats && Stats->bShieldActive ? Stats->ShieldEndTime - GetWorld()->GetTimeSeconds() : 0.0f;
		return FMath::Clamp(Left / GetDefault<APowerUp>()->Duration, 0.0f, 1.0f);
	}

	const FTimerHandle* Timer = PowerUpTimers.Find(Type);
	const FTimerManager& Timers = GetWorldTimerManager();
	return Timer && Timers.IsTimerActive(*Timer) ? FMath::Clamp(Timers.GetTimerRemaining(*Timer) / Timers.GetTimerRate(*Timer), 0.0f, 1.0f) : 0.0f;
}

void AKaveriCharacter::EndTimedPowerUp(EPowerUpType Type)
{
	if (!Stats)
		return;

	switch (Type)
	{
	case EPowerUpType::RapidFire:
		Stats->bRapidFireActive = false;
		break;
	case EPowerUpType::SpreadShot:
		Stats->bSpreadShotActive = false;
		break;
	case EPowerUpType::DamageUp:
		Stats->ExtraDamage = FMath::Max(0.0f, Stats->ExtraDamage - PowerUpDamage);
		break;
	case EPowerUpType::SpeedUp:
		Stats->ExtraMoveSpeed = FMath::Max(0.0f, Stats->ExtraMoveSpeed - PowerUpMoveSpeed);
		break;
	default:
		break;
	}
}

void AKaveriCharacter::OnAttackPressed()
{
	if (bIsDead || !WeaponSystem)
	{
		return;
	}

	bAttackHeld = true;
	HeldSeconds = 0.0f;
	if (CanStartMove())
	{
		StartMove(false);
	}
	else
	{
		bAttackQueued = true; // pressed a little early: attack again as soon as she can
	}
}

void AKaveriCharacter::OnAttackReleased()
{
	if (bAttackHeld && GetCharge() >= 1.0f && !bIsDead)
	{
		bSpecialQueued = true;
		bAttackQueued = false;
	}
	bAttackHeld = false;
	HeldSeconds = 0.0f;
}

float AKaveriCharacter::GetChargeTime() const
{
	return ChargeTime * (Stats ? Stats->GetFireRateMultiplier() : 1.0f);
}

float AKaveriCharacter::GetCharge() const
{
	return bAttackHeld ? FMath::Clamp(HeldSeconds / FMath::Max(0.05f, GetChargeTime()), 0.0f, 1.0f) : 0.0f;
}

void AKaveriCharacter::UpdateCharge(float DeltaSeconds)
{
	const float Before = GetCharge();
	if (bAttackHeld)
	{
		HeldSeconds += DeltaSeconds;
	}

	// A quick tap shows nothing
	const float Charge = GetCharge();
	const bool bShow = Charge > 0.35f && !bPlunging;
	if (bShow && Before < 1.0f && Charge >= 1.0f)
	{
		AAudioManager::Play(this, TEXT("ChargeReady"));
	}
	if (bShow && !ChargeGlow->IsVisible())
	{
		ChargeGlow->SetFlipbook(WeaponSystem->FindArt(TEXT("Charge") + UWeaponSystem::GetArtName(WeaponSystem->GetCurrentWeapon())));
		ChargeGlow->PlayFromStart();
	}
	ChargeGlow->SetVisibility(bShow);
	ChargeGlow->SetPlayRate(Charge >= 1.0f ? 2.0f : 1.0f);
	ChargeGlow->SetRelativeScale3D(FVector(Charge >= 1.0f ? 0.85f : 0.35f + 0.3f * Charge));
}

UPaperFlipbook* AKaveriCharacter::GetMoveFlipbook(const FWeaponMove& InMove) const
{
	if (*InMove.Art)
	{
		if (UPaperFlipbook* Flipbook = WeaponSystem->FindArt(InMove.Art))
		{
			return Flipbook;
		}
	}
	UPaperFlipbook* const* BowShot = IsCrouched() ? LoadedFlipbooks.Find(EKaveriAnim::CrouchAttack) : nullptr;
	if (!BowShot)
	{
		BowShot = LoadedFlipbooks.Find(EKaveriAnim::Attack);
	}
	return BowShot ? *BowShot : nullptr;
}

bool AKaveriCharacter::CanStartMove() const
{
	if (Move)
	{
		return bMoveLanded && !bPlunging && MovePosition >= Move->Strike + Move->FollowThrough * MoveRate
			&& (Move->RepeatUntil > 0.0f || WeaponSystem->CanFire()); // the bow draws while it cools down, and waits at full draw
	}
	return WeaponSystem->CanFire();
}

void AKaveriCharacter::StartMove(bool bSpecial)
{
	bAttackQueued = false;
	bSpecialQueued = false;

	// Turn towards the shot when aiming behind her
	const FVector2D Aim = GetAimDirection();
	if (FMath::Abs(Aim.X) > 0.1f)
	{
		bFacingRight = Aim.X > 0.0f;
	}

	const float Now = GetWorld()->GetTimeSeconds();
	Combo = !bSpecial && Now < ComboEnds ? Combo + 1 : 0;
	if (!bSpecial && IsSpinning() && WeaponSystem->GetCurrentWeapon() == EWeaponType::LotusShuriken)
	{
		// She spins on, and the lotuses fly off her in all directions
		EndMove();
		WeaponSystem->Strike(FWeaponMove::LotusSpin(), WeaponSystem->UseSwitchStrike() ? WeaponSystem->SwitchStrikeDamage : 0.0f);
		return;
	}

	const FWeaponMove* Previous = Move;
	const FWeaponMove& Next = FWeaponMove::Pick(WeaponSystem->GetCurrentWeapon(), Combo, GetCharacterMovement()->IsFalling(), bSpecial);
	const bool bSwitchStrike = WeaponSystem->UseSwitchStrike();
	MoveBonus = bSwitchStrike ? WeaponSystem->SwitchStrikeDamage : 0.0f;

	if (!GetMoveFlipbook(Next))
	{
		// No art at all: the attack still works
		Move = nullptr;
		if (Next.Effect == EMoveEffect::Plunge)
			WeaponSystem->Strike(FWeaponMove::PlungeLanding(), MoveBonus);
		else
			WeaponSystem->Strike(Next, MoveBonus);
		ComboEnds = Now + ComboWindow;
		return;
	}

	const bool bWeaponInHand = Previous && Previous->RepeatUntil > 0.0f && Next.RepeatUntil > 0.0f && MovePosition >= Next.RepeatFrom && MovePosition < Next.RepeatUntil;
	Move = &Next;
	MovePosition = bWeaponInHand ? Next.RepeatFrom : 0.0f;
	bMoveLanded = false;
	bPlunging = false;

	// Rapid Fire has to speed up the animation too, or it holds the attacks back
	MoveRate = 1.0f / FMath::Max(0.1f, Stats ? Stats->GetFireRateMultiplier() : 1.0f);
	if (bSwitchStrike)
	{
		MoveRate *= 1.4f;
	}
	ShowMove();
}

bool AKaveriCharacter::IsSpinning() const
{
	return bIsSummersaulting && !bIsDashing && GetCharacterMovement()->IsFalling();
}

void AKaveriCharacter::EndMove()
{
	Move = nullptr;
	bPlunging = false;
}

void AKaveriCharacter::OnWeaponChanged()
{
	EndMove();
	Combo = 0;
	ComboEnds = 0.0f;
	bAttackQueued = bSpecialQueued = false;
	HeldSeconds = 0.0f;
	ChargeGlow->SetVisibility(false);
}

void AKaveriCharacter::ShowMove()
{
	UPaperFlipbook* Flipbook = GetMoveFlipbook(*Move);
	if (IsAttackingOnTheRun())
	{
		UPaperFlipbook* UpperHalf = WeaponSystem->FindArt(Move->RunArt);
		UPaperFlipbook* LegsArt = WeaponSystem->FindArt(TEXT("RunLegs"));
		if (UpperHalf && LegsArt)
		{
			ShowRunningLegs(LegsArt); // looks at the picture she had until now, so it comes first
			Flipbook = UpperHalf;
		}
	}
	if (Sprite->GetFlipbook() != Flipbook)
	{
		Sprite->SetFlipbook(Flipbook);
	}
	CurrentAnim = EKaveriAnim::Attack;
	Sprite->Stop(); // the move keeps its own time
	Sprite->SetPlaybackPosition(FMath::Min(MovePosition, Flipbook->GetTotalDuration() - 0.001f), false);
}

bool AKaveriCharacter::IsAttackingOnTheRun() const
{
	return Move && *Move->RunArt && !IsCrouched() && GetCharacterMovement()->IsMovingOnGround() && FMath::Abs(GetVelocity().X) > 60.0f;
}

void AKaveriCharacter::ShowRunningLegs(UPaperFlipbook* LegsArt)
{
	UPaperFlipbook* const* Sprint = LoadedFlipbooks.Find(EKaveriAnim::Sprint);
	if (Sprint && Sprite->GetFlipbook() == *Sprint)
	{
		StridePosition = Sprite->GetPlaybackPosition() + StrideAhead; // she was running already: keep the step she is in
	}

	// As fast as in the sprint, and backwards while she aims behind her
	const float Speed = GetVelocity().X;
	const float Rate = GetRunRate() * ((Speed > 0.0f) == bFacingRight ? 1.0f : -1.0f);
	StridePosition = FMath::Fmod(StridePosition + Rate * GetWorld()->GetDeltaSeconds() + StrideTime, StrideTime);

	Legs->SetFlipbook(LegsArt);
	Legs->Stop();
	Legs->SetPlaybackPosition(FMath::Min(StridePosition, LegsArt->GetTotalDuration() - 0.001f), false);
	Legs->SetRelativeRotation(FRotator(0.0f, bFacingRight ? 0.0f : 180.0f, 0.0f));
	Legs->SetVisibility(true);

	// The rest of her rises and falls with her hips, twice in each stride: rise() in build_weapons.py
	const float Step = FMath::FloorToFloat(StridePosition * 30.0f) / 24.0f;
	StrideLift = -5.25f * SpritePixelScale * FMath::Cos(2.0f * UE_TWO_PI * (Step - 0.13f));
}

void AKaveriCharacter::UpdateMove(float DeltaSeconds)
{
	if ((bSpecialQueued || bAttackQueued) && CanStartMove())
	{
		StartMove(bSpecialQueued);
	}

	if (!Move)
	{
		return;
	}

	UCharacterMovementComponent* MoveComp = GetCharacterMovement();
	MovePosition += DeltaSeconds * MoveRate;

	if (!bMoveLanded && MovePosition >= Move->Strike)
	{
		if (!WeaponSystem->CanFire())
		{
			MovePosition = Move->Strike; // the weapon is still cooling down
			return;
		}
		bMoveLanded = true;
		ComboEnds = GetWorld()->GetTimeSeconds() + Move->FollowThrough + ComboWindow;
		if (Move->Effect == EMoveEffect::Plunge)
		{
			bPlunging = true;
		}
		else
		{
			WeaponSystem->Strike(*Move, MoveBonus);
		}
	}

	if (bPlunging)
	{
		if (!MoveComp->IsFalling())
		{
			// She lands: go on from the moment the bell hits the floor
			bPlunging = false;
			WeaponSystem->Strike(*Move, MoveBonus);
			Move = &FWeaponMove::PlungeLanding();
			MovePosition = FWeaponMove::PlungeLandingStart;
			ComboEnds = 0.0f;
			return;
		}
		if (!bIsDashing)
		{
			MoveComp->Velocity.Z = -PlungeSpeed;
		}
		constexpr float LoopTime = 2.0f / 30.0f;
		while (MovePosition >= FWeaponMove::PlungeLoopStart + LoopTime)
		{
			MovePosition -= LoopTime;
		}
		return;
	}

	// She hangs in the air for a special attack
	if (Move->bHeld && MoveComp->IsFalling() && !bIsDashing)
	{
		MoveComp->Velocity.Z = FMath::Max(MoveComp->Velocity.Z, -40.0f);
	}

	const UPaperFlipbook* Flipbook = GetMoveFlipbook(*Move);
	if (!Flipbook || MovePosition >= Flipbook->GetTotalDuration())
	{
		EndMove();
	}
}

void AKaveriCharacter::TakeKaveriDamage(int32 Amount)
{
	if (bIsDead || InvulnTimer > 0.0f)
		return;

	// Nothing touches her while she rides the bell down
	if (bPlunging)
		return;

	// A stray shot must not undo a win
	if (HasWonLevel())
		return;

	if (Stats && Stats->bShieldActive && GetWorld()->GetTimeSeconds() < Stats->ShieldEndTime)
	{
		Stats->bShieldActive = false;
		InvulnTimer = 1.0f;
		AAudioManager::Play(this, TEXT("ShotBlocked"));
		return;
	}

	if (Stats && Stats->bStartingShieldReady)
	{
		Stats->bStartingShieldReady = false;
		InvulnTimer = 1.0f;
		AAudioManager::Play(this, TEXT("ShotBlocked"));
		return;
	}

	if (Stats)
	{
		Stats->CurrentHp -= Amount;
	}

	InvulnTimer = InvulnDuration;
	AAudioManager::Play(this, TEXT("Hurt"));

	FVector KnockbackDir = bFacingRight ? FVector(-1.0f, 0.0f, 1.0f) : FVector(1.0f, 0.0f, 1.0f);
	LaunchCharacter(KnockbackDir * 600.0f, false, false);

	if (Stats && Stats->CurrentHp <= 0)
	{
		Die();
	}
}

void AKaveriCharacter::Die()
{
	Die(false);
}

void AKaveriCharacter::Die(bool bImpaled)
{
	if (bIsDead)
		return;

	bIsDead = true;
	DeathTimer = 0.0f;
	EndDash();
	EndMove();
	Legs->SetVisibility(false);
	StrideLift = 0.0f;
	bAttackHeld = bAttackQueued = bSpecialQueued = false;
	ChargeGlow->SetVisibility(false);
	StopJumping();
	bDashHeld = bSprinting = bCrouchHeld = false;
	UnCrouch();
	ShowAfterImages(false);

	if (Stats)
	{
		Stats->CurrentHp = 0;
	}

	AAudioManager::Play(this, bImpaled ? TEXT("Impaled") : TEXT("Die"));
	PlayAnim(Defeat);
	Sprite->SetPlayRate(1.0f);

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->HandlePlayerDeath();
	}
}

void AKaveriCharacter::Impale(float FloorHeight)
{
	// A win can't be undone
	if (bIsDead || HasWonLevel())
		return;

	FVector Place = GetActorLocation();
	Place.Z = FloorHeight + GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	SetActorLocation(Place);
	GetCharacterMovement()->StopMovementImmediately();
	GetCharacterMovement()->DisableMovement();

	if (LoadedFlipbooks.Contains(EKaveriAnim::Impaled))
	{
		Defeat = EKaveriAnim::Impaled;
	}
	Die(true);
}

void AKaveriCharacter::FellOutOfWorld(const UDamageType& DamageType)
{
	// Unreal would delete her here, and the game over screen still needs her
	if (!HasWonLevel())
	{
		Die();
	}
	GetCharacterMovement()->DisableMovement();
}

bool AKaveriCharacter::HasWonLevel() const
{
	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	return GM && GM->HasWon();
}

void AKaveriCharacter::StartLevelAt(const FVector& Location)
{
	EndDash();
	SetActorLocation(Location);
	GetCharacterMovement()->StopMovementImmediately();
	GetCharacterMovement()->PendingLaunchVelocity = FVector::ZeroVector; // a hit just before must not throw her from the new place
	GetCharacterMovement()->SetMovementMode(MOVE_Falling); // a fall after a win switches movement off
	bSnapCamera = true;
}

void AKaveriCharacter::SetCameraBounds(float Left, float Right, float FloorTop)
{
	CameraLowest = FloorTop + GetDefaultHalfHeight();
	CameraLeft = Left;
	CameraRight = Right;
}

void AKaveriCharacter::CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult)
{
	Super::CalcCamera(DeltaTime, OutResult);

	// In the air the camera waits at the height she left, until she gets too far from it
	// Ducking lowers the middle of her body, which must not move the view
	const float Middle = GetActorLocation().Z;
	const float Height = Middle + GetDefaultHalfHeight() - GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight();
	if (bSnapCamera || !GetCharacterMovement()->IsFalling())
	{
		CameraRestHeight = Height;
	}
	const float Target = FMath::Max(CameraLowest, FMath::Clamp(CameraRestHeight, Height - CameraRoomAbove, Height + CameraRoomBelow));
	CameraHeight = bSnapCamera ? Target : FMath::FInterpTo(CameraHeight, Target, DeltaTime, CameraFollowSpeed);
	bSnapCamera = false;
	OutResult.Location.Z += CameraHeight - Middle + CameraRise;

	if (CameraRight > CameraLeft)
	{
		// A level narrower than the view sits in its middle
		const float HalfView = FMath::Min(OutResult.OrthoWidth, CameraRight - CameraLeft) * 0.5f;
		OutResult.Location.X = FMath::Clamp(OutResult.Location.X, CameraLeft + HalfView, CameraRight - HalfView);
	}
}

void AKaveriCharacter::UpdateDeath(float DeltaSeconds)
{
	DeathTimer += DeltaSeconds;
	if (LoadedFlipbooks.Contains(Defeat))
	{
		// Her defeat animation takes her to the floor, so the sprite itself stays upright
		Sprite->SetRelativeRotation(FRotator(0.0f, bFacingRight ? 0.0f : 180.0f, 0.0f));
		Sprite->SetRelativeLocation(FVector(0.0f, 0.0f, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
		return;
	}

	// Without that art she topples backwards and stays down
	const float Fall = FMath::Clamp(DeathTimer / 0.4f, 0.0f, 1.0f);
	const float Lift = 50.0f * SpritePixelScale * Fall; // keeps the lying sprite above the floor
	Sprite->SetRelativeRotation(FRotator(90.0f * Fall * Fall, bFacingRight ? 0.0f : 180.0f, 0.0f));
	Sprite->SetRelativeLocation(FVector(0.0f, 0.0f, Lift - GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
}

void AKaveriCharacter::Heal(int32 Amount)
{
	if (Stats && !bIsDead)
	{
		Stats->CurrentHp = FMath::Min(Stats->MaxHp, Stats->CurrentHp + Amount);
	}
}

void AKaveriCharacter::Dash()
{
	if (bIsDead || HasWonLevel() || bIsDashing || !bDashReady || DashCooldownTimer > 0.0f)
		return;

	UCharacterMovementComponent* MoveComp = GetCharacterMovement();
	if (MoveComp->IsFalling() && !bAllowAirDash)
		return;

	bIsDashing = true;
	bDashReady = false;
	bIsSummersaulting = false;
	DashSeconds = 0.0f;
	DashCooldownTimer = DashCooldownDuration;

	// The way she is steered, or else the way she faces
	DashWay = FMath::Abs(MoveInput) > 0.1f ? FMath::Sign(MoveInput) : bFacingRight ? 1.0f : -1.0f;
	bFacingRight = DashWay > 0.0f;

	// This replaces her own speed, gravity, friction and steering until it is over,
	// so nothing she did before or does meanwhile changes how far she gets
	const float Buff = Stats ? Stats->GetMoveSpeedMultiplier() : 1.0f;
	TSharedPtr<FRootMotionSource_ConstantForce> Motion = MakeShared<FRootMotionSource_ConstantForce>();
	Motion->InstanceName = TEXT("Dash");
	Motion->AccumulateMode = ERootMotionAccumulateMode::Override;
	Motion->Priority = 10;
	Motion->Duration = DashDuration;
	Motion->Force = FVector(DashWay * DashDistance * Buff / FMath::Max(0.01f, DashDuration), 0.0f, 0.0f);
	Motion->FinishVelocityParams.Mode = ERootMotionFinishVelocityMode::SetVelocity;
	DashMotion = MoveComp->ApplyRootMotionSource(Motion);
	SetPassesEnemies(bDashThroughEnemies);

	// dashing must not cut short what a hit gave her
	InvulnTimer = FMath::Max3(InvulnTimer, DashInvulnDuration, DashDuration);

	AAudioManager::Play(this, TEXT("Dash"));
	PlayAnim(EKaveriAnim::Dash);
	BreakAhead();
}

void AKaveriCharacter::BreakAhead()
{
	// As high as she is, a little off the floor so that nothing she stands on counts
	const UCapsuleComponent* Body = GetCapsuleComponent();
	const float Reach = Body->GetScaledCapsuleRadius() + DashBreakReach;
	const FVector Middle = GetActorLocation() + FVector(DashWay * Reach * 0.5f, 0.0f, 0.0f);
	const FCollisionShape Box = FCollisionShape::MakeBox(FVector(Reach * 0.5f, 40.0f, Body->GetScaledCapsuleHalfHeight() - 8.0f));

	TArray<FOverlapResult> Found;
	GetWorld()->OverlapMultiByObjectType(Found, Middle, FQuat::Identity, FCollisionObjectQueryParams(ECC_WorldDynamic), Box, FCollisionQueryParams(NAME_None, false, this));
	for (const FOverlapResult& Overlap : Found)
	{
		ALevelProp* Prop = Cast<ALevelProp>(Overlap.GetActor());
		if (Prop && Prop->bBreakable && !Prop->IsActorBeingDestroyed())
		{
			Prop->TakeDamage(1.0f, FDamageEvent(), GetController(), this);
		}
	}
}

void AKaveriCharacter::SetPassesEnemies(bool bPasses)
{
	bPassesEnemies = bPasses;
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, bPasses ? ECR_Overlap : ECR_Block);
}

void AKaveriCharacter::OnCrouchPressed()
{
	bCrouchHeld = !bIsDead;
}

void AKaveriCharacter::OnCrouchReleased()
{
	bCrouchHeld = false;
}

void AKaveriCharacter::UpdateCrouch()
{
	// The bow is the only weapon drawn for use from a crouch. For the others she stands up
	const bool bStandsToAttack = Move && WeaponSystem->GetCurrentWeapon() != EWeaponType::ThunderBow;
	const bool bWanted = bCrouchHeld && !bIsDashing && !bSprinting && !bStandsToAttack && JumpBufferTimer <= 0.0f
		&& !HasWonLevel() && GetCharacterMovement()->IsMovingOnGround();
	if (bWanted)
	{
		Crouch();
	}
	else
	{
		UnCrouch();
	}
}

void AKaveriCharacter::OnStartCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust)
{
	Super::OnStartCrouch(HalfHeightAdjust, ScaledHalfHeightAdjust);
	PutSpriteAtFeet();
}

void AKaveriCharacter::OnEndCrouch(float HalfHeightAdjust, float ScaledHalfHeightAdjust)
{
	Super::OnEndCrouch(HalfHeightAdjust, ScaledHalfHeightAdjust);
	PutSpriteAtFeet();
}

void AKaveriCharacter::OnDashPressed()
{
	bDashHeld = bDashAsked = !bIsDead;
}

void AKaveriCharacter::OnDashReleased()
{
	bDashHeld = false;
}

void AKaveriCharacter::UpdateSprint()
{
	// It starts on the ground, once the dash itself is over, and lasts through jumps until the key is let go
	const bool bCanStart = !bIsDashing && !GetCharacterMovement()->IsFalling();
	bSprinting = bDashHeld && !HasWonLevel() && (bSprinting || bCanStart);

	if (bSprinting && MoveInput == 0.0f)
	{
		AddMovementInput(FVector(1.0f, 0.0f, 0.0f), bFacingRight ? 1.0f : -1.0f);
	}
}

void AKaveriCharacter::EndDash()
{
	if (bIsDashing)
	{
		GetCharacterMovement()->RemoveRootMotionSourceByID(DashMotion);
	}
	bIsDashing = false;
}

void AKaveriCharacter::UpdateDash(float DeltaSeconds)
{
	if (!bIsDashing)
	{
		// Enemies are solid again once she is clear of the one she passed through
		TArray<AActor*> Touching;
		if (bPassesEnemies)
		{
			GetCapsuleComponent()->GetOverlappingActors(Touching, APawn::StaticClass());
			SetPassesEnemies(Touching.Num() > 0);
		}
		return;
	}

	const TSharedPtr<FRootMotionSource> Motion = GetCharacterMovement()->GetRootMotionSourceByID(DashMotion);
	DashSeconds += DeltaSeconds;
	if (!Motion.IsValid() || DashSeconds > DashDuration + 0.1f)
	{
		EndDash();
		return;
	}

	// She comes out of it running if she is steered that way, and otherwise stops where it ends
	const bool bRunsOn = bDashHeld || MoveInput * DashWay > 0.1f;
	Motion->FinishVelocityParams.SetVelocity = FVector(bRunsOn ? DashWay * GetCharacterMovement()->MaxWalkSpeed : 0.0f, 0.0f, 0.0f);
	BreakAhead();
}

bool AKaveriCharacter::CanShoot() const
{
	return WeaponSystem && WeaponSystem->CanFire();
}
