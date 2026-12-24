#include "WeaponSystem.h"
#include "Bullet.h"
#include "EnemyBase.h"
#include "KaveriEnemy.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "Components/CapsuleComponent.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/DamageEvents.h"
#include "Engine/OverlapResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

UWeaponSystem::UWeaponSystem()
{
	PrimaryComponentTick.bCanEverTick = true;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	DefaultBulletMesh = SphereMesh.Object;
}

void UWeaponSystem::BeginPlay()
{
	Super::BeginPlay();

	PlayerCharacter = Cast<AKaveriCharacter>(GetOwner());

	// Default weapon loadout
	if (Weapons.Num() == 0)
	{
		Weapons.SetNum(5);

		Weapons[0] = FWeaponData{
			TEXT("Veena Blade"), EWeaponType::VeenaBlade, nullptr,
			1.0f, 0.15f, 1200.0f, 1, 0.0f, true, true, 120.0f, FLinearColor(1.0f, 0.9f, 0.5f)
		};
		Weapons[1] = FWeaponData{
			TEXT("Thunder Bow"), EWeaponType::ThunderBow, nullptr,
			2.0f, 0.35f, 1600.0f, 1, 0.0f, false, false, 0.0f, FLinearColor(0.6f, 0.8f, 1.0f)
		};
		Weapons[1].bPierces = true;
		Weapons[2] = FWeaponData{
			TEXT("Monsoon Gourd"), EWeaponType::MonsoonGourd, nullptr,
			1.0f, 0.12f, 800.0f, 3, 20.0f, false, false, 0.0f, FLinearColor(0.2f, 0.8f, 0.7f)
		};
		Weapons[3] = FWeaponData{
			TEXT("Temple Bell"), EWeaponType::TempleBell, nullptr,
			3.0f, 0.5f, 600.0f, 1, 0.0f, true, true, 140.0f, FLinearColor(1.0f, 0.7f, 0.2f)
		};
		Weapons[4] = FWeaponData{
			TEXT("Lotus Shuriken"), EWeaponType::LotusShuriken, nullptr,
			1.5f, 0.08f, 1400.0f, 2, 10.0f, false, false, 0.0f, FLinearColor(0.7f, 0.1f, 0.7f)
		};
	}
}

void UWeaponSystem::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
}

void UWeaponSystem::TryShoot()
{
	if (!CanFire())
		return;

	const FWeaponData& Weapon = GetWeaponData(CurrentWeapon);
	float Rate = Weapon.FireRate * (PlayerCharacter ? PlayerCharacter->Stats->GetFireRateMultiplier() : 1.0f);
	float CurrentTime = GetWorld()->GetTimeSeconds();
	NextFireTime = CurrentTime + Rate;

	int32 Count = Weapon.ProjectileCount + (PlayerCharacter ? PlayerCharacter->Stats->ExtraProjectiles : 0);
	if (PlayerCharacter && PlayerCharacter->Stats->bSpreadShotActive)
		Count += SpreadShotBonus;

	// Right stick if she is aiming, otherwise the way she faces
	FVector2D AimDir(0.0f, 0.0f);
	if (PlayerCharacter && PlayerCharacter->GetController())
	{
		AimDir = PlayerCharacter->GetAimDirection();
		if (AimDir.IsZero())
			AimDir = FVector2D(PlayerCharacter->bFacingRight ? 1.0f : -1.0f, 0.0f);
	}

	if (Weapon.bIsMelee)
	{
		PerformMeleeAttack(Weapon, AimDir);
	}
	else
	{
		const float SpreadAngle = Weapon.SpreadAngle > 0.0f ? Weapon.SpreadAngle : DefaultSpreadAngle;
		for (int32 i = 0; i < Count; ++i)
		{
			float AngleOffset = 0.0f;
			if (Count > 1)
				AngleOffset = (i - (Count - 1) / 2.0f) * SpreadAngle;
			FireBullet(Weapon, AngleOffset, AimDir);
		}
	}
}

FWeaponData UWeaponSystem::GetWeaponData(EWeaponType Type) const
{
	int32 Index = (int32)Type;
	if (Index >= 0 && Index < Weapons.Num())
		return Weapons[Index];
	return Weapons[0];
}

FString UWeaponSystem::GetCurrentWeaponName() const
{
	return GetWeaponData(CurrentWeapon).WeaponName;
}

bool UWeaponSystem::CanFire() const
{
	return GetWorld()->GetTimeSeconds() >= NextFireTime;
}

void UWeaponSystem::SwitchWeapon(int32 Direction)
{
	float CurrentTime = GetWorld()->GetTimeSeconds();
	if (CurrentTime < NextWeaponSwitchTime)
		return;

	int32 CurrentIdx = (int32)CurrentWeapon;
	int32 NextIdx = CurrentIdx + Direction;
	if (NextIdx < 0) NextIdx = Weapons.Num() - 1;
	if (NextIdx >= Weapons.Num()) NextIdx = 0;

	EWeaponType NextType = (EWeaponType)NextIdx;
	if (CanUnlockWeapon(NextType))
	{
		CurrentWeapon = NextType;
		NextWeaponSwitchTime = CurrentTime + 0.25f;

		if (PlayerCharacter)
		{
			// Rumble would be handled via Blueprint or GameplayStatics
		}
	}
}

