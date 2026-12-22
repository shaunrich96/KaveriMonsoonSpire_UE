#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "KaveriGameMode.h"
#include "UIManager.generated.h"

class UButton;
class UTextBlock;
class UImage;
class USkillTreeUI;

UCLASS()
class KAVERIMONSOONSPIRE_API UUIManager : public UUserWidget
{
	GENERATED_BODY()

public:
	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UButton* OverlayButton1;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* OverlayButton1Text;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UButton* OverlayButton2;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* OverlayButton2Text;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* OverlayTitle;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* OverlayBody;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* LevelText;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* HpText;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* RaindropsText;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* WeaponText;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UImage* HpBarFill;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* MessageText;

	UPROPERTY()
	USkillTreeUI* SkillTreeUI;

	UPROPERTY()
	FName OverlayButton1ActionName;

	UPROPERTY()
	FName OverlayButton2ActionName;

	float MessageTimer = 0.0f;

	UFUNCTION(BlueprintCallable, Category = "UI")
	void RefreshHUD();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void ShowMessage(FString Text, float Duration = 3.0f);

	UFUNCTION(BlueprintCallable, Category = "UI")
	void ShowOverlay(FString Title, FString Body, FString Btn1Text, FName Btn1Action, FString Btn2Text = TEXT(""), FName Btn2Action = NAME_None);

	UFUNCTION(BlueprintCallable, Category = "UI")
	void HideOverlay();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void OnNewRun();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void OnHub();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void OnSkillTree();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void OnCloseSkillTree();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void OnResume();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void OnRestart();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void OnQuit();

protected:
	virtual void NativeConstruct() override;
	virtual void NativeTick(const FGeometry& MyGeometry, float InDeltaTime) override;

private:
	UFUNCTION()
	void OnOverlayButton1Clicked();

	UFUNCTION()
	void OnOverlayButton2Clicked();

	void StartNewRun();
	void ShowMainMenu();
};
