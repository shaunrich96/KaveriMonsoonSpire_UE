#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/Button.h"
#include "SkillTreeUI.generated.h"

class UScrollBox;
class USkillTreeUI;
class UTextBlock;

USTRUCT(BlueprintType)
struct FSkillNodeEntry
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString Id;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString Name;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	FString Description;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	int32 Cost = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite)
	TArray<int32> Prerequisites;
};

// The texts of one row of the skill tree
USTRUCT()
struct FSkillRow
{
	GENERATED_BODY()

	UPROPERTY()
	UTextBlock* Name = nullptr;

	UPROPERTY()
	UTextBlock* Price = nullptr;

	UPROPERTY()
	UTextBlock* Effect = nullptr;

	UPROPERTY()
	UTextBlock* Needs = nullptr;
};

// The button of one row. A plain button can't say which skill it was clicked for
UCLASS()
class KAVERIMONSOONSPIRE_API USkillBuyButton : public UButton
{
	GENERATED_BODY()

public:
	void Setup(USkillTreeUI* InTree, int32 InSkillIndex);

private:
	UPROPERTY()
	USkillTreeUI* Tree = nullptr;

	int32 SkillIndex = INDEX_NONE;

	UFUNCTION()
	void HandleClicked();
};

// Works on its own or as the parent of a Widget Blueprint. With no Blueprint layout it builds a plain one
UCLASS()
class KAVERIMONSOONSPIRE_API USkillTreeUI : public UUserWidget
{
	GENERATED_BODY()

public:
	UPROPERTY(BlueprintReadOnly, Category = "Skills")
	TArray<FSkillNodeEntry> Skills;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidgetOptional))
	UTextBlock* RaindropsText;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidgetOptional))
	UScrollBox* NodeContainer;

	static const TArray<FSkillNodeEntry>& GetDefaultSkills();

	UFUNCTION(BlueprintCallable, Category = "UI")
	void Refresh();

	UFUNCTION(BlueprintPure, Category = "Skills")
	bool IsOwned(int32 Index) const;

	UFUNCTION(BlueprintPure, Category = "Skills")
	bool CanBuy(int32 Index) const;

	// Returns true if the skill was bought and saved
	UFUNCTION(BlueprintCallable, Category = "Skills")
	bool BuySkill(int32 Index);

protected:
	virtual void NativeOnInitialized() override;
	virtual void NativeConstruct() override;

private:
	UPROPERTY()
	TArray<USkillBuyButton*> BuyButtons;

	UPROPERTY()
	TArray<FSkillRow> Rows;

	void BuildDefaultLayout();
	void BuildSkillRows();
	void FocusFirstBuyable();
	bool PrerequisitesMet(const TArray<int32>& Reqs) const;
	FString DescribeNeeds(int32 Index) const; // the skills to buy first
};
