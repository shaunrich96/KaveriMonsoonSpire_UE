#include "SkillTreeUI.h"
#include "AudioManager.h"
#include "KaveriGameMode.h"
#include "KaveriCharacter.h"
#include "KaveriUIArt.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/ButtonSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/ScrollBox.h"
#include "Components/ScrollBoxSlot.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "PaperSprite.h"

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

// Widgets are laid out for a window 1080 pixels high, and the art for one of 720
static constexpr float ArtScale = 1.5f;

static UTextBlock* MakeLetters(UWidgetTree* Tree, float PixelSize, const FLinearColor& Color)
{
	UTextBlock* Text = Tree->ConstructWidget<UTextBlock>();
	Text->SetFont(KaveriUIArt::Font(PixelSize * ArtScale));
	Text->SetColorAndOpacity(FSlateColor(Color));
	Text->SetShadowColorAndOpacity(KaveriUIArt::Night);
	Text->SetShadowOffset(FVector2D(PixelSize * ArtScale));
	return Text;
}

void USkillTreeUI::BuildDefaultLayout()
{
	// AKaveriHUD draws the panel behind this, the title above it and the closing hint below it
	UBorder* Frame = WidgetTree->ConstructWidget<UBorder>();
	Frame->SetBrushColor(FLinearColor(0.0f, 0.0f, 0.0f, 0.0f));
	Frame->SetPadding(FMargin(0.0f, 104.0f, 0.0f, 84.0f) * ArtScale);
	Frame->SetHorizontalAlignment(HAlign_Center);
	WidgetTree->RootWidget = Frame;

	USizeBox* Width = WidgetTree->ConstructWidget<USizeBox>();
	Width->SetWidthOverride(910.0f * ArtScale);
	Frame->SetContent(Width);

	UVerticalBox* Column = WidgetTree->ConstructWidget<UVerticalBox>();
	Width->SetContent(Column);

	UHorizontalBox* Purse = WidgetTree->ConstructWidget<UHorizontalBox>();
	Column->AddChildToVerticalBox(Purse)->SetPadding(FMargin(0.0f, 0.0f, 0.0f, 4.0f) * ArtScale);
	if (UPaperSprite* Drop = KaveriUIArt::LoadPickup(TEXT("Raindrop_00")))
	{
		UImage* Picture = WidgetTree->ConstructWidget<UImage>();
		Picture->SetBrush(KaveriUIArt::Brush(Drop, FVector2D(32.0f * ArtScale)));
		Purse->AddChildToHorizontalBox(Picture);
	}
	RaindropsText = MakeLetters(WidgetTree, 2.0f, KaveriUIArt::Water);
	Purse->AddChildToHorizontalBox(RaindropsText)->SetVerticalAlignment(VAlign_Center);

	NodeContainer = WidgetTree->ConstructWidget<UScrollBox>();
	FScrollBarStyle Bar = NodeContainer->GetWidgetBarStyle();
	for (FSlateBrush* Thumb : {&Bar.NormalThumbImage, &Bar.HoveredThumbImage, &Bar.DraggedThumbImage})
	{
		Thumb->TintColor = FSlateColor(KaveriUIArt::Gold);
	}
	NodeContainer->SetWidgetBarStyle(Bar);
	Column->AddChildToVerticalBox(NodeContainer)->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
}

