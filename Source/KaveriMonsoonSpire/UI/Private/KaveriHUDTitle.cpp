// The title screen and the story that scrolls away into the distance
#include "KaveriHUD.h"
#include "AudioManager.h"
#include "KaveriUIArt.h"
#include "CanvasItem.h"
#include "Components/InputComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/KismetSystemLibrary.h"
#include "PaperFlipbook.h"
#include "PaperSprite.h"

namespace
{
	const TCHAR* const Choices[] = {TEXT("Begin the climb"), TEXT("The story"), TEXT("Quit")};
	constexpr int32 ChoiceCount = UE_ARRAY_COUNT(Choices);
	constexpr float ChoiceLeft = 116.0f;
	constexpr float ChoiceTop = 330.0f;
	constexpr float ChoiceStep = 54.0f;

	const TCHAR* const Opening[] = {TEXT("On the Chola coast,"), TEXT("the rain has not come...")};
	const TCHAR* const StoryTitle = TEXT("The stolen monsoon");
	const TCHAR* const Story[] = {
		TEXT("The monsoon is gone. The DROUGHT ASURA has choked the rain of the heavens behind nine gates, atop the SPIRE OF NINE SKIES."),
		TEXT("Imps, guards, spirits and cultists roam the way up, through temple and market, jungle and flooded ruin."),
		TEXT("Mightier foes bar the path: the YAKSHA GATEKEEPER, the ARCHIVIST and the ECLIPSE WARDEN. Beyond them waits the Asura himself."),
		TEXT("One temple dancer sets out against them. KAVERI carries the VEENA BLADE of her ancestors, and she knows the chants of the monsoon."),
		TEXT("If she falls, she must climb again from the first step. But what she has learned with the raindrops she gathers stays with her for good."),
		TEXT("Now she begins her climb, to open the nine gates and bring back the rain....")};

	constexpr float OpeningSeconds = 5.0f;
	constexpr float LogoSeconds = 5.0f;
	constexpr float PageStart = OpeningSeconds + 3.0f; // the first words follow the logo

	// The page lies on a slope. Sizes are in pixels of a window 720 high, measured where the page meets its lower edge
	constexpr float PageWidth = 1060.0f;
	constexpr float PagePixel = 5.0f;    // size of the letters' pixels
	constexpr float PageLine = 68.0f;
	constexpr float PageSpeed = 52.0f;   // each second
	constexpr float Horizon = 90.0f;     // where the page would end, in the black sun
	constexpr float Slope = 1.0f / 560.0f;
	constexpr float FadeFrom = 2.4f;     // how many times smaller the letters are when they start to fade
	constexpr float FadeTo = 4.2f;       // and when they are gone
}

void AKaveriHUD::ShowTitle(EGameState State)
{
	const bool bShow = AKaveriGameMode::IsTitleState(State);
	const bool bShown = AKaveriGameMode::IsTitleState(TitleState);
	TitleState = State;
	TitleStart = GetWorld()->GetRealTimeSeconds(); // the game clock stands still
	APlayerController* PC = GetOwningPlayerController();

	if (State == EGameState::Story && StoryWords.IsEmpty())
	{
		LayOutStory();
	}
	if (!PC || bShow == bShown)
		return;

	PC->bShowMouseCursor = bShow;
	if (bShow)
	{
		EnableInput(PC);
		BindTitleKeys();
		PC->SetInputMode(FInputModeGameAndUI());
	}
	else
	{
		DisableInput(PC);
		PC->SetInputMode(FInputModeGameOnly());
	}
}

void AKaveriHUD::BindTitleKeys()
{
	if (!InputComponent || InputComponent->KeyBindings.Num() > 0)
		return;

	const auto Bind = [this](std::initializer_list<FKey> Keys, void (AKaveriHUD::*Action)())
	{
		for (const FKey& Key : Keys)
		{
			InputComponent->BindKey(Key, IE_Pressed, this, Action).bExecuteWhenPaused = true;
		}
	};
	Bind({EKeys::W, EKeys::Up, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_LeftStick_Up}, &AKaveriHUD::ChooseUp);
	Bind({EKeys::S, EKeys::Down, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_LeftStick_Down}, &AKaveriHUD::ChooseDown);
	Bind({EKeys::SpaceBar, EKeys::Enter, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_Special_Right}, &AKaveriHUD::Confirm);
	Bind({EKeys::LeftMouseButton}, &AKaveriHUD::ClickTitle);
	Bind({EKeys::Escape, EKeys::Gamepad_FaceButton_Right}, &AKaveriHUD::LeaveStory);
}

float AKaveriHUD::GetTitleSeconds() const
{
	return GetWorld()->GetRealTimeSeconds() - TitleStart;
}

