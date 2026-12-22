#include "KaveriCharacter.h"
#include "WeaponSystem.h"
#include "EnhancedInputSubsystems.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "TimerManager.h"

AKaveriCharacter::AKaveriCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	// Character movement setup
	GetCharacterMovement()->GravityScale = 2.0f;
	GetCharacterMovement()->JumpZVelocity = 940.0f; // about 225 units high: clears a 2-tile step with a little to spare
	GetCharacterMovement()->AirControl = 0.6f;
	GetCharacterMovement()->MaxWalkSpeed = 320.0f;

	// Side-on: move along X and Z only, and turn the sprite instead of the actor
	GetCharacterMovement()->SetPlaneConstraintEnabled(true);
	GetCharacterMovement()->SetPlaneConstraintNormal(FVector(0.0f, 1.0f, 0.0f));
	GetCharacterMovement()->bOrientRotationToMovement = false;
	bUseControllerRotationYaw = false;

	// Create subobjects
	WeaponSystem = CreateDefaultSubobject<UWeaponSystem>(TEXT("WeaponSystem"));
	Stats = CreateDefaultSubobject<UPlayerStats>(TEXT("PlayerStats"));

	// The sprite's pivot is between her feet, so it sits at the bottom of the capsule
	Sprite = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Sprite"));
	Sprite->SetupAttachment(GetCapsuleComponent());
	Sprite->SetRelativeLocation(FVector(0.0f, 0.0f, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
	Sprite->SetRelativeScale3D(FVector(SpriteScale));
	Sprite->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Sprite->SetGenerateOverlapEvents(false);

	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(GetCapsuleComponent());
	CameraBoom->SetUsingAbsoluteRotation(true);
	CameraBoom->SetRelativeRotation(FRotator(0.0f, -90.0f, 0.0f));
	CameraBoom->TargetArmLength = 1000.0f;
	CameraBoom->bDoCollisionTest = false;

	SideCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("SideCamera"));
	SideCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	SideCamera->ProjectionMode = ECameraProjectionMode::Orthographic;
	SideCamera->OrthoWidth = 1600.0f;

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

	bFacingRight = true;
}

void AKaveriCharacter::BeginPlay()
{
	Super::BeginPlay();

	if (Stats)
	{
		Stats->CurrentHp = Stats->MaxHp;
	}

	Sprite->SetRelativeScale3D(FVector(SpriteScale));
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

	// Set up Enhanced Input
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

	if (InvulnTimer > 0.0f)
	{
		InvulnTimer -= DeltaSeconds;
	}

	if (DashCooldownTimer > 0.0f)
	{
		DashCooldownTimer -= DeltaSeconds;
	}

	UpdateAnimation();
	UpdateIdleJiggle(DeltaSeconds);
}

void AKaveriCharacter::UpdateAnimation()
{
	const FVector Velocity = GetVelocity();
	const float Speed = FMath::Abs(Velocity.X);
	const bool bInAir = GetCharacterMovement()->IsFalling();
	const bool bMoving = Speed > 10.0f;
	float PlayRate = 1.0f;

	if (bIsDashing)
	{
		// A dash briefly counts as falling, even along the ground
		PlayAnim(EKaveriAnim::Sprint);
		PlayRate = 1.5f;
	}
	else if (bInAir)
	{
		// Jump phases with proper timing
		const float JumpSpeed = GetCharacterMovement()->JumpZVelocity;
		const float ApexSpeed = JumpSpeed * 0.3f;
		if (Velocity.Z > ApexSpeed)
			PlayAnim(EKaveriAnim::JumpRise);
		else if (Velocity.Z > -ApexSpeed)
			PlayAnim(EKaveriAnim::JumpApex);
		else
			PlayAnim(EKaveriAnim::JumpFall);

		// Match play rate to actual jump physics
		const float SpeedChange = CurrentAnim == EKaveriAnim::JumpApex ? 2.0f * ApexSpeed : JumpSpeed - ApexSpeed;
		const float PhaseTime = SpeedChange / FMath::Max(1.0f, -GetCharacterMovement()->GetGravityZ());
		PlayRate = FMath::Clamp(Sprite->GetFlipbookLength() / FMath::Max(0.01f, PhaseTime), 0.4f, 2.0f);
	}
	else if (bMoving)
	{
		PlayAnim(EKaveriAnim::Sprint);
		// Match stride to actual movement speed
		PlayRate = FMath::Clamp(Speed / GetCharacterMovement()->MaxWalkSpeed, 0.5f, 1.5f);
	}
	else if (bWasInAir)
	{
		PlayAnim(EKaveriAnim::JumpLand);
	}
	else if (CurrentAnim != EKaveriAnim::JumpLand || !Sprite->IsPlaying())
	{
		// The landing plays out before she settles into idle
		PlayAnim(EKaveriAnim::Idle);
	}

	bWasInAir = bInAir;
	Sprite->SetPlayRate(PlayRate);
	Sprite->SetRelativeRotation(FRotator(0.0f, bFacingRight ? 0.0f : 180.0f, 0.0f));
}

