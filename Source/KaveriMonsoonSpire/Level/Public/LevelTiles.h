#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelTiles.generated.h"

class UPaperSprite;
class UPaperSpriteComponent;
class UPrimitiveComponent;
class UStaticMeshComponent;

// The blocks ALevelGenerator builds with. They show the temple art once it is imported, and plain shapes until then.
// Blueprints set on the generator replace them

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

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Tile")
	UPaperSpriteComponent* Picture;

	// One is picked by where the block stands: in order along the floor in a painted place, mixed in the others. The plain shape stays if none is imported
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tile")
	TArray<TSoftObjectPtr<UPaperSprite>> Pictures;

	// Shown under the level's floor, down to the bottom of the screen
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tile")
	TArray<TSoftObjectPtr<UPaperSprite>> GroundPictures;

	// Now and then one of these instead: ground with something buried in it
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tile")
	TArray<TSoftObjectPtr<UPaperSprite>> RelicPictures;

	void ShowGround();

	// The part of the game it stands in, which decides how it looks. Set before it begins play
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tile")
	FName Region = TEXT("Temple");

protected:
	virtual void BeginPlay() override;

	// Holds the picture at the block's foot, this far behind her
	void PlacePictureAtFoot(float Behind);

	// One more picture of its region that belongs to it
	UPaperSpriteComponent* AddPicture(const TCHAR* Name, const FVector& Place);

private:
	UPaperSprite* PickPicture(const TArray<TSoftObjectPtr<UPaperSprite>>& From) const;
};

// The end walls and the inside of anything tall: like a block, without the floor's border
UCLASS()
class KAVERIMONSOONSPIRE_API ALevelWall : public ALevelTile
{
	GENERATED_BODY()

public:
	ALevelWall();
};

// A block with nothing under it, such as a branch, a shelf or an awning
UCLASS()
class KAVERIMONSOONSPIRE_API ALevelLedge : public ALevelTile
{
	GENERATED_BODY()

public:
	ALevelLedge();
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

	// One of the sounds listed in AudioManager.cpp
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prop")
	FName OpenSound = TEXT("PotBreak");

	virtual float TakeDamage(float Amount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

protected:
	virtual void BeginPlay() override;

	// Stands behind her instead of in her way
	void PlaceBehind(const FVector& Scale);

	virtual void Open();

private:
	bool bOpened = false;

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
