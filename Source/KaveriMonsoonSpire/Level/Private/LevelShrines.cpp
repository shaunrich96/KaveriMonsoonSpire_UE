#include "LevelShrines.h"
#include "AudioManager.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "KaveriHUD.h"
#include "PlaceholderShape.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"

namespace
{
	void SetUpReach(UBoxComponent* Box, const FVector& Extent)
	{
		Box->SetBoxExtent(Extent);
		Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		Box->SetCollisionObjectType(ECC_WorldDynamic);
		Box->SetCollisionResponseToAllChannels(ECR_Ignore);
		Box->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
		Box->SetGenerateOverlapEvents(true);
	}
}

ALevelShrine::ALevelShrine()
{
	Color = FLinearColor(0.35f, 0.6f, 0.65f, 1.0f);
	Shape->SetRelativeScale3D(FVector(0.6f, 0.4f, 0.8f));
	Shape->SetRelativeLocation(FVector(0.0f, -45.0f, -10.0f));
	Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Reach = CreateDefaultSubobject<UBoxComponent>(TEXT("Reach"));
	Reach->SetupAttachment(RootComponent);
	SetUpReach(Reach, FVector(35.0f, 50.0f, 50.0f));

	PlacePictureAtFoot(25.0f);
}

void ALevelShrine::BeginPlay()
{
	Super::BeginPlay();
	Reach->OnComponentBeginOverlap.AddDynamic(this, &ALevelShrine::OnReached);
}

void ALevelShrine::OnReached(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(OtherActor);
	if (Kaveri && !Kaveri->IsDead())
	{
		Visit(*Kaveri);
	}
}

void ALevelShrine::ShowPicture(const TCHAR* Name)
{
	if (UPaperSprite* Art = PlaceholderShape::InRegion(PlaceholderShape::LevelPicture(Name), Region))
	{
		Picture->SetSprite(Art);
	}
}

void ALevelShrine::Say(const FString& Text, float Seconds) const
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	if (AKaveriHUD* HUD = PC ? Cast<AKaveriHUD>(PC->GetHUD()) : nullptr)
	{
		HUD->ShowMessage(Text, Seconds);
	}
}

AHiddenSpring::AHiddenSpring()
{
	Pictures = { PlaceholderShape::LevelPicture(TEXT("Spring")) };

	// A little smaller than the chamber, so that nobody outside it counts as inside
	Chamber = CreateDefaultSubobject<UBoxComponent>(TEXT("Chamber"));
	Chamber->SetupAttachment(RootComponent);
	Chamber->SetRelativeLocation(FVector(0.0f, 0.0f, (ChamberHeight - 1) * 50.0f));
	SetUpReach(Chamber, FVector(ChamberWidth * 50.0f - 5.0f, 50.0f, ChamberHeight * 50.0f - 20.0f));
}

void AHiddenSpring::BeginPlay()
{
	Super::BeginPlay();
	Chamber->OnComponentBeginOverlap.AddDynamic(this, &AHiddenSpring::OnEntered);

	// Two layers of wall: one that hides the chamber, just behind the floor's edge, and a dark one at its back
	static const TCHAR* const Walls[] = { TEXT("Wall1"), TEXT("Wall2"), TEXT("Wall3") };
	for (int32 i = 0; i < ChamberWidth * ChamberHeight; ++i)
	{
		UPaperSprite* Art = PlaceholderShape::InRegion(PlaceholderShape::LevelPicture(Walls[i % UE_ARRAY_COUNT(Walls)]), Region);
		if (!Art)
			return;

		for (const bool bBack : { false, true })
		{
			UPaperSpriteComponent* Piece = NewObject<UPaperSpriteComponent>(this);
			Piece->SetupAttachment(RootComponent);
			Piece->SetRelativeLocation(FVector((i % ChamberWidth - ChamberWidth / 2) * 100.0f, bBack ? -40.0f : -12.0f, i / ChamberWidth * 100.0f));
			Piece->SetSprite(Art);
			Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Piece->SetGenerateOverlapEvents(false);
			if (bBack)
			{
				Piece->SetSpriteColor(FLinearColor(0.16f, 0.13f, 0.24f, 1.0f));
			}
			else
			{
				Veil.Add(Piece);
			}
			Piece->RegisterComponent();
		}
	}
}

void AHiddenSpring::OnEntered(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (!Cast<AKaveriCharacter>(OtherActor))
		return;

	for (UPaperSpriteComponent* Piece : Veil)
	{
		Piece->DestroyComponent();
	}
	Veil.Empty();
}

void AHiddenSpring::Visit(AKaveriCharacter& Kaveri)
{
	AKaveriGameMode* GM = GetWorld()->GetAuthGameMode<AKaveriGameMode>();
	if (bOpen || !GM)
		return;

	bOpen = true;
	GM->FindSanctum();
	ShowPicture(TEXT("SpringOpen"));
	AAudioManager::Play(this, &AAudioManager::PlayChestOpen);
	Say(TEXT("Rain! A Sanctum opens when this level is won"), 5.0f);
}

ARainBowl::ARainBowl()
{
	Color = FLinearColor(0.9f, 0.65f, 0.1f, 1.0f);
	Pictures = { PlaceholderShape::LevelPicture(TEXT("RainBowl")) };
}

void ARainBowl::Visit(AKaveriCharacter& Kaveri)
{
	if (bEmpty)
		return;

	if (Kaveri.GetCurrentHp() >= Kaveri.GetMaxHp())
	{
		Say(TEXT("Her health is full already"), 2.0f);
		return;
	}

	bEmpty = true;
	Kaveri.Heal(Kaveri.GetMaxHp());
	ShowPicture(TEXT("RainBowlEmpty"));
	AAudioManager::Play(this, &AAudioManager::PlayPowerUp);
	Say(TEXT("The rain heals her"), 3.0f);
}

ADanceStone::ADanceStone()
{
	Shape->SetRelativeScale3D(FVector(2.4f, 0.4f, 0.1f));
	Shape->SetRelativeLocation(FVector(0.0f, -45.0f, -45.0f));
	Reach->SetBoxExtent(FVector(120.0f, 50.0f, 50.0f));
	Pictures = { PlaceholderShape::LevelPicture(TEXT("DanceStone")) };
}

void ADanceStone::Visit(AKaveriCharacter& Kaveri)
{
	Say(TEXT("Press T or Y / Triangle to learn a new step"), 5.0f);
}

AGateLamp::AGateLamp()
{
	Reach->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Pictures = { PlaceholderShape::LevelPicture(TEXT("GateLamp")) };
}

void AGateLamp::BeginPlay()
{
	const AKaveriGameMode* GM = GetWorld()->GetAuthGameMode<AKaveriGameMode>();
	bLit = GM && GM->HasOpenedGate(Gate);
	if (bLit)
	{
		Color = FLinearColor(1.0f, 0.7f, 0.2f, 1.0f);
		Pictures = { PlaceholderShape::LevelPicture(TEXT("GateLampLit")) };
	}
	Super::BeginPlay();
}
