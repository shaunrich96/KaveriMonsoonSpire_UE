#include "WeaponSystem.h"
#include "Bullet.h"
#include "BossBase.h"
#include "EnemyBase.h"
#include "KaveriEnemy.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "KaveriBoss.h"
#include "KaveriHUD.h"
#include "LevelTiles.h"
#include "WeaponEffect.h"
#include "WeaponMoves.h"
#include "AudioManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/SphereComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/DamageEvents.h"
#include "Engine/OverlapResult.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "PaperFlipbook.h"
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"

UWeaponSystem::UWeaponSystem()
{
	PrimaryComponentTick.bCanEverTick = true;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	DefaultBulletMesh = SphereMesh.Object;

	auto AddArt = [this](const FString& Name)
	{
		Art.Add(FName(Name), TSoftObjectPtr<UPaperFlipbook>(FSoftObjectPath(FString::Printf(TEXT("/Game/Weapons/Flipbooks/FB_Arsenal_%s.FB_Arsenal_%s"), *Name, *Name))));
	};
	for (const TCHAR* Name : {
		TEXT("BladeA"), TEXT("BladeB"), TEXT("BladeC"), TEXT("BladeAir"), TEXT("BladeHeld"), TEXT("BowAir"), TEXT("BowHeld"),
		TEXT("RunLegs"), TEXT("BowRun"), TEXT("GourdRun"), TEXT("LotusRunA"), TEXT("LotusRunB"),
		TEXT("GourdA"), TEXT("GourdAir"), TEXT("GourdHeld"), TEXT("BellA"), TEXT("BellAir"), TEXT("BellHeld"),
		TEXT("LotusA"), TEXT("LotusB"), TEXT("LotusAir"), TEXT("LotusHeld"),
		TEXT("Arrow"), TEXT("Vajra"), TEXT("Wave"), TEXT("Drop"), TEXT("Petal"), TEXT("Splash"), TEXT("Toll"), TEXT("Quake") })
	{
		AddArt(Name);
	}
	for (EWeaponType Type : TEnumRange<EWeaponType>())
	{
		AddArt(TEXT("Hit") + GetArtName(Type));
		AddArt(TEXT("Charge") + GetArtName(Type));
		AddArt(TEXT("Summon") + GetArtName(Type));
	}
}

void UWeaponSystem::BeginPlay()
{
	Super::BeginPlay();

	PlayerCharacter = Cast<AKaveriCharacter>(GetOwner());

	for (const TPair<FName, TSoftObjectPtr<UPaperFlipbook>>& Pair : Art)
	{
		if (UPaperFlipbook* Flipbook = Pair.Value.LoadSynchronous())
		{
			LoadedArt.Add(Pair.Key, Flipbook);
		}
	}
	if (LoadedArt.Num() < Art.Num())
	{
		UE_LOG(LogTemp, Warning, TEXT("%d of %d weapon flipbooks are missing. Run Art/import_to_unreal.py in the editor."), Art.Num() - LoadedArt.Num(), Art.Num());
	}

	// Default weapon loadout
	if (Weapons.Num() == 0)
	{
		Weapons.SetNum(5);

		Weapons[0] = FWeaponData{
			TEXT("Veena Blade"), EWeaponType::VeenaBlade, nullptr,
			1.0f, 0.15f, 1200.0f, 1, 0.0f, true, true, 140.0f, FLinearColor(1.0f, 0.9f, 0.5f)
		};
		Weapons[1] = FWeaponData{
			TEXT("Thunder Bow"), EWeaponType::ThunderBow, nullptr,
			2.0f, 0.35f, 1600.0f, 3, 6.0f, false, false, 0.0f, FLinearColor(0.6f, 0.8f, 1.0f)
		};
		Weapons[1].bPierces = true;
		Weapons[2] = FWeaponData{
			TEXT("Monsoon Gourd"), EWeaponType::MonsoonGourd, nullptr,
			1.0f, 0.12f, 800.0f, 3, 20.0f, false, false, 0.0f, FLinearColor(0.2f, 0.8f, 0.7f)
		};
		Weapons[3] = FWeaponData{
			TEXT("Temple Bell"), EWeaponType::TempleBell, nullptr,
			3.0f, 0.5f, 600.0f, 1, 0.0f, true, true, 170.0f, FLinearColor(1.0f, 0.7f, 0.2f)
		};
		Weapons[4] = FWeaponData{
			TEXT("Lotus Shuriken"), EWeaponType::LotusShuriken, nullptr,
			1.5f, 0.08f, 1400.0f, 2, 10.0f, false, false, 0.0f, FLinearColor(0.7f, 0.1f, 0.7f)
		};
		Weapons[4].Range = 330.0f; // it takes a little further to turn round
	}
}

