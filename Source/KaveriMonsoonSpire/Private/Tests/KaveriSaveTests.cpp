#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "SkillTreeUI.h"
#include "WeaponSystem.h"
#include "Blueprint/WidgetBlueprintLibrary.h"
#include "Framework/Application/SlateApplication.h"

using KaveriPlayTests::FPlay;

namespace
{
	USkillTreeUI* SkillTree()
	{
		TArray<UUserWidget*> Found;
		UWidgetBlueprintLibrary::GetAllWidgetsOfClass(FPlay::World(), Found, USkillTreeUI::StaticClass(), true); // only one that is on screen
		return Found.Num() > 0 ? Cast<USkillTreeUI>(Found[0]) : nullptr;
	}

	// Menus get their keys from the interface, not from the player controller
	void TapMenuKey(const FKey& Key)
	{
		const FKeyEvent Event(Key, FModifierKeysState(), 0, false, 0, 0);
		FSlateApplication::Get().ProcessKeyDownEvent(Event);
		FSlateApplication::Get().ProcessKeyUpEvent(Event);
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBuySkillTest, "Kaveri.Play.BuySkill", KaveriPlayTests::Flags)
bool FKaveriBuySkillTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([this]()
	{
		TestEqual(TEXT("A new game starts with no raindrops"), FPlay::Game()->Raindrops, 0);
		FPlay::Game()->AddRaindrops(24);
	});
	P->Tap(EKeys::T);
	P->Until(TEXT("the skill tree shows"), 1.0f, []() { return SkillTree() != nullptr; });
	P->Wait(0.2f);

	P->Do([]() { TapMenuKey(EKeys::Gamepad_FaceButton_Bottom); });
	P->Wait(0.2f);
	P->Do([this]()
	{
		TestTrue(TEXT("The controller buys the first skill"), SkillTree()->IsOwned(0));
		TestEqual(TEXT("It costs 10 raindrops"), FPlay::Game()->Raindrops, 14);
		TestFalse(TEXT("It can't be bought twice"), SkillTree()->BuySkill(0));
		TestFalse(TEXT("A skill she can't afford is refused"), SkillTree()->BuySkill(1));
		FPlay::Game()->AddRaindrops(11);
		TestFalse(TEXT("A skill that needs another one first is refused"), SkillTree()->BuySkill(4));
		TestEqual(TEXT("Refused skills cost nothing"), FPlay::Game()->Raindrops, 25);
	});
	P->Tap(EKeys::T);
	P->Do([this]() { TestTrue(TEXT("The skill tree closes"), SkillTree() == nullptr); });

	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 110.0f, false);
	P->Tap(EKeys::Z);
	P->Until(TEXT("the blade hurts an enemy"), 1.5f, [P]() { return P->Enemy->CurrentHealth < 5; });
	P->Do([this, P]() { TestEqual(TEXT("Blade Mastery adds 1 damage straight away"), P->Enemy->CurrentHealth, 3); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSaveTest, "Kaveri.Play.ProgressIsSaved", KaveriPlayTests::Flags)
bool FKaveriSaveTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	for (const TCHAR* Id : {TEXT("blade"), TEXT("iron"), TEXT("step"), TEXT("shield"), TEXT("arch")})
	{
		P->OwnSkill(Id);
	}
	P->Do([]()
	{
		FPlay::Game()->UnlockNextLevel();
		FPlay::Game()->AddRaindrops(33); // after the last purchase, so only leaving the game can save it
	});

	P->QuitAndPlayAgain();
	P->Do([this]()
	{
		TestEqual(TEXT("She keeps her raindrops"), FPlay::Game()->Raindrops, 33);
		TestEqual(TEXT("The next level stays unlocked"), FPlay::Game()->MaxLevelUnlocked, 2);
		TestTrue(TEXT("She keeps her skills"), FPlay::Game()->IsSkillOwned(TEXT("blade")));
		TestFalse(TEXT("She has only the skills she bought"), FPlay::Game()->IsSkillOwned(TEXT("rapid")));
		TestEqual(TEXT("Iron Skin gives two more hearts"), FPlay::Kaveri()->GetCurrentHp(), 6);

		FPlay::Kaveri()->TakeKaveriDamage(1);
		TestEqual(TEXT("The shield takes the first hit"), FPlay::Kaveri()->GetCurrentHp(), 6);
		FPlay::Kaveri()->InvulnTimer = 0.0f;
		FPlay::Kaveri()->TakeKaveriDamage(1);
		TestEqual(TEXT("The second hit hurts"), FPlay::Kaveri()->GetCurrentHp(), 5);
	});
	P->Wait(1.0f); // the hit knocks her back

	P->Press(EKeys::D);
	P->Wait(0.6f);
	P->Do([this]() { TestNearlyEqual(TEXT("Monsoon Step makes her 20% faster"), FPlay::Kaveri()->GetVelocity().X, 576.0, 10.0); });
	P->Release(EKeys::D);
	P->Wait(0.5f);
	P->Do([]() { FPlay::Kaveri()->StartLevelAt(FVector(0.0f, 0.0f, KaveriPlayTests::FloorZ + 120.0f)); });
	P->Wait(0.5f);

	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 110.0f, false);
	P->Tap(EKeys::Z);
	P->Until(TEXT("the blade hurts an enemy"), 1.5f, [P]() { return P->Enemy->CurrentHealth < 5; });
	P->Do([this, P]() { TestEqual(TEXT("Blade Mastery and Archmage make 1 damage into 3"), P->Enemy->CurrentHealth, 2); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriRangedSkillsTest, "Kaveri.Play.RangedSkills", KaveriPlayTests::Flags)
bool FKaveriRangedSkillsTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	// Applied when she spawns, as they are for a returning player
	for (const TCHAR* Id : {TEXT("rapid"), TEXT("pierce"), TEXT("spread"), TEXT("wlotus")})
	{
		P->OwnSkill(Id);
	}
	P->QuitAndPlayAgain();
	P->Do([this]()
	{
		TestNearlyEqual(TEXT("Rapid Draw shortens the wait between shots"), FPlay::Kaveri()->Stats->GetFireRateMultiplier(), 1.0f / 1.2f, 0.001f);
	});

	// With Spread Shot the shuriken throws three, and the middle one flies straight through both enemies
	TSharedRef<TWeakObjectPtr<AKaveriEnemy>> Near = MakeShared<TWeakObjectPtr<AKaveriEnemy>>();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 220.0f, false);
	P->Do([P, Near]() { *Near = P->Enemy; });
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 400.0f, false);
	P->Tap(EKeys::Three);
	P->Tap(EKeys::Z);
	P->Until(TEXT("a shuriken goes through the first enemy and hurts the second"), 2.0f, [P]() { return P->Enemy->CurrentHealth < 5; });
	P->Do([this, Near]() { TestTrue(TEXT("The first enemy is hurt too"), (*Near)->CurrentHealth < 5); });
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
