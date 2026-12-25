#pragma once

#include "CoreMinimal.h"
#include "KaveriBoss.h"
#include "KaveriBosses.generated.h"

// Level 3. Hovers, and throws wheels of fire from eight arms
UCLASS()
class KAVERIMONSOONSPIRE_API AYakshaGatekeeper : public AKaveriBoss
{
	GENERATED_BODY()

public:
	AYakshaGatekeeper();
};

// Level 6. Keeps her distance, and sends palm leaves in rows and from above
UCLASS()
class KAVERIMONSOONSPIRE_API AArchivist : public AKaveriBoss
{
	GENERATED_BODY()

public:
	AArchivist();
};

// Level 9. Walks and never vanishes. His mace sends waves along the floor, and the black sun behind him bursts
UCLASS()
class KAVERIMONSOONSPIRE_API AEclipseWarden : public AKaveriBoss
{
	GENERATED_BODY()

public:
	AEclipseWarden();
};

// Level 10. Uses what the others know, and more of it
UCLASS()
class KAVERIMONSOONSPIRE_API ADroughtAsura : public AKaveriBoss
{
	GENERATED_BODY()

public:
	ADroughtAsura();
};
