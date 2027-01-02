#include "KaveriHUD.h"
#include "LevelRegions.h"
#include "KaveriBoss.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "KaveriUIArt.h"
#include "SkillTreeUI.h"
#include "WeaponSystem.h"
#include "Blueprint/UserWidget.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "PaperFlipbook.h"
#include "PaperSprite.h"
#include "PlaceholderShape.h"
#include "Slate/SlateTextureAtlasInterface.h"

namespace
{
	const TCHAR* const PieceNames[] = {
		TEXT("Portrait"), TEXT("HpSocket"), TEXT("HpStone"), TEXT("HpLost"), TEXT("HpShield"), TEXT("HpLeft"), TEXT("HpRight"),
		TEXT("BossMid"), TEXT("BossFill"), TEXT("BossLost"), TEXT("BossRest"), TEXT("BossMark"), TEXT("BossEnd"), TEXT("BossEndRight"),
		TEXT("Divider"), TEXT("Panel"), TEXT("Plaque")};
	const TCHAR* const PickupNames[] = {
		TEXT("Raindrop_00"), TEXT("Icon_RapidFire"), TEXT("Icon_SpreadShot"), TEXT("Icon_DamageUp"), TEXT("Icon_Shield"), TEXT("Icon_SpeedUp")};

	constexpr float ChangeSeconds = 0.6f;    // how long lost and healed stones flash
	constexpr float BossLeaveSeconds = 2.0f; // how long the bar of a beaten boss stays
}

AKaveriHUD::AKaveriHUD()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true; // the story runs while the game stands still
	bBlockInput = true; // only while it has the keys, see ShowTitle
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
	for (const TCHAR* Name : PieceNames)
	{
		Pieces.Add(Name, KaveriUIArt::LoadPiece(Name));
	}
	for (const TCHAR* Name : {TEXT("Back"), TEXT("Ledge"), TEXT("Story"), TEXT("Logo")})
	{
		Pieces.Add(Name, KaveriUIArt::LoadTitle(Name));
	}
	IdlePose = Cast<UPaperFlipbook>(FSoftObjectPath(TEXT("/Game/Kaveri/Flipbooks/FB_Kaveri_Idle.FB_Kaveri_Idle")).TryLoad());
	for (const TCHAR* Name : PickupNames)
	{
		Pieces.Add(Name, KaveriUIArt::LoadPickup(Name));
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

void AKaveriHUD::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	if (TitleState == EGameState::Story && GetTitleSeconds() >= GetStoryLength())
	{
		LeaveStory();
	}
	if (GetWorld()->IsPaused())
		return;

	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	const AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(GetOwningPawn());
	if (GM && Kaveri)
	{
		WatchPlayer(*Kaveri, *GM);
	}
	WatchBoss(DeltaSeconds);
}

void AKaveriHUD::WatchPlayer(const AKaveriCharacter& Kaveri, const AKaveriGameMode& GM)
{
	const float Now = GetWorld()->GetTimeSeconds();

	const int32 Hp = Kaveri.GetCurrentHp();
	if (SeenHp != INDEX_NONE && Hp != SeenHp)
	{
		HpBeforeChange = SeenHp;
		HpChangeTime = Now;
	}
	SeenHp = Hp;

	if (SeenRaindrops != INDEX_NONE && GM.Raindrops > SeenRaindrops)
	{
		// Drops caught in quick succession add up
		RaindropsGained = (Now - RaindropTime < 1.0f ? RaindropsGained : 0) + GM.Raindrops - SeenRaindrops;
		RaindropTime = Now;
	}
	SeenRaindrops = GM.Raindrops;
}

void AKaveriHUD::WatchBoss(float DeltaSeconds)
{
	const float Now = GetWorld()->GetTimeSeconds();

	if (!Boss.IsValid())
	{
		for (TActorIterator<AKaveriBoss> It(GetWorld()); It; ++It)
		{
			if (It->IsFightActive())
			{
				Boss = *It;
				BossTrail = 1.0f;
				SeenBossHp = It->CurrentHealth;
				BossBeatenTime = 0.0f;
				break;
			}
		}
		return;
	}

	const int32 Hp = Boss->CurrentHealth;
	if (Hp < SeenBossHp)
	{
		BossHitTime = Now;
	}
	SeenBossHp = Hp;

	// The pale part waits a moment, then runs down to what is left
	const float Share = FMath::Clamp((float)Hp / FMath::Max(1, Boss->MaxHealth), 0.0f, 1.0f);
	if (Now - BossHitTime > 0.4f)
	{
		BossTrail = FMath::Max(Share, BossTrail - 0.5f * DeltaSeconds);
	}
	BossTrail = FMath::Max(BossTrail, Share);

	if (Hp <= 0)
	{
		if (BossBeatenTime <= 0.0f)
		{
			BossBeatenTime = Now;
		}
		else if (Now - BossBeatenTime > BossLeaveSeconds)
		{
			Boss.Reset();
		}
	}
}

