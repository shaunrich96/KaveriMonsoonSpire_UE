#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Bullet.h"
#include "EnemyRoster.h"
#include "KaveriBosses.h"
#include "LevelTiles.h"
#include "PaperFlipbookComponent.h"
#include "Components/CapsuleComponent.h"
#include "EngineUtils.h"
#include "PowerUp.h"
#include "WeaponSystem.h"

using KaveriPlayTests::FPlay;

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriWalkTest, "Kaveri.Play.Walk", KaveriPlayTests::Flags)
bool FKaveriWalkTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	P->Press(EKeys::D);
	P->Wait(0.6f);
	P->Do([this]()
	{
		TestTrue(TEXT("D moves her right"), FPlay::Kaveri()->GetActorLocation().X > 100.0f);
		TestNearlyEqual(TEXT("She reaches her walk speed"), FPlay::Kaveri()->GetVelocity().X, 480.0, 10.0);
		TestTrue(TEXT("She faces right"), FPlay::Kaveri()->bFacingRight);
		TestTrue(TEXT("The run animation plays"), FPlay::Kaveri()->CurrentAnim == EKaveriAnim::Sprint);
	});
	P->Release(EKeys::D);
	P->Wait(0.5f);
	P->Do([this]()
	{
		TestNearlyEqual(TEXT("She stops when the key is let go"), FPlay::Kaveri()->GetVelocity().X, 0.0, 1.0);
	});

	P->Press(EKeys::A);
	P->Wait(0.6f);
	P->Do([this]()
	{
		TestNearlyEqual(TEXT("A walks her left"), FPlay::Kaveri()->GetVelocity().X, -480.0, 10.0);
		TestFalse(TEXT("She faces left"), FPlay::Kaveri()->bFacingRight);
	});
	P->Release(EKeys::A);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriJumpTest, "Kaveri.Play.Jump", KaveriPlayTests::Flags)
