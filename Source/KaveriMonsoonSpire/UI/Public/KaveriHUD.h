#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "Templates/SubclassOf.h"
#include "KaveriHUD.generated.h"

class USkillTreeUI;

// Draws her health, level, raindrops and weapon, and the game over, level clear, victory, pause and skill tree screens. Needs no widget assets
UCLASS()
class KAVERIMONSOONSPIRE_API AKaveriHUD : public AHUD
{
	GENERATED_BODY()

public:
	AKaveriHUD();

	// Widget shown over the skill tree screen. A Blueprint based on USkillTreeUI can replace it
	UPROPERTY(EditDefaultsOnly, Category = "UI")
	TSubclassOf<USkillTreeUI> SkillTreeClass;

	void ShowSkillTree(bool bShow);

	// Short note near the top of the screen, such as the name of a pickup
	void ShowMessage(const FString& Text, float Seconds);

	virtual void DrawHUD() override;

protected:
	virtual void BeginPlay() override;

private:
	UPROPERTY(Transient)
	USkillTreeUI* SkillTree = nullptr;

	UPROPERTY(Transient)
	TArray<class UPaperSprite*> WeaponIcons;

	FString Message;
	float MessageEndTime = 0.0f;

	// The five weapons under the status line, with the charge of a held attack
	void DrawWeapons(const class AKaveriCharacter& Kaveri);
	void DrawStatus(const class AKaveriGameMode& GM);
	void DrawScreen(const FString& Title, const FString& Prompt, bool bShowPrompt, float Darkness = 1.0f);
	void DrawCentered(const FString& Text, const FLinearColor& Color, float Y, float Scale);
};
