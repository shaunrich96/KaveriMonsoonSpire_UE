#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "EngineUtils.h"
#include "LevelLoader.h"
#include "LevelRegions.h"
#include "LevelWeather.h"
#include "PaperSprite.h"

using KaveriPlayTests::FPlay;

namespace
{
	ALevelWeather* Weather()
	{
		ALevelWeather* Only = nullptr;
		for (TActorIterator<ALevelWeather> It(FPlay::World()); It; ++It)
		{
			if (Only)
				return nullptr; // the one of the level before should be gone
			Only = *It;
		}
		return Only;
	}

	bool IsIn(EWeatherPhase Phase) { return Weather() && Weather()->GetPhase() == Phase; }
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriWeatherListTest, "Kaveri.Play.EveryPlaceHasWeather", KaveriPlayTests::Flags)
bool FKaveriWeatherListTest::RunTest(const FString& Parameters)
{
	const auto Check = [this](const FLevelRegion& Region)
	{
		const TArray<FWeatherSpell> Spells = LevelWeathers::Of(Region.Name);
		TestTrue(Region.Name.ToString() + TEXT(" has weather"), Spells.Num() > 0);
		TSet<EWeather> Kinds;
		for (const FWeatherSpell& Spell : Spells)
		{
			Kinds.Add(Spell.Kind);
			TestTrue(Region.Name.ToString() + TEXT(" has weather that can build up"), Spell.Least >= 0.0f && Spell.Least < 1.0f);
		}
		TestEqual(Region.Name.ToString() + TEXT(" has no kind twice"), Kinds.Num(), Spells.Num());
	};
	for (int32 Index = 0; Index < LevelRegions::Num(); ++Index)
	{
		Check(LevelRegions::Get(Index));
		Check(LevelRegions::In(EClimbPlace::Sanctum, Index));
	}
	Check(LevelRegions::In(EClimbPlace::Courtyard, 0));
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriWeatherTest, "Kaveri.Play.WeatherBuildsUpAndPasses", KaveriPlayTests::Flags)
bool FKaveriWeatherTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	TSharedRef<EWeather> First = MakeShared<EWeather>(EWeather::Count);
	TSharedRef<float> CalmAmount = MakeShared<float>(0.0f);
	TSharedRef<int32> CalmSprites = MakeShared<int32>(0);
	P->Start();
	P->Do([]() { TActorIterator<ALevelLoader>(FPlay::World())->LoadLevel(3); }); // rain and mist
	P->Until(TEXT("the level has one weather"), 2.0f, []() { return Weather() != nullptr; });
	P->Wait(0.2f);
	P->Do([=, this]()
	{
		FPlay::Kaveri()->InvulnTimer = 1000.0f;
		TestTrue(TEXT("It starts calm"), IsIn(EWeatherPhase::Calm));
		*First = Weather()->GetKind();
		*CalmAmount = Weather()->GetAmount(*First);
		*CalmSprites = Weather()->CountSprites(*First);
		TestTrue(TEXT("The art of the weather is imported"), LoadObject<UPaperSprite>(nullptr, TEXT("/Game/Weather/Frames/Weather_RainFar_00.Weather_RainFar_00")) != nullptr);
		TestTrue(TEXT("Some of it is always there in this place"), *CalmAmount > 0.0f && Weather()->CountSprites() > 0);
	});
	P->Until(TEXT("it builds up by itself"), 15.0f, []() { return IsIn(EWeatherPhase::Full); });
	P->Wait(0.1f);
	P->Do([=, this]()
	{
		TestEqual(TEXT("All of it is there"), Weather()->GetAmount(*First), 1.0f, 0.01f);
		TestTrue(TEXT("More is drawn than in the calm"), Weather()->CountSprites(*First) > *CalmSprites);
		Weather()->SkipToNextPhase();
	});
	P->Until(TEXT("it passes"), 10.0f, []() { return IsIn(EWeatherPhase::Calm); });
	P->Do([=, this]()
	{
		TestEqual(TEXT("It is as calm as before"), Weather()->GetAmount(*First), *CalmAmount, 0.02f);
		TestTrue(TEXT("Another kind comes next"), Weather()->GetKind() != *First);
		TActorIterator<ALevelLoader>(FPlay::World())->LoadLevel(0);
	});
	P->Wait(0.2f);
	P->Do([this]()
	{
		TestTrue(TEXT("The next level has its own weather, and only that"), Weather() && IsIn(EWeatherPhase::Calm) && Weather()->GetAmount(EWeather::Rain) == 0.0f);
	});
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
