#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Components/ScrollBox.h"
#include "KaveriSaveGame.h"
#include "SkillTreeUI.generated.h"

class UButton;
class UTextBlock;
class UImage;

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

UCLASS()
class KAVERIMONSOONSPIRE_API USkillTreeUI : public UUserWidget
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Skills")
	TArray<FSkillNodeEntry> Skills;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UTextBlock* RaindropsText;

	UPROPERTY(BlueprintReadOnly, meta = (BindWidget))
	UScrollBox* NodeContainer;

	UFUNCTION(BlueprintCallable, Category = "UI")
	void Refresh();

protected:
	virtual void NativeConstruct() override;

private:
	void SetupDefaultSkills();
	bool PrerequisitesMet(const TArray<int32>& Reqs) const;
	void BuySkill(int32 Index);
	void ApplySkillEffect(const FString& SkillId);
};
