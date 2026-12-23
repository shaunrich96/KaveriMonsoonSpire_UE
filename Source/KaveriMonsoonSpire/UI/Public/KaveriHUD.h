#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "KaveriHUD.generated.h"

// Draws the game over screen. Needs no widget assets
UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;

private:
	void DrawCentered(const FString& Text, const FLinearColor& Color, float Y, float Scale);
};
