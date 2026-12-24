#include "KaveriSaveGame.h"

bool UKaveriSaveGame::IsSkillOwned(const FString& SkillId) const
{
	for (const FSkillNodeData& Skill : Skills)
	{
		if (Skill.SkillId == SkillId)
			return Skill.bOwned;
	}
	return false;
}

void UKaveriSaveGame::SetSkillOwned(const FString& SkillId, bool bOwned)
{
	for (FSkillNodeData& Skill : Skills)
	{
		if (Skill.SkillId == SkillId)
		{
			Skill.bOwned = bOwned;
			return;
		}
	}

	// A new save starts with no skills, so each one is added when it is first bought
	FSkillNodeData NewSkill;
	NewSkill.SkillId = SkillId;
	NewSkill.bOwned = bOwned;
	Skills.Add(NewSkill);
}
