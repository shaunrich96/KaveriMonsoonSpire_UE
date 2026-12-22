#include "SkillTreeUI.h"
#include "KaveriSaveGame.h"
#include "KaveriGameMode.h"
#include "KaveriCharacter.h"
#include "Components/Button.h"
#include "Components/TextBlock.h"
#include "Components/Image.h"
#include "Components/ScrollBox.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"

void USkillTreeUI::NativeConstruct()
{
	Super::NativeConstruct();
	SetupDefaultSkills();
	Refresh();
}

void USkillTreeUI::Refresh()
{
	if (!GetWorld()) return;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		if (RaindropsText)
			RaindropsText->SetText(FText::FromString(FString::Printf(TEXT("Raindrops: %d"), GM->Raindrops)));
	}

	if (NodeContainer)
	{
		NodeContainer->ClearChildren();
	}

	for (int32 i = 0; i < Skills.Num(); ++i)
	{
		const FSkillNodeEntry& Data = Skills[i];
		bool bOwned = false;

		// Check save game for owned status
		if (UKaveriSaveGame* Save = Cast<UKaveriSaveGame>(UGameplayStatics::LoadGameFromSlot(TEXT("KaveriSave"), 0)))
		{
			if (i < Save->Skills.Num())
				bOwned = Save->Skills[i].bOwned;
		}

		bool bCanAfford = false;
		if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
			bCanAfford = GM->CanAfford(Data.Cost) && PrerequisitesMet(Data.Prerequisites);

		// Create skill node widget (would be a UserWidget in practice)
		// For now, this is a placeholder - actual nodes created in UMG Blueprint
	}
}

void USkillTreeUI::SetupDefaultSkills()
{
	Skills.SetNum(12);

	Skills[0] = FSkillNodeEntry{ TEXT("blade"), TEXT("Blade Mastery"), TEXT("Melee damage +1"), 10, {} };
	Skills[1] = FSkillNodeEntry{ TEXT("rapid"), TEXT("Rapid Draw"), TEXT("Fire rate +20%"), 15, {} };
	Skills[2] = FSkillNodeEntry{ TEXT("iron"), TEXT("Iron Skin"), TEXT("Max HP +2"), 20, {} };
	Skills[3] = FSkillNodeEntry{ TEXT("step"), TEXT("Monsoon Step"), TEXT("Move speed +20%"), 15, {} };
	Skills[4] = FSkillNodeEntry{ TEXT("pierce"), TEXT("Piercing Shot"), TEXT("Bullets pierce enemies"), 25, {1} };
	Skills[5] = FSkillNodeEntry{ TEXT("spread"), TEXT("Spread Shot"), TEXT("Extra projectile"), 25, {1} };
	Skills[6] = FSkillNodeEntry{ TEXT("shield"), TEXT("Shield of Ganesha"), TEXT("Start runs with 1-hit shield"), 30, {2} };
	Skills[7] = FSkillNodeEntry{ TEXT("wbow"), TEXT("Unlock: Thunder Bow"), TEXT("Sniper playstyle"), 40, {1} };
	Skills[8] = FSkillNodeEntry{ TEXT("wgourd"), TEXT("Unlock: Monsoon Gourd"), TEXT("Crowd control"), 40, {5} };
	Skills[9] = FSkillNodeEntry{ TEXT("wbell"), TEXT("Unlock: Temple Bell"), TEXT("Heavy knockback"), 45, {2} };
	Skills[10] = FSkillNodeEntry{ TEXT("wlotus"), TEXT("Unlock: Lotus Shuriken"), TEXT("Fast dual throws"), 45, {4} };
	Skills[11] = FSkillNodeEntry{ TEXT("arch"), TEXT("Archmage"), TEXT("All damage +30%"), 60, {0, 1, 2} };
}

bool USkillTreeUI::PrerequisitesMet(const TArray<int32>& Reqs) const
{
	for (int32 Req : Reqs)
	{
		if (UKaveriSaveGame* Save = Cast<UKaveriSaveGame>(UGameplayStatics::LoadGameFromSlot(TEXT("KaveriSave"), 0)))
		{
			if (Req < Save->Skills.Num() && !Save->Skills[Req].bOwned)
				return false;
		}
		else
		{
			return false;
		}
	}
	return true;
}

void USkillTreeUI::BuySkill(int32 Index)
{
	if (Index < 0 || Index >= Skills.Num())
		return;

	const FSkillNodeEntry& Data = Skills[Index];
	if (!GetWorld()) return;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		if (!GM->CanAfford(Data.Cost) || !PrerequisitesMet(Data.Prerequisites))
			return;

		GM->SpendRaindrops(Data.Cost);
	}

	if (UKaveriSaveGame* Save = Cast<UKaveriSaveGame>(UGameplayStatics::LoadGameFromSlot(TEXT("KaveriSave"), 0)))
	{
		if (Index < Save->Skills.Num())
			Save->Skills[Index].bOwned = true;
		UGameplayStatics::SaveGameToSlot(Save, TEXT("KaveriSave"), 0);
	}

	ApplySkillEffect(Data.Id);

	if (Data.Id.StartsWith(TEXT("w")))
	{
		int32 WeaponIndex = Index - 7;
		if (UKaveriSaveGame* Save2 = Cast<UKaveriSaveGame>(UGameplayStatics::LoadGameFromSlot(TEXT("KaveriSave"), 0)))
		{
			if (WeaponIndex >= 0 && WeaponIndex < Save2->Weapons.Num())
				Save2->Weapons[WeaponIndex].bUnlocked = true;
			UGameplayStatics::SaveGameToSlot(Save2, TEXT("KaveriSave"), 0);
		}
	}

	Refresh();
}

void USkillTreeUI::ApplySkillEffect(const FString& SkillId)
{
	if (AKaveriCharacter* Player = Cast<AKaveriCharacter>(UGameplayStatics::GetPlayerCharacter(GetWorld(), 0)))
	{
		if (!Player->Stats) return;

		if (SkillId == TEXT("blade"))
			Player->Stats->Damage += 0.5f;
		else if (SkillId == TEXT("rapid"))
			Player->Stats->FireRate *= 0.8f;
		else if (SkillId == TEXT("iron"))
		{
			Player->Stats->MaxHp += 2;
			Player->Stats->CurrentHp += 2;
		}
		else if (SkillId == TEXT("step"))
			Player->Stats->MoveSpeed *= 1.2f;
		else if (SkillId == TEXT("pierce"))
			; // handled in bullet logic
		else if (SkillId == TEXT("spread"))
			Player->Stats->bSpreadShotActive = true;
		else if (SkillId == TEXT("shield"))
			Player->Stats->bShieldActive = true;
		else if (SkillId == TEXT("arch"))
			Player->Stats->Damage *= 1.3f;
	}
}