void UWeaponSystem::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
}

void UWeaponSystem::TryShoot()
{
	if (CanFire())
	{
		Strike(FWeaponMove::Pick(CurrentWeapon, 0, false, false), 0.0f);
	}
}

FVector2D UWeaponSystem::GetAim() const
{
	// Right stick if she is aiming, otherwise the way she faces
	const FVector2D Aim = PlayerCharacter ? PlayerCharacter->GetAimDirection() : FVector2D::ZeroVector;
	if (!Aim.IsZero())
		return Aim;
	return FVector2D(!PlayerCharacter || PlayerCharacter->bFacingRight ? 1.0f : -1.0f, 0.0f);
}

void UWeaponSystem::Strike(const FWeaponMove& Move, float Bonus)
{
	FWeaponData Weapon = GetWeaponData(CurrentWeapon);
	const bool bBlow = Weapon.bIsMelee;
	Weapon.Damage = Weapon.Damage * Move.DamageScale + Bonus;
	if (Move.Effect == EMoveEffect::LotusRing)
	{
		Weapon.FireRate = 0.3f; // two or three rings in one spin
	}

	NextFireTime = GetWorld()->GetTimeSeconds() + Weapon.FireRate * (PlayerCharacter ? PlayerCharacter->Stats->GetFireRateMultiplier() : 1.0f);
	AAudioManager::Play(this, GetSound(CurrentWeapon, Move));

	const FVector2D Aim = GetAim();
	const FVector Dir = FVector(Aim.X, 0.0f, Aim.Y).GetSafeNormal(); // the level runs along X, with Z up
	const float Way = Aim.X < 0.0f ? -1.0f : 1.0f;
	const FVector Here = GetOwner()->GetActorLocation();
	const int32 Damage = PlayerCharacter ? PlayerCharacter->Stats->GetWeaponDamage(Weapon.Damage, bBlow) : FMath::FloorToInt(Weapon.Damage);
	const FString ArtName = GetArtName(CurrentWeapon);

	switch (Move.Effect)
	{
	case EMoveEffect::Shots:
		FireShots(Weapon, Move);
		break;

	case EMoveEffect::Swing:
		HitAround(Here + Dir * (Weapon.MeleeRange * 0.5f), Weapon.MeleeRange * 0.6f, Damage, Dir + FVector(0.0f, 0.0f, 0.25f), Move.Knockback, 0.0f, TEXT("Hit") + ArtName);
		break;

	case EMoveEffect::Slam:
	case EMoveEffect::Plunge:
	{
		// The blow lands on the floor ahead of her and spreads from there, so it throws enemies away from that spot
		const FVector Spot = Here + FVector(Move.Muzzle.X * Way * 0.6f, 0.0f, 0.0f);
		HitAround(Spot, Weapon.MeleeRange, Damage, FVector::ZeroVector, Move.Knockback, 0.6f, TEXT("Hit") + ArtName);
		PlayEffect(TEXT("Quake"), Move.Muzzle, 0.6f, false);
		break;
	}

	case EMoveEffect::SoundWave:
	case EMoveEffect::Vajra:
	{
		const bool bWave = Move.Effect == EMoveEffect::SoundWave;
		Weapon.BulletSpeed = bWave ? 950.0f : 2300.0f;
		Weapon.Range = bWave ? 420.0f : 560.0f;
		Weapon.bPierces = true;
		if (ABullet* Bullet = FireBullet(Weapon, 0.0f, Aim, Move.Muzzle))
		{
			Bullet->Damage = Damage;
			Bullet->SetMotion(EBulletMotion::Straight, bWave ? 0.8f : 1.2f, bWave ? 60.0f : 24.0f);
			SetPicture(Bullet, bWave ? TEXT("Wave") : TEXT("Vajra"), 0.7f, bWave ? 0.0f : 34.0f);
		}
		break;
	}

	case EMoveEffect::Rain:
		Rain(Here + FVector(110.0f * Way, 0.0f, 420.0f), Way, Damage, 14);
		break;

	case EMoveEffect::Toll:
		Toll(Move.Muzzle, Damage, Move.Knockback, 3);
		break;

	case EMoveEffect::LotusWheel:
		OpenLotusWheel(Damage);
		break;

	case EMoveEffect::LotusRing:
		ThrowLotusRing(Weapon);
		break;
	}
}