void AKaveriHUD::DrawHUD()
{
	Super::DrawHUD();

	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (!Canvas || !GM)
		return;

	UiScale = Canvas->SizeY / 720.0f;

	if (GM->CurrentGameState == EGameState::Title)
	{
		DrawTitle();
		return;
	}
	if (GM->CurrentGameState == EGameState::Story)
	{
		DrawStory();
		return;
	}

	if (GM->CurrentGameState != EGameState::SkillTree)
	{
		DrawStatus(*GM);
		DrawBossHealth();
	}

	switch (GM->CurrentGameState)
	{
	case EGameState::GameOver:
		DrawDefeat(*GM);
		break;
	case EGameState::LevelEnd:
		DrawScreen(TEXT("LEVEL CLEAR"), GM->HasFoundSanctum() ? TEXT("Press jump to follow the sound of rain") : TEXT("Press jump to continue"), GM->CanContinue());
		break;
	case EGameState::Victory:
		DrawScreen(TEXT("VICTORY"), TEXT("Press jump to go home"), GM->CanContinue());
		break;
	case EGameState::Paused:
		DrawScreen(TEXT("PAUSED"), TEXT("Press Esc or Start to continue"), true);
		DrawControls();
		break;
	case EGameState::SkillTree:
	{
		// The frame, title and hint leave the middle to the widget
		const float Middle = GetScreenWidth() * 0.5f;
		DrawBlock(KaveriUIArt::Night.CopyWithNewOpacity(0.75f), 0.0f, 0.0f, GetScreenWidth(), 720.0f);
		DrawFrame(TEXT("Panel"), Middle - 480.0f, 84.0f, 960.0f, 572.0f, 20.0f);
		DrawLetters(TEXT("SKILL TREE"), KaveriUIArt::Gold, Middle, 14.0f, 5.0f, 0.5f);
		DrawPiece(TEXT("Divider"), Middle - 160.0f, 52.0f, 320.0f, 44.0f);
		DrawLetters(TEXT("Press T or Y / Triangle to close"), KaveriUIArt::Cream, Middle, 674.0f, 2.0f, 0.5f);
		break;
	}
	default:
		if (GetWorld()->GetTimeSeconds() < MessageEndTime)
		{
			// Below the name of the place while that is up
			DrawLetters(Message, KaveriUIArt::Cream, GetScreenWidth() * 0.5f, bShowsPlace ? 236.0f : 118.0f, 3.0f, 0.5f);
		}
		break;
	}
}

void AKaveriHUD::DrawStatus(const AKaveriGameMode& GM)
{
	const AKaveriCharacter* Kaveri = Cast<AKaveriCharacter>(GetOwningPawn());
	if (!Kaveri)
		return;

	DrawHealth(*Kaveri);
	if (Kaveri->WeaponSystem)
	{
		DrawWeapons(*Kaveri);
	}
	DrawRaindrops(GM);
	DrawLives(GM);
	DrawPowerUps(*Kaveri);

	const FString Level = GM.Place == EClimbPlace::Level
		? FString::Printf(TEXT("LEVEL %d/%d"), GM.CurrentLevelIndex + 1, GM.TotalLevels)
		: LevelRegions::In(GM.Place, GM.CurrentLevelIndex).Title.ToUpper();
	const float Width = MeasureLetters(Level, 2.0f) + 36.0f;
	const float Middle = GetScreenWidth() * 0.5f;
	DrawFrame(TEXT("Plaque"), Middle - Width * 0.5f, 12.0f, Width, 34.0f, 14.0f);
	DrawLetters(Level, KaveriUIArt::Cream, Middle, 20.0f, 2.0f, 0.5f);
	DrawPlace(GM);
}

