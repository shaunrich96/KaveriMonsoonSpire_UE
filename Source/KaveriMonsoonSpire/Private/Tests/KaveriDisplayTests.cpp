#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "KaveriBoss.h"
#include "KaveriHUD.h"
#include "PowerUp.h"
#include "PaperFlipbookComponent.h"

using KaveriPlayTests::FPlay;

namespace
{
	APowerUp* DropBeside(EPowerUpType Type, float X)
	{
		const FTransform Place(FVector(X, 0.0f, FPlay::Kaveri()->GetActorLocation().Z));
		APowerUp* Item = FPlay::World()->SpawnActorDeferred<APowerUp>(APowerUp::StaticClass(), Place, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
		Item->PowerUpType = Type;
		Item->FinishSpawning(Place);
		return Item;
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPickupArtTest, "Kaveri.Play.PickupsHaveArt", KaveriPlayTests::Flags)
bool FKaveriPickupArtTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([this]()
	{
		const UEnum* Types = StaticEnum<EPowerUpType>();
		for (int32 i = 0; i < Types->NumEnums() - 1; ++i) // the last one is Unreal's own
		{
			const APowerUp* Item = DropBeside((EPowerUpType)Types->GetValueByIndex(i), 600.0f + 100.0f * i);
			TestNotNull(*(TEXT("There is a picture for ") + Types->GetNameStringByIndex(i)), Item->Sprite->GetFlipbook());
			TestFalse(TEXT("The plain shape is hidden"), Item->Placeholder->IsVisible());
		}
	});
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPowerUpClockTest, "Kaveri.Play.PowerUpTimeLeft", KaveriPlayTests::Flags)
bool FKaveriPowerUpClockTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	for (EPowerUpType Type : {EPowerUpType::Shield, EPowerUpType::RapidFire})
	{
		P->Do([this, Type]()
		{
			TestEqual(TEXT("Nothing is left before the pickup"), FPlay::Kaveri()->GetPowerUpShare(Type), 0.0f);
			DropBeside(Type, FPlay::Kaveri()->GetActorLocation().X);
		});
		P->Wait(3.0f); // half of its six seconds
		P->Do([this, Type]() { TestNearlyEqual(TEXT("Half is left at half time"), FPlay::Kaveri()->GetPowerUpShare(Type), 0.5f, 0.05f); });
		P->Wait(3.2f);
		P->Do([this, Type]() { TestEqual(TEXT("Nothing is left at the end"), FPlay::Kaveri()->GetPowerUpShare(Type), 0.0f); });
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossBarTest, "Kaveri.Play.BossHealthBar", KaveriPlayTests::Flags)
bool FKaveriBossBarTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	auto Shown = []() { return Cast<AKaveriHUD>(FPlay::Controller()->GetHUD())->GetShownBoss(); };

	P->Start();
	P->Do([this, Shown]() { TestNull(TEXT("There is no bar without a boss"), Shown()); });
	P->SpawnEnemy(AKaveriBoss::StaticClass(), 500.0f, true);
	P->Until(TEXT("the bar shows the boss she is fighting"), 3.0f, [P, Shown]() { return Shown() && Shown() == P->Enemy.Get(); });
	P->Do([P]()
	{
		AKaveriBoss* Boss = CastChecked<AKaveriBoss>(P->Enemy.Get());
		Boss->bIsTransitioning = false;
		Boss->ApplyHit(Boss->CurrentHealth, FVector::ForwardVector, 0.0f);
	});
	P->Until(TEXT("the bar goes away after the boss is beaten"), 6.0f, [Shown]() { return Shown() == nullptr; });

	// What counts is the screen, not where in its arena the boss is
	P->SpawnEnemy(AKaveriBoss::StaticClass(), 3000.0f, false);
	P->Wait(0.5f);
	P->Do([this, P, Shown]()
	{
		TestNull(TEXT("There is no bar for a boss out of sight"), Shown());
		P->Enemy->SetActorTickEnabled(true);
		P->Enemy->SetActorLocation(FPlay::Kaveri()->GetActorLocation() + FVector(780.0f, 0.0f, 100.0f));
	});
	P->Until(TEXT("the bar shows as soon as the boss is in frame"), 0.2f, [P, Shown]() { return Shown() && Shown() == P->Enemy.Get(); });
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