void UWeaponSystem::FireShots(const FWeaponData& Weapon, const FWeaponMove& Move)
{
	// The bow always shoots three, with or without the Spread Shot skill
	const bool bSkillAdds = PlayerCharacter && Weapon.Type != EWeaponType::ThunderBow;
	int32 Count = Weapon.ProjectileCount + (bSkillAdds ? PlayerCharacter->Stats->ExtraProjectiles : 0);
	if (PlayerCharacter && PlayerCharacter->Stats->bSpreadShotActive)
		Count += SpreadShotBonus;

	const float SpreadAngle = Weapon.SpreadAngle > 0.0f ? Weapon.SpreadAngle : DefaultSpreadAngle;
	for (int32 i = 0; i < Count; ++i)
	{
		ABullet* Bullet = FireBullet(Weapon, (i - (Count - 1) / 2.0f) * SpreadAngle, GetAim(), Move.Muzzle);
		if (!Bullet)
			continue;

		// It flies low enough to hit a pot. Only its picture starts as high as the weapon is drawn
		const TCHAR* Picture = Weapon.Type == EWeaponType::ThunderBow ? TEXT("Arrow") : Weapon.Type == EWeaponType::MonsoonGourd ? TEXT("Drop") : TEXT("Petal");
		SetPicture(Bullet, Picture, Weapon.Type == EWeaponType::MonsoonGourd ? 0.9f : 0.7f, Move.Muzzle.Y);

		if (Weapon.Type == EWeaponType::MonsoonGourd)
		{
			Bullet->SetMotion(EBulletMotion::Arc, 1.5f, 14.0f);
			Bullet->HitEffect = FindArt(TEXT("Splash"));
		}
		else if (Weapon.Type == EWeaponType::LotusShuriken)
		{
			Bullet->SetMotion(EBulletMotion::Return, 2.0f, 16.0f);
		}
	}
}

void UWeaponSystem::Rain(FVector From, float Way, int32 Damage, int32 Drops)
{
	FWeaponData Drop = GetWeaponData(EWeaponType::MonsoonGourd);
	Drop.BulletSpeed = 900.0f;
	FActorSpawnParameters Params;
	Params.Owner = GetOwner();
	Params.Instigator = GetOwner()->GetInstigator();
	const FVector Down = FVector(0.12f * Way, 0.0f, -1.0f).GetSafeNormal();
	const FVector Place = From + FVector(FMath::FRandRange(0.0f, 330.0f) * Way, 0.0f, FMath::FRandRange(-30.0f, 30.0f));
	if (ABullet* Bullet = GetWorld()->SpawnActor<ABullet>(ABullet::StaticClass(), Place, Down.Rotation(), Params))
	{
		Bullet->Initialize(Down, Drop.BulletSpeed, Damage, false, Drop.BulletColor, TEXT("Player"));
		Bullet->SetMotion(EBulletMotion::Arc, 1.2f, 18.0f);
		Bullet->HitEffect = FindArt(TEXT("Splash"));
		SetPicture(Bullet, TEXT("Drop"), 1.3f, 0.0f);
	}

	if (Drops > 1)
	{
		FTimerHandle Next;
		GetWorld()->GetTimerManager().SetTimer(Next, FTimerDelegate::CreateUObject(this, &UWeaponSystem::Rain, From, Way, Damage, Drops - 1), 0.06f, false);
	}
}

