#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelSupports.generated.h"

class UPaperGroupedSpriteComponent;
class UPaperSprite;
struct FLevelLayout;

// What holds up everything that would otherwise float: pillars, posts or tree trunks under platforms, ropes or chains from a ceiling,
// frames that swings, blades, weights and bells hang from, and rails under carts. Only pictures: she passes in front of them.
// Also the back walls of rooms indoors, and the inside of rock. The generator places it once for a whole level
UCLASS()
class KAVERIMONSOONSPIRE_API ALevelSupports : public AActor
{
	GENERATED_BODY()

public:
	ALevelSupports();

	// Height 0 of the layout's ground is height 0 in the world
	void Build(const FLevelLayout& Layout, FName InRegion, float InTileSize);

	// How many blocks apart two supports of one platform can be
	static constexpr int32 Reach = 6;

	// Blocks that are part of a platform with nothing to hold it, which should be none
	int32 CountFloating() const { return Floating; }

private:
	enum class EKind : uint8 { Pillar, Post, Trunk };

	UPROPERTY(VisibleAnywhere, Category = "Supports")
	TObjectPtr<UPaperGroupedSpriteComponent> Pieces;

	const FLevelLayout* Layout = nullptr; // only while it builds
	FName Region;
	float TileSize = 100.0f;
	EKind Kind = EKind::Pillar;
	FLinearColor Color = FLinearColor::White;
	int32 Floating = 0;

	void AddBackWalls();
	void AddPlatforms();
	void AddHanging();
	void Hold(int32 X, int32 Z, EKind With);

	// Heights are in the world. A column stands under From, a line hangs from From
	void AddColumn(EKind With, float X, float From, float To);
	void AddLine(float X, float From, float To);
	void AddBeam(float FromX, float ToX, float Z, float Thickness);

	// Something hangs from the middle of this block: lines up to the ceiling, or a frame if there is none near
	void HangFrom(int32 X, int32 Z, TConstArrayView<float> Lines, float HalfWidth);
	float FloorUnder(int32 X, int32 Z) const;
	float HeightOf(int32 Z) const;

	UPaperSprite* Find(const TCHAR* Name) const;
	void Add(const TCHAR* Name, const FVector& Place, const FVector& Scale = FVector::OneVector, float Pitch = 0.0f, const FLinearColor& Tint = FLinearColor::White);
};
