#include "LevelSupports.h"
#include "LevelLayout.h"
#include "PlaceholderShape.h"
#include "PaperGroupedSpriteComponent.h"
#include "PaperSprite.h"

namespace
{
	// Behind the blocks, which are at -10, and the spikes of pits, in front of a pit's shaft at -14
	constexpr float ColumnY = -13.0f;
	constexpr float ShaftY = -13.4f;
	constexpr float TallBack = -195.0f;
	constexpr float LineY = -12.6f;
	constexpr float RockY = -10.0f;
	constexpr float BackWallY = -250.0f; // in front of the near row, which would show through it

	constexpr float LineStep = 48.0f;
	constexpr float PieceStep = 100.0f;

	// A ceiling further up than this is not what a platform hangs from
	constexpr int32 HangsAtMost = 8; // blocks wide
	constexpr int32 LongestLine = 9;

	struct FLook
	{
		const TCHAR* Start; // of the region's name, so that a place by night is built like the place by day
		int32 Kind;         // 0 pillar, 1 post, 2 trunk
		FLinearColor Color;
	};

	const FLook Looks[] = {
		{ TEXT("Temple"), 0, FLinearColor(0.62f, 0.6f, 0.8f) },
		{ TEXT("Jungle"), 2, FLinearColor(0.62f, 0.72f, 0.5f) },
		{ TEXT("Grove"), 2, FLinearColor(0.9f, 0.8f, 0.7f) },
		{ TEXT("Mangrove"), 2, FLinearColor(0.5f, 0.6f, 0.5f) },
		{ TEXT("Banyan"), 2, FLinearColor(0.7f, 0.72f, 0.6f) },
		{ TEXT("Bamboo"), 1, FLinearColor(0.9f, 1.0f, 0.55f) },
		{ TEXT("Bazaar"), 1, FLinearColor::White },
		{ TEXT("Mine"), 1, FLinearColor(0.75f, 0.72f, 0.8f) },
		{ TEXT("Paddy"), 1, FLinearColor::White },
		{ TEXT("Harbour"), 1, FLinearColor(0.85f, 0.88f, 0.95f) },
		{ TEXT("Hills"), 1, FLinearColor::White },
		{ TEXT("Gorge"), 1, FLinearColor(0.85f, 0.85f, 0.9f) },
		{ TEXT("Jasmine"), 1, FLinearColor::White },
		{ TEXT("Weavers"), 1, FLinearColor::White },
		{ TEXT("Library"), 1, FLinearColor::White },
		{ TEXT("Festival"), 1, FLinearColor::White },
		{ TEXT("Drums"), 1, FLinearColor(1.0f, 0.8f, 0.75f) },
		{ TEXT("Puppet"), 1, FLinearColor::White },
		{ TEXT("Riverbed"), 1, FLinearColor(0.8f, 0.75f, 0.8f) },
		{ TEXT("Aqueduct"), 0, FLinearColor(0.32f, 0.47f, 0.95f) },
		{ TEXT("Spire"), 0, FLinearColor(0.6f, 0.68f, 0.95f) },
		{ TEXT("Falls"), 0, FLinearColor(0.4f, 0.55f, 0.95f) },
		{ TEXT("Reef"), 0, FLinearColor(0.42f, 0.6f, 1.0f) },
		{ TEXT("Crown"), 0, FLinearColor(0.45f, 0.42f, 0.7f) },
		{ TEXT("Core"), 0, FLinearColor(0.35f, 0.25f, 0.28f) },
		{ TEXT("Ember"), 0, FLinearColor(0.55f, 0.38f, 0.38f) },
		{ TEXT("Foundry"), 0, FLinearColor(0.55f, 0.42f, 0.38f) },
		{ TEXT("Palace"), 0, FLinearColor(1.0f, 0.97f, 0.95f) },
	};
}

ALevelSupports::ALevelSupports()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Pieces = CreateDefaultSubobject<UPaperGroupedSpriteComponent>(TEXT("Pieces"));
	Pieces->SetupAttachment(RootComponent);
	Pieces->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Pieces->SetGenerateOverlapEvents(false);
}

void ALevelSupports::Build(const FLevelLayout& InLayout, FName InRegion, float InTileSize)
{
	Layout = &InLayout;
	Region = InRegion;
	TileSize = InTileSize;
	for (const FLook& Look : Looks)
	{
		if (Region.ToString().StartsWith(Look.Start))
		{
			Kind = static_cast<EKind>(Look.Kind);
			Color = Look.Color;
			break;
		}
	}
	AddBackWalls();
	AddPlatforms();
	AddHanging();
	Layout = nullptr;
}

UPaperSprite* ALevelSupports::Find(const TCHAR* Name) const
{
	return PlaceholderShape::InRegion(PlaceholderShape::LevelPicture(Name), Region);
}