void AKaveriHUD::DrawPlace(const AKaveriGameMode& GM)
{
	const float Now = GetWorld()->GetTimeSeconds();
	if (LevelShown != GM.CurrentLevelIndex || PlaceShown != GM.Place)
	{
		LevelShown = GM.CurrentLevelIndex;
		PlaceShown = GM.Place;
		PlaceTime = Now;
	}

	// The name of the place and its part of the tale, for as long as it takes to read them
	const FString Story = LevelRegions::GetStoryIn(PlaceShown, LevelShown);
	const float Seconds = 3.0f + 0.05f * Story.Len();
	const float Since = Now - PlaceTime;
	if ((GM.CurrentGameState != EGameState::Playing && GM.CurrentGameState != EGameState::Hub) || Since > Seconds)
	{
		bShowsPlace = false;
		return;
	}
	bShowsPlace = true;

	const float Light = FMath::Clamp(FMath::Min(Since * 2.0f, (Seconds - Since) * 1.5f), 0.0f, 1.0f);
	const float Middle = GetScreenWidth() * 0.5f;
	const float Width = MeasureLetters(Story, 2.0f) + 60.0f;
	DrawBlock(KaveriUIArt::Night.CopyWithNewOpacity(0.72f * Light), Middle - Width * 0.5f, 142.0f, Width, 78.0f);
	DrawLetters(LevelRegions::In(PlaceShown, LevelShown).Title, KaveriUIArt::Gold.CopyWithNewOpacity(Light), Middle, 152.0f, 4.0f, 0.5f);
	DrawLetters(Story, KaveriUIArt::Cream.CopyWithNewOpacity(Light), Middle, 194.0f, 2.0f, 0.5f);
}

void AKaveriHUD::DrawHealth(const AKaveriCharacter& Kaveri)
{
	const float Now = GetWorld()->GetTimeSeconds();
	const int32 Hp = Kaveri.GetCurrentHp();
	const int32 MaxHp = Kaveri.GetMaxHp();
	const bool bChanged = Now - HpChangeTime < ChangeSeconds;
	const bool bHurt = bChanged && Hp < HpBeforeChange;
	const bool bBlink = FMath::Fmod(Now - HpChangeTime, 0.2f) < 0.12f;

	// Her face flushes red as she is hit
	DrawPiece(TEXT("Portrait"), 14.0f, 12.0f, 92.0f, 92.0f, bHurt && bBlink ? FLinearColor(1.0f, 0.35f, 0.35f, 1.0f) : FLinearColor::White);

	// One stone for each hit point, set in a gold band. A long band gets narrower stones
	const float Stone = FMath::Min(42.0f, 420.0f / FMath::Max(1, MaxHp));
	const float Left = 112.0f;
	const float Top = 14.0f;
	const float First = Left + 30.0f;
	const float Pulse = 0.75f + 0.25f * FMath::Cos(Now * 8.0f);

	for (int32 i = 0; i < MaxHp; ++i)
	{
		const float X = First + i * Stone;
		DrawPiece(TEXT("HpSocket"), X, Top, Stone, 34.0f, FLinearColor::White, FLinearColor(0.1f, 0.02f, 0.04f, 1.0f));
		if (i < Hp)
		{
			const bool bHealed = bChanged && i >= HpBeforeChange && bBlink;
			const float Light = Hp == 1 ? Pulse : 1.0f; // the last one beats
			DrawPiece(bHealed ? TEXT("HpLost") : TEXT("HpStone"), X, Top, Stone, 34.0f, FLinearColor(Light, Light, Light, 1.0f), FLinearColor(0.8f, 0.05f, 0.1f, 1.0f));
		}
		else if (bHurt && i < HpBeforeChange && bBlink)
		{
			DrawPiece(TEXT("HpLost"), X, Top, Stone, 34.0f);
		}
	}
	DrawPiece(TEXT("HpRight"), First + MaxHp * Stone, Top, 34.0f, 34.0f);

	const UPlayerStats* Stats = Kaveri.Stats;
	if (Stats && (Stats->bStartingShieldReady || Kaveri.GetPowerUpShare(EPowerUpType::Shield) > 0.0f))
	{
		const float Glow = 0.8f + 0.2f * FMath::Sin(Now * 5.0f);
		for (int32 i = 0; i < MaxHp; ++i)
		{
			DrawPiece(TEXT("HpShield"), First + i * Stone, Top, Stone, 34.0f, FLinearColor(1.0f, 1.0f, 1.0f, Glow));
		}
	}
	DrawPiece(TEXT("HpLeft"), Left, Top, 34.0f, 34.0f);
}

