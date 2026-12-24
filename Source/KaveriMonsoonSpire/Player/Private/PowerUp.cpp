#include "PowerUp.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "KaveriHUD.h"
#include "AudioManager.h"
#include "PlaceholderShape.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

APowerUp::APowerUp()
{
	PrimaryActorTick.bCanEverTick = false;

	USphereComponent* OverlapComp = CreateDefaultSubobject<USphereComponent>(TEXT("Overlap"));
	OverlapComp->SetSphereRadius(32.0f);
	OverlapComp->SetCollisionProfileName(TEXT("OverlapAll"));
	OverlapComp->OnComponentBeginOverlap.AddDynamic(this, &APowerUp::OnOverlapBegin);
	RootComponent = OverlapComp;

	Placeholder = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Placeholder"));
	Placeholder->SetupAttachment(RootComponent);
	PlaceholderShape::Setup(Placeholder, TEXT("Sphere"), FVector(0.4f));
}

void APowerUp::BeginPlay()
{
	Super::BeginPlay();

	Placeholder->SetVisibility(!PlaceholderShape::HasArt(this, Placeholder));
	PlaceholderShape::SetColor(Placeholder, GetColor());
}

FLinearColor APowerUp::GetColor() const
{
	switch (PowerUpType)
	{
	case EPowerUpType::Heal:
		return FLinearColor(0.9f, 0.1f, 0.2f, 1.0f);
	case EPowerUpType::RapidFire:
		return FLinearColor(1.0f, 0.5f, 0.05f, 1.0f);
	case EPowerUpType::SpreadShot:
		return FLinearColor(0.6f, 0.2f, 0.9f, 1.0f);
	case EPowerUpType::DamageUp:
		return FLinearColor(1.0f, 0.15f, 0.6f, 1.0f);
	case EPowerUpType::Shield:
		return FLinearColor(0.2f, 0.45f, 1.0f, 1.0f);
	case EPowerUpType::SpeedUp:
		return FLinearColor(0.2f, 0.9f, 0.3f, 1.0f);
	default:
		return FLinearColor(0.2f, 0.85f, 0.9f, 1.0f); // raindrops
	}
}

void APowerUp::OnOverlapBegin(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	AKaveriCharacter* Player = Cast<AKaveriCharacter>(OtherActor);
	if (!Player)
		return;

	Apply(Player);

	if (AAudioManager* AM = Cast<AAudioManager>(UGameplayStatics::GetActorOfClass(GetWorld(), AAudioManager::StaticClass())))
	{
		AM->PlayCoin();
	}

	Destroy();
}

void APowerUp::ShowMessage(const FString& Text, float Seconds) const
{
	if (const APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		if (AKaveriHUD* HUD = Cast<AKaveriHUD>(PC->GetHUD()))
		{
			HUD->ShowMessage(Text, Seconds);
		}
	}
}

void APowerUp::Apply(AKaveriCharacter* Player)
{
	if (!Player || !Player->Stats)
		return;

	switch (PowerUpType)
	{
	case EPowerUpType::Heal:
		Player->Heal(2);
		ShowMessage(TEXT("HEAL +2"), 2.0f);
		break;
	case EPowerUpType::RapidFire:
		Player->StartTimedPowerUp(PowerUpType, Duration);
		ShowMessage(TEXT("RAPID FIRE"), 3.0f);
		break;
	case EPowerUpType::SpreadShot:
		Player->StartTimedPowerUp(PowerUpType, Duration);
		ShowMessage(TEXT("SPREAD SHOT"), 3.0f);
		break;
	case EPowerUpType::DamageUp:
		Player->StartTimedPowerUp(PowerUpType, Duration);
		ShowMessage(TEXT("POWER UP"), 3.0f);
		break;
	case EPowerUpType::Shield:
		Player->Stats->bShieldActive = true;
		Player->Stats->ShieldEndTime = GetWorld()->GetTimeSeconds() + Duration;
		ShowMessage(TEXT("SHIELD"), 3.0f);
		break;
	case EPowerUpType::SpeedUp:
		Player->StartTimedPowerUp(PowerUpType, Duration);
		ShowMessage(TEXT("SPEED UP"), 3.0f);
		break;
	case EPowerUpType::Coin:
		if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
			GM->AddRaindrops(10);
		ShowMessage(TEXT("RAINDROP +10"), 2.0f);
		break;
	}

	if (AAudioManager* AM = Cast<AAudioManager>(UGameplayStatics::GetActorOfClass(GetWorld(), AAudioManager::StaticClass())))
		AM->PlayPowerUp();
}