void AKaveriCharacter::UpdateIdleJiggle(float DeltaSeconds)
{
	// Only run jiggle physics when idle
	if (CurrentAnim != EKaveriAnim::Idle) return;

	IdleJiggleTimer += DeltaSeconds;

	// Breathing cycle (~2.5 seconds per breath)
	const float BreathCycle = 2.5f;
	const float BreathPhase = FMath::Fmod(IdleJiggleTimer, BreathCycle) / BreathCycle;
	const float BreathAmount = FMath::Sin(BreathPhase * 2.0f * PI) * 0.5f + 0.5f; // 0 to 1

	// Hair sway - slower, more fluid
	const float HairCycle = 3.2f;
	const float HairPhase = FMath::Fmod(IdleJiggleTimer * 0.8f, HairCycle) / HairCycle;
	HairJiggleOffset = FMath::Sin(HairPhase * 2.0f * PI) * 2.0f; // pixels

	// Cloth/silk sway - follows hair but delayed
	const float ClothCycle = 3.8f;
	const float ClothPhase = FMath::Fmod(IdleJiggleTimer * 0.6f, ClothCycle) / ClothCycle;
	ClothJiggleOffset = FMath::Sin(ClothPhase * 2.0f * PI) * 1.5f; // pixels

	// Apply jiggle via sprite offset (could also drive material parameters)
	// For Paper2D, we can offset the sprite component slightly
	// Or drive a material parameter for vertex displacement
	if (Sprite)
	{
		// Subtle vertical breathing bob
		const float BobOffset = BreathAmount * 1.5f; // 1.5 pixel bob
		FVector CurrentLoc = Sprite->GetRelativeLocation();
		Sprite->SetRelativeLocation(FVector(CurrentLoc.X, CurrentLoc.Y, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() + BobOffset));
	}
}

void AKaveriCharacter::PlayAnim(EKaveriAnim NewAnim)
{
	UPaperFlipbook* const* Flipbook = LoadedFlipbooks.Find(NewAnim);
	if (Flipbook && (NewAnim != CurrentAnim || Sprite->GetFlipbook() != *Flipbook))
	{
		Sprite->SetFlipbook(*Flipbook);
		// Jump phases play once and hold their last frame
		Sprite->SetLooping(NewAnim == EKaveriAnim::Idle || NewAnim == EKaveriAnim::Sprint);
		Sprite->PlayFromStart();
	}
	CurrentAnim = NewAnim;
}

void AKaveriCharacter::MoveRight(float Value)
{
	if (Value != 0.0f)
	{
		bFacingRight = Value > 0.0f;
		AddMovementInput(FVector(1.0f, 0.0f, 0.0f), Value);
	}
}

void AKaveriCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	// These names come from Config/DefaultInput.ini. Enhanced Input actions can replace them once they exist
	PlayerInputComponent->BindAxis(TEXT("MoveRight"), this, &AKaveriCharacter::MoveRight);
	PlayerInputComponent->BindAction(TEXT("Jump"), IE_Pressed, this, &ACharacter::Jump);
	PlayerInputComponent->BindAction(TEXT("Jump"), IE_Released, this, &ACharacter::StopJumping);
	PlayerInputComponent->BindAction(TEXT("Dash"), IE_Pressed, this, &AKaveriCharacter::Dash);
}

void AKaveriCharacter::TakeKaveriDamage(int32 Amount)
{
	if (InvulnTimer > 0.0f)
		return;

	// Shield blocks one hit
	if (Stats && Stats->bShieldActive && GetWorld()->GetTimeSeconds() < Stats->ShieldEndTime)
	{
		Stats->bShieldActive = false;
		InvulnTimer = 1.0f;
		return;
	}

	if (Stats)
	{
		Stats->CurrentHp -= Amount;
	}

	InvulnTimer = InvulnDuration;

	// Knockback
	FVector KnockbackDir = bFacingRight ? FVector(-1.0f, 0.0f, 1.0f) : FVector(1.0f, 0.0f, 1.0f);
	LaunchCharacter(KnockbackDir * 600.0f, false, false);

	if (Stats && Stats->CurrentHp <= 0)
	{
		Stats->CurrentHp = 0;
		// Game over handled by GameMode
	}
}

void AKaveriCharacter::Heal(int32 Amount)
{
	if (Stats)
	{
		Stats->CurrentHp = FMath::Min(Stats->MaxHp, Stats->CurrentHp + Amount);
	}
}

void AKaveriCharacter::Dash()
{
	if (bIsDashing || DashCooldownTimer > 0.0f)
		return;

	bIsDashing = true;
	DashCooldownTimer = DashCooldownDuration;

	FVector DashDir = bFacingRight ? FVector(1.0f, 0.0f, 0.0f) : FVector(-1.0f, 0.0f, 0.0f);
	LaunchCharacter(DashDir * 800.0f, false, false);

	InvulnTimer = 0.15f;

	// End dash after duration
	GetWorldTimerManager().SetTimer(DashTimerHandle, this, &AKaveriCharacter::EndDash, 0.3f, false);
}

void AKaveriCharacter::EndDash()
{
	bIsDashing = false;
}

bool AKaveriCharacter::CanShoot() const
{
	return WeaponSystem && WeaponSystem->CanFire();
}
