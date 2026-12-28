#include "KaveriBoss.h"
#include "AudioManager.h"
#include "Bullet.h"
#include "EnemyAI.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "LevelTraps.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/DamageEvents.h"
#include "Particles/ParticleSystemComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "TimerManager.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Particles/ParticleSystem.h"
#include "UObject/ConstructorHelpers.h"

AKaveriBoss::AKaveriBoss()
{
	HitSound = TEXT("BossHit");
	DefeatSound = TEXT("BossDie");

	PrimaryActorTick.bCanEverTick = true;

	// Arena boundary
	ArenaBoundary = CreateDefaultSubobject<USphereComponent>(TEXT("ArenaBoundary"));
	ArenaBoundary->SetupAttachment(GetRootComponent());
	ArenaBoundary->SetSphereRadius(1500.0f);
	ArenaBoundary->SetCollisionProfileName(TEXT("Trigger"));
	ArenaBoundary->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	ArenaBoundary->OnComponentBeginOverlap.AddDynamic(this, &AKaveriBoss::OnPlayerEnteredArena);

	// Phase transition effect
	PhaseTransitionEffect = CreateDefaultSubobject<UParticleSystemComponent>(TEXT("PhaseTransitionEffect"));
	PhaseTransitionEffect->SetupAttachment(GetRootComponent());
	PhaseTransitionEffect->bAutoActivate = false;

	// Default phase attacks
	Phase1Attacks = {
		{TEXT("MeleeCombo"), 4.0f, 2.0f, 1.0f, 200.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 8.0f, 3.0f, 1.0f, 400.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 6.0f, 1.5f, 1.0f, 600.0f, false, nullptr, FVector(0,0,0), 3, 30.0f, 600.0f}
	};

	Phase2Attacks = {
		{TEXT("MeleeCombo"), 3.0f, 2.0f, 1.0f, 250.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 6.0f, 3.0f, 1.0f, 500.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 5.0f, 1.5f, 1.0f, 800.0f, false, nullptr, FVector(0,0,0), 5, 20.0f, 800.0f},
		{TEXT("TeleportStrike"), 7.0f, 2.5f, 1.0f, 300.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f}
	};

	Phase3Attacks = {
		{TEXT("MeleeCombo"), 2.5f, 2.0f, 1.0f, 300.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 5.0f, 3.0f, 1.0f, 600.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 4.0f, 1.5f, 1.0f, 1000.0f, false, nullptr, FVector(0,0,0), 7, 15.0f, 1000.0f},
		{TEXT("TeleportStrike"), 5.0f, 2.5f, 1.0f, 400.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("MeteorRain"), 10.0f, 4.0f, 1.0f, 1500.0f, false, nullptr, FVector(0,0,200), 10, 10.0f, 500.0f}
	};

	EnragedAttacks = {
		{TEXT("MeleeCombo"), 1.5f, 1.5f, 1.0f, 350.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("GroundSlam"), 3.0f, 2.5f, 2.0f, 700.0f, false, nullptr, FVector(0,0,50), 1, 0.0f, 0.0f},
		{TEXT("Shockwave"), 3.0f, 1.0f, 1.0f, 1200.0f, false, nullptr, FVector(0,0,0), 9, 10.0f, 1200.0f},
		{TEXT("TeleportStrike"), 3.0f, 2.0f, 2.0f, 500.0f, true, nullptr, FVector(0,0,0), 1, 0.0f, 0.0f},
		{TEXT("MeteorRain"), 6.0f, 3.0f, 1.0f, 2000.0f, false, nullptr, FVector(0,0,200), 15, 5.0f, 600.0f}
	};

	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	DefaultProjectileMesh = SphereMesh.Object;

	// Boss properties
	BossName = TEXT("Unknown Boss");
	BossTitle = TEXT("The Forgotten");
	BossLevel = 1;
	MaxHealth = 120;
	CurrentHealth = MaxHealth;
	StunChance = 0.0f; // Her fastest weapons would otherwise hold a boss still for good
	MoveSpeed = 200.0f;
	ChaseRange = 2000.0f;
	AttackRange = 900.0f;
	TeleportCooldown = 8.0f;
	TeleportRange = 1000.0f;
}

void AKaveriBoss::BeginPlay()
{
	StandOnFloor();
	LoadFlipbooks(); // first, because the plain shape hides if there is a picture
	Super::BeginPlay();
	ShotArt = FEnemyShot::LoadArt();

	// Set up arena boundary
	if (ArenaBoundary)
	{
		ArenaBoundary->SetSphereRadius(1500.0f);
		// The arena stays put while the boss moves around in it
		ArenaBoundary->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
	}
	ArenaCenter = GetActorLocation();

	// Initialize boss
	CurrentPhase = EBossPhase::Phase1;
	CurrentAttackIndex = 0;
	AttackTimer = 0.0f;
	TeleportTimer = 0.0f;
	bIsTransitioning = false;
	TransitionTimer = 0.0f;
	NextAttackDelay = MinTimeBetweenAttacks;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
	{
		GM->SetBossAlive(true);
	}
}

