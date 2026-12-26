#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "KaveriBoss.h"
#include "KaveriHUD.h"
#include "PowerUp.h"
#include "Engine/GameViewportClient.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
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

	// Sent the way the game's window passes it on, which FPlay::Press skips. Unreal gives the button to the player the controller belongs to
	void SendPad(FInputDeviceId Pad, const FKey& Button, EInputEvent Event)
	{
		UGameViewportClient* Window = FPlay::World()->GetGameViewport();
		Window->InputKey(FInputKeyEventArgs(Window->Viewport, Pad, Button, Event, Event == IE_Pressed ? 1.0f : 0.0f, false, FPlatformTime::Cycles64()));
	}

	// Does what a controller's driver does when one is plugged in
	FInputDeviceId PlugInPad()
	{
		IPlatformInputDeviceMapper& Mapper = IPlatformInputDeviceMapper::Get();
		const FInputDeviceId Pad = Mapper.AllocateNewInputDeviceId();
		Mapper.Internal_MapInputDeviceToUser(Pad, Mapper.GetPlatformUserForNewlyConnectedDevice(), EInputDeviceConnectionState::Connected);
		return Pad;
	}

	void TapPad(FPlay& P, TSharedRef<FInputDeviceId> Pad, const FKey& Button)
	{
		P.Do([Pad, Button]() { SendPad(*Pad, Button, IE_Pressed); });
		P.Wait(0.05f);
		P.Do([Pad, Button]() { SendPad(*Pad, Button, IE_Released); });
		P.Wait(0.05f);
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

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriTitleTest, "Kaveri.Play.TitleAndStory", KaveriPlayTests::Flags)
bool FKaveriTitleTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	const auto Is = [](EGameState State) { return [State]() { return FPlay::Game()->CurrentGameState == State; }; };
	const auto Choice = []() { return Cast<AKaveriHUD>(FPlay::Controller()->GetHUD())->GetMenuChoice(); };
	const auto OpenGame = [P]()
	{
		P->ExpectNewMap();
		P->Do([]() { UGameplayStatics::OpenLevel(FPlay::World(), TEXT("/Engine/Maps/Entry")); });
		P->UntilNewMap();
	};

	P->Start(); // with an empty save
	P->Do([]() { AKaveriGameMode::bSkipTitle = false; });
	OpenGame();
	P->Until(TEXT("the game opens on the title screen"), 1.0f, Is(EGameState::Title));
	P->Do([this]() { TestTrue(TEXT("The game stands still behind it"), FPlay::World()->IsPaused()); });
	P->Tap(EKeys::Escape);
	P->Tap(EKeys::T);
	P->Do([this, Is]() { TestTrue(TEXT("Pause and the skill tree don't open from it"), Is(EGameState::Title)()); });

	// The story from the menu comes back to the menu
	P->Tap(EKeys::W);
	P->Do([this, Choice]() { TestEqual(TEXT("Up from the first line goes to the last"), Choice(), 2); });
	P->Tap(EKeys::S);
	P->Tap(EKeys::Down);
	P->Do([this, Choice]() { TestEqual(TEXT("Down picks the story"), Choice(), 1); });
	P->Tap(EKeys::Enter);
	P->Until(TEXT("the story starts"), 0.5f, Is(EGameState::Story));
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("jump skips it, back to the title screen"), 0.5f, Is(EGameState::Title));

	// Seen once, so the climb starts at once
	P->Tap(EKeys::W);
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("she comes to the temple courtyard"), 0.5f, Is(EGameState::Hub));
	P->Do([this]()
	{
		TestFalse(TEXT("The game runs"), FPlay::World()->IsPaused());
		TestEqual(TEXT("It begins at level 1"), FPlay::Game()->CurrentLevelIndex, 0);
	});
	P->Until(TEXT("Kaveri stands in the courtyard"), 3.0f, []() { return FPlay::OnGround(); });
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("the keys are hers again"), 0.5f, []() { return !FPlay::OnGround(); });

	// A new player sees the story first, to its end
	P->Do([]() { AKaveriGameMode::bSkipTitle = true; });
	P->Start();
	P->Do([]() { AKaveriGameMode::bSkipTitle = false; });
	OpenGame();
	P->Tap(EKeys::SpaceBar);
	P->Until(TEXT("the first climb starts with the story"), 0.5f, Is(EGameState::Story));
	P->Do([this]()
	{
		const float Length = Cast<AKaveriHUD>(FPlay::Controller()->GetHUD())->GetStoryLength();
		TestTrue(FString::Printf(TEXT("The story takes one to two minutes (%.0f seconds)"), Length), Length > 60.0f && Length < 120.0f);
	});
	P->Until(TEXT("it ends by itself in the courtyard"), 125.0f, Is(EGameState::Hub));
	P->Do([]() { AKaveriGameMode::bSkipTitle = true; });
	P->Finish();
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FKaveriTitlePadTest, "Kaveri.Play.TitleWithController", KaveriPlayTests::Flags)
bool FKaveriTitlePadTest::RunTest(const FString& Parameters)
{
	TSharedRef<FPlay> P = MakeShared<FPlay>(*this);
	const auto Is = [](EGameState State) { return [State]() { return FPlay::Game()->CurrentGameState == State; }; };
	TSharedRef<FInputDeviceId> Pad = MakeShared<FInputDeviceId>(INPUTDEVICEID_NONE);
	const auto ExpectChoice = [this, P, Pad](const FKey& Button, int32 Line)
	{
		TapPad(*P, Pad, Button);
		P->Do([this, Button, Line]()
		{
			TestEqual(*FString::Printf(TEXT("The line picked after %s"), *Button.ToString()), Cast<AKaveriHUD>(FPlay::Controller()->GetHUD())->GetMenuChoice(), Line);
		});
	};

	P->Start(); // with an empty save
	P->Do([]() { AKaveriGameMode::bSkipTitle = false; });
	P->ExpectNewMap();
	P->Do([]() { UGameplayStatics::OpenLevel(FPlay::World(), TEXT("/Engine/Maps/Entry")); });
	P->UntilNewMap();
	P->Until(TEXT("the game opens on the title screen"), 1.0f, Is(EGameState::Title));

	P->Do([Pad]() { *Pad = PlugInPad(); });
	ExpectChoice(EKeys::Gamepad_DPad_Down, 1);
	ExpectChoice(EKeys::Gamepad_LeftStick_Down, 2);
	ExpectChoice(EKeys::Gamepad_DPad_Down, 0);
	ExpectChoice(EKeys::Gamepad_LeftStick_Up, 2);
	ExpectChoice(EKeys::Gamepad_DPad_Up, 1);
	for (const FKey& Button : {EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Top, EKeys::Gamepad_FaceButton_Left})
	{
		TapPad(*P, Pad, Button);
		P->Do([this, Is]() { TestTrue(TEXT("The other buttons leave the menu alone"), Is(EGameState::Title)()); });
	}

	for (const FKey& Skip : {EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_Special_Right})
	{
		TapPad(*P, Pad, EKeys::Gamepad_FaceButton_Bottom);
		P->Until(TEXT("A opens the story"), 0.5f, Is(EGameState::Story));
		TapPad(*P, Pad, Skip);
		P->Until(TEXT("the controller skips the story"), 0.5f, Is(EGameState::Title));
	}

	// There is only one player, so a second controller must not belong to somebody else
	P->Do([Pad]() { *Pad = PlugInPad(); });
	ExpectChoice(EKeys::Gamepad_LeftStick_Up, 0);
	TapPad(*P, Pad, EKeys::Gamepad_Special_Right);
	P->Until(TEXT("Start begins the climb"), 0.5f, []() { return !AKaveriGameMode::IsTitleState(FPlay::Game()->CurrentGameState); });
	P->Until(TEXT("Kaveri stands in the level"), 3.0f, []() { return FPlay::OnGround(); });
	P->Do([this]() { TestFalse(TEXT("The same press doesn't pause the game"), FPlay::World()->IsPaused()); });
	TapPad(*P, Pad, EKeys::Gamepad_FaceButton_Bottom);
	P->Until(TEXT("A makes her jump"), 0.5f, []() { return !FPlay::OnGround(); });

	P->Do([]() { AKaveriGameMode::bSkipTitle = true; });
	P->Finish();
	return true;
}

#endif // WITH_DEV_AUTOMATION_TESTS