void ALevelSupports::Add(const TCHAR* Name, const FVector& Place, const FVector& Scale, float Pitch, const FLinearColor& Tint)
{
	if (UPaperSprite* Art = Find(Name))
	{
		Pieces->AddInstance(FTransform(FRotator(Pitch, 0.0f, 0.0f), Place, Scale), Art, false, Tint);
	}
}

float ALevelSupports::HeightOf(int32 Z) const
{
	return (Z - Layout->Below) * TileSize;
}

float ALevelSupports::FloorUnder(int32 X, int32 Z) const
{
	const int32 Top = Layout->TopBelow(X, Z);
	return Top < 0 ? HeightOf(0) - 1.5f * TileSize : HeightOf(Top) + 0.5f * TileSize; // else the floor of a pit
}

void ALevelSupports::AddBackWalls()
{
	const FLinearColor BackColor(0.3f, 0.28f, 0.38f);
	const FLinearColor RockColor(0.34f, 0.3f, 0.36f);
	for (int32 Z = 0; Z < Layout->Height; ++Z)
	{
		for (int32 X = 0; X < Layout->Width; ++X)
		{
			const bool bBuried = Layout->IsBuried(X, Z);
			// Behind floors and walls too, or the sky would show through their carved edges
			if (!bBuried && !Layout->IsIndoors(X, Z))
				continue;

			const int32 Picture = (X + 2 * Z) % 5 + 1;
			Add(*FString::Printf(TEXT("Wall%d"), Picture), FVector(X * TileSize, bBuried ? RockY : BackWallY, HeightOf(Z)), FVector::OneVector, 0.0f, bBuried ? RockColor : BackColor);
		}
	}
}

void ALevelSupports::AddPlatforms()
{
	const auto IsPart = [this](int32 X, int32 Z) { return Layout->IsSolid(X, Z) || Layout->At(X, Z) == TEXT('~'); };
	const auto IsHeld = [this](int32 X, int32 Z) { return Z == 0 || (Layout->IsSolid(X, Z) && (Layout->IsSolid(X, Z - 1) || Layout->At(X, Z - 1) == TEXT('b') || Layout->At(X, Z - 1) == TEXT('G'))); };

	for (int32 Z = 1; Z < Layout->Height; ++Z)
	{
		for (int32 From = 0; From < Layout->Width; ++From)
		{
			if (!IsPart(From, Z))
				continue;

			int32 To = From;
			while (To + 1 < Layout->Width && IsPart(To + 1, Z))
			{
				++To;
			}

			// Along the platform, each stretch between two places that are held. A short end can jut out from a wall
			constexpr int32 JutsOut = 2;
			int32 Last = INDEX_NONE;
			for (int32 X = From; X <= To + 1; ++X)
			{
				const bool bEnd = X > To;
				if (!bEnd && !IsHeld(X, Z))
					continue;

				const int32 First = Last == INDEX_NONE ? From : Last + 1;
				const int32 Final = X - 1;
				const int32 Length = Final - First + 1;
				if (Length > 0)
				{
					const EKind With = Layout->At(First, Z) == TEXT('~') && Kind != EKind::Trunk ? EKind::Post : Kind;
					const bool bHeldLeft = Last != INDEX_NONE;
					const bool bHeldRight = !bEnd;
					TArray<int32> Places;
					if (!bHeldLeft && !bHeldRight)
					{
						// A tree holds up its branches alone, unless they are wide
						const bool bTree = With == EKind::Trunk && Length <= 5;
						const int32 Inset = With == EKind::Trunk && !bTree ? 1 : 0;
						Places.Add(bTree ? First + Length / 2 : First + Inset);
						if (Length > 2 && !bTree)
						{
							Places.Add(Final - Inset);
						}
					}
					else if (!(bHeldLeft && bHeldRight) && Length > JutsOut)
					{
						Places.Add(bHeldLeft ? Final : First);
					}
					// And as many between them as it takes
					const int32 Left = bHeldLeft ? First - 1 : First;
					const int32 Right = bHeldRight ? Final + 1 : Final;
					const int32 Parts = FMath::DivideAndRoundUp(Right - Left, Reach);
					for (int32 i = 1; i < Parts; ++i)
					{
						Places.AddUnique(Left + (Right - Left) * i / Parts);
					}
					for (const int32 Place : Places)
					{
						Hold(Place, Z, With);
					}
					if (Places.Num() == 0 && !bHeldLeft && !bHeldRight)
					{
						Floating += Length;
					}
				}
				Last = X;
			}
			From = To;
		}
	}
}