void AKaveriBoss::StandOnFloor()
{
	// Levels place every boss at the same height, whatever its size
	const FVector Location = GetActorLocation();
	const float HalfHeight = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	FHitResult Floor;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(BossFloor), false, this);
	if (GetWorld()->LineTraceSingleByChannel(Floor, Location, Location - FVector(0.0f, 0.0f, 400.0f), ECC_Visibility, Params)
		&& Floor.Distance < HalfHeight)
	{
		SetActorLocation(Floor.ImpactPoint + FVector(0.0f, 0.0f, HalfHeight + 2.0f));
	}
}

void AKaveriBoss::LoadFlipbooks()
{
	// Leave a Blueprint's own picture alone
	if (ArtName.IsEmpty() || Sprite->GetFlipbook())
		return;

	for (const EBossAnim Anim : { EBossAnim::Idle, EBossAnim::Move, EBossAnim::Strike, EBossAnim::Slam, EBossAnim::Cast, EBossAnim::Rage, EBossAnim::Defeat })
	{
		const FString Name = FString::Printf(TEXT("FB_%s_%s"), *ArtName, *StaticEnum<EBossAnim>()->GetNameStringByValue(static_cast<int64>(Anim)));
		const TSoftObjectPtr<UPaperFlipbook> Path(FSoftObjectPath(FString::Printf(TEXT("/Game/Bosses/Flipbooks/%s.%s"), *Name, *Name)));
		if (UPaperFlipbook* Flipbook = Path.LoadSynchronous())
		{
			LoadedFlipbooks.Add(Anim, Flipbook);
		}
	}
	if (LoadedFlipbooks.Num() == 0)
		return;

	// Her sprite and the shots stay in front of something this large
	Sprite->SetRelativeLocation(FVector(0.0f, -6.0f, HoverHeight - GetCapsuleComponent()->GetScaledCapsuleHalfHeight()));
	Sprite->SetRelativeScale3D(FVector(SpritePixelScale));
	PlayAnim(EBossAnim::Idle);
}

void AKaveriBoss::PlayAnim(EBossAnim Anim)
{
	CurrentAnim = Anim;
	Sprite->SetPlayRate(1.0f);

	UPaperFlipbook* const* Found = LoadedFlipbooks.Find(Anim);
	if (!Found && Anim == EBossAnim::Move)
	{
		Found = LoadedFlipbooks.Find(EBossAnim::Idle);
	}
	if (!Found)
		return;

	const bool bLoops = Anim == EBossAnim::Idle || Anim == EBossAnim::Move || Anim == EBossAnim::Rage;
	if (Sprite->GetFlipbook() != *Found || !bLoops)
	{
		Sprite->SetFlipbook(*Found);
		Sprite->SetLooping(bLoops);
		Sprite->PlayFromStart();
	}
}

void AKaveriBoss::UpdateAnim()
{
	if (LoadedFlipbooks.Num() == 0)
		return;

	if (CurrentHealth <= 0)
	{
		// Its last pieces are gone before the actor is
		if (CurrentAnim == EBossAnim::Defeat && !Sprite->IsPlaying())
		{
			Sprite->SetVisibility(false);
		}
		return;
	}

	if (bIsTransitioning)
	{
		PlayAnim(EBossAnim::Rage);
	}
	else if (CurrentAnim == EBossAnim::Rage || CurrentAnim == EBossAnim::Idle || CurrentAnim == EBossAnim::Move || !Sprite->IsPlaying())
	{
		const float Speed = FMath::Abs(GetVelocity().X);
		PlayAnim(Speed > 10.0f ? EBossAnim::Move : EBossAnim::Idle);
		if (CurrentAnim == EBossAnim::Move && LoadedFlipbooks.Contains(EBossAnim::Move))
		{
			Sprite->SetPlayRate(FMath::Clamp(Speed / AEnemyAI::DrawnMoveSpeed, 0.4f, 3.0f)); // its feet don't slide
		}
	}

	if (TargetPlayer)
	{
		const float ToPlayer = IsRushing() ? RushWay * 100.0f : TargetPlayer->GetActorLocation().X - GetActorLocation().X;
		if (FMath::Abs(ToPlayer) > 5.0f)
		{
			Sprite->SetRelativeRotation(FRotator(0.0f, ToPlayer > 0.0f ? 180.0f : 0.0f, 0.0f));
		}
	}
}

