#pragma once

#include "CoreMinimal.h"
#include "LevelTiles.h"
#include "LevelShrines.generated.h"

class AKaveriCharacter;
class UBoxComponent;

// The quiet things of a level, the courtyard and the Sanctums. ALevelGenerator places them where a room's drawing says so, see LevelRegions.h

// Stands behind her and does something when she comes to it. Weapons and shots pass through
UCLASS(Abstract)
class KAVERIMONSOONSPIRE_API ALevelShrine : public ALevelTile
{
	GENERATED_BODY()

public:
	ALevelShrine();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Shrine")
	UBoxComponent* Reach;

protected:
	virtual void BeginPlay() override;
	virtual void Visit(AKaveriCharacter& Kaveri) {}

	void ShowPicture(const TCHAR* Name);
	void Say(const FString& Text, float Seconds) const;

private:
	UFUNCTION()
	void OnReached(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};

// A stone lotus in a chamber that looks like solid wall until she steps in through the weak bricks.
// Touching it opens the way to a Sanctum once the level is won
UCLASS()
class KAVERIMONSOONSPIRE_API AHiddenSpring : public ALevelShrine
{
	GENERATED_BODY()

public:
	AHiddenSpring();

	// The chamber is this many blocks wide and high, with the lotus in the middle of its floor
	static constexpr int32 ChamberWidth = 3;
	static constexpr int32 ChamberHeight = 2;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Shrine")
	UBoxComponent* Chamber;

	UFUNCTION(BlueprintPure, Category = "Shrine")
	bool IsVeiled() const { return Veil.Num() > 0; }

protected:
	virtual void BeginPlay() override;
	virtual void Visit(AKaveriCharacter& Kaveri) override;

private:
	bool bOpen = false;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UPaperSpriteComponent>> Veil;

	UFUNCTION()
	void OnEntered(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult);
};

// Holds the rain of a Sanctum. One drink gives back all her health
UCLASS()
class KAVERIMONSOONSPIRE_API ARainBowl : public ALevelShrine
{
	GENERATED_BODY()

public:
	ARainBowl();

protected:
	virtual void Visit(AKaveriCharacter& Kaveri) override;

private:
	bool bEmpty = false;
};

// Where she learned to dance. Reminds her of the skill tree
UCLASS()
class KAVERIMONSOONSPIRE_API ADanceStone : public ALevelShrine
{
	GENERATED_BODY()

public:
	ADanceStone();

protected:
	virtual void Visit(AKaveriCharacter& Kaveri) override;
};

// One of nine in the courtyard, for the nine gates of the Spire. It burns if she has ever been past its gate
UCLASS()
class KAVERIMONSOONSPIRE_API AGateLamp : public ALevelShrine
{
	GENERATED_BODY()

public:
	AGateLamp();

	// Counts from 1. Set before it begins play
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Shrine")
	int32 Gate = 1;

	UFUNCTION(BlueprintPure, Category = "Shrine")
	bool IsLit() const { return bLit; }

protected:
	virtual void BeginPlay() override;

private:
	bool bLit = false;
};
