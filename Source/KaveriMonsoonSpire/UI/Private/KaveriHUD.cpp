#include "KaveriHUD.h"
#include "KaveriGameMode.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"

void AKaveriHUD::DrawHUD()
{
	Super::DrawHUD();

	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (!Canvas || !GM)
		return;

	switch (GM->CurrentGameState)
	{
	case EGameState::GameOver:
		// Darkens slowly, so her defeat animation (2.6 seconds) can be seen
		DrawScreen(TEXT("GAME OVER"), TEXT("Press jump to try again"), GM->CanRetry(), FMath::Clamp(GM->GetGameOverSeconds() / 2.6f, 0.0f, 1.0f));
		break;
	case EGameState::LevelEnd:
		DrawScreen(TEXT("LEVEL CLEAR"), TEXT("Press jump to continue"), GM->CanContinue());
		break;
	case EGameState::Victory:
		DrawScreen(TEXT("VICTORY"), TEXT("Press jump to play again"), GM->CanContinue());
		break;
	default:
		break;
	}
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
	DrawText(Text, Color, (Canvas->SizeX - Width) * 0.5f, Y, nullptr, Scale);
}