void AKaveriHUD::MoveChoice(int32 Step)
{
	if (TitleState == EGameState::Title)
	{
		MenuChoice = (MenuChoice + Step + ChoiceCount) % ChoiceCount;
		AAudioManager::Play(this, TEXT("MenuMove"));
	}
}

void AKaveriHUD::Confirm()
{
	AKaveriGameMode* GM = GetWorld()->GetAuthGameMode<AKaveriGameMode>();
	if (!GM)
		return;

	AAudioManager::Play(this, TEXT("MenuChoose"));
	if (TitleState == EGameState::Story)
	{
		GM->EndStory();
		return;
	}
	switch (MenuChoice)
	{
	case 0: GM->BeginClimb(); break;
	case 1: GM->ReplayStory(); break;
	default: UKismetSystemLibrary::QuitGame(this, GetOwningPlayerController(), EQuitPreference::Quit, false); break;
	}
}

void AKaveriHUD::ClickTitle()
{
	if (TitleState == EGameState::Title)
	{
		// A click beside the menu does nothing
		const int32 Clicked = GetChoiceUnderMouse();
		if (Clicked == INDEX_NONE)
			return;
		MenuChoice = Clicked;
	}
	Confirm();
}

void AKaveriHUD::LeaveStory()
{
	if (TitleState == EGameState::Story)
	{
		Confirm();
	}
}

int32 AKaveriHUD::GetChoiceUnderMouse() const
{
	float X = 0.0f;
	float Y = 0.0f;
	if (!GetOwningPlayerController()->GetMousePosition(X, Y))
		return INDEX_NONE;

	X /= UiScale;
	const int32 Row = FMath::FloorToInt32((Y / UiScale - ChoiceTop + 8.0f) / ChoiceStep);
	return X > ChoiceLeft - 60.0f && X < ChoiceLeft + 400.0f && Row >= 0 && Row < ChoiceCount ? Row : INDEX_NONE;
}

void AKaveriHUD::DrawBackdrop(FName Name, float Y, float Height)
{
	// 1920 wide, which only a very wide window shows all of
	const float Width = FMath::Max(1920.0f, GetScreenWidth());
	DrawPiece(Name, (GetScreenWidth() - Width) * 0.5f, Y, Width, Height);
}

void AKaveriHUD::DrawKaveri(float FootX, float FootY)
{
	const UPaperSprite* Pose = IdlePose ? IdlePose->GetSpriteAtTime(FMath::Fmod(GetTitleSeconds(), IdlePose->GetTotalDuration())) : nullptr;
	if (!Pose || !Pose->GetBakedTexture())
		return;

	// The sprite's own triangles, in pixels from the point between her feet
	TArray<FCanvasUVTri> Triangles;
	const auto Corner = [&](const FVector4& Point) { return FVector2D(FootX + Point.X, FootY - Point.Y) * UiScale; };
	for (int32 i = 0; i + 2 < Pose->BakedRenderData.Num(); i += 3)
	{
		const FVector4 (&P)[3] = reinterpret_cast<const FVector4(&)[3]>(Pose->BakedRenderData[i]);
		FCanvasUVTri& Triangle = Triangles.AddDefaulted_GetRef();
		Triangle.V0_Pos = Corner(P[0]);
		Triangle.V1_Pos = Corner(P[1]);
		Triangle.V2_Pos = Corner(P[2]);
		Triangle.V0_UV = FVector2D(P[0].Z, P[0].W);
		Triangle.V1_UV = FVector2D(P[1].Z, P[1].W);
		Triangle.V2_UV = FVector2D(P[2].Z, P[2].W);
		Triangle.V0_Color = Triangle.V1_Color = Triangle.V2_Color = FLinearColor::White;
	}
	FCanvasTriangleItem Item(Triangles, Pose->GetBakedTexture()->GetResource());
	Item.BlendMode = SE_BLEND_Translucent;
	Canvas->DrawItem(Item);
}

