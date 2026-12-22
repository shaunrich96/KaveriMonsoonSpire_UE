#include "PowerUp.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "UIManager.h"
#include "AudioManager.h"
#include "Components/SphereComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "TimerManager.h"

APowerUp::APowerUp()
{
	PrimaryActorTick.bCanEverTick = false;

	USphereComponent* OverlapComp = CreateDefaultSubobject<USphereComponent>(TEXT("Overlap"));
	OverlapComp->SetSphereRadius(32.0f);
	OverlapComp->SetCollisionProfileName(TEXT("OverlapAll"));
	OverlapComp->OnComponentBeginOverlap.AddDynamic(this, &APowerUp::OnOverlapBegin);
	RootComponent = OverlapComp;
}

void APowerUp::BeginPlay()
{
	Super::BeginPlay();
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

void APowerUp::Apply(AKaveriCharacter* Player)
{
	if (!Player || !Player->Stats)
		return;

	switch (PowerUpType)
	{
	case EPowerUpType::Heal:
		Player->Heal(2);
		if (UUIManager* UI = Cast<UUIManager>(UGameplayStatics::GetActorOfClass(GetWorld(), UUIManager::StaticClass())))
			UI->ShowMessage(TEXT("HEAL +2"), 2.0f);
		break;
	case EPowerUpType::RapidFire:
		Player->Stats->bRapidFireActive = true;
		if (UUIManager* UI = Cast<UUIManager>(UGameplayStatics::GetActorOfClass(GetWorld(), UUIManager::StaticClass())))
			UI->ShowMessage(TEXT("RAPID FIRE"), 3.0f);
		GetWorldTimerManager().SetTimer(ResetTimerHandle, this, &APowerUp::ResetRapid, Duration, false);
		break;
	case EPowerUpType::SpreadShot:
		Player->Stats->bSpreadShotActive = true;
		if (UUIManager* UI = Cast<UUIManager>(UGameplayStatics::GetActorOfClass(GetWorld(), UUIManager::StaticClass())))
			UI->ShowMessage(TEXT("SPREAD SHOT"), 3.0f);
		GetWorldTimerManager().SetTimer(ResetTimerHandle, this, &APowerUp::ResetSpread, Duration, false);
		break;
	case EPowerUpType::DamageUp:
		Player->Stats->ExtraDamage += 1.0f;
		if (UUIManager* UI = Cast<UUIManager>(UGameplayStatics::GetActorOfClass(GetWorld(), UUIManager::StaticClass())))
			UI->ShowMessage(TEXT("POWER UP"), 3.0f);
		GetWorldTimerManager().SetTimer(ResetTimerHandle, this, &APowerUp::ResetDamage, Duration, false);
		break;
	case EPowerUpType::Shield:
		Player->Stats->bShieldActive = true;
		Player->Stats->ShieldEndTime = GetWorld()->GetTimeSeconds() + Duration;
		if (UUIManager* UI = Cast<UUIManager>(UGameplayStatics::GetActorOfClass(GetWorld(), UUIManager::StaticClass())))
			UI->ShowMessage(TEXT("SHIELD"), 3.0f);
		break;
	case EPowerUpType::SpeedUp:
		Player->Stats->ExtraMoveSpeed += 0.4f;
		if (UUIManager* UI = Cast<UUIManager>(UGameplayStatics::GetActorOfClass(GetWorld(), UUIManager::StaticClass())))
			UI->ShowMessage(TEXT("SPEED UP"), 3.0f);
		GetWorldTimerManager().SetTimer(ResetTimerHandle, this, &APowerUp::ResetSpeed, Duration, false);
		break;
	case EPowerUpType::Coin:
		if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
			GM->AddRaindrops(10);
		if (UUIManager* UI = Cast<UUIManager>(UGameplayStatics::GetActorOfClass(GetWorld(), UUIManager::StaticClass())))
			UI->ShowMessage(TEXT("RAINDROP +10"), 2.0f);
		break;
	}

	if (AAudioManager* AM = Cast<AAudioManager>(UGameplayStatics::GetActorOfClass(GetWorld(), AAudioManager::StaticClass())))
		AM->PlayPowerUp();
}

void APowerUp::ResetRapid()
{
	if (AKaveriCharacter* P = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
		P->Stats->bRapidFireActive = false;
}

void APowerUp::ResetSpread()
{
	if (AKaveriCharacter* P = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
		P->Stats->bSpreadShotActive = false;
}

void APowerUp::ResetDamage()
{
	if (AKaveriCharacter* P = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
		P->Stats->ExtraDamage = FMath::Max(0.0f, P->Stats->ExtraDamage - 1.0f);
}

void APowerUp::ResetSpeed()
{
	if (AKaveriCharacter* P = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
		P->Stats->ExtraMoveSpeed = FMath::Max(0.0f, P->Stats->ExtraMoveSpeed - 0.4f);
}
