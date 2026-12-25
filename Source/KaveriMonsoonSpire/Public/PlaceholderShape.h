#pragma once

#include "CoreMinimal.h"

class AActor;
class UMeshComponent;
class UPaperSprite;
class UStaticMeshComponent;

// Plain coloured shapes that stand in for art that hasn't been made or imported yet, and the built-in level art
namespace PlaceholderShape
{
	// Call in a constructor. ShapeName is a mesh in /Engine/BasicShapes. They are 100 units across at scale 1
	void Setup(UStaticMeshComponent* Shape, const TCHAR* ShapeName, const FVector& Scale);

	// True if the actor has a sprite, flipbook or mesh of its own, so the placeholder can be hidden
	bool HasArt(const AActor* Actor, const UStaticMeshComponent* Placeholder);

	void SetColor(UStaticMeshComponent* Shape, const FLinearColor& Color);

	// A picture of the temple by its name in Art/Level/source/build_level.py, such as Floor1
	TSoftObjectPtr<UPaperSprite> LevelPicture(const TCHAR* Name);

	// Draws a sprite's half-transparent pixels as such. Otherwise each pixel is either solid or missing
	void MakeSeeThrough(UMeshComponent* Sprite);
}