bool FKaveriJumpTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	P->Do([P]() { P->StartZ = FPlay::Kaveri()->GetActorLocation().Z; });
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("the space bar lifts her off the floor"), 0.5f, []() { return !FPlay::OnGround(); });
	P->Until(TEXT("she lands again"), 3.0f, [P]()
	{
		P->PeakZ = FMath::Max(P->PeakZ, static_cast<float>(FPlay::Kaveri()->GetActorLocation().Z));
		return FPlay::OnGround();
	});
	P->Do([this, P]()
	{
		const float Height = P->PeakZ - P->StartZ;
		TestTrue(FString::Printf(TEXT("The jump is high enough to be useful, over 100 (was %.0f)"), Height), Height > 100.0f);
	});
	P->Wait(0.3f);
	P->Do([this]() { TestTrue(TEXT("One press gives one jump"), FPlay::OnGround()); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriDoubleJumpTest, "Kaveri.Play.DoubleJump", KaveriPlayTests::Flags)
bool FKaveriDoubleJumpTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	const auto Rise = [P]()
	{
		P->PeakZ = FMath::Max(P->PeakZ, static_cast<float>(FPlay::Kaveri()->GetActorLocation().Z) - P->StartZ);
		return FPlay::Kaveri()->GetVelocity().Z <= 0.0f;
	};
	TSharedRef<float> First = MakeShared<float>(0.0f);
	P->Do([P]() { P->StartZ = FPlay::Kaveri()->GetActorLocation().Z; });
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("the first jump reaches its top"), 2.0f, Rise);
	P->Do([P, First]() { *First = P->PeakZ; });
	P->Tap(EKeys::W);
	P->Do([this]()
	{
		TestTrue(TEXT("A second press in the air jumps again"), FPlay::Kaveri()->GetVelocity().Z > 900.0f);
		TestTrue(TEXT("She somersaults"), FPlay::Kaveri()->CurrentAnim == EKaveriAnim::JumpSummersaultForward);
	});
	P->Until(TEXT("the second jump reaches its top"), 2.0f, Rise);
	P->Do([this, P, First]()
	{
		TestTrue(FString::Printf(TEXT("The second jump rises further (%.0f) than the first (%.0f)"), P->PeakZ - *First, *First), P->PeakZ > 2.0f * *First);
	});
	P->Tap(EKeys::SpaceBar);
	P->Do([this]()
	{
		TestTrue(TEXT("There is no third jump"), FPlay::Kaveri()->GetVelocity().Z < 0.0f);
		TestFalse(TEXT("She still spins at the top"), FPlay::Kaveri()->IsSpinning());
		TestTrue(TEXT("She keeps the end of the somersault"), FPlay::Kaveri()->CurrentAnim == EKaveriAnim::JumpSummersaultForward && !FPlay::Kaveri()->Sprite->IsPlaying());
	});
	P->Until(TEXT("she lands"), 3.0f, []() { return FPlay::OnGround(); });
	P->Wait(0.5f);
	P->Tap(EKeys::SpaceBar);
	P->Wait(0.2f);
	P->Tap(EKeys::SpaceBar);
	P->Do([this]() { TestTrue(TEXT("Landing gives it back"), FPlay::Kaveri()->GetVelocity().Z > 1000.0f); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriDashTest, "Kaveri.Play.Dash", KaveriPlayTests::Flags)
bool FKaveriDashTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	// However she moves before and during it, each dash goes equally far, equally fast and level
	const auto Measure = [this, P](const TCHAR* What, double Distance)
	{
		TSharedRef<int32> Frames = MakeShared<int32>(0);
		P->Do([P, Frames]()
		{
			P->StartX = FPlay::Kaveri()->GetActorLocation().X;
			P->StartZ = FPlay::Kaveri()->GetActorLocation().Z;
			*Frames = 0;
			FPlay::SendKey(EKeys::LeftShift, IE_Pressed);
			FPlay::SendKey(EKeys::LeftShift, IE_Released);
		});
		P->Until(TEXT("the dash starts"), 0.1f, []() { return FPlay::Kaveri()->bIsDashing; });
		P->Until(TEXT("the dash ends by itself"), 0.5f, [Frames]() { ++*Frames; return !FPlay::Kaveri()->bIsDashing; });
		P->Do([this, P, Frames, What = FString(What), Distance]()
		{
			// Up to three frames of her own movement show at the ends
			const FVector Now = FPlay::Kaveri()->GetActorLocation();
			TestNearlyEqual(What + TEXT(": distance"), Now.X - P->StartX, Distance, 25.0);
			TestNearlyEqual(What + TEXT(": height"), Now.Z, static_cast<double>(P->StartZ), 45.0);
			TestNearlyEqual(What + TEXT(": frames"), static_cast<double>(*Frames), 15.0, 2.0);
		});
		P->Until(TEXT("she lands"), 3.0f, []() { return FPlay::OnGround(); });
		P->Wait(0.6f);
	};
	const auto Back = [P]() { P->Do([]() { FPlay::Kaveri()->StartLevelAt(FVector(0.0f, 0.0f, KaveriPlayTests::FloorZ + 90.0f)); }); P->Wait(0.3f); };

	Measure(TEXT("Standing"), 400.0);
	P->Do([this]() { TestNearlyEqual(TEXT("She stops where it ends"), FPlay::Kaveri()->GetVelocity().X, 0.0, 1.0); });
	P->Press(EKeys::A);
	P->Wait(0.1f);
	P->Release(EKeys::A);
	P->Wait(0.3f);
	Measure(TEXT("Standing, to the left"), -400.0);
	P->Press(EKeys::D);
	P->Wait(0.5f);
	Measure(TEXT("Running right"), 400.0);
	P->Release(EKeys::D);
	P->Press(EKeys::A);
	P->Wait(0.8f);
	Measure(TEXT("Running left"), -400.0);
	P->Release(EKeys::A);
	Back();

	// Turning round in the same moment
	P->Press(EKeys::D);
	P->Wait(0.5f);
	P->Release(EKeys::D);
	P->Press(EKeys::A);
	Measure(TEXT("Turning left"), -400.0);
	P->Release(EKeys::A);
	Back();

	P->Tap(EKeys::SpaceBar);
	Measure(TEXT("Rising"), -400.0);
	Back();
	P->Tap(EKeys::SpaceBar);
	P->Wait(0.8f);
	Measure(TEXT("Falling"), -400.0);
	Back();

	P->Do([]() { FPlay::Kaveri()->StartTimedPowerUp(EPowerUpType::SpeedUp, 30.0f); });
	Measure(TEXT("With Speed Up"), -500.0);

	P->Do([]() { FPlay::Kaveri()->StartLevelAt(FVector(0.0f, 0.0f, KaveriPlayTests::FloorZ + 90.0f)); });
	P->Wait(0.3f);
	P->Tap(EKeys::LeftShift);
	P->Until(TEXT("the dash is over"), 0.5f, []() { return !FPlay::Kaveri()->bIsDashing; });
	P->Tap(EKeys::LeftShift);
	P->Do([this]() { TestFalse(TEXT("She can't dash again straight away"), FPlay::Kaveri()->bIsDashing); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriDashThroughTest, "Kaveri.Play.DashBreaksAndPasses", KaveriPlayTests::Flags)
bool FKaveriDashThroughTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	TSharedRef<TArray<TWeakObjectPtr<AActor>>> Props = MakeShared<TArray<TWeakObjectPtr<AActor>>>();
	P->Do([Props]()
	{
		// A wall two blocks high with a pot behind it, all within one dash, and a wall further off
		for (const FVector& Place : { FVector(200.0, 0.0, 50.0), FVector(200.0, 0.0, 150.0), FVector(900.0, 0.0, 50.0) })
		{
			Props->Add(FPlay::World()->SpawnActor<ABreakableWall>(Place + FVector(0.0, 0.0, KaveriPlayTests::FloorZ), FRotator::ZeroRotator));
		}
		Props->Add(FPlay::World()->SpawnActor<APot>(FVector(320.0, 0.0, KaveriPlayTests::FloorZ + 50.0), FRotator::ZeroRotator));
	});
	P->Tap(EKeys::LeftShift);
	P->Until(TEXT("the dash ends"), 0.5f, []() { return !FPlay::Kaveri()->bIsDashing; });
	P->Do([this, Props]()
	{
		TestFalse(TEXT("The dash breaks the wall"), (*Props)[0].IsValid() || (*Props)[1].IsValid());
		TestFalse(TEXT("The dash breaks the pot"), (*Props)[3].IsValid());
		TestTrue(TEXT("A wall out of reach stays"), (*Props)[2].IsValid());
		TestNearlyEqual(TEXT("They don't slow her down"), FPlay::Kaveri()->GetActorLocation().X, 400.0, 25.0);
	});
	P->Wait(0.5f);

	P->Do([]() { FPlay::Kaveri()->StartLevelAt(FVector(-1500.0f, 0.0f, KaveriPlayTests::FloorZ + 90.0f)); });
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), -1300.0f, false);
	P->Wait(0.3f);
	P->Tap(EKeys::LeftShift);
	P->Until(TEXT("the second dash ends"), 0.5f, []() { return !FPlay::Kaveri()->bIsDashing; });
	P->Do([this]()
	{
		TestNearlyEqual(TEXT("Enemies don't stop her"), FPlay::Kaveri()->GetActorLocation().X, -1100.0, 25.0);
		TestEqual(TEXT("They don't hurt her on the way"), FPlay::Kaveri()->GetCurrentHp(), 4);
	});
	P->Press(EKeys::A);
	P->Wait(0.8f);
	P->Do([this, P]() { TestTrue(TEXT("Afterwards an enemy is solid again"), FPlay::Kaveri()->GetActorLocation().X > P->Enemy->GetActorLocation().X); });
	P->Release(EKeys::A);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriCrouchTest, "Kaveri.Play.Crouch", KaveriPlayTests::Flags)
