#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "LevelBackdrop.generated.h"

class UPaperSprite;
struct FLevelRegion;
class UPaperSpriteComponent;

// What is seen behind a level: the sky and far towers, a row of temple pillars above the tank that pits open into, and solid stone beyond both ends.
// Only pictures, nothing to touch. Shows nothing until the level art has been imported
UCLASS()
class KAVERIMONSOONSPIRE_API ALevelBackdrop : public AActor
{
	GENERATED_BODY()

public:
	ALevelBackdrop();

	// Held in its middle. It moves with the camera, a little slower, so it looks far away
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	TSoftObjectPtr<UPaperSprite> FarPicture;

	// Repeats along the level. Held at the middle of the floor blocks
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	TSoftObjectPtr<UPaperSprite> NearPicture;

	// A row between the two, for the regions that have one. It repeats too
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	TSoftObjectPtr<UPaperSprite> MidPicture;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	TSoftObjectPtr<UPaperSprite> StonePicture;

	// How much the pillars move with the camera, 0 to 1
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	float NearParallax = 0.12f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	float MidParallax = 0.5f;

	// Drifts through the air, in front of her and behind
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	TSoftObjectPtr<UPaperSprite> MotePicture;

	// Things on the floor behind her that tell the story of the place, such as a dry well or a chained cloud
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	TArray<TSoftObjectPtr<UPaperSprite>> StoryPictures;

	// The gate she has just come through, on the levels that follow one
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Backdrop")
	TSoftObjectPtr<UPaperSprite> OpenGatePicture;

	// Covers a level whose floor starts at X = 0 and is this long
	void Build(const FLevelRegion& Region, float LevelLength, float TileSize);

	// Stands the story pictures at these places along the floor, in turn, and the open gate where she comes in
	void AddStory(const FLevelRegion& Region, TConstArrayView<FVector> Places, bool bFollowsGate);

	// The top of the level. The far picture sinks by what it has to spare until she gets there
	void SetHighest(float Height);

	virtual void Tick(float DeltaSeconds) override;

private:
	UPROPERTY(Transient)
	TObjectPtr<UPaperSpriteComponent> Far;

	UPROPERTY(Transient)
	TObjectPtr<USceneComponent> Pillars;

	UPROPERTY(Transient)
	TObjectPtr<USceneComponent> Middle;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UPaperSpriteComponent>> Motes;

	FVector2D MoteSpeed = FVector2D::ZeroVector;
	float Length = 0.0f;
	float RiseShare = 0.12f;

	UPaperSpriteComponent* AddPicture(UPaperSprite* Picture, USceneComponent* Parent, const FVector& Location, bool bSeeThrough);
	void AddRow(const TSoftObjectPtr<UPaperSprite>& Picture, FName Region, USceneComponent* Parent, float Y, float Parallax, int32 Order);
	void FollowCamera();
	void DriftMotes(float DeltaSeconds);
};
