#include "KaveriHUD.h"
#include "KaveriGameMode.h"
#include "SkillTreeUI.h"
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

void AKaveriHUD::DrawHUD()
{
	Super::DrawHUD();

	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (!Canvas || !GM)
		return;

	// Text grows with the window; 1.0 is a 720-pixel-high one
	const float UiScale = Canvas->SizeY / 720.0f;

	switch (GM->CurrentGameState)
	{
	case EGameState::GameOver:
		DrawBackdrop(TEXT("GAME OVER"));
		if (GM->CanRetry())
		{
			DrawCentered(TEXT("Press jump to try again"), FLinearColor::White, Canvas->SizeY * 0.56f, 2.0f * UiScale);
		}
		break;
	case EGameState::Paused:
		DrawBackdrop(TEXT("PAUSED"));
		DrawCentered(TEXT("Press Esc or Start to continue"), FLinearColor::White, Canvas->SizeY * 0.56f, 2.0f * UiScale);
		break;
	case EGameState::SkillTree:
		// The title and hint sit at the edges to leave the middle to the widget
		DrawRect(FLinearColor(0.02f, 0.01f, 0.06f, 0.7f), 0.0f, 0.0f, Canvas->SizeX, Canvas->SizeY);
		DrawCentered(TEXT("SKILL TREE"), FLinearColor(0.96f, 0.76f, 0.15f, 1.0f), Canvas->SizeY * 0.03f, 2.5f * UiScale);
		DrawCentered(TEXT("Press S or Y / Triangle to close"), FLinearColor::White, Canvas->SizeY * 0.94f, 1.5f * UiScale);
		break;
	default:
		break;
	}
}

void AKaveriHUD::DrawBackdrop(const FString& Title)
{
	DrawRect(FLinearColor(0.02f, 0.01f, 0.06f, 0.7f), 0.0f, 0.0f, Canvas->SizeX, Canvas->SizeY);
	DrawCentered(Title, FLinearColor(0.96f, 0.76f, 0.15f, 1.0f), Canvas->SizeY * 0.38f, 5.0f * Canvas->SizeY / 720.0f);
}

void AKaveriHUD::DrawCentered(const FString& Text, const FLinearColor& Color, float Y, float Scale)
{
	float Width = 0.0f;
	float Height = 0.0f;
	GetTextSize(Text, Width, Height, nullptr, Scale);
	DrawText(Text, Color, (Canvas->SizeX - Width) * 0.5f, Y, nullptr, Scale);
}