void AKaveriHUD::DrawWeapons(const AKaveriCharacter& Kaveri)
{
	const UWeaponSystem& Weapons = *Kaveri.WeaponSystem;
	const float Middle = 78.0f;
	float X = 116.0f;

	for (int32 i = 0; i < Weapons.Weapons.Num() && WeaponIcons.IsValidIndex(i); ++i)
	{
		const EWeaponType Type = (EWeaponType)i;
		const bool bInHand = Type == Weapons.GetCurrentWeapon();
		const bool bOwned = Weapons.CanUnlockWeapon(Type);
		const float Size = bInHand ? 48.0f : 36.0f;
		const float Y = Middle - Size * 0.5f;

		if (bInHand)
		{
			// A bright frame while a switch strike is waiting
			const float Rim = Weapons.IsSwitchStrikeReady() ? 3.0f : 1.0f;
			DrawBlock(Weapons.IsSwitchStrikeReady() ? FLinearColor::White : KaveriUIArt::Gold, X - Rim, Y - Rim, Size + 2.0f * Rim, Size + 2.0f * Rim);
		}
		if (WeaponIcons[i])
		{
			const float Light = bInHand ? 1.0f : bOwned ? 0.75f : 0.12f;
			DrawSprite(WeaponIcons[i], X, Y, Size, Size, FLinearColor(Light, Light, Light, 1.0f));
		}
		else
		{
			DrawBlock(bOwned ? Weapons.Weapons[i].BulletColor : FLinearColor(0.1f, 0.1f, 0.1f, 1.0f), X, Y, Size, Size);
		}
		DrawLetters(FString::FromInt(i + 1), bInHand ? KaveriUIArt::Gold : bOwned ? KaveriUIArt::Cream : FLinearColor(0.3f, 0.3f, 0.3f, 1.0f), X + 1.0f, Y + Size - 13.0f, 1.5f);

		if (bInHand && Kaveri.GetCharge() > 0.0f)
		{
			DrawBlock(KaveriUIArt::Night, X, Y + Size + 2.0f, Size, 7.0f);
			DrawBlock(Kaveri.GetCharge() >= 1.0f ? FLinearColor::White : KaveriUIArt::Gold, X + 1.0f, Y + Size + 3.0f, (Size - 2.0f) * Kaveri.GetCharge(), 5.0f);
		}
		X += Size + 6.0f;
	}
	DrawLetters(Weapons.GetCurrentWeaponName(), KaveriUIArt::Cream, X + 6.0f, Middle - 8.0f, 2.0f);
}

void AKaveriHUD::DrawRaindrops(const AKaveriGameMode& GM)
{
	// The drop jumps a little as another one joins it
	const float Since = GetWorld()->GetTimeSeconds() - RaindropTime;
	const float Hop = Since < 0.25f ? 6.0f * FMath::Sin(Since / 0.25f * PI) : 0.0f;
	const FString Count = FText::AsNumber(GM.Raindrops).ToString();

	DrawPiece(TEXT("Raindrop_00"), 8.0f, 98.0f - Hop, 56.0f, 56.0f, FLinearColor::White, KaveriUIArt::Water);
	DrawLetters(Count, KaveriUIArt::Water, 60.0f, 118.0f, 2.0f);
	if (Since < 1.0f)
	{
		DrawLetters(FString::Printf(TEXT("+%d"), RaindropsGained), FLinearColor(1.0f, 1.0f, 1.0f, FMath::Min(1.0f, 3.0f * (1.0f - Since))), 72.0f + MeasureLetters(Count, 2.0f), 118.0f - 10.0f * Since, 2.0f);
	}
}

void AKaveriHUD::DrawLives(const AKaveriGameMode& GM)
{
	// The one just lost blinks before it goes dark
	const bool bBlink = GM.CurrentGameState == EGameState::GameOver && GM.GetGameOverSeconds() < 2.0f && FMath::Fmod(GM.GetGameOverSeconds(), 0.3f) < 0.15f;
	for (int32 i = 0; i < GM.StartingLives; ++i)
	{
		const bool bLeft = i < GM.Lives || (bBlink && i == GM.Lives);
		DrawPiece(TEXT("Portrait"), 16.0f + i * 40.0f, 152.0f, 36.0f, 36.0f, bLeft ? FLinearColor::White : FLinearColor(0.08f, 0.08f, 0.08f, 0.9f), bLeft ? KaveriUIArt::Gold : KaveriUIArt::Night);
	}
}

