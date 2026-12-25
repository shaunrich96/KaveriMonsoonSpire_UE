#include "KaveriHUD.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "SkillTreeUI.h"
#include "WeaponSystem.h"
#include "Blueprint/UserWidget.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "Engine/Texture2D.h"
#include "GameFramework/PlayerController.h"
#include "PaperSprite.h"
#include "Slate/SlateTextureAtlasInterface.h"

AKaveriHUD::AKaveriHUD()
{
	SkillTreeClass = USkillTreeUI::StaticClass();
}

void AKaveriHUD::BeginPlay()
{
	Super::BeginPlay();
	for (EWeaponType Type : TEnumRange<EWeaponType>())
	{
		const FString Name = TEXT("Arsenal_Icon_") + UWeaponSystem::GetArtName(Type);
		WeaponIcons.Add(Cast<UPaperSprite>(FSoftObjectPath(FString::Printf(TEXT("/Game/Weapons/%s/Frames/%s.%s"), *UWeaponSystem::GetArtName(Type), *Name, *Name)).TryLoad()));
	}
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

	if (Kaveri->WeaponSystem)
	{
		DrawWeapons(*Kaveri);
	}
}

void AKaveriHUD::DrawWeapons(const AKaveriCharacter& Kaveri)
{
	const UWeaponSystem& Weapons = *Kaveri.WeaponSystem;
	const float UiScale = Canvas->SizeY / 720.0f;
	const float Middle = 82.0f * UiScale;
	const FLinearColor Gold(0.96f, 0.76f, 0.15f, 1.0f);
	float X = 24.0f * UiScale;

	for (int32 i = 0; i < Weapons.Weapons.Num() && WeaponIcons.IsValidIndex(i); ++i)
	{
		const EWeaponType Type = (EWeaponType)i;
		const bool bInHand = Type == Weapons.GetCurrentWeapon();
		const bool bOwned = Weapons.CanUnlockWeapon(Type);
		const float Size = (bInHand ? 56.0f : 40.0f) * UiScale;
		const float Y = Middle - Size * 0.5f;

		if (bInHand)
		{
			// A bright frame while a switch strike is waiting
			const float Rim = (Weapons.IsSwitchStrikeReady() ? 4.0f : 2.0f) * UiScale;
			DrawRect(Weapons.IsSwitchStrikeReady() ? FLinearColor::White : Gold, X - Rim, Y - Rim, Size + 2.0f * Rim, Size + 2.0f * Rim);
		}
		const FSlateAtlasData Icon = WeaponIcons[i] ? WeaponIcons[i]->GetSlateAtlasData() : FSlateAtlasData(nullptr, FVector2D::ZeroVector, FVector2D::ZeroVector);
		if (Icon.AtlasTexture)
		{
			const float Light = bInHand ? 1.0f : bOwned ? 0.75f : 0.12f;
			DrawTexture(Icon.AtlasTexture, X, Y, Size, Size, Icon.StartUV.X, Icon.StartUV.Y, Icon.SizeUV.X, Icon.SizeUV.Y, FLinearColor(Light, Light, Light, 1.0f), BLEND_Opaque);
		}
		else
		{
			DrawRect(bOwned ? Weapons.Weapons[i].BulletColor : FLinearColor(0.1f, 0.1f, 0.1f, 1.0f), X, Y, Size, Size);
		}

		const FString Number = FString::FromInt(i + 1);
		const float TextX = X + 2.0f * UiScale;
		const float TextY = Y + Size - 14.0f * UiScale;
		DrawText(Number, FLinearColor::Black, TextX + 1.5f * UiScale, TextY + 1.5f * UiScale, nullptr, UiScale);
		DrawText(Number, bInHand ? Gold : bOwned ? FLinearColor::White : FLinearColor(0.4f, 0.4f, 0.4f, 1.0f), TextX, TextY, nullptr, UiScale);

		if (bInHand && Kaveri.GetCharge() > 0.0f)
		{
			DrawRect(FLinearColor(0.02f, 0.01f, 0.06f, 0.8f), X, Y + Size + 5.0f * UiScale, Size, 5.0f * UiScale);
			DrawRect(Kaveri.GetCharge() >= 1.0f ? FLinearColor::White : Gold, X, Y + Size + 5.0f * UiScale, Size * Kaveri.GetCharge(), 5.0f * UiScale);
		}
		X += Size + 8.0f * UiScale;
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
	DrawText(Text, FLinearColor(0.0f, 0.0f, 0.0f, Color.A), (Canvas->SizeX - Width) * 0.5f + 1.4f * Scale, Y + 1.4f * Scale, nullptr, Scale);
	DrawText(Text, Color, (Canvas->SizeX - Width) * 0.5f, Y, nullptr, Scale);
}