void UWeaponSystem::Toll(FVector2D Muzzle, int32 Damage, float Knockback, int32 Strokes)
{
	if (PlayerCharacter && PlayerCharacter->IsDead())
		return;

	constexpr float Radius = 320.0f;
	const FVector Center = GetOwner()->GetActorLocation();
	PlayEffect(TEXT("Toll"), Muzzle, 1.1f, true);

	for (TActorIterator<ABullet> It(GetWorld()); It; ++It)
	{
		if (It->BulletOwner == TEXT("Enemy") && FVector::Dist(It->CollisionComponent->GetComponentLocation(), Center) < Radius)
		{
			AWeaponEffect::Play(GetWorld(), FindArt(TEXT("HitBell")), It->CollisionComponent->GetComponentLocation(), 0.4f);
			AAudioManager::Play(this, TEXT("ShotBlocked"));
			It->Destroy();
		}
	}

	// Every stroke wipes away shots, but only the first one hurts
	if (Damage > 0)
	{
		HitAround(Center, Radius, Damage, FVector::ZeroVector, Knockback, 1.2f, TEXT("HitBell"));
	}

	if (Strokes > 1)
	{
		FTimerHandle Next;
		GetWorld()->GetTimerManager().SetTimer(Next, FTimerDelegate::CreateUObject(this, &UWeaponSystem::Toll, Muzzle, 0, 0.0f, Strokes - 1), 4.0f / 30.0f, false);
	}
}

void UWeaponSystem::OpenLotusWheel(int32 Damage)
{
	const FWeaponData Weapon = GetWeaponData(EWeaponType::LotusShuriken);
	constexpr int32 Count = 6;
	for (int32 i = 0; i < Count; ++i)
	{
		if (ABullet* Bullet = FireBullet(Weapon, 0.0f, GetAim(), FVector2D::ZeroVector))
		{
			Bullet->Damage = Damage;
			Bullet->bPierces = true;
			Bullet->SetMotion(EBulletMotion::Orbit, 3.0f, 18.0f);
			SetPicture(Bullet, TEXT("Petal"), 0.7f, 0.0f);
			Bullet->SetOrbit(115.0f, 360.0f * i / Count);
		}
	}
}

void UWeaponSystem::ThrowLotusRing(const FWeaponData& Weapon)
{
	constexpr int32 Count = 8;
	for (int32 i = 0; i < Count; ++i)
	{
		if (ABullet* Bullet = FireBullet(Weapon, 360.0f * i / Count, FVector2D(1.0f, 0.0f), FVector2D::ZeroVector))
		{
			Bullet->CollisionComponent->AddWorldOffset(Bullet->Direction * 50.0f); // around her, not in one heap on top of her
			SetPicture(Bullet, TEXT("Petal"), 0.7f, 0.0f);
			Bullet->SetMotion(EBulletMotion::Return, 2.0f, 16.0f);
		}
	}
}

void UWeaponSystem::SetPicture(ABullet* Bullet, const TCHAR* Name, float Scale, float Lift) const
{
	if (Bullet->GetClass() != ABullet::StaticClass())
		return; // a Bullet Class of the weapon's own has its own picture

	if (UPaperFlipbook* Flipbook = FindArt(Name))
		Bullet->SetLook(Flipbook, Scale, Lift);
	else
		Bullet->AddOrb(DefaultBulletMesh, 0.25f);
}

UPaperFlipbook* UWeaponSystem::FindArt(const FString& Name) const
{
	UPaperFlipbook* const* Found = LoadedArt.Find(FName(Name));
	return Found ? *Found : nullptr;
}

FName UWeaponSystem::GetSound(EWeaponType Type, const FWeaponMove& Move)
{
	switch (Move.Effect)
	{
	case EMoveEffect::Swing:
		return *Move.Art ? FName(Move.Art) : FName(TEXT("BladeA")); // each stroke has its own
	case EMoveEffect::Shots:
		return Type == EWeaponType::ThunderBow ? TEXT("BowShot") : Type == EWeaponType::MonsoonGourd ? TEXT("GourdPour") : TEXT("LotusFling");
	case EMoveEffect::Slam:
	case EMoveEffect::Plunge:
		return TEXT("BellSlam");
	case EMoveEffect::LotusRing:
		return TEXT("LotusRing");
	default:
		return FName(GetArtName(Type) + TEXT("Held"));
	}
}

