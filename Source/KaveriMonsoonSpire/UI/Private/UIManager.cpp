#include "UIManager.h"
#include "SkillTreeUI.h"
#include "KaveriGameMode.h"
#include "KaveriCharacter.h"
#include "WeaponSystem.h"
#include "LevelLoader.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"

void UUIManager::NativeConstruct()
{
	Super::NativeConstruct();

	SkillTreeUI = Cast<USkillTreeUI>(GetWidgetFromName(TEXT("SkillTreePanel")));

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->SetGameState(EGameState::Menu);
	}

	RefreshHUD();
}

void UUIManager::NativeTick(const FGeometry& MyGeometry, float InDeltaTime)
{
	Super::NativeTick(MyGeometry, InDeltaTime);

	RefreshHUD();

	if (MessageTimer > 0.0f)
	{
		MessageTimer -= InDeltaTime;
		if (MessageTimer <= 0.0f && MessageText)
			MessageText->SetText(FText::FromString(TEXT("")));
	}
}

void UUIManager::RefreshHUD()
{
	if (!GetWorld()) return;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		if (LevelText)
			LevelText->SetText(FText::FromString(FString::Printf(TEXT("LV %d / %d"), GM->CurrentLevelIndex + 1, GM->TotalLevels)));

		if (RaindropsText)
			RaindropsText->SetText(FText::FromString(FString::Printf(TEXT("R %d"), GM->Raindrops)));
	}

	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
	{
		if (HpText)
			HpText->SetText(FText::FromString(FString::Printf(TEXT("HP %d/%d"), Player->GetCurrentHp(), Player->GetMaxHp())));

		if (UWeaponSystem* Weapon = Player->FindComponentByClass<UWeaponSystem>())
		{
			if (WeaponText)
				WeaponText->SetText(FText::FromString(Weapon->GetCurrentWeaponName()));
		}
	}
}

void UUIManager::ShowMessage(FString Text, float Duration)
{
	if (MessageText)
	{
		MessageText->SetText(FText::FromString(Text));
		MessageTimer = Duration;
	}
}

void UUIManager::ShowOverlay(FString Title, FString Body, FString Btn1Text, FName Btn1Action, FString Btn2Text, FName Btn2Action)
{
	if (OverlayTitle)
		OverlayTitle->SetText(FText::FromString(Title));
	if (OverlayBody)
		OverlayBody->SetText(FText::FromString(Body));
	if (OverlayButton1Text)
		OverlayButton1Text->SetText(FText::FromString(Btn1Text));

	if (OverlayButton1)
	{
		OverlayButton1->OnClicked.Clear();
		OverlayButton1->OnClicked.AddDynamic(this, &UUIManager::OnOverlayButton1Clicked);
		OverlayButton1ActionName = Btn1Action;
	}

	if (OverlayButton2)
	{
		if (!Btn2Text.IsEmpty())
		{
			OverlayButton2->SetVisibility(ESlateVisibility::Visible);
			OverlayButton2Text->SetText(FText::FromString(Btn2Text));
			OverlayButton2->OnClicked.Clear();
			OverlayButton2->OnClicked.AddDynamic(this, &UUIManager::OnOverlayButton2Clicked);
			OverlayButton2ActionName = Btn2Action;
		}
		else
		{
			OverlayButton2->SetVisibility(ESlateVisibility::Hidden);
		}
	}
}

void UUIManager::HideOverlay()
{
	// Overlay hidden via Blueprint or parent widget
}

void UUIManager::OnNewRun()
{
	StartNewRun();
}

void UUIManager::OnHub()
{
	if (ALevelLoader* Loader = Cast<ALevelLoader>(UGameplayStatics::GetActorOfClass(GetWorld(), ALevelLoader::StaticClass())))
		Loader->LoadHub();
}

void UUIManager::OnSkillTree()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
		GM->SetGameState(EGameState::SkillTree);
}

void UUIManager::OnCloseSkillTree()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		// Back to wherever the skill tree was opened from
		if (GM->CurrentGameState == EGameState::SkillTree)
			GM->ToggleSkillTree();
	}
}

void UUIManager::OnResume()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		// Back to whatever was paused
		if (GM->CurrentGameState == EGameState::Paused)
			GM->TogglePause();
	}
}

void UUIManager::OnRestart()
{
	UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)));
}

void UUIManager::OnQuit()
{
	if (GetWorld())
		GetWorld()->GetFirstPlayerController()->ConsoleCommand(TEXT("quit"));
}

void UUIManager::StartNewRun()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->CurrentLevelIndex = 0;
		GM->SetGameState(EGameState::Playing);
	}

	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
	{
		if (Player->Stats)
			Player->Stats->RestoreStartingShield();
	}

	if (ALevelLoader* Loader = Cast<ALevelLoader>(UGameplayStatics::GetActorOfClass(GetWorld(), ALevelLoader::StaticClass())))
		Loader->LoadLevel(0);
}

void UUIManager::ShowMainMenu()
{
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
		GM->SetGameState(EGameState::Menu);

	RefreshHUD();
}

void UUIManager::OnOverlayButton1Clicked()
{
	if (OverlayButton1ActionName != NAME_None)
	{
		// Handle named action
		if (OverlayButton1ActionName == FName("NewRun"))
			OnNewRun();
		else if (OverlayButton1ActionName == FName("Hub"))
			OnHub();
	}
	HideOverlay();
}

void UUIManager::OnOverlayButton2Clicked()
{
	if (OverlayButton2ActionName != NAME_None)
	{
		if (OverlayButton2ActionName == FName("EnterBonus"))
		{
			// Bonus level logic
		}
		else if (OverlayButton2ActionName == FName("Skip"))
		{
			if (ALevelLoader* Loader = Cast<ALevelLoader>(UGameplayStatics::GetActorOfClass(GetWorld(), ALevelLoader::StaticClass())))
				Loader->NextLevel();
		}
	}
	HideOverlay();
}
