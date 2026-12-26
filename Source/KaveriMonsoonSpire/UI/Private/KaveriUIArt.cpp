#include "KaveriUIArt.h"
#include "Fonts/CompositeFont.h"
#include "Misc/Paths.h"
#include "PaperSprite.h"

FSlateFontInfo KaveriUIArt::Font(float PixelSize)
{
	static const TSharedRef<const FCompositeFont> Letters = MakeShared<FStandaloneCompositeFont>(
		NAME_None, FPaths::ProjectContentDir() / TEXT("Slate/Fonts/KaveriPixel.ttf"), EFontHinting::None, EFontLoadingPolicy::LazyLoad);

	// Slate counts in points, of which 72 make 96 screen pixels
	return FSlateFontInfo(Letters, PixelSize * 10.0f * 72.0f / 96.0f);
}

static UPaperSprite* LoadSprite(const TCHAR* Folder, const FString& Name)
{
	return Cast<UPaperSprite>(FSoftObjectPath(FString::Printf(TEXT("/Game/UI/%s/Frames/%s.%s"), Folder, *Name, *Name)).TryLoad());
}

UPaperSprite* KaveriUIArt::LoadPiece(const FString& Name)
{
	return LoadSprite(TEXT("Screen"), TEXT("UI_") + Name);
}

UPaperSprite* KaveriUIArt::LoadPickup(const FString& Name)
{
	return LoadSprite(TEXT("Pickups"), TEXT("Pickup_") + Name);
}

UPaperSprite* KaveriUIArt::LoadTitle(const FString& Name)
{
	return LoadSprite(TEXT("Title"), TEXT("Title_") + Name);
}

FSlateBrush KaveriUIArt::Brush(UPaperSprite* Sprite, const FVector2D& Size, float Border)
{
	FSlateBrush Result;
	Result.ImageSize = Size;
	if (Sprite)
	{
		Result.SetResourceObject(Sprite);
		Result.DrawAs = Border > 0.0f ? ESlateBrushDrawType::Box : ESlateBrushDrawType::Image;
		Result.Margin = FMargin(Border);
	}
	else
	{
		Result.DrawAs = ESlateBrushDrawType::NoDrawType;
	}
	return Result;
}
