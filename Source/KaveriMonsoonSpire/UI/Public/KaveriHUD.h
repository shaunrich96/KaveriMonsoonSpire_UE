#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "KaveriHUD.generated.h"

// Draws the game over, level clear and victory screens. Needs no widget assets
UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;

private:
	void DrawScreen(const FString& Title, const FString& Prompt, bool bShowPrompt, float Darkness = 1.0f);
	void DrawCentered(const FString& Text, const FLinearColor& Color, float Y, float Scale);
};