void AKaveriHUD::DrawDefeat(const AKaveriGameMode& GM)
{
	// Darkens slowly, so her defeat animation (3 seconds) can be seen
	const float Darkness = FMath::Clamp(GM.GetGameOverSeconds() / 3.0f, 0.0f, 1.0f);
	if (GM.Lives > 0)
	{
		DrawScreen(GM.Lives == 1 ? FString(TEXT("1 LIFE LEFT")) : FString::Printf(TEXT("%d LIVES LEFT"), GM.Lives),
			FString::Printf(TEXT("Press jump to go back to level %d"), GM.CheckpointLevel + 1), GM.CanRetry(), Darkness);
	}
	else
	{
		DrawScreen(TEXT("GAME OVER"), TEXT("Press jump to start anew from level 1"), GM.CanRetry(), Darkness);
	}
	if (GM.CanRetry())
	{
		DrawLetters(TEXT("T or Y / Triangle to wake in the temple courtyard"), KaveriUIArt::Cream, GetScreenWidth() * 0.5f, 292.0f, 2.0f, 0.5f);
	}
}

void AKaveriHUD::DrawPowerUps(const AKaveriCharacter& Kaveri)
{
	static const TPair<EPowerUpType, FName> Kinds[] = {
		{EPowerUpType::Shield, TEXT("Icon_Shield")}, {EPowerUpType::SpreadShot, TEXT("Icon_SpreadShot")}, {EPowerUpType::RapidFire, TEXT("Icon_RapidFire")},
		{EPowerUpType::DamageUp, TEXT("Icon_DamageUp")}, {EPowerUpType::SpeedUp, TEXT("Icon_SpeedUp")}};

	float X = GetScreenWidth() - 20.0f;
	for (const TPair<EPowerUpType, FName>& Kind : Kinds)
	{
		const float Share = Kaveri.GetPowerUpShare(Kind.Key);
		if (Share <= 0.0f)
			continue;

		X -= 60.0f;
		const bool bEnding = Share < 0.25f && FMath::Fmod(GetWorld()->GetTimeSeconds(), 0.3f) < 0.12f;
		// The coin fills only the middle of its picture
		DrawPiece(Kind.Value, X - 10.0f, 2.0f, 80.0f, 80.0f, FLinearColor(1.0f, 1.0f, 1.0f, bEnding ? 0.35f : 1.0f), KaveriUIArt::Gold);
		DrawBlock(KaveriUIArt::Night, X + 5.0f, 76.0f, 50.0f, 8.0f);
		DrawBlock(KaveriUIArt::Gold, X + 6.0f, 77.0f, 48.0f * Share, 6.0f);
		X -= 6.0f;
	}
}

void AKaveriHUD::DrawBossHealth()
{
	const AKaveriBoss* Shown = Boss.Get();
	if (!Shown)
		return;

	constexpr float BarWidth = 560.0f;
	const float Now = GetWorld()->GetTimeSeconds();
	const float Left = (GetScreenWidth() - BarWidth) * 0.5f;
	const float Top = 672.0f;
	const float Share = FMath::Clamp((float)Shown->CurrentHealth / FMath::Max(1, Shown->MaxHealth), 0.0f, 1.0f);

	DrawPiece(TEXT("BossMid"), Left, Top, BarWidth, 34.0f, FLinearColor::White, KaveriUIArt::Night);
	DrawPiece(TEXT("BossLost"), Left, Top, BarWidth * BossTrail, 34.0f, FLinearColor::White, FLinearColor::White);
	// Grey while it can't be hurt
	const bool bFlash = Now - BossHitTime < 0.08f;
	DrawPiece(Shown->bIsTransitioning ? TEXT("BossRest") : bFlash ? TEXT("BossLost") : TEXT("BossFill"), Left, Top, BarWidth * Share, 34.0f, FLinearColor::White, FLinearColor(0.8f, 0.15f, 0.05f, 1.0f));

	for (float Mark : {Shown->Phase2HealthThreshold, Shown->Phase3HealthThreshold, Shown->EnragedHealthThreshold})
	{
		DrawPiece(TEXT("BossMark"), Left + BarWidth * Mark - 8.0f, Top, 16.0f, 34.0f, Share > Mark ? FLinearColor::White : FLinearColor(0.35f, 0.35f, 0.35f, 1.0f), KaveriUIArt::Gold);
	}
	DrawPiece(TEXT("BossEnd"), Left - 50.0f, Top - 6.0f, 56.0f, 46.0f);
	DrawPiece(TEXT("BossEndRight"), Left + BarWidth - 6.0f, Top - 6.0f, 56.0f, 46.0f);

	FString Phase;
	switch (Shown->CurrentPhase)
	{
	case EBossPhase::Phase1: break;
	case EBossPhase::Phase2: Phase = TEXT(" - PHASE 2"); break;
	case EBossPhase::Phase3: Phase = TEXT(" - PHASE 3"); break;
	case EBossPhase::Enraged: Phase = TEXT(" - ENRAGED"); break;
	case EBossPhase::Defeated: Phase = TEXT(" - DEFEATED"); break;
	}
	DrawLetters(Shown->BossName + Phase, Shown->CurrentPhase == EBossPhase::Enraged ? FLinearColor(1.0f, 0.3f, 0.12f, 1.0f) : KaveriUIArt::Cream, GetScreenWidth() * 0.5f, Top - 28.0f, 3.0f, 0.5f);
}

