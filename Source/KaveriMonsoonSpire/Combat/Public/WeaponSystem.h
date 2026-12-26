#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "WeaponSystem.generated.h"

class UPaperFlipbook;
struct FWeaponMove;

UENUM(BlueprintType)
enum class EWeaponType : uint8
{
	VeenaBlade,
	ThunderBow,
	MonsoonGourd,
	TempleBell,
	LotusShuriken
};
ENUM_RANGE_BY_FIRST_AND_LAST(EWeaponType, EWeaponType::VeenaBlade, EWeaponType::LotusShuriken)

USTRUCT(BlueprintType)
struct FWeaponData
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString WeaponName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	EWeaponType Type = EWeaponType::VeenaBlade;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TSubclassOf<class ABullet> BulletClass;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Damage = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float FireRate = 0.15f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float BulletSpeed = 1000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 ProjectileCount = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float SpreadAngle = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bPierces = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	bool bIsMelee = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float MeleeRange = 120.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FLinearColor BulletColor = FLinearColor::White;

	// How far its shots fly. The screen is 1600 wide, with her near the middle
	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	float Range = 420.0f;
};

UCLASS(ClassGroup=(Custom), meta=(BlueprintSpawnableComponent))
class KAVERIMONSOONSPIRE_API UWeaponSystem : public UActorComponent
{
	GENERATED_BODY()

public:
	UWeaponSystem();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapons")
	TArray<FWeaponData> Weapons;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapons")
	EWeaponType CurrentWeapon = EWeaponType::VeenaBlade;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	AActor* FirePoint;

	// Look of the plain shot used by weapons that have no BulletClass
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	class UStaticMesh* DefaultBulletMesh = nullptr;

	// Extra shots while the Spread Shot power-up lasts
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	int32 SpreadShotBonus = 2;

	// Degrees between shots when the weapon has no spread of its own
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Combat")
	float DefaultSpreadAngle = 10.0f;

	UPROPERTY()
	class AKaveriCharacter* PlayerCharacter;

	// Moves, shots and effects, by the name they have in Art/Weapons/Arsenal_Animations.json
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Animation")
	TMap<FName, TSoftObjectPtr<UPaperFlipbook>> Art;

	// The first attack this soon after changing weapons is a switch strike: quicker, and worth SwitchStrikeDamage more
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapons")
	float SwitchStrikeWindow = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapons")
	float SwitchStrikeDamage = 1.0f;

	// Seconds between two switch strikes
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weapons")
	float SwitchStrikeCooldown = 2.0f;

	UFUNCTION(BlueprintPure, Category = "Weapons")
	bool IsSwitchStrikeReady() const;

	// Takes the switch strike, if there is one, for the attack that is starting
	bool UseSwitchStrike();

	// A plain attack at once, without an animation
	UFUNCTION(BlueprintCallable, Category = "Combat")
	void TryShoot();

	// The moment an attack lands. Bonus is added to its damage
	void Strike(const FWeaponMove& Move, float Bonus);

	// Null until Art/import_to_unreal.py has been run
	UPaperFlipbook* FindArt(const FString& Name) const;

	// "Blade", "Bow", "Gourd", "Bell" or "Lotus", as in the names of the art
	static FString GetArtName(EWeaponType Type);

	// The sound of a move as it lands
	static FName GetSound(EWeaponType Type, const FWeaponMove& Move);

	// Shows an effect beside her. The offset is ahead of her and up
	void PlayEffect(const FString& Name, const FVector2D& Offset, float Scale, bool bFollow) const;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	FWeaponData GetWeaponData(EWeaponType Type) const;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	EWeaponType GetCurrentWeapon() const { return CurrentWeapon; }

	UFUNCTION(BlueprintCallable, Category = "Combat")
	FString GetCurrentWeaponName() const;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	bool CanFire() const;

	UFUNCTION(BlueprintCallable, Category = "Combat")
	void SwitchWeapon(int32 Direction);

	// Goes straight to one weapon, counted from 0
	UFUNCTION(BlueprintCallable, Category = "Combat")
	void SelectWeapon(int32 Index);

	UFUNCTION(BlueprintCallable, Category = "Combat")
	bool CanUnlockWeapon(EWeaponType Type) const;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	UPROPERTY(Transient)
	TMap<FName, UPaperFlipbook*> LoadedArt;

	float NextFireTime = 0.0f;
	float SwitchStrikeEnds = 0.0f;
	float NextSwitchStrike = 0.0f;
	float NextWeaponSwitchTime = 0.0f;

	void ChangeWeapon(EWeaponType Type);
	FVector2D GetAim() const;
	void FireShots(const FWeaponData& Weapon, const FWeaponMove& Move);
	class ABullet* FireBullet(const FWeaponData& Weapon, float AngleOffset, const FVector2D& OverrideAimDir, const FVector2D& Muzzle);
	void SetPicture(class ABullet* Bullet, const TCHAR* Name, float Scale, float Lift) const;
	void HitAround(const FVector& Center, float Radius, int32 Damage, const FVector& Push, float Knockback, float Stun, const FString& Effect);
	void Rain(FVector From, float Way, int32 Damage, int32 Drops);
	void Toll(FVector2D Muzzle, int32 Damage, float Knockback, int32 Strokes);
	void OpenLotusWheel(int32 Damage);
	void ThrowLotusRing(const FWeaponData& Weapon);
};