EBossAnim AKaveriBoss::GetAttackAnim(const FString& AttackName)
{
	if (AttackName.Contains(TEXT("Melee")) || AttackName.Contains(TEXT("TeleportStrike")) || AttackName.Contains(TEXT("Charge"))
		|| AttackName.Contains(TEXT("Sweep")))
		return EBossAnim::Strike;
	if (AttackName.Contains(TEXT("GroundSlam")) || AttackName.Contains(TEXT("GroundWave")) || AttackName.Contains(TEXT("MeteorRain"))
		|| AttackName.Contains(TEXT("Leap")) || AttackName.Contains(TEXT("Eruption")))
		return EBossAnim::Slam;
	return EBossAnim::Cast;
}

void AKaveriBoss::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UpdateAnim();

	if (CurrentHealth <= 0)
	{
		return;
	}

	if (IsOnScreen() || (TargetPlayer && FVector::Dist(TargetPlayer->GetActorLocation(), ArenaCenter) <= ArenaBoundary->GetScaledSphereRadius()))
	{
		if (!bFightStarted)
		{
			AAudioManager::Play(this, TEXT("BossAlert"));
		}
		bFightStarted = true;
	}

	if (bIsTransitioning)
	{
		UpdatePhaseTransition(DeltaSeconds);
		return;
	}

	if (bIsStunned || bIsKnockedBack)
	{
		return;
	}

	UpdateBoss(DeltaSeconds);
}

void AKaveriBoss::UpdateBoss(float DeltaSeconds)
{
	UpdatePhaseTransitions(DeltaSeconds);

	if (bIsTransitioning)
		return;

	if (!TargetPlayer)
	{
		CancelWindup();
		VolleysLeft = 0;
		return;
	}

	UpdateVolleys(DeltaSeconds);
	HurtOnTouch();

	// Solid again once she is out of its way
	if (bLetsHerThrough && !IsRushing() && !IsTouchingHer(0.0f))
	{
		bLetsHerThrough = false;
		GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	}

	TeleportTimer += DeltaSeconds;

	// Move to a new spot now and then, but never in the middle of an attack
	if (bCanTeleport && !bWindingUp && !IsRushing() && TeleportTimer >= TeleportCooldown)
	{
		TeleportToRandomPosition();
	}
}

bool AKaveriBoss::IsOnScreen() const
{
	const APlayerController* Controller = GetWorld()->GetFirstPlayerController();
	if (!Controller || !Controller->PlayerCameraManager)
		return false;

	const FMinimalViewInfo& View = Controller->PlayerCameraManager->GetCameraCacheView();
	if (View.ProjectionMode != ECameraProjectionMode::Orthographic)
		return false;

	int32 Width = 0, Height = 0;
	Controller->GetViewportSize(Width, Height);
	const float Shape = Width > 0 && Height > 0 ? (float)Height / Width : 9.0f / 16.0f;
	const FVector Away = GetActorLocation() - View.Location;
	return FMath::Abs(Away.X) < View.OrthoWidth * 0.5f + GetCapsuleComponent()->GetScaledCapsuleRadius()
		&& FMath::Abs(Away.Z) < View.OrthoWidth * 0.5f * Shape + GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
}

void AKaveriBoss::HurtOnTouch()
{
	if (ContactDamage <= 0)
		return;

	// The bodies stop each other, so nearly touching counts
	if (IsTouchingHer(6.0f))
	{
		TargetPlayer->TakeKaveriDamage(ContactDamage);
	}
}

bool AKaveriBoss::IsTouchingHer(float Margin) const
{
	const UCapsuleComponent* Mine = GetCapsuleComponent();
	const UCapsuleComponent* Hers = TargetPlayer->GetCapsuleComponent();
	const FVector Away = TargetPlayer->GetActorLocation() - GetActorLocation();
	return FMath::Abs(Away.X) < Mine->GetScaledCapsuleRadius() + Hers->GetScaledCapsuleRadius() + Margin
		&& FMath::Abs(Away.Z) < Mine->GetScaledCapsuleHalfHeight() + Hers->GetScaledCapsuleHalfHeight() + Margin;
}

void AKaveriBoss::MoveTowardsTarget(float DeltaSeconds)
{
	// It doesn't follow her out of the arena, where there are pits
	const float FromCenter = GetActorLocation().X - ArenaCenter.X;
	const float ToHer = TargetPlayer ? TargetPlayer->GetActorLocation().X - GetActorLocation().X : 0.0f;
	if (FMath::Abs(FromCenter) < TeleportRange || FromCenter * ToHer < 0.0f)
	{
		Super::MoveTowardsTarget(DeltaSeconds);
	}
}

void AKaveriBoss::UpdateState(float DeltaSeconds)
{
	if (IsRushing())
	{
		UpdateRush(DeltaSeconds);
	}
	else if (!bIsTransitioning)
	{
		Super::UpdateState(DeltaSeconds);
	}
}