void AKaveriHUD::DrawScreen(const FString& Title, const FString& Prompt, bool bShowPrompt, float Darkness)
{
	const float Middle = GetScreenWidth() * 0.5f;

	DrawBlock(KaveriUIArt::Night.CopyWithNewOpacity(0.7f * Darkness), 0.0f, 0.0f, GetScreenWidth(), 720.0f);
	// High enough to leave her in view
	DrawLetters(Title, KaveriUIArt::Gold, Middle, 112.0f, 9.0f, 0.5f);
	DrawPiece(TEXT("Divider"), Middle - 240.0f, 184.0f, 480.0f, 66.0f);

	if (bShowPrompt)
	{
		DrawLetters(Prompt, KaveriUIArt::Cream, Middle, 254.0f, 3.0f, 0.5f);
	}
}

void AKaveriHUD::DrawControls()
{
	static const TCHAR* const Controls[][3] = {
		{TEXT("Move"), TEXT("A D / Arrows"), TEXT("Left stick")},
		{TEXT("Jump, again in the air"), TEXT("Space / W"), TEXT("A / Cross")},
		{TEXT("Crouch"), TEXT("S / Left Ctrl"), TEXT("Stick down")},
		{TEXT("Attack, hold to charge"), TEXT("Left click"), TEXT("X / Square")},
		{TEXT("Dash, hold to sprint"), TEXT("Left Shift"), TEXT("B / Circle")},
		{TEXT("Weapons"), TEXT("1-5 / Q E"), TEXT("LB RB")},
		{TEXT("Skill tree"), TEXT("T"), TEXT("Y / Triangle")}};

	const float Left = GetScreenWidth() * 0.5f - 400.0f;
	DrawFrame(TEXT("Panel"), Left, 316.0f, 800.0f, 307.0f, 20.0f);
	DrawLetters(TEXT("Keyboard"), KaveriUIArt::Gold, Left + 370.0f, 338.0f, 2.0f);
	DrawLetters(TEXT("Controller"), KaveriUIArt::Gold, Left + 600.0f, 338.0f, 2.0f);
	float Y = 372.0f;
	for (const TCHAR* const (&Row)[3] : Controls)
	{
		DrawLetters(Row[0], KaveriUIArt::Cream, Left + 34.0f, Y, 2.0f);
		DrawLetters(Row[1], FLinearColor::White, Left + 370.0f, Y, 2.0f);
		DrawLetters(Row[2], FLinearColor::White, Left + 600.0f, Y, 2.0f);
		Y += 33.0f;
	}
}

float AKaveriHUD::GetScreenWidth() const
{
	return Canvas->SizeX / UiScale;
}

void AKaveriHUD::DrawBlock(const FLinearColor& Color, float X, float Y, float Width, float Height)
{
	DrawRect(Color, X * UiScale, Y * UiScale, Width * UiScale, Height * UiScale);
}

void AKaveriHUD::DrawSprite(const UPaperSprite* Sprite, float X, float Y, float Width, float Height, const FLinearColor& Tint)
{
	const FSlateAtlasData Picture = Sprite->GetSlateAtlasData();
	if (Picture.AtlasTexture)
	{
		DrawTexture(Picture.AtlasTexture, X * UiScale, Y * UiScale, Width * UiScale, Height * UiScale, Picture.StartUV.X, Picture.StartUV.Y, Picture.SizeUV.X, Picture.SizeUV.Y, Tint);
	}
}

