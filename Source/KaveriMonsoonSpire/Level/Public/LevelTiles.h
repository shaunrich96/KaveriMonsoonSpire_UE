#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelTiles.generated.h"

class UPrimitiveComponent;
class UStaticMeshComponent;

// The plain blocks ALevelGenerator builds with until there is tile art. Blueprints set on the generator replace them

// A solid 100 x 100 unit block, used for floors, platforms and end walls
UCLASS()
class KAVERIMONSOONSPIRE_API ALevelTile : public AActor
{
	GENERATED_BODY()

public:
	ALevelTile();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Tile")
	UStaticMeshComponent* Shape;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tile")
	FLinearColor Color = FLinearColor(0.16f, 0.12f, 0.22f, 1.0f);

protected:
	virtual void BeginPlay() override;
};

UENUM(BlueprintType)
enum class ELevelPropDrop : uint8
{
	Nothing,
	Coin,
	RandomItem
};

// Anything on the floor that Kaveri can break or open
UCLASS(Abstract)
class KAVERIMONSOONSPIRE_API ALevelProp : public ALevelTile
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prop")
	ELevelPropDrop Drop = ELevelPropDrop::Nothing;

	// Breaks when her weapons hit it
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prop")
	bool bBreakable = false;

	// Opens when she touches it
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prop")
	bool bOpensOnTouch = false;

	virtual float TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

protected:
	virtual void BeginPlay() override;

	// Stands behind her instead of in her way
	void PlaceBehind(const FVector& Scale);

private:
	bool bOpened = false;

	void Open();

	UFUNCTION()
	void OnTouched(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};

UCLASS()
class KAVERIMONSOONSPIRE_API ABreakableWall : public ALevelProp
{
	GENERATED_BODY()

public:
	ABreakableWall();
};

UCLASS()
class KAVERIMONSOONSPIRE_API APot : public ALevelProp
{
	GENERATED_BODY()

public:
	APot();
};

UCLASS()
class KAVERIMONSOONSPIRE_API AChest : public ALevelProp
{
	GENERATED_BODY()

public:
	AChest();
};

// Only the picture of a door: the generator notices when she reaches it
UCLASS()
class KAVERIMONSOONSPIRE_API AExitDoor : public ALevelTile
{
	GENERATED_BODY()

public:
	AExitDoor();
};