FString UWeaponSystem::GetArtName(EWeaponType Type)
{
	switch (Type)
	{
	case EWeaponType::ThunderBow: return TEXT("Bow");
	case EWeaponType::MonsoonGourd: return TEXT("Gourd");
	case EWeaponType::TempleBell: return TEXT("Bell");
	case EWeaponType::LotusShuriken: return TEXT("Lotus");
	default: return TEXT("Blade");
	}
}

void UWeaponSystem::PlayEffect(const FString& Name, const FVector2D& Offset, float Scale, bool bFollow) const
{
	const float Way = !PlayerCharacter || PlayerCharacter->bFacingRight ? 1.0f : -1.0f;
	const FVector Location = GetOwner()->GetActorLocation() + FVector(Offset.X * Way, 0.0f, Offset.Y);
	AWeaponEffect::Play(GetWorld(), FindArt(Name), Location, Scale, bFollow ? GetOwner() : nullptr);
}

bool UWeaponSystem::IsSwitchStrikeReady() const
{
	return GetWorld()->GetTimeSeconds() < SwitchStrikeEnds;
}

bool UWeaponSystem::UseSwitchStrike()
{
	if (!IsSwitchStrikeReady())
		return false;

	SwitchStrikeEnds = 0.0f;
	NextSwitchStrike = GetWorld()->GetTimeSeconds() + SwitchStrikeCooldown;
	return true;
}