void UWeaponSystem::SelectWeapon(int32 Index)
{
	if (!Weapons.IsValidIndex(Index))
		return;

	const EWeaponType Type = (EWeaponType)Index;
	if (CanUnlockWeapon(Type))
	{
		CurrentWeapon = Type;
	}
}

bool UWeaponSystem::CanUnlockWeapon(EWeaponType Type) const
{
	int32 Index = (int32)Type;
	if (Index < 0 || Index >= Weapons.Num())
		return false;

	// Check save system for unlock flag
	if (Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		// Veena blade is unlocked by default
		if (Type == EWeaponType::VeenaBlade)
			return true;
		// Other weapons checked via save game
		return true; // Save system check would go here
	}
	return true;
}

void UWeaponSystem::FireBullet(const FWeaponData& Weapon, float AngleOffset, const FVector2D& OverrideAimDir)
{
	if (!GetWorld())
		return;

	FVector Dir;
	if (OverrideAimDir.SizeSquared() > 0.01f)
	{
		Dir = FVector(OverrideAimDir.X, 0.0f, OverrideAimDir.Y).GetSafeNormal(); // the level runs along X, with Z up
	}
	else
	{
		Dir = PlayerCharacter->bFacingRight ? FVector(1.0f, 0.0f, 0.0f) : FVector(-1.0f, 0.0f, 0.0f);
	}

	if (AngleOffset != 0.0f)
	{
		// Fans out up and down, because the game is played side-on
		Dir = Dir.RotateAngleAxis(AngleOffset, FVector(0.0f, 1.0f, 0.0f));
	}

	FVector SpawnLoc = FirePoint ? FirePoint->GetActorLocation() : GetOwner()->GetActorLocation();
	if (!PlayerCharacter->bFacingRight && OverrideAimDir.SizeSquared() <= 0.01f)
		SpawnLoc.X -= 20.0f;

	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = GetOwner();
	SpawnParams.Instigator = GetOwner()->GetInstigator();

	const bool bUseDefault = !Weapon.BulletClass;
	const TSubclassOf<ABullet> ShotClass = bUseDefault ? TSubclassOf<ABullet>(ABullet::StaticClass()) : Weapon.BulletClass;
	ABullet* Bullet = GetWorld()->SpawnActor<ABullet>(ShotClass, SpawnLoc, Dir.Rotation(), SpawnParams);
	if (Bullet)
	{
		float BulletDmg = Weapon.Damage + (PlayerCharacter ? PlayerCharacter->Stats->ExtraDamage : 0.0f);
		Bullet->Initialize(Dir, Weapon.BulletSpeed, BulletDmg, Weapon.bPierces, Weapon.BulletColor, TEXT("Player"));

		if (bUseDefault && DefaultBulletMesh)
		{
			UStaticMeshComponent* Orb = NewObject<UStaticMeshComponent>(Bullet);
			Orb->SetStaticMesh(DefaultBulletMesh);
			Orb->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Orb->SetupAttachment(Bullet->CollisionComponent);
			Orb->SetRelativeScale3D(FVector(0.15f, 0.15f, 0.15f));
			Orb->RegisterComponent();
		}
	}
}

void UWeaponSystem::PerformMeleeAttack(const FWeaponData& Weapon, const FVector2D& OverrideAimDir)
{
	FVector Dir;
	if (OverrideAimDir.SizeSquared() > 0.01f)
	{
		Dir = FVector(OverrideAimDir.X, 0.0f, OverrideAimDir.Y).GetSafeNormal(); // the level runs along X, with Z up
	}
	else
	{
		Dir = PlayerCharacter->bFacingRight ? FVector(1.0f, 0.0f, 0.0f) : FVector(-1.0f, 0.0f, 0.0f);
	}

	FVector Center = GetOwner()->GetActorLocation() + Dir * (Weapon.MeleeRange * 0.5f);
	TArray<AActor*> OverlappingActors;
	GetOwner()->GetOverlappingActors(OverlappingActors, nullptr);

	// Sphere overlap for melee
	TArray<FOverlapResult> Overlaps;
	FCollisionShape Sphere = FCollisionShape::MakeSphere(Weapon.MeleeRange * 0.6f);
	GetWorld()->OverlapMultiByChannel(Overlaps, Center, FQuat::Identity, ECollisionChannel::ECC_Pawn, Sphere);

	for (const FOverlapResult& Overlap : Overlaps)
	{
		if (AActor* Other = Overlap.GetActor())
		{
			if (Other != GetOwner())
			{
				// Damage enemy
				if (AEnemyBase* Enemy = Cast<AEnemyBase>(Other))
				{
					float Dmg = Weapon.Damage + (PlayerCharacter ? PlayerCharacter->Stats->ExtraDamage : 0.0f);
					Enemy->TakeDamage(FMath::FloorToInt(Dmg), FDamageEvent(), nullptr, GetOwner());
					Enemy->ApplyKnockback(Dir * 600.0f);
				}
				else if (AKaveriEnemy* KaveriEnemy = Cast<AKaveriEnemy>(Other))
				{
					// Only the body counts: a boss also carries a large arena trigger
					if (Overlap.GetComponent() == KaveriEnemy->GetCapsuleComponent())
					{
						float Dmg = Weapon.Damage + (PlayerCharacter ? PlayerCharacter->Stats->ExtraDamage : 0.0f);
						KaveriEnemy->TakeDamage(FMath::FloorToInt(Dmg), FDamageEvent(), nullptr, GetOwner());
					}
				}
			}
		}
	}
}