bool FKaveriCrouchTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	const auto Height = []() { return 2.0f * FPlay::Kaveri()->GetCapsuleComponent()->GetScaledCapsuleHalfHeight(); };
	for (const FKey& Key : { EKeys::S, EKeys::LeftControl })
	{
		const FString Name = Key.ToString();
		TSharedRef<double> View = MakeShared<double>(0.0);
		P->Do([View]() { *View = FPlay::View().Z; });
		P->Press(Key);
		P->Wait(0.3f);
		P->Do([this, Name, View, Height]()
		{
			TestTrue(Name + TEXT(" makes her crouch"), FPlay::Kaveri()->CurrentAnim == EKaveriAnim::Crouch);
			TestNearlyEqual(Name + TEXT(": shots pass over her"), Height(), 116.0f, 1.0f);
			TestNearlyEqual(Name + TEXT(": the view stays level"), FPlay::View().Z, *View, 2.0);
			const double Feet = FPlay::Kaveri()->Sprite->GetComponentLocation().Z - KaveriPlayTests::FloorZ;
			TestNearlyEqual(Name + TEXT(": her feet stay on the floor"), Feet, 0.0, 4.0);
		});
		P->Release(Key);
		P->Wait(0.3f);
		P->Do([this, Name, Height]() { TestNearlyEqual(Name + TEXT(": she stands up again"), Height(), 176.0f, 1.0f); });
	}

	P->Press(EKeys::S);
	P->Press(EKeys::D);
	P->Wait(0.5f);
	P->Do([this]()
	{
		TestNearlyEqual(TEXT("She creeps forward"), FPlay::Kaveri()->GetVelocity().X, 130.0, 5.0);
		TestTrue(TEXT("The crouched walk plays"), FPlay::Kaveri()->CurrentAnim == EKaveriAnim::CrouchWalk);
	});
	P->Release(EKeys::D);
	P->Tap(EKeys::SpaceBar);
	P->Do([this]() { TestTrue(TEXT("She can jump out of a crouch"), FPlay::Kaveri()->GetVelocity().Z > 900.0f); });
	P->Until(TEXT("she lands in a crouch"), 3.0f, []() { return FPlay::Kaveri()->IsCrouched(); });
	P->Tap(EKeys::LeftShift);
	P->Do([this]() { TestTrue(TEXT("She can dash out of a crouch"), FPlay::Kaveri()->bIsDashing && !FPlay::Kaveri()->IsCrouched()); });
	P->Wait(0.6f);

	// The blade is swung standing, the bow is shot from one knee
	P->Tap(EKeys::LeftMouseButton);
	P->Do([this]() { TestFalse(TEXT("She stands up for the blade"), FPlay::Kaveri()->IsCrouched()); });
	P->Until(TEXT("she ducks again after it"), 1.5f, []() { return FPlay::Kaveri()->IsCrouched(); });
	P->OwnSkill(TEXT("wbow"));
	P->Tap(EKeys::Two);
	P->Do([P]() { P->StartX = FPlay::Kaveri()->GetActorLocation().X; });
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 900.0f, false);
	P->Tap(EKeys::LeftMouseButton);
	P->Do([this]() { TestTrue(TEXT("She stays down for the bow"), FPlay::Kaveri()->IsCrouched()); });
	P->Until(TEXT("an arrow from the crouch hits"), 2.0f, [P]() { return P->Enemy->CurrentHealth < 5; });
	P->Release(EKeys::S);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriSprintTest, "Kaveri.Play.HoldDashToSprint", KaveriPlayTests::Flags)
