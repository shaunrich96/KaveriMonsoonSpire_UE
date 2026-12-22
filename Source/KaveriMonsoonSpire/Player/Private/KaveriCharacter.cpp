#include "KaveriCharacter.h"
#include "WeaponSystem.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/CharacterMovementComponent.h"

AKaveriCharacter::AKaveriCharacter()
{
	PrimaryActorTick.bCanEverTick = true;

	// Character movement setup
	GetCharacterMovement()->GravityScale = 2.0f;
	GetCharacterMovement()->JumpZVelocity = 460.0f;
	GetCharacterMovement()->AirControl = 0.6f;
	GetCharacterMovement()->MaxWalkSpeed = 320.0f;

	// Create subobjects
	WeaponSystem = CreateDefaultSubobject<UWeaponSystem>(TEXT("WeaponSystem"));
	Stats = CreateDefaultSubobject<UPlayerStats>(TEXT("PlayerStats"));

	bFacingRight = true;
}

void AKaveriCharacter::BeginPlay()
{
	Super::BeginPlay();

	if (Stats)
	{
		Stats->CurrentHp = Stats->MaxHp;
	}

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

	if (bIsDashing && GetWorldTimerManager().IsTimerActive(DashTimerHandle))
	{
		// Dash is handled by timer
	}
}

void AKaveriCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	Super::SetupPlayerInputComponent(PlayerInputComponent);

	if (UEnhancedInputComponent* EnhancedInput = Cast<UEnhancedInputComponent>(PlayerInputComponent))
	{
		// Input actions will be bound in Blueprints or via code when Input Actions are created
	}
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