void AKaveriHUD::DrawPiece(FName Name, float X, float Y, float Width, float Height, const FLinearColor& Tint, const FLinearColor& Plain)
{
	if (Width <= 0.0f)
		return;

	if (const UPaperSprite* Sprite = Pieces.FindRef(Name))
	{
		DrawSprite(Sprite, X, Y, Width, Height, Tint);
	}
	else if (Plain.A > 0.0f)
	{
		DrawBlock(Plain, X + 1.0f, Y + Height * 0.25f, Width - 2.0f, Height * 0.5f);
	}
}

void AKaveriHUD::DrawFrame(FName Name, float X, float Y, float Width, float Height, float Corner, float Opacity)
{
	const UPaperSprite* Sprite = Pieces.FindRef(Name);
	const FSlateAtlasData Picture = Sprite ? Sprite->GetSlateAtlasData() : FSlateAtlasData(nullptr, FVector2D::ZeroVector, FVector2D::ZeroVector);
	if (!Picture.AtlasTexture)
	{
		DrawBlock(KaveriUIArt::Night.CopyWithNewOpacity(0.85f * Opacity), X, Y, Width, Height);
		return;
	}

	// The art is stored at twice its size
	const FVector2D Size = PlaceholderShape::PictureSize(Sprite) * 0.5;
	const float XTo[] = {X, X + Corner, X + Width - Corner, X + Width};
	const float YTo[] = {Y, Y + Corner, Y + Height - Corner, Y + Height};
	const float UFrom[] = {0.0f, Corner / (float)Size.X, 1.0f - Corner / (float)Size.X, 1.0f};
	const float VFrom[] = {0.0f, Corner / (float)Size.Y, 1.0f - Corner / (float)Size.Y, 1.0f};
	for (int32 Row = 0; Row < 3; ++Row)
	{
		for (int32 Column = 0; Column < 3; ++Column)
		{
			// Whole screen pixels, so that no seams show between see-through parts
			const float Left = FMath::RoundToFloat(XTo[Column] * UiScale);
			const float Top = FMath::RoundToFloat(YTo[Row] * UiScale);
			DrawTexture(Picture.AtlasTexture, Left, Top, FMath::RoundToFloat(XTo[Column + 1] * UiScale) - Left, FMath::RoundToFloat(YTo[Row + 1] * UiScale) - Top,
				Picture.StartUV.X + UFrom[Column] * Picture.SizeUV.X, Picture.StartUV.Y + VFrom[Row] * Picture.SizeUV.Y,
				(UFrom[Column + 1] - UFrom[Column]) * Picture.SizeUV.X, (VFrom[Row + 1] - VFrom[Row]) * Picture.SizeUV.Y, FLinearColor(1.0f, 1.0f, 1.0f, Opacity));
		}
	}
}

float AKaveriHUD::MeasureLetters(const FString& Text, float PixelSize) const
{
	return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, KaveriUIArt::Font(PixelSize * UiScale)).X / UiScale;
}

void AKaveriHUD::DrawLetters(const FString& Text, const FLinearColor& Color, float X, float Y, float PixelSize, float Align)
{
	if (Align > 0.0f)
	{
		X -= MeasureLetters(Text, PixelSize) * Align;
	}

	FCanvasTextItem Item(FVector2D(FMath::RoundToFloat(X * UiScale), FMath::RoundToFloat(Y * UiScale)), FText::FromString(Text), KaveriUIArt::Font(PixelSize * UiScale), Color);
	Item.Font = GEngine->GetMediumFont(); // never seen, but without a font asset the canvas draws nothing

	// A dark edge, heavier below, keeps it readable against the sky
	const FVector2D Start = Item.Position;
	const float Edge = PixelSize * UiScale;
	Item.SetColor(KaveriUIArt::Night.CopyWithNewOpacity(Color.A));
	for (const FVector2D& Step : {FVector2D(-1, 0), FVector2D(1, 0), FVector2D(0, -1), FVector2D(0, 1), FVector2D(1, 1), FVector2D(-1, 1), FVector2D(0, 2), FVector2D(1, 2)})
	{
		Item.Position = Start + Step * Edge;
		Canvas->DrawItem(Item);
	}
	Item.Position = Start;
	Item.SetColor(Color);
	Canvas->DrawItem(Item);
}