void ALevelSupports::Hold(int32 X, int32 Z, EKind With)
{
	const float Under = HeightOf(Z) - 0.5f * TileSize;
	const int32 Ceiling = Layout->CeilingAbove(X, Z + 1);
	const float Floor = FloorUnder(X, Z - 1);
	const auto IsPart = [this, Z](int32 At) { return Layout->IsSolid(At, Z) || Layout->At(At, Z) == TEXT('~'); };
	int32 Wide = 1;
	for (const int32 Side : { -1, 1 })
	{
		for (int32 At = X + Side; IsPart(At); At += Side)
		{
			++Wide;
		}
	}
	// The floor of a hall stands on pillars. It doesn't hang from a ledge over it
	const bool bHangs = Wide <= HangsAtMost && Ceiling != INDEX_NONE && Ceiling - Z <= LongestLine && HeightOf(Ceiling) - HeightOf(Z) < Under - Floor;

	// A platform of one or two blocks is held in its middle
	const bool bLeftEnd = !IsPart(X - 1);
	const bool bPair = bLeftEnd && IsPart(X + 1) && !IsPart(X + 2);
	const float Middle = (X + (bPair ? 0.5f : 0.0f)) * TileSize;
	if (bHangs)
	{
		AddLine(Middle, HeightOf(Ceiling) - 0.5f * TileSize + 20.0f, HeightOf(Z) + 0.35f * TileSize);
		return;
	}
	// Branches and planks are thinner than a block, so what carries them goes on up behind them
	AddColumn(With, Middle, Under + (With == EKind::Pillar ? 12.0f : 60.0f), Floor);
}

void ALevelSupports::AddColumn(EKind With, float X, float From, float To)
{
	const float Length = From - To;
	if (Length <= 0.0f)
		return;

	const TCHAR* const Name = With == EKind::Pillar ? TEXT("Pillar") : With == EKind::Post ? TEXT("Post") : TEXT("Trunk");
	const int32 Mids = With == EKind::Pillar ? 1 : With == EKind::Post ? 2 : 4;
	// Higher ones are thicker
	const float Thick = (Length > 1400.0f ? 1.5f : Length > 700.0f ? 1.2f : 1.0f) * (With == EKind::Trunk ? 1.6f : 1.0f);
	const FLinearColor Shade = With == Kind ? Color : FLinearColor::White;
	// The tall ones that carry a whole storey stand behind the pictures that tell the story
	// Each at a depth of its own, for where two overlap
	const float Back = (From - To > 5.0f * PieceStep ? TallBack : 0.0f) - 0.02f * (FMath::RoundToInt(X / 50.0f) % 13);

	float TopLength = 0.0f;
	float FootLength = 0.0f;
	if (With != EKind::Trunk)
	{
		const FString Top = FString(Name) + TEXT("Top");
		const FString Foot = FString(Name) + TEXT("Foot");
		const UPaperSprite* TopArt = Find(*Top);
		const UPaperSprite* FootArt = Find(*Foot);
		TopLength = TopArt ? PlaceholderShape::PictureSize(TopArt).Y * Thick : 0.0f;
		FootLength = FootArt ? PlaceholderShape::PictureSize(FootArt).Y * Thick : 0.0f;
		if (TopLength + FootLength > Length)
		{
			// Too low for both. Squeezed a little, or the foot alone
			const float Squeeze = Length / FMath::Max(1.0f, FootLength);
			Add(*Foot, FVector(X, ColumnY + Back, To), FVector(Thick, 1.0f, Thick * Squeeze), 0.0f, Shade);
			return;
		}
		Add(*Top, FVector(X, ColumnY + Back, From), FVector(Thick, 1.0f, Thick), 0.0f, Shade);
		Add(*Foot, FVector(X, ColumnY + Back, To), FVector(Thick, 1.0f, Thick), 0.0f, Shade);
	}
	// The last piece is hidden by the foot. A trunk's goes into the ground
	int32 i = 0;
	for (float Down = TopLength; Down < Length - FootLength; Down += PieceStep * Thick, ++i)
	{
		const float Left = Length - Down;
		const float Share = With == EKind::Trunk ? FMath::Min(1.0f, Left / (PieceStep * Thick)) : 1.0f;
		Add(*FString::Printf(TEXT("%sMid%d"), Name, i % Mids + 1), FVector(X, ShaftY + Back, From - Down), FVector(Thick, 1.0f, Thick * Share), 0.0f, Shade);
	}
}

void ALevelSupports::AddLine(float X, float From, float To)
{
	const TCHAR* const Name = Kind == EKind::Pillar ? TEXT("Chain") : TEXT("Rope");
	for (float Down = 0.0f; Down < From - To; Down += LineStep)
	{
		const float Share = FMath::Min(1.0f, (From - To - Down) / LineStep);
		Add(Name, FVector(X, LineY, From - Down), FVector(1.0f, 1.0f, Share));
	}
}