bool FKaveriSprintTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	const auto Sprints = [this, P](const TCHAR* What, float Speed)
	{
		P->Do([this, What = FString(What), Speed]()
		{
			TestNearlyEqual(What + TEXT(": her speed"), FPlay::Kaveri()->GetVelocity().X, static_cast<double>(Speed), 20.0);
			TestTrue(What + TEXT(": the trail shows only while she sprints"), FPlay::Kaveri()->AfterImages[0]->IsVisible() == (FMath::Abs(Speed) > 600.0f));
		});
	};
	P->Press(EKeys::LeftShift);
	P->Wait(0.8f);
	P->Do([this]() { TestFalse(TEXT("The dash itself is over"), FPlay::Kaveri()->bIsDashing); });
	Sprints(TEXT("Holding only dash"), 720.0f);
	P->Press(EKeys::A);
	P->Wait(0.8f);
	Sprints(TEXT("Turning round"), -720.0f);

	P->Tap(EKeys::SpaceBar);
	P->Wait(0.3f);
	P->Do([this]()
	{
		TestFalse(TEXT("She can jump out of it"), FPlay::OnGround());
		TestTrue(TEXT("A sprinting jump keeps its speed"), FPlay::Kaveri()->GetVelocity().X < -680.0f);
	});
	P->Until(TEXT("she lands"), 3.0f, []() { return FPlay::OnGround(); });
	P->Wait(0.05f);
	Sprints(TEXT("Straight after landing"), -720.0f);

	P->Release(EKeys::LeftShift);
	P->Wait(0.5f);
	Sprints(TEXT("Letting go of dash"), -480.0f);
	P->Release(EKeys::A);
	P->Wait(0.5f);
	Sprints(TEXT("Letting go of everything"), 0.0f);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriAirDashTest, "Kaveri.Play.AirDash", KaveriPlayTests::Flags)