void AKaveriBoss::UpdateAttack(float DeltaSeconds)
{
	if (!TargetPlayer)
	{
		CancelWindup();
		SetState(EEnemyState::Idle);
		return;
	}

	if (bWindingUp)
	{
		SetBodyColor(AttackWarningColor);
		WindupTimer -= DeltaSeconds;
		if (WindupTimer <= 0.0f)
		{
			const FBossAttackPattern Attack = PendingAttack;
			CancelWindup();
			PerformAttack(Attack);
		}
		return;
	}

	const float Distance = GetDistanceToTarget();
	if (Distance > AttackRange * 1.2f)
	{
		SetState(EEnemyState::Chase);
		return;
	}

	// Close in between attacks, so the short-range ones get used too. Stops short of touching her
	if (Distance > 210.0f)
	{
		MoveTowardsTarget(DeltaSeconds);
	}

	AttackTimer += DeltaSeconds;
	if (AttackTimer >= NextAttackDelay)
	{
		SelectNextAttack();
	}
}

void AKaveriBoss::UpdatePhaseTransitions(float DeltaSeconds)
{
	float HealthPercent = (float)CurrentHealth / (float)MaxHealth;

	if (CurrentPhase == EBossPhase::Phase1 && HealthPercent <= Phase2HealthThreshold)
	{
		StartPhaseTransition(EBossPhase::Phase2);
	}
	else if (CurrentPhase == EBossPhase::Phase2 && HealthPercent <= Phase3HealthThreshold)
	{
		StartPhaseTransition(EBossPhase::Phase3);
	}
	else if (CurrentPhase == EBossPhase::Phase3 && HealthPercent <= EnragedHealthThreshold)
	{
		EnterEnragedState();
	}
}

void AKaveriBoss::TransitionToNextPhase()
{
	switch (CurrentPhase)
	{
	case EBossPhase::Phase1:
		StartPhaseTransition(EBossPhase::Phase2);
		break;
	case EBossPhase::Phase2:
		StartPhaseTransition(EBossPhase::Phase3);
		break;
	case EBossPhase::Phase3:
		EnterEnragedState();
		break;
	default:
		break;
	}
}

void AKaveriBoss::StartPhaseTransition(EBossPhase NextPhase)
{
	if (bIsTransitioning)
		return;

	CancelWindup();
	StopRush();
	VolleysLeft = 0;
	bIsTransitioning = true;
	bIsStunned = true;
	CurrentPhase = NextPhase;
	TransitionTimer = 0.0f;

	SpawnPhaseTransitionEffects();

	// Could trigger phase transition animation/sound here
}

void AKaveriBoss::UpdatePhaseTransition(float DeltaSeconds)
{
	TransitionTimer += DeltaSeconds;

	if (TransitionTimer >= PhaseTransitionTime)
	{
		CompletePhaseTransition();
	}
}

void AKaveriBoss::CompletePhaseTransition()
{
	bIsTransitioning = false;
	bIsStunned = false;
	SetState(TargetPlayer ? EEnemyState::Chase : EEnemyState::Idle);

	// Update attack patterns based on new phase
	CurrentAttackIndex = 0;
	AttackTimer = NextAttackDelay; // the new phase opens with an attack

	// Could trigger phase-specific effects here
}

void AKaveriBoss::SpawnPhaseTransitionEffects()
{
	AAudioManager::Play(this, TEXT("BossRoar"));
	if (PhaseTransitionEffect)
	{
		PhaseTransitionEffect->ActivateSystem();
	}

	// Could spawn screen shake, sound, visual effects here
}

const TArray<FBossAttackPattern>& AKaveriBoss::GetPhaseAttacks() const
{
	switch (CurrentPhase)
	{
	case EBossPhase::Phase2:
		return Phase2Attacks;
	case EBossPhase::Phase3:
		return Phase3Attacks;
	case EBossPhase::Enraged:
		return EnragedAttacks;
	default:
		return Phase1Attacks;
	}
}

void AKaveriBoss::SelectNextAttack()
{
	const TArray<FBossAttackPattern>& Attacks = GetPhaseAttacks();
	const float Distance = GetDistanceToTarget();

	// Take the next attack in the list that can reach her from here
	for (int32 Step = 0; Step < Attacks.Num(); ++Step)
	{
		const int32 Index = (CurrentAttackIndex + Step) % Attacks.Num();
		const FBossAttackPattern& Attack = Attacks[Index];
		const bool bTeleports = Attack.AttackName.Contains(TEXT("TeleportStrike"));

		if (!bTeleports && Distance > Attack.Range)
			continue;

		// Out there it could land in a pit
		if (bTeleports && FMath::Abs(TargetPlayer->GetActorLocation().X - ArenaCenter.X) > ArenaBoundary->GetScaledSphereRadius())
			continue;

		// One round of shots at a time. It can still strike while they fly
		if (VolleysLeft > 0 && IsShotAttack(Attack.AttackName))
			continue;

		if (Attack.AttackName.Contains(TEXT("Summon")) && !HasRoomForHelpers())
			continue;

		// At the end of its arena there is nowhere to run to
		if ((Attack.AttackName.Contains(TEXT("Charge")) || Attack.AttackName.Contains(TEXT("Leap")))
			&& FMath::Abs(GetActorLocation().X - ArenaCenter.X) > TeleportRange - 50.0f
			&& (GetActorLocation().X - ArenaCenter.X) * (TargetPlayer->GetActorLocation().X - GetActorLocation().X) > 0.0f)
			continue;

		CurrentAttackIndex = (Index + 1) % Attacks.Num();
		AttackTimer = 0.0f;
		NextAttackDelay = FMath::Clamp(Attack.Cooldown, MinTimeBetweenAttacks, MaxTimeBetweenAttacks);

		if (bTeleports)
		{
			TeleportBesideTarget(FMath::Min(Attack.Range * 0.5f, 150.0f));
		}

		PendingAttack = Attack;
		bWindingUp = true;
		WindupTimer = AttackWindupTime;
		PlayAnim(GetAttackAnim(Attack.AttackName));
		Sprite->SetPlayRate(0.6f / FMath::Max(AttackWindupTime, 0.1f)); // the blow is drawn 0.6 seconds in
		return;
	}
}