void AKaveriHUD::DrawTitle()
{
	const float Now = GetTitleSeconds();
	const float Middle = GetScreenWidth() * 0.5f;

	DrawBlock(KaveriUIArt::Night, 0.0f, 0.0f, GetScreenWidth(), 720.0f);
	DrawBackdrop(TEXT("Back"), 0.0f, 720.0f);

	// Rain falls from the clouds round the spire, and dries up on the way down. Whole pixels of the art, which are 4 wide
	for (int32 i = 0; i < 44; ++i)
	{
		const float Fall = FMath::Frac(Now * (0.55f + 0.07f * (i % 5)) + i * 0.7548f);
		const float X = (i % 2 ? 1.0f : -1.0f) * (76.0f + 200.0f * FMath::Frac(i * 0.618f));
		DrawBlock((i % 3 ? KaveriUIArt::Water : FLinearColor::White).CopyWithNewOpacity(0.85f * (1.0f - Fall)),
			Middle + 368.0f + 4.0f * FMath::RoundToFloat(X / 4.0f), 340.0f + 4.0f * FMath::RoundToFloat(Fall * 40.0f), 4.0f, 12.0f + 4.0f * (i % 3));
	}

	DrawBackdrop(TEXT("Ledge"), 584.0f, 136.0f);
	DrawKaveri(Middle - 20.0f, 642.0f);

	// Dust on the dry wind
	for (int32 i = 0; i < 26; ++i)
	{
		const float Drift = FMath::Frac(Now * (0.03f + 0.012f * (i % 4)) + i * 0.618f);
		const float X = Drift * (GetScreenWidth() + 40.0f) - 20.0f;
		const float Y = 430.0f + (i * 71) % 280 + 14.0f * FMath::Sin(Now * 0.8f + i);
		DrawBlock(FLinearColor(1.0f, 0.62f, 0.25f, 0.55f), 4.0f * FMath::RoundToFloat(X / 4.0f), 4.0f * FMath::RoundToFloat(Y / 4.0f), 4.0f, 4.0f);
	}

	// In narrow windows too, the name and the menu start at the left edge
	DrawPiece(TEXT("Logo"), 56.0f, 28.0f, 700.0f, 264.0f);
	if (!Pieces.FindRef(TEXT("Logo")))
	{
		DrawLetters(TEXT("KAVERI"), KaveriUIArt::Gold, 88.0f, 52.0f, 15.0f);
	}
	DrawLetters(TEXT("MONSOON SPIRE"), KaveriUIArt::Cream, 92.0f, 206.0f, 7.0f);

	// The mouse picks a line only when it moves, so that it doesn't fight the keys
	FVector2D Mouse;
	if (GetOwningPlayerController()->GetMousePosition(Mouse.X, Mouse.Y) && Mouse != SeenMouse)
	{
		const int32 Under = GetChoiceUnderMouse();
		if (Under != INDEX_NONE && Under != MenuChoice)
		{
			MenuChoice = Under;
			AAudioManager::Play(this, TEXT("MenuMove"));
		}
		SeenMouse = Mouse;
	}
	for (int32 i = 0; i < ChoiceCount; ++i)
	{
		const float Y = ChoiceTop + i * ChoiceStep;
		const bool bPicked = i == MenuChoice;
		if (bPicked)
		{
			DrawPiece(TEXT("Raindrop_00"), ChoiceLeft - 66.0f, Y - 14.0f + 3.0f * FMath::Sin(Now * 4.0f), 60.0f, 60.0f, FLinearColor::White, KaveriUIArt::Water);
		}
		// The door of the courtyard leads to her checkpoint
		const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
		DrawLetters(i == 0 && GM && GM->IsClimbUnderway() ? TEXT("Continue the climb") : Choices[i], bPicked ? KaveriUIArt::Gold : KaveriUIArt::Cream, ChoiceLeft, Y, 4.0f);
	}
}

void AKaveriHUD::LayOutStory()
{
	// Measured for a window 720 high. The letters keep their proportions in every other one
	const float Scale = UiScale;
	UiScale = 1.0f;
	const float Space = MeasureLetters(TEXT(" "), PagePixel);

	StoryWords.Add({StoryTitle, -0.5f * MeasureLetters(StoryTitle, PagePixel), 0.0f});
	float Y = 1.7f * PageLine;
	for (const TCHAR* Paragraph : Story)
	{
		TArray<FString> Words;
		FString(Paragraph).ParseIntoArrayWS(Words);
		int32 First = 0;
		while (First < Words.Num())
		{
			// As many words as fit, spread so that both edges are straight. The last line of a paragraph isn't spread
			float Used = MeasureLetters(Words[First], PagePixel);
			int32 End = First + 1;
			for (; End < Words.Num(); ++End)
			{
				const float More = Space + MeasureLetters(Words[End], PagePixel);
				if (Used + More > PageWidth)
					break;
				Used += More;
			}
			float Gap = Space + (End < Words.Num() && End - First > 1 ? (PageWidth - Used) / (End - First - 1) : 0.0f);
			if (Gap > 4.0f * Space)
			{
				Gap = Space; // holes would look worse than an uneven edge
			}
			float X = -0.5f * PageWidth;
			for (; First < End; ++First)
			{
				StoryWords.Add({Words[First], X, Y});
				X += MeasureLetters(Words[First], PagePixel) + Gap;
			}
			Y += PageLine;
		}
		Y += 0.6f * PageLine;
	}
	StoryHeight = Y;
	UiScale = Scale;
}

