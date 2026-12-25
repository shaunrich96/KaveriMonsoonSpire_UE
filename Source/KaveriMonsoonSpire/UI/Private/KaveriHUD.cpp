#include "KaveriHUD.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "SkillTreeUI.h"
#include "WeaponSystem.h"
#include "Blueprint/UserWidget.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

AKaveriHUD::AKaveriHUD()
{
	SkillTreeClass = USkillTreeUI::StaticClass();
}

void AKaveriHUD::ShowSkillTree(bool bShow)
{
	APlayerController* PC = GetOwningPlayerController();
	if (!PC || bShow == (SkillTree != nullptr))
		return;

	if (bShow)
	{
		SkillTree = CreateWidget<USkillTreeUI>(PC, SkillTreeClass);
		if (!SkillTree)
			return;

		SkillTree->AddToViewport();
		PC->bShowMouseCursor = true;
		PC->SetInputMode(FInputModeGameAndUI()); // the key that opened it still has to close it
	}
	else
	{
		SkillTree->RemoveFromParent();
		SkillTree = nullptr;
		PC->bShowMouseCursor = false;
		PC->SetInputMode(FInputModeGameOnly());
	}
}

void AKaveriHUD::ShowMessage(const FString& Text, float Seconds)
{
	Message = Text;
	MessageEndTime = GetWorld()->GetTimeSeconds() + Seconds;
}

void AKaveriHUD::DrawHUD()
{
	Super::DrawHUD();

	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (!Canvas || !GM)
		return;

	DrawStatus(*GM);

	switch (GM->CurrentGameState)
	{
	case EGameState::GameOver:
		// Darkens slowly, so her defeat animation (3 seconds) can be seen
		DrawScreen(TEXT("GAME OVER"), TEXT("Press jump to try again"), GM->CanRetry(), FMath::Clamp(GM->GetGameOverSeconds() / 3.0f, 0.0f, 1.0f));
		break;
	case EGameState::LevelEnd:
		DrawScreen(TEXT("LEVEL CLEAR"), TEXT("Press jump to continue"), GM->CanContinue());
		break;
	case EGameState::Victory:
		DrawScreen(TEXT("VICTORY"), TEXT("Press jump to play again"), GM->CanContinue());
		break;
	case EGameState::Paused:
		DrawScreen(TEXT("PAUSED"), TEXT("Press Esc or Start to continue"), true);
		break;
	case EGameState::SkillTree:
	{
		// The title and hint sit at the edges to leave the middle to the widget
		const float UiScale = Canvas->SizeY / 720.0f;
		DrawRect(FLinearColor(0.02f, 0.01f, 0.06f, 0.7f), 0.0f, 0.0f, Canvas->SizeX, Canvas->SizeY);
		DrawCentered(TEXT("SKILL TREE"), FLinearColor(0.96f, 0.76f, 0.15f, 1.0f), Canvas->SizeY * 0.03f, 2.5f * UiScale);
		DrawCentered(TEXT("Press S or Y / Triangle to close"), FLinearColor::White, Canvas->SizeY * 0.94f, 1.5f * UiScale);
		break;
	}
	default:
		if (GetWorld()->GetTimeSeconds() < MessageEndTime)
		{
			DrawCentered(Message, FLinearColor::White, Canvas->SizeY * 0.15f, 2.0f * Canvas->SizeY / 720.0f);
		}
		break;
	}
}

void AKaveriHUD::DrawStatus(const AKaveriGameMode& GM)
{
	const AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(GetOwningPawn());
	if (!Kaveri)
		return;

	const float UiScale = Canvas->SizeY / 720.0f;
	const FString Weapon = Kaveri->WeaponSystem ? Kaveri->WeaponSystem->GetCurrentWeaponName() : FString();
	const FString Status = FString::Printf(TEXT("HP %d/%d     LV %d/%d     Raindrops %d     %s"),
		Kaveri->GetCurrentHp(), Kaveri->GetMaxHp(), GM.CurrentLevelIndex + 1, GM.TotalLevels, GM.Raindrops, *Weapon);
	// A dark copy underneath keeps it readable against the sky
	DrawText(Status, FLinearColor::Black, 26.0f * UiScale, 22.0f * UiScale, nullptr, 1.5f * UiScale);
	DrawText(Status, FLinearColor::White, 24.0f * UiScale, 20.0f * UiScale, nullptr, 1.5f * UiScale);
}

void AKaveriHUD::DrawScreen(const FString& Title, const FString& Prompt, bool bShowPrompt, float Darkness)
{
	// Text grows with the window; 1.0 is a 720-pixel-high one
	const float UiScale = Canvas->SizeY / 720.0f;

	DrawRect(FLinearColor(0.02f, 0.01f, 0.06f, 0.7f * Darkness), 0.0f, 0.0f, Canvas->SizeX, Canvas->SizeY);
	DrawCentered(Title, FLinearColor(0.96f, 0.76f, 0.15f, 1.0f), Canvas->SizeY * 0.38f, 5.0f * UiScale);

	if (bShowPrompt)
	{
		DrawCentered(Prompt, FLinearColor::White, Canvas->SizeY * 0.56f, 2.0f * UiScale);
	}
}

void AKaveriHUD::DrawCentered(const FString& Text, const FLinearColor& Color, float Y, float Scale)
{
	float Width = 0.0f;
	float Height = 0.0f;
	GetTextSize(Text, Width, Height, nullptr, Scale);
	DrawText(Text, FLinearColor(0.0f, 0.0f, 0.0f, Color.A), (Canvas->SizeX - Width) * 0.5f + 1.4f * Scale, Y + 1.4f * Scale, nullptr, Scale);
	DrawText(Text, Color, (Canvas->SizeX - Width) * 0.5f, Y, nullptr, Scale);
}