void AKaveriBoss::CancelWindup()
{
	if (bWindingUp)
	{
		bWindingUp = false;
		SetBodyColor(FLinearColor::White);
	}
}

void AKaveriBoss::HitTarget(const FBossAttackPattern& Attack, bool bGroundOnly)
{
	if (!TargetPlayer || GetDistanceToTarget() > Attack.Range)
		return;

	// Jumping clears attacks that run along the ground
	if (bGroundOnly && TargetPlayer->GetCharacterMovement()->IsFalling())
		return;

	TargetPlayer->TakeKaveriDamage(FMath::FloorToInt(Attack.Damage));
}

void AKaveriBoss::ExecuteAttack(const FBossAttackPattern& Attack)
{
	PerformAttack(Attack);
}

void AKaveriBoss::PerformAttack(const FBossAttackPattern& Attack)
{
	if (Attack.AttackName.Contains(TEXT("Melee")) || Attack.AttackName.Contains(TEXT("TeleportStrike")))
	{
		AAudioManager::PlayAt(this, TEXT("EnemySwing"), GetActorLocation());
		HitTarget(Attack, false);
	}
	else if (Attack.AttackName.Contains(TEXT("GroundSlam")))
	{
		AAudioManager::PlayAt(this, TEXT("BossSlam"), GetActorLocation());
		HitTarget(Attack, true);
	}
	else if (Attack.AttackName.Contains(TEXT("Charge")) || Attack.AttackName.Contains(TEXT("Leap")))
	{
		StartRush(Attack);
	}
	else if (Attack.AttackName.Contains(TEXT("Summon")))
	{
		SummonHelpers(Attack);
	}
	else if (IsShotAttack(Attack.AttackName))
	{
		SpawnProjectiles(Attack);
		VolleyAttack = Attack;
		VolleysLeft = Attack.Volleys - 1;
		VolleyTimer = Attack.VolleyDelay;
	}
}

bool AKaveriBoss::IsShotAttack(const FString& AttackName)
{
	for (const TCHAR* Kind : { TEXT("Shockwave"), TEXT("MeteorRain"), TEXT("Wheel"), TEXT("GroundWave"), TEXT("Lanes"), TEXT("Eruption"), TEXT("Sweep") })
	{
		if (AttackName.Contains(Kind))
			return true;
	}
	return false;
}

void AKaveriBoss::UpdateVolleys(float DeltaSeconds)
{
	if (VolleysLeft <= 0)
		return;

	VolleyTimer -= DeltaSeconds;
	if (VolleyTimer <= 0.0f)
	{
		SpawnProjectiles(VolleyAttack, VolleyAttack.Volleys - VolleysLeft);
		--VolleysLeft;
		VolleyTimer += VolleyAttack.VolleyDelay;
	}
}

