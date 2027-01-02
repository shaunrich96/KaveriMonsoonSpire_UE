#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelWeather.generated.h"

class UMaterialInterface;
class UPaperGroupedSpriteComponent;
class UPaperSprite;

UENUM(BlueprintType)
enum class EWeather : uint8
{
	Drizzle,
	Rain,
	Storm,     // heavy rain, dark clouds and lightning
	Cyclone,   // the same with palm fronds torn off
	DryStorm,  // dark clouds and lightning, but no rain
	Mist,
	Clouds,    // banks of cloud rushing past, high up
	Dust,
	Leaves,
	Petals,
	Jasmine,
	Pages,     // palm leaves of old books in a draught
	Ash,
	Embers,
	Fireflies,
	Drips,     // water from the roof of a cave
	Bubbles,

	Count UMETA(Hidden)
};

UENUM(BlueprintType)
enum class EWeatherPhase : uint8
{
	Calm,
	Rising,
	Full,
	Easing
};

// One kind of weather that a place has
struct FWeatherSpell
{
	EWeather Kind = EWeather::Dust;
	float Least = 0.0f;                       // how much of it there always is, 0 to 1
	FLinearColor Tint = FLinearColor::White;  // colours its clouds, dust and mist
};

namespace LevelWeathers
{
	// The weather of a place, by the name of its region. Its kinds take turns
	TArray<FWeatherSpell> Of(FName Region);

	// Whether its rain replaces the specks the backdrop would let fall
	bool BringsRain(FName Region);
}

// The weather of a level: it builds up, rages for a while, passes, and after a calm the next kind comes.
// Only pictures, nothing that touches her. It is drawn around the camera wherever that goes, and finds the ground by itself,
// so it needs to know nothing of a level's layout. Shows nothing until the weather art has been imported
UCLASS()
class KAVERIMONSOONSPIRE_API ALevelWeather : public AActor
{
	GENERATED_BODY()

public:
	ALevelWeather();

	// Seconds, shortest and longest. The first calm of a level takes FirstCalm
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	float FirstCalm = 5.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	FVector2D CalmTime = FVector2D(10.0, 18.0);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	FVector2D FullTime = FVector2D(18.0, 30.0);

	// To build up, and to pass
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather")
	float ChangeTime = 6.0f;

	// How strongly lightning lights up the scenery. 0 turns the flash off and leaves the bolt
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weather", meta = (ClampMin = "0", ClampMax = "1"))
	float FlashStrength = 0.3f;

	// Whether a place in the level has a roof over it that keeps the rain out. Without an answer it rains everywhere
	TFunction<bool(const FVector2D&)> IsSheltered;

	// Starts the weather of a place
	void Begin(FName Region);

	EWeatherPhase GetPhase() const { return Phase; }

	// The kind that is building up, raging or passing, or that comes next
	EWeather GetKind() const;

	// How much of a kind there is now, 0 to 1
	float GetAmount(EWeather Kind) const;

	// How many sprites are drawn now
	int32 CountSprites() const;
	// The same for one kind, without the splashes, which come and go by chance
	int32 CountSprites(EWeather Kind) const;

	void SkipToNextPhase() { TimeLeft = 0.0f; }

	virtual void Tick(float DeltaSeconds) override;

private:
	struct FDrop
	{
		FVector2D Place; // in the level
		float Seed = 0.0f;
		double Ground = 0.0; // what is under it, for those that hug the ground
		float LookAgain = 0.0f;
	};

	// The drops of one layer of one spell
	struct FSheet
	{
		int32 Spell = 0;
		int32 Layer = 0;
		FVector2D Area = FVector2D::ZeroVector; // what leaves it on one side comes back on the other
		TArray<FDrop> Drops;
		int32 Drawn = 0;
	};

	struct FSplash
	{
		FVector2D Place;
		float Age = 0.0f;
	};

	TArray<FWeatherSpell> Spells;
	TArray<FSheet> Sheets;
	TArray<FSplash> Splashes;
	int32 Current = 0;
	EWeatherPhase Phase = EWeatherPhase::Calm;
	float TimeLeft = 0.0f;
	float Build = 0.0f; // how far the current spell has built up, 0 to 1
	float Clock = 0.0f;
	float SplashesDue = 0.0f;
	float NextBolt = 0.0f;
	float BoltAge = 100.0f;
	int32 BoltPicture = 0;
	float BoltX = 0.0f; // from the middle of the view
	FVector2D LastView = FVector2D::ZeroVector;
	bool bHasView = false;

	// From the back to the front
	UPROPERTY(VisibleAnywhere, Category = "Weather")
	TObjectPtr<UPaperGroupedSpriteComponent> Sky;

	UPROPERTY(VisibleAnywhere, Category = "Weather")
	TObjectPtr<UPaperGroupedSpriteComponent> Shade;

	UPROPERTY(VisibleAnywhere, Category = "Weather")
	TObjectPtr<UPaperGroupedSpriteComponent> Back;

	UPROPERTY(VisibleAnywhere, Category = "Weather")
	TObjectPtr<UPaperGroupedSpriteComponent> Front;

	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<UPaperSprite>> Art;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInterface> SeeThrough;

	UPaperGroupedSpriteComponent* MakePlane(const TCHAR* Name, float Y, int32 Order);
	UPaperSprite* Find(const TCHAR* Name, int32 Frame);
	void Draw(UPaperGroupedSpriteComponent* Plane, UPaperSprite* Sprite, const FVector2D& Place, const FLinearColor& Color, float Angle = 0.0f, const FVector2D& Size = FVector2D(1.0, 1.0));
	float GetAmountOf(int32 Spell) const;
	bool FindGround(const FVector2D& From, float Depth, double& OutZ) const;
	void NextPhase();
	void MoveDrops(const FVector2D& View, float DeltaSeconds);
	void DrawShade(const FVector2D& View);
	void UpdateSplashes(const FVector2D& View, float DeltaSeconds);
	void UpdateLightning(const FVector2D& View, float DeltaSeconds);
};
