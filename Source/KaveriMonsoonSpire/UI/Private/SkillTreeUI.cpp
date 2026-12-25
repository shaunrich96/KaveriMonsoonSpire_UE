#include "SkillTreeUI.h"
#include "KaveriGameMode.h"
#include "KaveriCharacter.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/ScrollBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"

void USkillBuyButton::Setup(USkillTreeUI* InTree, int32 InSkillIndex)
{
	Tree = InTree;
	SkillIndex = InSkillIndex;
	OnClicked.AddDynamic(this, &USkillBuyButton::HandleClicked);
}

void USkillBuyButton::HandleClicked()
{
	if (Tree)
		Tree->BuySkill(SkillIndex);
}

const TArray<FSkillNodeEntry>& USkillTreeUI::GetDefaultSkills()
{
	// Prerequisites are positions in this list
	static const TArray<FSkillNodeEntry> DefaultSkills = {
		FSkillNodeEntry{ TEXT("blade"), TEXT("Blade Mastery"), TEXT("Melee damage +1"), 10, {} },
		FSkillNodeEntry{ TEXT("rapid"), TEXT("Rapid Draw"), TEXT("Fire rate +20%"), 15, {} },
		FSkillNodeEntry{ TEXT("iron"), TEXT("Iron Skin"), TEXT("Max HP +2"), 20, {} },
		FSkillNodeEntry{ TEXT("step"), TEXT("Monsoon Step"), TEXT("Move speed +20%"), 15, {} },
		FSkillNodeEntry{ TEXT("pierce"), TEXT("Piercing Shot"), TEXT("Bullets pierce enemies"), 25, {1} },
		FSkillNodeEntry{ TEXT("spread"), TEXT("Spread Shot"), TEXT("Extra projectile for gourd and lotus"), 25, {1} },
		FSkillNodeEntry{ TEXT("shield"), TEXT("Shield of Ganesha"), TEXT("Start runs with 1-hit shield"), 30, {2} },
		FSkillNodeEntry{ TEXT("wbow"), TEXT("Unlock: Thunder Bow"), TEXT("Sniper playstyle"), 40, {1} },
		FSkillNodeEntry{ TEXT("wgourd"), TEXT("Unlock: Monsoon Gourd"), TEXT("Crowd control"), 40, {5} },
		FSkillNodeEntry{ TEXT("wbell"), TEXT("Unlock: Temple Bell"), TEXT("Heavy knockback"), 45, {2} },
		FSkillNodeEntry{ TEXT("wlotus"), TEXT("Unlock: Lotus Shuriken"), TEXT("Fast dual throws"), 45, {4} },
		FSkillNodeEntry{ TEXT("arch"), TEXT("Archmage"), TEXT("All damage +30%"), 60, {0, 1, 2} },
	};
	return DefaultSkills;
}

void USkillTreeUI::NativeOnInitialized()
{
	Super::NativeOnInitialized();

	Skills = GetDefaultSkills();

	if (WidgetTree && !WidgetTree->RootWidget)
		BuildDefaultLayout();
	BuildSkillRows();
}

void USkillTreeUI::NativeConstruct()
{
	Super::NativeConstruct();
	Refresh();
	FocusFirstBuyable();
}

void USkillTreeUI::FocusFirstBuyable()
{
	// A controller can only move between buttons once one of them has focus
	for (USkillBuyButton* Button : BuyButtons)
	{
		if (Button->GetIsEnabled())
		{
			Button->SetFocus();
			return;
		}
	}
}

void USkillTreeUI::BuildDefaultLayout()
{
	// AKaveriHUD darkens the game and draws the title above this and the closing hint below it
	UBorder* Frame = WidgetTree->ConstructWidget<UBorder>();
	Frame->SetBrushColor(FLinearColor(0.0f, 0.0f, 0.0f, 0.0f));
	Frame->SetPadding(FMargin(160.0f, 130.0f, 160.0f, 100.0f));
	WidgetTree->RootWidget = Frame;

	UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>();
	Frame->SetContent(Column);

	RaindropsText = WidgetTree->ConstructWidget<UTextBlock>();
	Column->AddChildToVerticalBox(RaindropsText)->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 16.0f));

	NodeContainer = WidgetTree->ConstructWidget<UScrollBox>();
	Column->AddChildToVerticalBox(NodeContainer)->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
}

void USkillTreeUI::BuildSkillRows()
{
	if (!WidgetTree || !NodeContainer)
		return;

	NodeContainer->ClearChildren();

	for (int32 i = 0; i < Skills.Num(); ++i)
	{
		USkillBuyButton* Button = WidgetTree->ConstructWidget<USkillBuyButton>();
		Button->Setup(this, i);
		Button->SetBackgroundColor(FLinearColor(0.12f, 0.28f, 0.58f, 1.0f));

		UTextBlock* Label = WidgetTree->ConstructWidget<UTextBlock>();
		Button->AddChild(Label);
		NodeContainer->AddChild(Button);

		BuyButtons.Add(Button);
		BuyLabels.Add(Label);
	}
}

void USkillTreeUI::Refresh()
{
	if (!GetWorld()) return;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		if (RaindropsText)
			RaindropsText->SetText(FText::FromString(FString::Printf(TEXT("Raindrops: %d"), GM->Raindrops)));
	}

	for (int32 i = 0; i < BuyButtons.Num(); ++i)
	{
		BuyButtons[i]->SetIsEnabled(CanBuy(i));
		BuyLabels[i]->SetText(FText::FromString(DescribeSkill(i)));
	}
}

FString USkillTreeUI::DescribeSkill(int32 Index) const
{
	const FSkillNodeEntry& Skill = Skills[Index];

	FString Status = FString::Printf(TEXT("%d raindrops"), Skill.Cost);
	if (IsOwned(Index))
	{
		Status = TEXT("Owned");
	}
	else
	{
		for (int32 Req : Skill.Prerequisites)
		{
			if (!IsOwned(Req))
				Status += FString::Printf(TEXT(", needs %s"), *Skills[Req].Name);
		}
	}

	return FString::Printf(TEXT("%s - %s (%s)"), *Skill.Name, *Skill.Description, *Status);
}

bool USkillTreeUI::IsOwned(int32 Index) const
{
	if (!Skills.IsValidIndex(Index) || !GetWorld())
		return false;

	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	return GM && GM->IsSkillOwned(Skills[Index].Id);
}

bool USkillTreeUI::PrerequisitesMet(const TArray<int32>& Reqs) const
{
	for (int32 Req : Reqs)
	{
		if (!IsOwned(Req))
			return false;
	}
	return true;
}

bool USkillTreeUI::CanBuy(int32 Index) const
{
	if (!Skills.IsValidIndex(Index) || !GetWorld())
		return false;

	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	return GM && !IsOwned(Index) && GM->CanAfford(Skills[Index].Cost) && PrerequisitesMet(Skills[Index].Prerequisites);
}

bool USkillTreeUI::BuySkill(int32 Index)
{
	if (!CanBuy(Index))
		return false;

	AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (!GM->PurchaseSkill(Skills[Index].Id, Skills[Index].Cost))
		return false;

	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
	{
		if (Player->Stats)
			Player->Stats->ApplySkill(Skills[Index].Id);
	}

	Refresh();
	FocusFirstBuyable(); // the button just used is now switched off
	return true;
}