void AKaveriBoss::SpawnProjectiles(const FBossAttackPattern& Attack, int32 Volley)
{
	if (!GetWorld() || !TargetPlayer)
		return;

	const FVector TargetLocation = TargetPlayer->GetActorLocation();
	const FVector Center = GetActorLocation() + Attack.ProjectileOffset;
	const float FloorZ = GetActorLocation().Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	const float Side = TargetLocation.X < Center.X ? -1.0f : 1.0f;
	const FVector Aim = (TargetLocation - Center).GetSafeNormal();

	if (Attack.AttackName.Contains(TEXT("Eruption")))
	{
		Erupt(Attack, Volley);
		return;
	}

	if (Attack.AttackName.Contains(TEXT("GroundWave")))
	{
		// Runs along the floor to both sides. Jump over it
		for (const float Way : { -1.0f, 1.0f })
		{
			SpawnShot(Attack, FVector(Center.X, Center.Y, FloorZ + 45.0f), FVector(Way, 0.0f, 0.0f), Volley);
		}
		return;
	}

	if (Attack.AttackName.Contains(TEXT("Sweep")))
	{
		// Low, one after the other, on her side only
		SpawnShot(Attack, FVector(Center.X, Center.Y, FloorZ + 40.0f), FVector(Side, 0.0f, 0.0f), 0);
		return;
	}

	if (Attack.AttackName.Contains(TEXT("Lanes")))
	{
		// Flat rows in turn: a low one to jump over, then high ones that only hit her if she jumps
		const bool bLow = Volley % 2 == 0;
		for (int32 i = 0; i < (bLow ? 1 : Attack.ProjectileCount); ++i)
		{
			const float Height = bLow ? 40.0f : 250.0f + i * 80.0f;
			SpawnShot(Attack, FVector(Center.X, Center.Y, FloorZ + Height), FVector(Side, 0.0f, 0.0f), Volley + i);
		}
		return;
	}

	for (int32 i = 0; i < Attack.ProjectileCount; ++i)
	{
		const float FromMiddle = i - (Attack.ProjectileCount - 1) / 2.0f;
		if (Attack.AttackName.Contains(TEXT("MeteorRain")))
		{
			// Falls around where she is heading, at uneven heights so there are gaps to run through
			const float Ahead = TargetPlayer->GetVelocity().X * 0.4f;
			const FVector Above(Ahead + FromMiddle * 150.0f, 0.0f, 400.0f + Attack.ProjectileOffset.Z + FMath::FRandRange(0.0f, 300.0f));
			SpawnShot(Attack, TargetLocation + Above, FVector(0.0f, 0.0f, -1.0f), i);
		}
		else if (Attack.AttackName.Contains(TEXT("Wheel")))
		{
			// Evenly in all directions, like the spokes of a wheel, the first one straight at her. Turning each round makes the spokes curl
			const float Angle = 360.0f * i / Attack.ProjectileCount + Attack.VolleyTurn * Volley;
			SpawnShot(Attack, Center, Aim.RotateAngleAxis(Angle, FVector(0.0f, 1.0f, 0.0f)), i);
		}
		else
		{
			// Fans out up and down, because the game is played side-on
			SpawnShot(Attack, Center, Aim.RotateAngleAxis(FromMiddle * Attack.ProjectileSpread, FVector(0.0f, 1.0f, 0.0f)), i);
		}
	}
}

void AKaveriBoss::SpawnShot(const FBossAttackPattern& Attack, const FVector& Location, const FVector& Direction, int32 ColorIndex)
{
	const bool bUseDefault = !Attack.ProjectileClass;
	const TSubclassOf<AActor> ShotClass = bUseDefault ? TSubclassOf<AActor>(ABullet::StaticClass()) : Attack.ProjectileClass;

	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = this;
	SpawnParams.Instigator = GetInstigator();
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

	AActor* Projectile = GetWorld()->SpawnActor<AActor>(ShotClass, Location, Direction.Rotation(), SpawnParams);

	if (ABullet* Bullet = Cast<ABullet>(Projectile))
	{
		const FLinearColor Color = ShotColors.Num() > 0 ? ShotColors[ColorIndex % ShotColors.Num()] : FLinearColor::Red;
		Bullet->Initialize(Direction, Attack.ProjectileSpeed, Attack.Damage, false, Color, TEXT("Enemy"));

		if (bUseDefault)
		{
			const bool bRolls = Attack.AttackName.Contains(TEXT("GroundWave"));
			const bool bErupts = Attack.AttackName.Contains(TEXT("Eruption"));
			const EEnemyShot Kind = bErupts ? EruptionKind : bRolls || ShotKinds.Num() == 0 ? WaveKind : ShotKinds[ColorIndex % ShotKinds.Num()];
			constexpr float Lifetime = 3.0f;
			const bool bHasPicture = FEnemyShot::Dress(Bullet, Kind);
			AAudioManager::PlayAt(this, FEnemyShot::GetSound(Kind), GetActorLocation());
			if (!bRolls && !bErupts)
			{
				// The attack sets the path, so the shot must not fall or weave off it
				Bullet->SetMotion(EBulletMotion::Straight, Lifetime, Bullet->CollisionComponent->GetUnscaledSphereRadius());
			}
			if (!bHasPicture)
			{
				Bullet->AddOrb(DefaultProjectileMesh, 0.3f);
			}
		}
	}
	else if (Projectile)
	{
		if (UPrimitiveComponent* RootComp = Cast<UPrimitiveComponent>(Projectile->GetRootComponent()))
		{
			RootComp->SetPhysicsLinearVelocity(Direction * Attack.ProjectileSpeed);
		}
	}
}