void USkillTreeUI::BuildSkillRows()
{
	if (!WidgetTree || !NodeContainer)
		return;

	NodeContainer->ClearChildren();

	const FVector2D ButtonSize(40.0f * ArtScale);
	UPaperSprite* Ready = KaveriUIArt::LoadPiece(TEXT("ButtonReady"));
	UPaperSprite* Hover = KaveriUIArt::LoadPiece(TEXT("ButtonHover"));
	UPaperSprite* Off = KaveriUIArt::LoadPiece(TEXT("ButtonOff"));

	for (int32 i = 0; i < Skills.Num(); ++i)
	{
		USkillBuyButton* Button = WidgetTree->ConstructWidget<USkillBuyButton>();
		Button->Setup(this, i);
		if (Ready && Hover && Off)
		{
			FButtonStyle Style = Button->GetStyle();
			Style.SetNormal(KaveriUIArt::Brush(Ready, ButtonSize, 0.2f));
			Style.SetHovered(KaveriUIArt::Brush(Hover, ButtonSize, 0.2f));
			Style.SetPressed(KaveriUIArt::Brush(Hover, ButtonSize, 0.2f));
			Style.SetDisabled(KaveriUIArt::Brush(Off, ButtonSize, 0.2f));
			Style.SetNormalPadding(FMargin(14.0f, 7.0f, 14.0f, 4.0f) * ArtScale);
			Style.SetPressedPadding(FMargin(14.0f, 8.0f, 14.0f, 3.0f) * ArtScale);
			Button->SetStyle(Style);
		}
		else
		{
			Button->SetBackgroundColor(FLinearColor(0.12f, 0.28f, 0.58f, 1.0f));
		}

		// Name and price above, what it does and what it needs below
		UVerticalBox* Lines = WidgetTree->ConstructWidget<UVerticalBox>();
		if (UButtonSlot* Middle = Cast<UButtonSlot>(Button->AddChild(Lines)))
		{
			Middle->SetHorizontalAlignment(HAlign_Fill);
			Middle->SetVerticalAlignment(VAlign_Center);
		}
		auto AddLine = [this, Lines](UTextBlock* Left, UTextBlock* Right)
		{
			UHorizontalBox* Line = WidgetTree->ConstructWidget<UHorizontalBox>();
			Lines->AddChildToVerticalBox(Line);
			Line->AddChildToHorizontalBox(Left)->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
			Line->AddChildToHorizontalBox(Right);
		};

		FSkillRow Row;
		Row.Name = MakeLetters(WidgetTree, 2.0f, KaveriUIArt::Gold);
		Row.Price = MakeLetters(WidgetTree, 2.0f, KaveriUIArt::Water);
		Row.Effect = MakeLetters(WidgetTree, 1.5f, KaveriUIArt::Cream);
		Row.Needs = MakeLetters(WidgetTree, 1.5f, FLinearColor(1.0f, 0.42f, 0.32f, 1.0f));
		Row.Name->SetText(FText::FromString(Skills[i].Name));
		Row.Effect->SetText(FText::FromString(Skills[i].Description));
		AddLine(Row.Name, Row.Price);
		AddLine(Row.Effect, Row.Needs);

		if (UScrollBoxSlot* Place = Cast<UScrollBoxSlot>(NodeContainer->AddChild(Button)))
		{
			Place->SetPadding(FMargin(0.0f, 0.0f, 6.0f, 3.0f) * ArtScale);
		}
		BuyButtons.Add(Button);
		Rows.Add(Row);
	}
}

void USkillTreeUI::Refresh()
{
	if (!GetWorld()) return;

	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (GM && RaindropsText)
	{
		RaindropsText->SetText(FText::Format(INVTEXT("{0} raindrops"), FText::AsNumber(GM->Raindrops)));
	}

	for (int32 i = 0; i < BuyButtons.Num(); ++i)
	{
		const bool bOwned = IsOwned(i);
		const bool bCanBuy = CanBuy(i);
		BuyButtons[i]->SetIsEnabled(bCanBuy);

		const FSkillRow& Row = Rows[i];
		Row.Name->SetColorAndOpacity(FSlateColor(bOwned || bCanBuy ? KaveriUIArt::Gold : FLinearColor(0.45f, 0.4f, 0.45f, 1.0f)));
		Row.Price->SetColorAndOpacity(FSlateColor(bOwned ? FLinearColor(0.45f, 0.85f, 0.3f, 1.0f) : KaveriUIArt::Water));
		Row.Price->SetText(bOwned ? INVTEXT("Owned") : FText::AsNumber(Skills[i].Cost));
		Row.Needs->SetText(FText::FromString(DescribeNeeds(i)));
	}
}

FString USkillTreeUI::DescribeNeeds(int32 Index) const
{
	if (IsOwned(Index))
		return FString();

	TArray<FString> Missing;
	for (int32 Req : Skills[Index].Prerequisites)
	{
		if (!IsOwned(Req))
			Missing.Add(Skills[Req].Name);
	}
	return Missing.Num() > 0 ? TEXT("Needs ") + FString::Join(Missing, TEXT(", ")) : FString();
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
	{
		AAudioManager::Play(this, TEXT("MenuRefuse"));
		return false;
	}

	AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (!GM->PurchaseSkill(Skills[Index].Id, Skills[Index].Cost))
		return false;

	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
	{
		if (Player->Stats)
			Player->Stats->ApplySkill(Skills[Index].Id);
	}

	AAudioManager::Play(this, TEXT("SkillBought"));
	Refresh();
	FocusFirstBuyable(); // the button just used is now switched off
	return true;
}
