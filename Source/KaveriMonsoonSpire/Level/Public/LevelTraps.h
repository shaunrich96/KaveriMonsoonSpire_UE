#pragma once

#include "CoreMinimal.h"
#include "LevelTiles.h"
#include "LevelTraps.generated.h"

class AKaveriCharacter;
class UBoxComponent;

// The dangers and moving parts of a level. ALevelGenerator places them where a room's drawing says so, see LevelRegions.h

// Hurts her while she touches it. Most are not solid, and weapons and shots pass through them
UCLASS(Abstract)
class KAVERIMONSOONSPIRE_API ALevelTrap : public ALevelTile
{
	GENERATED_BODY()

public:
	ALevelTrap();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Trap")
	UBoxComponent* HurtBox;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	int32 Damage = 1;

	virtual void Tick(float DeltaSeconds) override;

	// Seconds already gone from its rhythm when the level starts, so that neighbours take turns
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float Clock = 0.0f;

	UFUNCTION(BlueprintPure, Category = "Trap")
	virtual bool IsDangerous() const { return true; }

protected:
	virtual void Touch(AKaveriCharacter* Kaveri);

	void SetHurtBox(const FVector& Place, float HalfWidth, float HalfHeight);
};

// Points in a row on a block. With bComesAndGoes they slide out of the block and back in
UCLASS()
class KAVERIMONSOONSPIRE_API ASpikes : public ALevelTrap
{
	GENERATED_BODY()

public:
	ASpikes();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	bool bComesAndGoes = false;

	// She sees the tips this long before the rest comes out
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float WarningTime = 0.45f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float OutTime = 0.9f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float InTime = 1.3f;

	virtual void Tick(float DeltaSeconds) override;
	virtual bool IsDangerous() const override { return !bComesAndGoes || Out > 0.6f; }

private:
	float Out = 0.0f; // when they come and go: 0 inside the block, 1 all the way out
	bool bHeard = false; // its sound has been played for this time round
};

// One block of a pit: the shaft, its floor and the spikes on it. They kill her outright
UCLASS()
class KAVERIMONSOONSPIRE_API ASpikePit : public ALevelTrap
{
	GENERATED_BODY()

public:
	ASpikePit();

	// Without one it lies between blocks of the level, which are its walls and its floor
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	bool bHasShaft = true;

protected:
	virtual void BeginPlay() override;
	virtual void Touch(AKaveriCharacter* Kaveri) override;
};

// Hangs on a chain and swings from side to side
UCLASS()
class KAVERIMONSOONSPIRE_API ASwingingBlade : public ALevelTrap
{
	GENERATED_BODY()

public:
	ASwingingBlade();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float Length = 400.0f;

	// Degrees to each side
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float Swing = 50.0f;

	// Seconds there and back
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float Period = 3.0f;

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(Transient)
	TArray<TObjectPtr<UPaperSpriteComponent>> Links;

	void Hang();
};

// A burner that throws up a column of fire, with a small flame as a warning
UCLASS()
class KAVERIMONSOONSPIRE_API AFireJet : public ALevelTrap
{
	GENERATED_BODY()

public:
	AFireJet();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float RestTime = 1.3f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float WarningTime = 0.6f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float BurnTime = 1.1f;

	virtual void Tick(float DeltaSeconds) override;
	virtual bool IsDangerous() const override;

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(Transient)
	TArray<TObjectPtr<UPaperSpriteComponent>> Flames;

	bool bHeard = false; // its sound has been played for this flame
};

// Hangs still until she comes near, shakes, falls, and is pulled up again.
// Hurts only while it falls, but is always solid: she can stand on it and ride it up
UCLASS()
class KAVERIMONSOONSPIRE_API AFallingWeight : public ALevelTrap
{
	GENERATED_BODY()

public:
	AFallingWeight();

	// From where it hangs to the floor
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float Drop = 500.0f;

	// How close she must come, to either side
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float Reach = 150.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float ShakeTime = 0.4f;

	// From where it hangs up to what it hangs from. Its chain shows as far as that
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Trap")
	float ChainUp = 0.0f;

	virtual void Tick(float DeltaSeconds) override;
	virtual bool IsDangerous() const override { return Phase == EPhase::Falling; }

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(Transient)
	TArray<TObjectPtr<UPaperSpriteComponent>> Links;

	void HangChain();

	enum class EPhase : uint8 { Hanging, Shaking, Falling, Lying, Rising };

	EPhase Phase = EPhase::Hanging;
	float Seconds = 0.0f; // in this phase
	float Fallen = 0.0f;

	void Enter(EPhase NewPhase);
	void LetGo();
};

// A raft, cart or slab two blocks wide that carries her there and back
UCLASS()
class KAVERIMONSOONSPIRE_API AMovingPlatform : public ALevelTile
{
	GENERATED_BODY()

public:
	AMovingPlatform();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	FVector Travel = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	float Speed = 190.0f;

	// At each end
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	float WaitTime = 0.7f;

	// Where it is when this many seconds have gone by on its clock
	virtual FVector GetPlaceAt(float Seconds) const;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	float Clock = 0.0f;

	// Seconds until it is back where it was
	virtual float GetRound() const;

	// All the room it needs on its way
	FBox GetSweep() const;

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

	FVector Start = FVector::ZeroVector;
};

// A plank three blocks wide on two ropes. It swings from side to side and always stays level
UCLASS()
class KAVERIMONSOONSPIRE_API ASwingingPlatform : public AMovingPlatform
{
	GENERATED_BODY()

public:
	ASwingingPlatform();

	// It is placed where its ropes are tied. This is how long they are
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	float Length = 400.0f;

	// Degrees to each side
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	float Swing = 32.0f;

	// Seconds there and back
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	float Period = 4.4f;

	virtual FVector GetPlaceAt(float Seconds) const override;
	virtual float GetRound() const override { return Period; }
	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(Transient)
	TArray<TObjectPtr<UPaperSpriteComponent>> Links;

	void Hang();
};

// Holds her for a moment, then falls. It comes back after a while
UCLASS()
class KAVERIMONSOONSPIRE_API ACrumblingLedge : public ALevelTile
{
	GENERATED_BODY()

public:
	ACrumblingLedge();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	float HoldTime = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Platform")
	float ReturnTime = 2.5f;

	virtual void Tick(float DeltaSeconds) override;

private:
	float SteppedOn = -1.0f; // seconds since she first stood on it, below 0 while it waits for her
};

// Rings when she strikes or touches it. When every bell of the level has rung, the gates open
UCLASS()
class KAVERIMONSOONSPIRE_API ATempleBell : public ALevelProp
{
	GENERATED_BODY()

public:
	ATempleBell();

	bool HasRung() const { return bRung; }

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void Open() override;

private:
	bool bRung = false;
	float Ringing = 0.0f; // seconds since it was struck
};

// As wide as a wall. She can't get past until the bells have rung
UCLASS()
class KAVERIMONSOONSPIRE_API ASealedGate : public ALevelTile
{
	GENERATED_BODY()

public:
	ASealedGate();

	// In blocks. It stands on the one it is placed on
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate")
	int32 Blocks = 4;

	UFUNCTION(BlueprintCallable, Category = "Gate")
	void Unseal();

	bool IsOpen() const { return bOpen; }

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	bool bOpen = false;
	float Raised = 0.0f; // 0 shut, 1 all the way up
};

// Only light and brass, for rooms indoors
UCLASS()
class KAVERIMONSOONSPIRE_API AHangingLamp : public ALevelTile
{
	GENERATED_BODY()

public:
	AHangingLamp();
};