void UWeaponSystem::ChangeWeapon(EWeaponType Type)
{
	if (Type == CurrentWeapon)
		return;

	CurrentWeapon = Type;
	const float Now = GetWorld()->GetTimeSeconds();
	NextFireTime = Now; // the new weapon doesn't wait for the old one
	if (Now >= NextSwitchStrike)
	{
		SwitchStrikeEnds = Now + SwitchStrikeWindow;
	}

	PlayEffect(TEXT("Summon") + GetArtName(Type), FVector2D(0.0f, 150.0f), 0.6f, true);
	AAudioManager::Play(this, FName(TEXT("Switch") + GetArtName(Type)));
	if (PlayerCharacter)
	{
		PlayerCharacter->OnWeaponChanged();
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

	if (Direction == 0)
		return;

	// Step past locked weapons, so one she hasn't bought doesn't block the ones after it
	const int32 Step = Direction > 0 ? 1 : -1;
	const int32 Count = Weapons.Num();
	for (int32 Offset = 1; Offset < Count; ++Offset)
	{
		const EWeaponType NextType = (EWeaponType)(((int32)CurrentWeapon + Step * Offset + Count) % Count);
		if (CanUnlockWeapon(NextType))
		{
			ChangeWeapon(NextType);
			NextWeaponSwitchTime = CurrentTime + 0.25f;
			return;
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
		ChangeWeapon(Type);
	}
	else if (const APlayerController* PC = PlayerCharacter ? Cast<APlayerController>(PlayerCharacter->GetController()) : nullptr)
	{
		AAudioManager::Play(this, TEXT("MenuRefuse"));
		if (AKaveriHUD* HUD = Cast<AKaveriHUD>(PC->GetHUD()))
			HUD->ShowMessage(GetWeaponData(Type).WeaponName + TEXT(" is locked. The skill tree unlocks it"), 2.0f);
	}
}

bool UWeaponSystem::CanUnlockWeapon(EWeaponType Type) const
{
	const int32 Index = (int32)Type;
	if (Index < 0 || Index >= Weapons.Num())
		return false;

	// Test maps with another game mode have no save, so everything is available there
	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (!GM)
		return true;

	switch (Type)
	{
	case EWeaponType::ThunderBow:
		return GM->IsSkillOwned(TEXT("wbow"));
	case EWeaponType::MonsoonGourd:
		return GM->IsSkillOwned(TEXT("wgourd"));
	case EWeaponType::TempleBell:
		return GM->IsSkillOwned(TEXT("wbell"));
	case EWeaponType::LotusShuriken:
		return GM->IsSkillOwned(TEXT("wlotus"));
	default:
		return true; // she starts with the Veena Blade
	}
}

ABullet* UWeaponSystem::FireBullet(const FWeaponData& Weapon, float AngleOffset, const FVector2D& OverrideAimDir, const FVector2D& Muzzle)
{
	if (!GetWorld())
		return nullptr;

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
	SpawnLoc.X += Muzzle.X * 0.5f * (PlayerCharacter && !PlayerCharacter->bFacingRight ? -1.0f : 1.0f);

	FActorSpawnParameters SpawnParams;
	SpawnParams.Owner = GetOwner();
	SpawnParams.Instigator = GetOwner()->GetInstigator();

	const TSubclassOf<ABullet> ShotClass = Weapon.BulletClass ? Weapon.BulletClass : TSubclassOf<ABullet>(ABullet::StaticClass());
	ABullet* Bullet = GetWorld()->SpawnActor<ABullet>(ShotClass, SpawnLoc, Dir.Rotation(), SpawnParams);
	if (Bullet)
	{
		const float BulletDmg = PlayerCharacter ? PlayerCharacter->Stats->GetWeaponDamage(Weapon.Damage, false) : Weapon.Damage;
		const bool bPierces = Weapon.bPierces || (PlayerCharacter && PlayerCharacter->Stats->bPiercingShots);
		Bullet->Initialize(Dir, Weapon.BulletSpeed, BulletDmg, bPierces, Weapon.BulletColor, TEXT("Player"));

		Bullet->Range = Weapon.Range;
		Bullet->HitEffect = FindArt(TEXT("Hit") + GetArtName(Weapon.Type));
	}
	return Bullet;
}

void UWeaponSystem::HitAround(const FVector& Center, float Radius, int32 Damage, const FVector& Push, float Knockback, float Stun, const FString& Effect)
{
	TArray<FOverlapResult> Overlaps;
	GetWorld()->OverlapMultiByChannel(Overlaps, Center, FQuat::Identity, ECollisionChannel::ECC_Pawn, FCollisionShape::MakeSphere(Radius));

	// An actor can be found once for each of its parts, but is hit once
	TSet<AActor*> Hit;
	for (const FOverlapResult& Overlap : Overlaps)
	{
		AActor* Other = Overlap.GetActor();
		if (!Other || Other == GetOwner() || Hit.Contains(Other))
			continue;

		// Without a push of its own, the blow throws everything outwards
		const FVector Away = Push.IsZero() ? FVector(FMath::Sign(Other->GetActorLocation().X - Center.X), 0.0f, 0.4f) : Push;
		if (AEnemyBase* Enemy = Cast<AEnemyBase>(Other))
		{
			Enemy->TakeDamage(Damage, FDamageEvent(), nullptr, GetOwner());
			Enemy->ApplyKnockback(Away * FMath::Max(Knockback, 600.0f));
			if (Stun > 0.0f && !Enemy->IsA<ABossBase>())
				Enemy->Stun(Stun);
		}
		else if (AKaveriEnemy* KaveriEnemy = Cast<AKaveriEnemy>(Other))
		{
			// Only the body counts: a boss also carries a large arena trigger
			if (Overlap.GetComponent() != KaveriEnemy->GetCapsuleComponent())
				continue;

			// Bosses are too heavy to be moved or stunned
			const bool bHeavy = KaveriEnemy->IsA<AKaveriBoss>();
			if (Stun > 0.0f && !bHeavy && !KaveriEnemy->IsDead())
				KaveriEnemy->Stun(Stun);
			KaveriEnemy->ApplyHit(Damage, Away, bHeavy ? 0.0f : Knockback * (1.0f - KaveriEnemy->KnockbackResistance));
		}
		else if (ALevelProp* Prop = Cast<ALevelProp>(Other))
		{
			Prop->TakeDamage(Damage, FDamageEvent(), nullptr, GetOwner());
		}
		else
		{
			continue;
		}
		Hit.Add(Other);
		AWeaponEffect::Play(GetWorld(), FindArt(Effect), Other->GetActorLocation(), 0.7f);
	}
}
