#pragma once

#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"
#include "Styling/SlateBrush.h"

class UPaperSprite;

// The letters, colours and pictures shared by everything on screen. They are made by the scripts in Art/UI/source
namespace KaveriUIArt
{
	const FLinearColor Gold(0.93f, 0.5f, 0.07f, 1.0f);
	const FLinearColor Cream(0.93f, 0.84f, 0.66f, 1.0f);
	const FLinearColor Water(0.45f, 0.82f, 1.0f, 1.0f);
	const FLinearColor Night(0.012f, 0.007f, 0.03f, 1.0f);

	// The pixel letters, with each of their pixels this many screen pixels wide. A line is ten pixels high, a capital seven
	FSlateFontInfo Font(float PixelSize);

	// Null until Art/import_to_unreal.py has been run. Screen pieces are "Portrait" and so on, pickups "Icon_Shield"
	UPaperSprite* LoadPiece(const FString& Name);
	UPaperSprite* LoadPickup(const FString& Name);
	UPaperSprite* LoadTitle(const FString& Name); // "Back", "Ledge", "Story" and "Logo"

	// For widgets. Border is how much of each side keeps its shape when the picture is stretched, from 0 to 0.5
	FSlateBrush Brush(UPaperSprite* Sprite, const FVector2D& Size, float Border = 0.0f);
}