bool FKaveriAirDashTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	// High enough to still be falling after the dash cooldown
	auto DropHer = [P]()
	{
		P->Do([]() { FPlay::Kaveri()->StartLevelAt(FVector(0.0f, 0.0f, KaveriPlayTests::FloorZ + 2500.0f)); });
		P->Wait(0.1f);
	};

	DropHer();
	P->Tap(EKeys::LeftShift);
	P->Do([this]() { TestTrue(TEXT("She can dash in the air"), FPlay::Kaveri()->bIsDashing); });
	P->Wait(0.6f);
	P->Tap(EKeys::LeftShift);
	P->Do([this]()
	{
		TestFalse(TEXT("She is still in the air for the second try"), FPlay::OnGround());
		TestFalse(TEXT("She only gets one dash per jump"), FPlay::Kaveri()->bIsDashing);
	});
	P->Until(TEXT("she lands"), 3.0f, []() { return FPlay::OnGround(); });
	P->Wait(0.6f);

	DropHer();
	P->Tap(EKeys::LeftShift);
	P->Do([this]() { TestTrue(TEXT("Landing gives the air dash back"), FPlay::Kaveri()->bIsDashing); });
	P->Until(TEXT("she lands from that"), 3.0f, []() { return FPlay::OnGround(); });
	P->Wait(0.6f);

	// Off the end of a ledge: the ground dash is the one dash she has
	P->Do([]()
	{
		FPlay::World()->SpawnActor<ALevelTile>(FVector(2000.0f, 0.0f, KaveriPlayTests::FloorZ + 2000.0f), FRotator::ZeroRotator);
		FPlay::Kaveri()->StartLevelAt(FVector(2000.0f, 0.0f, KaveriPlayTests::FloorZ + 2145.0f));
	});
	P->Until(TEXT("she stands on the ledge"), 1.0f, []() { return FPlay::OnGround(); });
	P->Wait(0.3f);
	P->Tap(EKeys::LeftShift);
	P->Wait(0.6f);
	P->Do([this]() { TestFalse(TEXT("The dash took her off the ledge"), FPlay::OnGround()); });
	P->Tap(EKeys::LeftShift);
	P->Do([this]() { TestFalse(TEXT("She has to land before she dashes again"), FPlay::Kaveri()->bIsDashing); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriMeleeTest, "Kaveri.Play.VeenaBlade", KaveriPlayTests::Flags)
bool FKaveriMeleeTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 110.0f, false);
	P->Tap(EKeys::Z);
	P->Do([this]() { TestTrue(TEXT("The attack animation plays"), FPlay::Kaveri()->CurrentAnim == EKaveriAnim::Attack); });
	P->Until(TEXT("Z hurts an enemy beside her"), 1.5f, [P]() { return P->Enemy->CurrentHealth < 5; });
	P->Wait(0.5f);
	P->Do([this, P]() { TestEqual(TEXT("One press does one hit of 1 damage"), P->Enemy->CurrentHealth, 4); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBowTest, "Kaveri.Play.ThunderBow", KaveriPlayTests::Flags)
bool FKaveriBowTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->OwnSkill(TEXT("wbow"));
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 400.0f, false);
	P->Tap(EKeys::Two);
	P->Do([P]() { P->Enemy->CurrentHealth = 50; });
	P->Wait(1.2f); // the first attack right after a switch is stronger
	P->Tap(EKeys::Z);
	P->Until(TEXT("an arrow reaches an enemy further off"), 2.0f, [P]() { return P->Enemy->CurrentHealth < 50; });
	P->Wait(0.5f);
	P->Do([this, P]() { TestEqual(TEXT("Three arrows do 2 damage each, once"), P->Enemy->CurrentHealth, 44); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriWeaponKeysTest, "Kaveri.Play.WeaponKeys", KaveriPlayTests::Flags)
bool FKaveriWeaponKeysTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	P->Tap(EKeys::Two);
	P->Do([this]()
	{
		TestTrue(TEXT("A weapon she hasn't bought stays locked"), FPlay::Kaveri()->WeaponSystem->CurrentWeapon == EWeaponType::VeenaBlade);
	});
	P->OwnSkill(TEXT("wbow"));
	P->OwnSkill(TEXT("wlotus"));

	// Ends on 1, because she already holds that weapon at the start
	const TArray<TPair<FKey, EWeaponType>> Keys = {
		{EKeys::Two, EWeaponType::ThunderBow},
		{EKeys::Three, EWeaponType::LotusShuriken},
		{EKeys::One, EWeaponType::VeenaBlade},
	};
	for (const TPair<FKey, EWeaponType>& Pair : Keys)
	{
		P->Tap(Pair.Key);
		P->Do([this, Pair]()
		{
			TestTrue(FString::Printf(TEXT("Key %s picks its weapon"), *Pair.Key.ToString()), FPlay::Kaveri()->WeaponSystem->CurrentWeapon == Pair.Value);
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPauseTest, "Kaveri.Play.PauseAndSkillTree", KaveriPlayTests::Flags)
bool FKaveriPauseTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	const TArray<TPair<FKey, EGameState>> Keys = {
		{EKeys::Escape, EGameState::Paused},
		{EKeys::T, EGameState::SkillTree},
	};
	for (const TPair<FKey, EGameState>& Pair : Keys)
	{
		const FString Name = Pair.Key.ToString();
		P->Tap(Pair.Key);
		P->Do([this, Pair, Name]()
		{
			TestTrue(Name + TEXT(" opens its screen"), FPlay::Game()->CurrentGameState == Pair.Value);
			TestTrue(Name + TEXT(" stops the game"), FPlay::World()->IsPaused());
		});
		P->Tap(Pair.Key);
		P->Do([this, Pair, Name]()
		{
			TestFalse(Name + TEXT(" closes its screen again"), FPlay::Game()->CurrentGameState == Pair.Value);
			TestFalse(Name + TEXT(" lets the game go on"), FPlay::World()->IsPaused());
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriPowerUpTest, "Kaveri.Play.TimedPowerUps", KaveriPlayTests::Flags)
bool FKaveriPowerUpTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();

	auto PickUpAll = [P]()
	{
		P->Do([]()
		{
			for (EPowerUpType Type : {EPowerUpType::RapidFire, EPowerUpType::SpreadShot, EPowerUpType::DamageUp, EPowerUpType::SpeedUp})
			{
				FPlay::Kaveri()->StartTimedPowerUp(Type, 1.0f);
			}
		});
	};
	auto CheckActive = [this, P](const TCHAR* When, bool bActive)
	{
		P->Do([this, When = FString(When), bActive]()
		{
			const UPlayerStats* Stats = FPlay::Kaveri()->Stats;
			TestEqual(TEXT("Rapid Fire ") + When, Stats->bRapidFireActive, bActive);
			TestEqual(TEXT("Spread Shot ") + When, Stats->bSpreadShotActive, bActive);
			TestEqual(TEXT("Damage Up ") + When, Stats->ExtraDamage, bActive ? 1.0f : 0.0f);
			TestEqual(TEXT("Speed Up ") + When, Stats->ExtraMoveSpeed, bActive ? 0.4f : 0.0f);
		});
	};

	PickUpAll();
	CheckActive(TEXT("starts"), true);
	P->Wait(0.6f);
	PickUpAll();
	CheckActive(TEXT("doesn't stack"), true);
	P->Wait(0.7f);
	CheckActive(TEXT("lasts longer after a second pickup"), true);
	P->Wait(0.6f);
	CheckActive(TEXT("ends"), false);
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriEnemyFightTest, "Kaveri.Play.EnemyChasesAndDefeatsHer", KaveriPlayTests::Flags)
bool FKaveriEnemyFightTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->SpawnEnemy(AKaveriEnemy::StaticClass(), 600.0f, true);
	P->Until(TEXT("the enemy walks up and hurts her"), 10.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < 4; });
	P->Do([this]() { TestEqual(TEXT("A hit takes one heart"), FPlay::Kaveri()->GetCurrentHp(), 3); });
	P->Until(TEXT("the enemy defeats her"), 40.0f, []() { return FPlay::Kaveri()->IsDead(); });
	P->Do([this]() { TestTrue(TEXT("The game is over"), FPlay::Game()->CurrentGameState == EGameState::GameOver); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossFightTest, "Kaveri.Play.BossFight", KaveriPlayTests::Flags)
bool FKaveriBossFightTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->SpawnEnemy(AKaveriBoss::StaticClass(), 700.0f, true);
	P->Until(TEXT("the boss hurts her"), 30.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < 4; });
	P->Do([this]()
	{
		TestTrue(TEXT("The level is locked while the boss lives"), FPlay::Game()->bIsBossAlive);
		FPlay::Kaveri()->InvulnTimer = 1000.0f; // the rest is about the boss
	});

	// Wears the boss down as steady blade hits would, but without aiming
	TSharedRef<TSet<EBossPhase>> Phases = MakeShared<TSet<EBossPhase>>();
	P->Until(TEXT("the boss can be worn down"), 60.0f, [P, Phases]()
	{
		AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
		if (!Boss)
		{
			return false; // it fell or was removed, which must not happen
		}
		Phases->Add(Boss->CurrentPhase);
		if (GFrameCounter % 6 == 0)
		{
			Boss->ApplyHit(1, FVector::ZeroVector, 0.0f);
		}
		return Boss->IsDead();
	});
	P->Do([this, Phases]()
	{
		TestTrue(TEXT("The boss goes through phase 2"), Phases->Contains(EBossPhase::Phase2));
		TestTrue(TEXT("The boss goes through phase 3"), Phases->Contains(EBossPhase::Phase3));
		TestTrue(TEXT("The boss gets enraged"), Phases->Contains(EBossPhase::Enraged));
		TestFalse(TEXT("The level is unlocked again"), FPlay::Game()->bIsBossAlive);
		TestTrue(TEXT("Beating the boss wins the level"), FPlay::Game()->CurrentGameState == EGameState::LevelEnd);
	});
	P->Finish();
	return true;
}

// A run for the first ten levels and one for the later ones, so that neither takes too long
static TArray<TSubclassOf<AKaveriBoss>> GetBosses(const FString& Levels)
{
	TArray<TSubclassOf<AKaveriBoss>> Bosses;
	const bool bLater = Levels == TEXT("Later");
	for (int32 Level = bLater ? 10 : 0; Level < (bLater ? 50 : 10); ++Level)
	{
		if (UClass* Boss = EnemyRoster::GetBoss(Level))
		{
			Bosses.Add(Boss);
		}
	}
	return Bosses;
}

static bool EachBoss(FAutomationTestBase& Test, const FString& Which)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(Test);
	for (const TSubclassOf<AKaveriBoss>& BossClass : GetBosses(Which))
	{
		const FString Name = BossClass->GetName() + TEXT(": ");
		P->Start();
		P->SpawnEnemy(BossClass, 700.0f, true);

		TSharedRef<TSet<EBossAnim>> Seen = MakeShared<TSet<EBossAnim>>();
		TSharedRef<int32> MostShots = MakeShared<int32>(0);
		TSharedRef<bool> bAllDrawn = MakeShared<bool>(true);
		P->Wait(0.5f);
		P->Do([&Test, P, Name]()
		{
			AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
			for (const EBossAnim Anim : { EBossAnim::Idle, EBossAnim::Strike, EBossAnim::Slam, EBossAnim::Cast, EBossAnim::Rage, EBossAnim::Defeat })
			{
				Test.TestTrue(Name + TEXT("move ") + StaticEnum<EBossAnim>()->GetNameStringByValue(static_cast<int64>(Anim)) + TEXT(" is drawn"), Boss->HasAnim(Anim));
			}
			const bool bFloats = Boss->ArtName == TEXT("Archivist") || Boss->ArtName == TEXT("Asura") || Boss->ArtName == TEXT("Vetala");
			Test.TestEqual(Name + TEXT("it has a walk, unless it floats"), Boss->HasAnim(EBossAnim::Move), !bFloats);
			Test.TestFalse(Name + TEXT("the plain shape is hidden"), Boss->Placeholder->IsVisible());
			Test.TestTrue(Name + TEXT("it stands on the floor"), Boss->GetCharacterMovement()->IsMovingOnGround());
			Test.TestTrue(Name + TEXT("the fight is on"), Boss->IsFightActive());
			FPlay::Kaveri()->InvulnTimer = 1000.0f;
		});
		P->Until(TEXT("the first phase shows every kind of attack"), 40.0f, [P, Seen]()
		{
			Seen->Add(Cast<AKaveriBoss>(P->Enemy.Get())->GetAnim());
			return Seen->Contains(EBossAnim::Strike) && Seen->Contains(EBossAnim::Slam) && Seen->Contains(EBossAnim::Cast);
		});
		P->Until(TEXT("the boss can be worn down"), 90.0f, [P, Seen, MostShots, bAllDrawn]()
		{
			AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
			if (!Boss)
				return false;
			Seen->Add(Boss->GetAnim());
			int32 Shots = 0;
			for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
			{
				if (It->GetOwner() == Boss) // the level far below has enemies that shoot too
				{
					++Shots;
					*bAllDrawn &= It->HitEffect != nullptr;
				}
			}
			*MostShots = FMath::Max(*MostShots, Shots);
			if (GFrameCounter % 12 == 0)
			{
				Boss->ApplyHit(1, FVector::ZeroVector, 0.0f);
			}
			return Boss->IsDead();
		});
		P->Do([&Test, P, Name, Seen, MostShots, bAllDrawn]()
		{
			AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
			Test.TestTrue(Name + TEXT("it shows its rage between phases"), Seen->Contains(EBossAnim::Rage));
			Test.TestTrue(Name + TEXT("it threw many shots at once"), *MostShots >= 5);
			Test.TestTrue(Name + TEXT("its shots are drawn"), *bAllDrawn);
			Test.TestTrue(Name + TEXT("it falls apart"), Boss->GetAnim() == EBossAnim::Defeat);
			int32 ShotsLeft = 0;
			for (TActorIterator<ABullet> It(FPlay::World()); It; ++It)
			{
				ShotsLeft += It->GetOwner() == Boss ? 1 : 0;
			}
			Test.TestEqual(Name + TEXT("its shots are gone with it"), ShotsLeft, 0);
			Test.TestFalse(Name + TEXT("the fight is over"), Boss->IsFightActive());
		});
	}
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossesFirstTest, "Kaveri.Play.EachBoss.First", KaveriPlayTests::Flags)
bool FKaveriBossesFirstTest::RunTest(const FString&)
{
	return EachBoss(*this, TEXT("First"));
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossesLaterTest, "Kaveri.Play.EachBoss.Later", KaveriPlayTests::Flags)
bool FKaveriBossesLaterTest::RunTest(const FString&)
{
	return EachBoss(*this, TEXT("Later"));
}

static bool BossKeepsUpThePressure(FAutomationTestBase& Test, const FString& Which)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(Test);

	TSharedRef<int32> AllHits = MakeShared<int32>(0);

	// Touching it hurts, even if it never attacks
	P->Start();
	P->SpawnEnemy(AYakshaGatekeeper::StaticClass(), 300.0f, true);
	P->Do([P]() { Cast<AKaveriBoss>(P->Enemy.Get())->Phase1Attacks.Reset(); });
	P->Press(EKeys::D);
	P->Until(TEXT("walking into the boss hurts her"), 3.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < FPlay::Kaveri()->GetMaxHp(); });
	P->Release(EKeys::D);

	const TArray<TSubclassOf<AKaveriBoss>> Bosses = GetBosses(Which);
	for (const TSubclassOf<AKaveriBoss>& BossClass : Bosses)
	{
		const FString Name = BossClass->GetName() + TEXT(": ");
		P->Start();
		P->SpawnEnemy(BossClass, 500.0f, true);
		TSharedRef<int32> Hits = MakeShared<int32>(0);
		TSharedRef<int32> Frames = MakeShared<int32>(0);
		P->Until(TEXT("20 seconds pass"), 21.0f, [Hits, Frames]()
		{
			AKaveriCharacter* Kaveri = FPlay::Kaveri();
			if (Kaveri->GetCurrentHp() < Kaveri->GetMaxHp())
			{
				++*Hits;
				Kaveri->Heal(Kaveri->GetMaxHp());
			}
			return ++*Frames >= 1200;
		});
		P->Do([P, Name, Hits, AllHits]()
		{
			UE_LOG(LogTemp, Display, TEXT("%s%d hits in 20 seconds"), *Name, *Hits);
			*AllHits += *Hits;

			// Running out of its arena doesn't make it forget her
			P->Enemy->SetActorLocation(P->Enemy->GetActorLocation() + FVector(1000.0f, 0.0f, 0.0f));
			FPlay::Kaveri()->StartLevelAt(P->Enemy->GetActorLocation() + FVector(600.0f, 0.0f, 0.0f));
		});
		P->Until(TEXT("it still attacks her outside its arena"), 8.0f, []() { return FPlay::Kaveri()->GetCurrentHp() < FPlay::Kaveri()->GetMaxHp(); });
	}

	// Its teleport strike stays in the arena, because there are pits outside
	P->Start();
	P->SpawnEnemy(AYakshaGatekeeper::StaticClass(), 500.0f, true);
	P->Do([P]()
	{
		AKaveriBoss* Boss = Cast<AKaveriBoss>(P->Enemy.Get());
		Boss->bCanTeleport = false;
		Boss->Phase1Attacks = Boss->Phase2Attacks.FilterByPredicate([](const FBossAttackPattern& Attack) { return Attack.AttackName == TEXT("TeleportStrike"); });
		P->StartX = Boss->GetActorLocation().X;
		FPlay::Kaveri()->StartLevelAt(Boss->GetActorLocation() + FVector(1700.0f, 0.0f, 0.0f));
	});
	P->Wait(8.0f);
	P->Do([&Test, P]() { Test.TestTrue(TEXT("The boss doesn't teleport out of its arena"), P->Enemy->GetActorLocation().X - P->StartX < 1100.0f); });

	P->Do([&Test, AllHits, Least = 4 * Bosses.Num()]() { Test.TestTrue(FString::Printf(TEXT("Standing still is punished, %d hits or more from all of them (was %d)"), Least, *AllHits), *AllHits >= Least); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossPressureFirstTest, "Kaveri.Play.BossKeepsUpThePressure.First", KaveriPlayTests::Flags)
bool FKaveriBossPressureFirstTest::RunTest(const FString&)
{
	return BossKeepsUpThePressure(*this, TEXT("First"));
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriBossPressureLaterTest, "Kaveri.Play.BossKeepsUpThePressure.Later", KaveriPlayTests::Flags)
bool FKaveriBossPressureLaterTest::RunTest(const FString&)
{
	return BossKeepsUpThePressure(*this, TEXT("Later"));
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriFallTest, "Kaveri.Play.FallingOutIsDeath", KaveriPlayTests::Flags)
bool FKaveriFallTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([]()
	{
		FPlay::World()->GetWorldSettings()->KillZ = KaveriPlayTests::FloorZ - 500.0f;
		FPlay::Kaveri()->StartLevelAt(FVector(2.0f * KaveriPlayTests::FloorHalfLength, 0.0f, KaveriPlayTests::FloorZ));
	});
	P->Until(TEXT("falling out of the level defeats her"), 5.0f, []() { return FPlay::Kaveri() && FPlay::Kaveri()->IsDead(); });
	P->Do([this]() { TestTrue(TEXT("The game is over"), FPlay::Game()->CurrentGameState == EGameState::GameOver); });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriRetryTest, "Kaveri.Play.DieAndRetry", KaveriPlayTests::Flags)