void ALevelSupports::AddBeam(float FromX, float ToX, float Z, float Thickness)
{
	// A post laid on its side. A piece hangs down from its place, so turned by 90 degrees it reaches to the right
	const FLinearColor Shade = Kind == EKind::Trunk ? Color : FLinearColor::White;
	int32 i = 0;
	for (float X = FromX; X < ToX; X += PieceStep, ++i)
	{
		const float Share = FMath::Min(1.0f, (ToX - X) / PieceStep);
		Add(i % 2 ? TEXT("PostMid2") : TEXT("PostMid1"), FVector(X, ColumnY + 0.1f, Z), FVector(Thickness, 1.0f, Share), 90.0f, Shade);
	}
}

void ALevelSupports::HangFrom(int32 X, int32 Z, TConstArrayView<float> Lines, float HalfWidth)
{
	const float Middle = X * TileSize;
	const int32 Ceiling = Layout->CeilingAbove(X, Z + 1);
	if (Ceiling != INDEX_NONE && Ceiling - Z <= LongestLine)
	{
		for (const float Line : Lines)
		{
			AddLine(Middle + Line, HeightOf(Ceiling) - 0.5f * TileSize + 20.0f, HeightOf(Z));
		}
		return;
	}
	const float Beam = HeightOf(Z) + 12.0f;
	AddBeam(Middle - HalfWidth - 45.0f, Middle + HalfWidth + 45.0f, Beam, 1.0f);
	for (const float Side : { -HalfWidth, HalfWidth })
	{
		const int32 Column = FMath::Clamp(FMath::RoundToInt((Middle + Side) / TileSize), 0, Layout->Width - 1);
		AddColumn(Kind == EKind::Trunk ? EKind::Trunk : EKind::Post, Middle + Side, Beam + 30.0f, FloorUnder(Column, Z));
	}
}

void ALevelSupports::AddHanging()
{
	for (int32 X = 0; X < Layout->Width; ++X)
	{
		for (int32 Z = 0; Z < Layout->Height; ++Z)
		{
			switch (Layout->At(X, Z))
			{
			case TEXT('o'):
			case TEXT('k'):
			case TEXT('B'):
			case TEXT('l'):
				HangFrom(X, Z, { 0.0f }, 1.6f * TileSize);
				break;
			case TEXT('S'):
				HangFrom(X, Z, { -118.0f, 118.0f }, 2.2f * TileSize);
				break;
			case TEXT('M'):
			{
				// Rails on trestles, from wall to wall
				int32 End = X;
				while (Layout->At(End + 1, Z) == TEXT('>'))
				{
					++End;
				}
				const float Rail = HeightOf(Z) - 26.0f;
				AddBeam((X - 0.5f) * TileSize, (End + 0.5f) * TileSize, Rail, 0.5f);
				const int32 Parts = FMath::Max(1, FMath::DivideAndRoundUp(End - X + 1, 4));
				for (int32 i = 0; i <= Parts; ++i)
				{
					const bool bEnd = i == 0 || i == Parts;
					const int32 Column = FMath::Clamp(X + (End - X) * i / Parts, 0, Layout->Width - 1);
					if (!bEnd || !Layout->IsSolid(i == 0 ? X - 1 : End + 1, Z))
					{
						AddColumn(EKind::Post, Column * TileSize, Rail, FloorUnder(Column, Z));
					}
				}
				break;
			}
			case TEXT('L'):
			{
				int32 Steps = 0;
				while (Layout->At(X, Z + Steps + 1) == TEXT('|'))
				{
					++Steps;
				}
				// Two lines it slides along, from a frame that she can stand under
				const float Foot = FMath::Max(FloorUnder(X, Z), HeightOf(Z) - 1.5f * TileSize);
				const int32 Head = Z + Steps;
				const int32 Ceiling = Layout->CeilingAbove(X, Head + 1);
				const bool bCeiling = Ceiling != INDEX_NONE && Ceiling - Head <= LongestLine;
				const float Top = bCeiling ? HeightOf(Ceiling) - 0.5f * TileSize + 20.0f : HeightOf(Head) + 3.2f * TileSize;
				for (const float Side : { -0.38f, 1.38f })
				{
					AddLine((X + Side) * TileSize, Top, Foot);
				}
				if (!bCeiling)
				{
					AddBeam((X - 1.3f) * TileSize, (X + 2.3f) * TileSize, Top, 1.0f);
					for (const int32 Column : { X - 1, X + 2 })
					{
						AddColumn(Kind == EKind::Trunk ? EKind::Trunk : EKind::Post, Column * TileSize, Top + 20.0f, FloorUnder(Column, Z));
					}
				}
				break;
			}
			default:
				break;
			}
		}
	}
}
