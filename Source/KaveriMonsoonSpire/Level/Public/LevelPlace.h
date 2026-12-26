#pragma once

#include "CoreMinimal.h"
#include "LevelPlace.generated.h"

// Where on her way she is
UENUM(BlueprintType)
enum class EClimbPlace : uint8
{
	Level,     // one of the fifty levels
	Courtyard, // the temple courtyard, from which she starts. Nothing can hurt her there
	Sanctum    // a hidden Monsoon Sanctum, between two levels
};