bool FKaveriRetryTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	P->Start();
	P->Do([this]()
	{
		FPlay::Game()->CurrentLevelIndex = 1;
		TestTrue(TEXT("She has bought a skill"), FPlay::Game()->PurchaseSkill(TEXT("blade"), 0));
		FPlay::Game()->Raindrops = 7;
		TestEqual(TEXT("She starts with three lives"), FPlay::Game()->Lives, 3);
		FPlay::Kaveri()->TakeKaveriDamage(4);
		TestTrue(TEXT("Losing every heart defeats her"), FPlay::Kaveri()->IsDead());
		TestTrue(TEXT("The game is over"), FPlay::Game()->CurrentGameState == EGameState::GameOver);
	});
	P->ExpectNewMap();
	P->Tap(EKeys::SpaceBar);
	P->Wait(0.5f);
	P->Do([this]() { TestTrue(TEXT("Mashing jump doesn't skip the game over screen"), FPlay::Kaveri()->IsDead()); });
	P->Wait(0.6f);
	P->Tap(EKeys::SpaceBar);

	P->StandInNewMap();
	P->Do([this]()
	{
		TestFalse(TEXT("She is alive again"), FPlay::Kaveri()->IsDead());
		TestEqual(TEXT("She has all her hearts back"), FPlay::Kaveri()->GetCurrentHp(), 4);
		TestTrue(TEXT("The game is running"), FPlay::Game()->CurrentGameState == EGameState::Playing);
		TestEqual(TEXT("Before the first checkpoint she goes back to level 1"), FPlay::Game()->CurrentLevelIndex, 0);
		TestEqual(TEXT("It cost a life"), FPlay::Game()->Lives, 2);
		TestEqual(TEXT("She keeps her raindrops while she has lives"), FPlay::Game()->Raindrops, 7);
		TestTrue(TEXT("She keeps her skills"), FPlay::Game()->IsSkillOwned(TEXT("blade")));
	});
	P->Press(EKeys::D);
	P->Wait(0.5f);
	P->Do([this]() { TestTrue(TEXT("The controls still work"), FPlay::Kaveri()->GetActorLocation().X > 50.0f); });
	P->Release(EKeys::D);
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