void AKaveriBoss::Erupt(const FBossAttackPattern& Attack, int32 Volley)
{
	// Rounds come in pairs: one shows where the floor will break, the next breaks it
	if (Volley % 2 == 1)
	{
		for (const FVector& Place : MarkedPlaces)
		{
			SpawnShot(Attack, Place + FVector(0.0f, 0.0f, 15.0f), FVector(0.0f, 0.0f, 1.0f), Volley);
		}
		return;
	}

	MarkedPlaces.Reset();
	const FVector Hers = TargetPlayer->GetActorLocation();
	const float Ahead = TargetPlayer->GetVelocity().X * 0.35f;
	const FCollisionQueryParams Params(SCENE_QUERY_STAT(BossEruption), false, this);
	for (int32 i = 0; i < Attack.ProjectileCount; ++i)
	{
		constexpr float Gap = 200.0f; // she fits between two of them
		const FVector Above(Hers.X + Ahead + (i - (Attack.ProjectileCount - 1) / 2.0f) * Gap, Hers.Y, Hers.Z);
		FHitResult Floor;
		if (GetWorld()->LineTraceSingleByChannel(Floor, Above, Above - FVector(0.0f, 0.0f, 900.0f), ECC_Visibility, Params)
			&& !Floor.bStartPenetrating && !Cast<ASpikePit>(Floor.GetActor()))
		{
			MarkedPlaces.Add(Floor.ImpactPoint);
			FEnemyShot::PlayEffect(GetWorld(), TEXT("Warn"), Floor.ImpactPoint + FVector(0.0f, 0.0f, 12.0f));
			AAudioManager::PlayAt(this, TEXT("TrapWarn"), Floor.ImpactPoint);
		}
	}
}

void AKaveriBoss::StartRush(const FBossAttackPattern& Attack)
{
	if (!TargetPlayer)
		return;

	const float Here = GetActorLocation().X;
	const float Hers = TargetPlayer->GetActorLocation().X;
	RushAttack = Attack;
	RushWay = Hers < Here ? -1.0f : 1.0f;

	// Not past the ends of the arena, where there are pits. She isn't pushed along, only hurt
	const bool bLeaps = Attack.AttackName.Contains(TEXT("Leap"));
	RushTo = FMath::Clamp(bLeaps ? Hers : Hers + RushWay * 380.0f, ArenaCenter.X - TeleportRange, ArenaCenter.X + TeleportRange);
	if ((RushTo - Here) * RushWay <= 0.0f && !bLeaps)
		return;

	AAudioManager::PlayAt(this, TEXT("EnemySwing"), GetActorLocation());
	bLetsHerThrough = true;
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	if (bLeaps)
	{
		constexpr float Time = 0.85f;
		RushTime = RushTimeLeft = Time + 1.0f; // it ends when it lands
		LaunchCharacter(FVector((RushTo - Here) / Time, 0.0f, -0.5f * GetCharacterMovement()->GetGravityZ() * Time), true, true);
	}
	else
	{
		const float Speed = FMath::Max(Attack.ProjectileSpeed, 100.0f);
		RushTime = RushTimeLeft = FMath::Abs(RushTo - Here) / Speed + 0.5f;
		GetCharacterMovement()->MaxWalkSpeed = Speed;
	}
}

void AKaveriBoss::UpdateRush(float DeltaSeconds)
{
	RushTimeLeft -= DeltaSeconds;
	const float Elapsed = RushTime - RushTimeLeft;
	if (RushAttack.AttackName.Contains(TEXT("Leap")))
	{
		if (Elapsed > 0.2f && GetCharacterMovement()->IsMovingOnGround())
		{
			// The floor shakes where it lands
			AAudioManager::PlayAt(this, TEXT("BossSlam"), GetActorLocation());
			HitTarget(RushAttack, true);
			FBossAttackPattern Wave = RushAttack;
			Wave.AttackName = TEXT("GroundWave");
			SpawnProjectiles(Wave);
			StopRush();
		}
		return;
	}

	const bool bBlocked = Elapsed > 0.3f && FMath::Abs(GetVelocity().X) < 40.0f;
	if (bBlocked || RushTimeLeft <= 0.0f || (RushTo - GetActorLocation().X) * RushWay <= 0.0f)
	{
		StopRush();
		return;
	}
	AddMovementInput(FVector(RushWay, 0.0f, 0.0f), 1.0f);
}

void AKaveriBoss::StopRush()
{
	if (IsRushing())
	{
		RushTimeLeft = 0.0f;
		GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	}
}

bool AKaveriBoss::HasRoomForHelpers() const
{
	int32 Alive = 0;
	for (const TWeakObjectPtr<AEnemyAI>& Helper : Helpers)
	{
		Alive += Helper.IsValid() && !Helper->bIsDead;
	}
	return Alive < 2;
}