float AKaveriHUD::GetStoryLength() const
{
	// Until the last line has faded
	return PageStart + (StoryHeight + (FadeTo - 1.0f) / Slope) / PageSpeed;
}

void AKaveriHUD::DrawStory()
{
	const float Now = GetTitleSeconds();
	const float Middle = GetScreenWidth() * 0.5f;

	DrawBlock(KaveriUIArt::Night, 0.0f, 0.0f, GetScreenWidth(), 720.0f);

	if (Now < OpeningSeconds)
	{
		const float Light = FMath::Clamp(FMath::Min(Now, OpeningSeconds - Now), 0.0f, 1.0f);
		DrawLetters(Opening[0], KaveriUIArt::Water.CopyWithNewOpacity(Light), Middle, 310.0f, 4.0f, 0.5f);
		DrawLetters(Opening[1], KaveriUIArt::Water.CopyWithNewOpacity(Light), Middle, 364.0f, 4.0f, 0.5f);
	}
	else
	{
		DrawBackdrop(TEXT("Story"), 0.0f, 720.0f);

		// The name flies off into the black sun
		const float Flight = (Now - OpeningSeconds) / LogoSeconds;
		if (Flight < 1.0f)
		{
			const float Size = 1.0f / (0.6f + 9.0f * Flight * Flight);
			const float Light = FMath::Clamp(4.0f * (1.0f - Flight), 0.0f, 1.0f);
			const float Y = FMath::Lerp(84.0f, 330.0f, FMath::Min(1.0f, Size));
			DrawPiece(TEXT("Logo"), Middle - 350.0f * Size, Y - 88.0f * Size, 700.0f * Size, 264.0f * Size, FLinearColor(1.0f, 1.0f, 1.0f, Light));
			DrawLetters(TEXT("MONSOON SPIRE"), KaveriUIArt::Cream.CopyWithNewOpacity(Light), Middle, Y + 90.0f * Size, 7.0f * Size, 0.5f);
		}
	}

	const float Climbed = (Now - PageStart) * PageSpeed;
	if (Climbed > 0.0f)
	{
		// A point X, Y of the page is drawn 1 + distance * Slope times smaller, towards the horizon. As a matrix, Unreal does the division
		const float Tilt = Slope / UiScale;
		const float Foot = 720.0f * UiScale;
		const float Far = Horizon * UiScale;
		const float Up = Climbed * UiScale;
		const float Centre = Middle * UiScale;
		const FMatrix OnSlope(
			FPlane(1.0, 0.0, 0.0, 0.0),
			FPlane(-Tilt * Centre, -Tilt * Far, 0.0, -Tilt),
			FPlane(0.0, 0.0, 1.0, 0.0),
			FPlane(Centre * (1.0 + Tilt * Up), Far * (1.0 + Tilt * Up) + Foot - Far, 0.0, 1.0 + Tilt * Up));

		// Letters shrunk to a fraction of their size lose parts of themselves, so distant words are written smaller and enlarged
		for (const float Shrink : {1.0f, 2.0f, 4.0f})
		{
			Canvas->Canvas->PushRelativeTransform(FScaleMatrix(FVector(Shrink, Shrink, 1.0f)) * OnSlope);
			const FSlateFontInfo Letters = KaveriUIArt::Font(PagePixel * UiScale / Shrink);
			for (const FStoryWord& Word : StoryWords)
			{
				// Nothing below the window, where the slope would pass behind the viewer
				const float Smaller = 1.0f + (Climbed - Word.Y) * Slope;
				if (Smaller < 0.85f || Smaller > FadeTo || Shrink != (Smaller < 1.4f ? 1.0f : Smaller < 2.1f ? 2.0f : 4.0f))
					continue;

				const FLinearColor Color = (Word.Y == 0.0f ? KaveriUIArt::Water : KaveriUIArt::Gold).CopyWithNewOpacity(FMath::Min(1.0f, (FadeTo - Smaller) / (FadeTo - FadeFrom)));
				FCanvasTextItem Item(FVector2D(Word.X, Word.Y) * UiScale / Shrink, FText::FromString(Word.Text), Letters, Color);
				Item.Font = GEngine->GetMediumFont(); // as in DrawLetters
				Canvas->DrawItem(Item);
			}
			Canvas->Canvas->PopTransform();
		}
	}

	DrawLetters(TEXT("Jump to skip"), KaveriUIArt::Cream.CopyWithNewOpacity(0.6f), GetScreenWidth() - 24.0f, 20.0f, 2.0f, 1.0f);
}
