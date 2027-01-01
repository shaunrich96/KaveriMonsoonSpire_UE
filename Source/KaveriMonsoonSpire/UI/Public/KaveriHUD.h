#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "KaveriGameMode.h"
#include "Templates/SubclassOf.h"
#include "KaveriHUD.generated.h"

class AKaveriBoss;
class AKaveriCharacter;
class UPaperFlipbook;
class UPaperSprite;
class USkillTreeUI;

// Draws her health, level, raindrops, weapons and power-ups, the boss's health, and the game over, level clear, victory,
// pause and skill tree screens, and the title screen with its story. Needs no widget assets. Without the imported art it falls back to plain bars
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

	// Takes the keys while the title screen or the story is up, and gives them back afterwards
	void ShowTitle(EGameState State);

	// The line of the title menu that is picked, from 0
	int32 GetMenuChoice() const { return MenuChoice; }

	// How long the story takes when nobody skips it
	float GetStoryLength() const;

	// Short note near the top of the screen, such as the name of a pickup
	void ShowMessage(const FString& Text, float Seconds);

	// The boss whose health is on screen, or null. Stays a moment after it is beaten
	AKaveriBoss* GetShownBoss() const { return Boss.Get(); }

	virtual void DrawHUD() override;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	UPROPERTY(Transient)
	USkillTreeUI* SkillTree = nullptr;

	UPROPERTY(Transient)
	TArray<UPaperSprite*> WeaponIcons;

	UPROPERTY(Transient)
	TMap<FName, UPaperSprite*> Pieces;

	FString Message;
	float MessageEndTime = 0.0f;

	// The level or place whose name is on the screen, and since when
	int32 LevelShown = INDEX_NONE;
	EClimbPlace PlaceShown = EClimbPlace::Level;
	float PlaceTime = 0.0f;
	bool bShowsPlace = false;

	// Screen pixels to one pixel of the art. 1 in a window 720 pixels high
	float UiScale = 1.0f;

	// What was last seen, to show what changed
	int32 SeenHp = INDEX_NONE;
	int32 HpBeforeChange = 0;
	float HpChangeTime = -10.0f;
	int32 SeenRaindrops = INDEX_NONE;
	int32 RaindropsGained = 0;
	float RaindropTime = -10.0f;

	TWeakObjectPtr<AKaveriBoss> Boss;
	float BossTrail = 1.0f; // share of health the pale part of the bar still shows
	float BossHitTime = -10.0f;
	int32 SeenBossHp = 0;
	float BossBeatenTime = 0.0f;

	// The title screen, in KaveriHUDTitle.cpp
	struct FStoryWord
	{
		FString Text;
		float X = 0.0f; // from the middle of the page
		float Y = 0.0f; // from its top
	};

	UPROPERTY(Transient)
	UPaperFlipbook* IdlePose = nullptr;

	EGameState TitleState = EGameState::Menu; // Title or Story while one of them is up
	int32 MenuChoice = 0;
	FVector2D SeenMouse = FVector2D::ZeroVector;
	float TitleStart = 0.0f;
	TArray<FStoryWord> StoryWords;
	float StoryHeight = 0.0f;

	void BindTitleKeys();
	void LayOutStory();
	float GetTitleSeconds() const;
	void MoveChoice(int32 Step);
	void ChooseUp() { MoveChoice(-1); }
	void ChooseDown() { MoveChoice(1); }
	void Confirm();
	void ClickTitle();
	void LeaveStory();
	int32 GetChoiceUnderMouse() const;
	void DrawTitle();
	void DrawStory();
	void DrawBackdrop(FName Name, float Y, float Height);
	void DrawKaveri(float FootX, float FootY);

	void WatchPlayer(const AKaveriCharacter& Kaveri, const AKaveriGameMode& GM);
	void WatchBoss(float DeltaSeconds);

	void DrawStatus(const AKaveriGameMode& GM);
	void DrawPlace(const AKaveriGameMode& GM);
	void DrawHealth(const AKaveriCharacter& Kaveri);
	// The five weapons under her health, with the charge of a held attack
	void DrawWeapons(const AKaveriCharacter& Kaveri);
	void DrawRaindrops(const AKaveriGameMode& GM);
	// Her face once for each life, under the raindrops. Lost ones are dark
	void DrawLives(const AKaveriGameMode& GM);
	void DrawDefeat(const AKaveriGameMode& GM);
	void DrawPowerUps(const AKaveriCharacter& Kaveri);
	void DrawBossHealth();
	void DrawControls();
	void DrawScreen(const FString& Title, const FString& Prompt, bool bShowPrompt, float Darkness = 1.0f);

	// Positions and sizes below are in pixels of the art, from the upper left corner
	void DrawPiece(FName Name, float X, float Y, float Width, float Height, const FLinearColor& Tint = FLinearColor::White, const FLinearColor& Plain = FLinearColor::Transparent);
	void DrawSprite(const UPaperSprite* Sprite, float X, float Y, float Width, float Height, const FLinearColor& Tint);
	// Keeps the corners of the picture as they are and stretches the rest
	void DrawFrame(FName Name, float X, float Y, float Width, float Height, float Corner, float Opacity = 1.0f);
	void DrawBlock(const FLinearColor& Color, float X, float Y, float Width, float Height);
	// Align is 0 to start at X, 0.5 to centre on it, 1 to end there. PixelSize is the size of the letters' pixels
	void DrawLetters(const FString& Text, const FLinearColor& Color, float X, float Y, float PixelSize, float Align = 0.0f);
	float MeasureLetters(const FString& Text, float PixelSize) const;
	float GetScreenWidth() const;
};