void AKaveriBoss::SummonHelpers(const FBossAttackPattern& Attack)
{
	// As much tougher as this boss was made
	const AKaveriBoss* Untouched = GetClass()->GetDefaultObject<AKaveriBoss>();
	const float HealthFactor = Untouched->MaxHealth > 0 ? (float)MaxHealth / Untouched->MaxHealth : 1.0f;
	const float FloorZ = GetActorLocation().Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	for (int32 i = 0; i < Attack.ProjectileCount && HasRoomForHelpers(); ++i)
	{
		const float Side = i % 2 == 0 ? 1.0f : -1.0f;
		const float X = FMath::Clamp(GetActorLocation().X + Side * 280.0f, ArenaCenter.X - TeleportRange, ArenaCenter.X + TeleportRange);
		if (AEnemyAI* Helper = AEnemyAI::Summon(GetWorld(), SummonType, FVector(X, GetActorLocation().Y, FloorZ + 100.0f), HealthFactor))
		{
			Helper->RaindropValue = 0; // no harvest from a long fight
			Helper->ItemDropChance = 0.0f;
			Helpers.Add(Helper);
			FEnemyShot::PlayEffect(GetWorld(), TEXT("BigBurst"), Helper->GetActorLocation());
			AAudioManager::PlayAt(this, TEXT("ShotMagic"), GetActorLocation());
		}
	}
}

void AKaveriBoss::TeleportToRandomPosition()
{
	// TeleportTo keeps the boss where it is if the new spot is inside something solid
	if (TeleportPositions.Num() == 0)
	{
		// Reappear within reach of her, on either side, without leaving the arena
		FVector NewLocation = ArenaCenter;
		if (TargetPlayer)
		{
			const float Side = FMath::FRand() < 0.5f ? -1.0f : 1.0f;
			NewLocation.X = TargetPlayer->GetActorLocation().X + Side * FMath::FRandRange(200.0f, 600.0f);
		}
		NewLocation.X = FMath::Clamp(NewLocation.X, ArenaCenter.X - TeleportRange, ArenaCenter.X + TeleportRange);
		TeleportTo(NewLocation, GetActorRotation());
	}
	else
	{
		TeleportTo(TeleportPositions[FMath::RandRange(0, TeleportPositions.Num() - 1)], GetActorRotation());
	}

	TeleportTimer = 0.0f;
}

void AKaveriBoss::TeleportBesideTarget(float Distance)
{
	// At its own height, because it is taller than she is and she may be in the air
	const FVector TargetLocation(TargetPlayer->GetActorLocation().X, GetActorLocation().Y, GetActorLocation().Z);
	const float Side = GetActorLocation().X < TargetLocation.X ? 1.0f : -1.0f;

	// Lands behind her, or in front of her if there is no room
	if (!TeleportTo(TargetLocation + FVector(Side * Distance, 0.0f, 0.0f), GetActorRotation()))
	{
		TeleportTo(TargetLocation - FVector(Side * Distance, 0.0f, 0.0f), GetActorRotation());
	}
}

void AKaveriBoss::EnterEnragedState()
{
	if (CurrentPhase == EBossPhase::Enraged)
		return;

	CancelWindup();
	StopRush();
	VolleysLeft = 0;
	CurrentPhase = EBossPhase::Enraged;
	bIsTransitioning = true;
	bIsStunned = true;
	TransitionTimer = 0.0f;

	// Increase stats
	MoveSpeed *= 1.3f;
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	AttackDamage = FMath::FloorToInt(AttackDamage * 1.5f);

	SpawnPhaseTransitionEffects();
}

void AKaveriBoss::OnPlayerEnteredArena(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(OtherActor))
	{
		TargetPlayer = Player;
		SetState(EEnemyState::Chase);
	}
}

void AKaveriBoss::ApplyHit(int32 Damage, FVector KnockbackDirection, float KnockbackForce)
{
	if (bIsTransitioning && bInvulnerableDuringTransition)
		return;

	Super::ApplyHit(Damage, KnockbackDirection, KnockbackForce);
}

void AKaveriBoss::Die()
{
	CancelWindup();
	StopRush();
	VolleysLeft = 0;
	CurrentPhase = EBossPhase::Defeated;
	Super::Die();
	PlayAnim(EBossAnim::Defeat);

	// Nothing it threw can hurt her any more
	for (TActorIterator<ABullet> It(GetWorld()); It; ++It)
	{
		if (It->GetOwner() == this)
		{
			It->Break();
		}
	}

	// Its helpers go with it
	for (const TWeakObjectPtr<AEnemyAI>& Helper : Helpers)
	{
		if (Helper.IsValid() && !Helper->bIsDead)
		{
			Helper->TakeDamage(Helper->CurrentHp, FDamageEvent(), nullptr, nullptr);
		}
	}

	// Boss death logic
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(UGameplayStatics::GetGameMode(GetWorld())))
	{
		GM->SetBossAlive(false);
		GM->UnlockNextLevel();
		GM->SetGameState(EGameState::LevelEnd);
	}

	// Could spawn boss death effects, loot, etc.
}
