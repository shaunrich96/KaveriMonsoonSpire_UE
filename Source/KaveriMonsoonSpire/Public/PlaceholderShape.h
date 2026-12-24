#pragma once

#include "CoreMinimal.h"

class AActor;
class UStaticMeshComponent;

// Plain coloured shapes that stand in for art that hasn't been made yet
namespace PlaceholderShape
{
	// Call in a constructor. ShapeName is a mesh in /Engine/BasicShapes. They are 100 units across at scale 1
	void Setup(UStaticMeshComponent* Shape, const TCHAR* ShapeName, const FVector& Scale);

	// True if the actor has a sprite, flipbook or mesh of its own, so the placeholder can be hidden
	bool HasArt(const AActor* Actor, const UStaticMeshComponent* Placeholder);

	void SetColor(UStaticMeshComponent* Shape, const FLinearColor& Color);
}
