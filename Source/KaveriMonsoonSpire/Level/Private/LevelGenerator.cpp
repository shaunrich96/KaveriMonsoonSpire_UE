#include "LevelGenerator.h"
#include "KaveriCharacter.h"
#include "KaveriGameMode.h"
#include "EnemyAI.h"
#include "EnemyRoster.h"
#include "ItemSpawner.h"
#include "LevelBackdrop.h"
#include "LevelDifficulty.h"
#include "LevelRegions.h"
#include "LevelShrines.h"
#include "LevelSupports.h"
#include "LevelTiles.h"
#include "LevelTraps.h"
#include "LevelWeather.h"
#include "Components/BoxComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/WorldSettings.h"

// Enemies start just above the floor, and settle on it
static constexpr float EnemyRise = 45.0f;

ALevelGenerator::ALevelGenerator()
{
	PrimaryActorTick.bCanEverTick = false;

	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));

	TileFloorPrefab = ALevelTile::StaticClass();
	TileWallPrefab = ALevelWall::StaticClass();
	LedgePrefab = ALevelLedge::StaticClass();
	BreakableWallPrefab = ABreakableWall::StaticClass();
	ExitDoorPrefab = AExitDoor::StaticClass();
	PotPrefab = APot::StaticClass();
	ChestPrefab = AChest::StaticClass();
	BackdropClass = ALevelBackdrop::StaticClass();
	WeatherClass = ALevelWeather::StaticClass();

	// Tiles are placed in world space, so the exit is too. It stays off until a level is built
	ExitTrigger = CreateDefaultSubobject<UBoxComponent>(TEXT("ExitTrigger"));
	ExitTrigger->SetupAttachment(RootComponent);
	ExitTrigger->SetAbsolute(true, true, true);
	ExitTrigger->SetCollisionProfileName(TEXT("Trigger"));
	ExitTrigger->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	ExitTrigger->OnComponentBeginOverlap.AddDynamic(this, &ALevelGenerator::OnExitReached);
}

void ALevelGenerator::LayOut()
{
	// The old level may still stand, and she must not finish it on her way to the new one
	ExitTrigger->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// The boss stands between these two, with room to walk and teleport on both sides
	const int32 ArenaRooms = IsBossLevel() ? 2 : 0;
	const FLevelRegion& Region = GetRegion();
	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (Place == EClimbPlace::Level && !Region.Map.IsEmpty())
	{
		Layout = FLevelLayout::OfMap(Region.Map, GM && GM->HidesSanctum(LevelIndex), ArenaRooms);
	}
	else
	{
		TArray<const FLevelRoom*> Rooms;
		ChooseRooms(Rooms);
		for (int32 i = 0; i < ArenaRooms; ++i)
		{
			Rooms.Add(&LevelRegions::Arena());
		}
		Layout = FLevelLayout::OfRooms(Rooms);
	}
	ChunkWidth = LevelRegions::RoomWidth;
	Chunks = Layout.Width / ChunkWidth;
	bLaidOut = true;
}

FVector ALevelGenerator::GetSpot(int32 X, int32 Z) const
{
	return FVector(X * TileSize, 0.0f, (Z - Layout.Below) * TileSize);
}

void ALevelGenerator::GenerateLevel()
{
	ClearLevel();
	if (!bLaidOut)
	{
		LayOut();
	}
	bLaidOut = false; // the next time, a new one

	// Side-on layout: X runs along the level, Z is height, and everything sits at Y = 0 with Kaveri
	const FLevelRegion& Region = GetRegion();
	const int32 TotalWidth = Layout.Width;
	const int32 DangerWidth = TotalWidth - (IsBossLevel() ? 2 * ChunkWidth : 0);

	// Unreal's default kill height is so low that falling out of the level would take minutes
	if (AWorldSettings* WorldSettings = GetWorld()->GetWorldSettings())
	{
		WorldSettings->KillZ = GetSpot(0, 0).Z - KillDepth;
	}

	GateLamps = 0;
	BuildBlocks();
	SpawnPlain<ALevelSupports>([this, &Region](ALevelSupports& Supports) { Supports.Build(Layout, Region.Name, TileSize); });
	if (Place == EClimbPlace::Level)
	{
		AddEnemies(DangerWidth, FLevelDifficulty::Of(LevelIndex).ExtraEnemies);
	}

	// Walls at both ends, so she can't walk off the level
	const int32 WallTop = Layout.bMap ? Layout.Height + ChunkHeight / 2 : ChunkHeight;
	for (int32 z = 0; z < WallTop; ++z)
	{
		for (const int32 X : { -1, TotalWidth })
		{
			ALevelTile* Wall = Cast<ALevelTile>(SpawnTile(TileWallPrefab, GetSpot(X, z), FName("Wall")));
			if (Wall && z == 0)
			{
				Wall->ShowGround(); // the ground goes on under the wall
			}
		}
	}

	if (ALevelBackdrop* Backdrop = Cast<ALevelBackdrop>(SpawnTile(BackdropClass, FVector::ZeroVector, FName("Backdrop"))))
	{
		Backdrop->Build(Region, TotalWidth * TileSize, TileSize);
		Backdrop->SetHighest(GetSpot(0, Layout.Height).Z);
		if (Place == EClimbPlace::Level)
		{
			Backdrop->AddStory(Region, FindStoryPlaces(), LevelRegions::FollowsGate(LevelIndex));
		}
	}

	if (ALevelWeather* Weather = Cast<ALevelWeather>(SpawnTile(WeatherClass, FVector::ZeroVector, FName("Weather"))))
	{
		if (Layout.bMap)
		{
			Weather->IsSheltered = [Roofs = Layout.FindRoofs(), Wide = Layout.Width, Below = Layout.Below, Size = TileSize](const FVector2D& Place)
			{
				const int32 X = FMath::RoundToInt32(Place.X / Size);
				return X >= 0 && X < Wide && Place.Y < (Roofs[X] - Below) * Size;
			};
		}
		Weather->Begin(Region.Name);
	}

	SpawnTile(ExitDoorPrefab, GetSpot(Layout.Exit.X, Layout.Exit.Y), FName("Exit"));
	// In a level on one floor, as tall as the level, or she could jump over the door and land behind it
	const float Tall = Layout.bMap ? 4.0f : ChunkHeight;
	ExitTrigger->SetBoxExtent(FVector(0.5f, 1.0f, Tall / 2.0f) * TileSize);
	ExitTrigger->SetWorldLocation(GetSpot(Layout.Exit.X, Layout.Exit.Y) + FVector(0.0f, 0.0f, (Tall / 2.0f - (Layout.bMap ? 0.5f : 1.0f)) * TileSize));
	ExitTrigger->SetCollisionEnabled(ECollisionEnabled::QueryOnly);

	if (IsBossLevel())
	{
		SpawnBoss();
	}
}

void ALevelGenerator::ChooseRooms(TArray<const FLevelRoom*>& Rooms) const
{
	for (const FLevelRoom& Room : GetRegion().Rooms)
	{
		Rooms.Add(&Room);
	}
	if (Place != EClimbPlace::Level)
		return;

	if (bBorrowRooms)
	{
		BorrowRooms(Rooms, FLevelDifficulty::Of(LevelIndex).Rooms);
	}
	const AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode());
	if (GM && GM->HidesSanctum(LevelIndex))
	{
		Rooms.Add(&LevelRegions::HiddenSpring(FMath::RandRange(0, 1)));
	}
	if (bShuffleRooms)
	{
		for (int32 i = Rooms.Num() - 1; i > 1; --i)
		{
			Rooms.Swap(i, FMath::RandRange(1, i));
		}
	}
}

const FLevelRegion& ALevelGenerator::GetRegion() const
{
	return LevelRegions::In(Place, LevelIndex);
}

void ALevelGenerator::BorrowRooms(TArray<const FLevelRoom*>& Rooms, int32 Wanted) const
{
	// From the places she has just come through, so she has met what is in them. No room comes twice
	constexpr int32 PlacesBack = 6;
	TArray<const FLevelRoom*> Known;
	for (int32 Index = FMath::Max(0, LevelIndex - PlacesBack); Index < LevelIndex; ++Index)
	{
		for (const FLevelRoom& Room : LevelRegions::Get(Index).Rooms)
		{
			Known.Add(&Room);
		}
	}
	while (Rooms.Num() < Wanted && Known.Num() > 0)
	{
		const int32 Pick = FMath::RandRange(0, Known.Num() - 1);
		Rooms.Add(Known[Pick]);
		Known.RemoveAtSwap(Pick);
	}
}

void ALevelGenerator::AddEnemies(int32 Width, int32 Count)
{
	// Open floor, three blocks wide and four high, and not where she starts or where the door is
	constexpr int32 FromStart = 7;
	constexpr int32 Headroom = 4;
	constexpr int32 Apart = 4;
	const auto IsNear = [](const FIntPoint& A, const FIntPoint& B, int32 Blocks) { return FMath::Abs(A.X - B.X) < Blocks && FMath::Abs(A.Y - B.Y) < Headroom; };
	TArray<FIntPoint> Open;
	TArray<FIntPoint> Taken;
	for (int32 X = 0; X < Width; ++X)
	{
		for (int32 Z = 1; Z < FMath::Max(2, Layout.Height); ++Z)
		{
			if (Layout.At(X, Z) == TEXT('e'))
			{
				Taken.Add(FIntPoint(X, Z));
			}
			// Without a map, only the ground is for them
			bool bOpen = (Layout.bMap || Z == 1) && !IsNear(FIntPoint(X, Z), Layout.Start, FromStart) && !IsNear(FIntPoint(X, Z), Layout.Exit, Apart);
			for (int32 Side = -1; Side <= 1 && bOpen; ++Side)
			{
				bOpen = X + Side >= 0 && X + Side < Width && Layout.IsSolid(X + Side, Z - 1);
				for (int32 Up = 0; Up < Headroom && bOpen; ++Up)
				{
					bOpen = Layout.At(X + Side, Z + Up) == TEXT('.');
				}
			}
			if (bOpen)
			{
				Open.Add(FIntPoint(X, Z));
			}
		}
	}

	while (Count > 0 && Open.Num() > 0)
	{
		const int32 Pick = FMath::RandRange(0, Open.Num() - 1);
		const FIntPoint Spot = Open[Pick];
		Open.RemoveAtSwap(Pick);
		if (!Taken.ContainsByPredicate([&IsNear, &Spot](const FIntPoint& Other) { return IsNear(Other, Spot, Apart); }))
		{
			SpawnEnemy(GetSpot(Spot.X, Spot.Y) + FVector(0.0f, 0.0f, EnemyRise));
			Taken.Add(Spot);
			--Count;
		}
	}
}

TArray<FVector> ALevelGenerator::FindStoryPlaces() const
{
	// Unbroken floor with nothing standing on it, so that no trap or chest is lost against the picture
	constexpr int32 Width = 5;
	constexpr int32 Apart = 11;
	constexpr int32 FromEnd = 6; // room for the door
	TArray<FVector> Places;
	// On a map, one row for each storey of chambers
	for (int32 Floor = 0; Floor < FMath::Max(1, Layout.Height); Floor += LevelRegions::ChamberHeight)
	{
		if (Floor > 0 && !Layout.bMap)
			break;

		const auto IsClear = [this, Floor](int32 X)
		{
			const TCHAR Above = Layout.At(X, Floor + 1);
			return Layout.IsSolid(X, Floor) && (Above == TEXT('.') || Above == TEXT('e')) && !Layout.IsSolid(X, Floor + 2)
				&& (!Layout.bMap || (!Layout.IsSolid(X, Floor + 3) && FMath::Abs(X - Layout.Exit.X) > 4));
		};
		int32 Run = 0;
		int32 Next = 6; // not on top of where she starts
		for (int32 X = 0; X < Layout.Width - FromEnd; ++X)
		{
			Run = X >= Next && IsClear(X) ? Run + 1 : 0;
			if (Run == Width)
			{
				Places.Add(GetSpot(X - Width / 2, Floor) + FVector(0.0f, 0.0f, TileSize / 2.0f));
				Next = X + Apart;
				Run = 0;
			}
		}
	}
	return Places;
}

template <typename T>
void ALevelGenerator::SpawnPlain(TFunctionRef<void(T&)> SetUp)
{
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	if (T* Part = GetWorld()->SpawnActor<T>(Params))
	{
		SetUp(*Part);
		SpawnedTiles.Add(Part);
	}
}

template <typename T>
void ALevelGenerator::SpawnPart(const FVector& Position, TFunctionRef<void(T&)> SetUp)
{
	const FTransform Where(Position);
	if (T* Part = GetWorld()->SpawnActorDeferred<T>(T::StaticClass(), Where, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn))
	{
		Part->Region = GetRegion().Name;
		SetUp(*Part);
		Part->FinishSpawning(Where);
		SpawnedTiles.Add(Part);
	}
}

void ALevelGenerator::BuildBlocks()
{
	const float TrapRate = FLevelDifficulty::Of(LevelIndex).TrapRate;
	const FLevelLayout& Room = Layout;
	const auto IsSolid = [&Room](int32 X, int32 Z) { return Room.IsSolid(X, Z); };

	// From the middle of a block that something hangs in, up to the ceiling if there is one
	const auto ChainUp = [this, &Room](int32 X, int32 Z)
	{
		const int32 Ceiling = Room.CeilingAbove(X, Z + 1);
		return (Ceiling == INDEX_NONE ? 0.5f : Ceiling - Z - 0.5f) * TileSize;
	};

	for (int32 X = 0; X < Room.Width; ++X)
	{
		// Traps side by side take turns
		const float Turn = X * 0.37f;

		if (!IsSolid(X, 0))
		{
			SpawnPart<ASpikePit>(GetSpot(X, 0), [](ASpikePit&) {});
		}

		for (int32 Z = 0; Z < Room.Height; ++Z)
		{
			const FVector Spot = GetSpot(X, Z);
			switch (Room.At(X, Z))
			{
			case TEXT('#'):
			case TEXT('='):
				if (Room.IsBuried(X, Z))
				{
					break; // ALevelSupports draws it
				}
				if (Z > 0 && Room.At(X, Z) == TEXT('#') && !IsSolid(X, Z - 1) && !(Room.bMap && IsSolid(X, Z + 1)))
				{
					SpawnTile(LedgePrefab, Spot, FName("Platform"));
				}
				else if (ALevelTile* Tile = Cast<ALevelTile>(SpawnTile(IsSolid(X, Z + 1) ? TileWallPrefab : TileFloorPrefab, Spot, FName("Floor"))))
				{
					if (Z == 0)
					{
						Tile->ShowGround();
					}
				}
				break;
			case TEXT('~'):
				SpawnPart<ACrumblingLedge>(Spot, [TrapRate](ACrumblingLedge& Ledge) { Ledge.HoldTime /= TrapRate; });
				break;
			case TEXT('M'):
			case TEXT('L'):
			{
				const bool bLift = Room.At(X, Z) == TEXT('L');
				int32 Steps = 0;
				while (bLift ? Room.At(X, Z + Steps + 1) == TEXT('|') : Room.At(X + Steps + 1, Z) == TEXT('>'))
				{
					++Steps;
				}
				// It is two blocks wide, so its middle lies between them and it stops one short of the last arrow
				const FVector Travel = bLift ? FVector(0.0f, 0.0f, Steps * TileSize) : FVector((Steps - 1) * TileSize, 0.0f, 0.0f);
				SpawnPart<AMovingPlatform>(Spot + FVector(TileSize / 2.0f, 0.0f, 0.0f), [&Travel](AMovingPlatform& Platform) { Platform.Travel = Travel; });
				break;
			}
			case TEXT('^'):
			case TEXT('t'):
			{
				const bool bComesAndGoes = Room.At(X, Z) == TEXT('t');
				SpawnPart<ASpikes>(Spot, [bComesAndGoes, Turn, TrapRate](ASpikes& Spikes)
				{
					Spikes.bComesAndGoes = bComesAndGoes;
					Spikes.Clock = Turn;
					Spikes.InTime /= TrapRate;
				});
				break;
			}
			case TEXT('f'):
				SpawnPart<AFireJet>(Spot, [Turn, TrapRate](AFireJet& Jet)
				{
					Jet.Clock = Turn;
					Jet.RestTime /= TrapRate;
				});
				break;
			case TEXT('o'):
			{
				// The blade's lowest point is just above the ground
				const float Length = (Z - Room.TopBelow(X, Z)) * TileSize - 145.0f;
				SpawnPart<ASwingingBlade>(Spot, [Length, Turn, TrapRate](ASwingingBlade& Blade)
				{
					Blade.Length = Length;
					Blade.Clock = Turn;
					Blade.Period /= TrapRate;
				});
				break;
			}
			case TEXT('k'):
			{
				const float Drop = (Z - Room.TopBelow(X, Z)) * TileSize - 115.0f;
				SpawnPart<AFallingWeight>(Spot, [Drop, TrapRate, Chain = ChainUp(X, Z)](AFallingWeight& Weight)
				{
					Weight.ChainUp = Chain;
					Weight.Drop = Drop;
					Weight.ShakeTime /= TrapRate;
				});
				break;
			}
			case TEXT('S'):
			{
				int32 Steps = 0;
				while (Room.At(X, Z - Steps - 1) == TEXT('!'))
				{
					++Steps;
				}
				SpawnPart<ASwingingPlatform>(Spot, [Steps, X, this](ASwingingPlatform& Platform)
				{
					Platform.Length = Steps * TileSize;
					Platform.Clock = X * 0.37f;
				});
				break;
			}
			case TEXT('x'):
				SpawnPart<ASpikePit>(Spot, [](ASpikePit& Pit) { Pit.bHasShaft = false; });
				break;
			case TEXT('B'):
				SpawnPart<ATempleBell>(Spot, [](ATempleBell&) {});
				break;
			case TEXT('G'):
				if (Room.At(X, Z - 1) != TEXT('G'))
				{
					int32 Tall = 1;
					while (Room.At(X, Z + Tall) == TEXT('G'))
					{
						++Tall;
					}
					SpawnPart<ASealedGate>(Spot, [Tall](ASealedGate& Gate) { Gate.Blocks = Tall; });
				}
				break;
			case TEXT('l'):
				SpawnPart<AHangingLamp>(Spot, [](AHangingLamp&) {});
				break;
			case TEXT('b'):
				SpawnTile(BreakableWallPrefab, Spot, FName("Breakable"));
				break;
			case TEXT('c'):
				SpawnTile(ChestPrefab, Spot, FName("Chest"));
				break;
			case TEXT('p'):
				SpawnTile(PotPrefab, Spot, FName("Pot"));
				break;
			case TEXT('e'):
				SpawnEnemy(Spot + FVector(0.0f, 0.0f, EnemyRise));
				break;
			case TEXT('s'):
				SpawnPart<AHiddenSpring>(Spot, [](AHiddenSpring&) {});
				break;
			case TEXT('w'):
				SpawnPart<ARainBowl>(Spot, [](ARainBowl&) {});
				break;
			case TEXT('d'):
				SpawnPart<ADanceStone>(Spot, [](ADanceStone&) {});
				break;
			case TEXT('g'):
				++GateLamps;
				SpawnPart<AGateLamp>(Spot, [this](AGateLamp& Lamp) { Lamp.Gate = GateLamps; });
				break;
			case TEXT('r'):
				if (AItemSpawner* Items = AItemSpawner::Get(GetWorld()))
				{
					Items->SpawnCoin(Spot);
				}
				break;
			default:
				break;
			}
		}
	}
}

void ALevelGenerator::SpawnBoss()
{
	const TSubclassOf<ACharacter> BossClass = EnemyRoster::GetBoss(LevelIndex);
	if (!BossClass)
		return;

	// One chunk before the end: she meets the boss before the door, and it has room to teleport
	const FVector Position((Chunks - 1) * ChunkWidth * TileSize, 0.0f, TileSize + 50.0f);

	// It stands up on the floor by itself. Unreal's own adjusting moved the tallest one sideways, off the floor, and it fell
	const FTransform Transform(Position);
	ACharacter* Boss = GetWorld()->SpawnActorDeferred<ACharacter>(BossClass, Transform, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (!Boss)
		return;

	FLevelDifficulty::Of(LevelIndex).ApplyTo(*Boss);
	Boss->FinishSpawning(Transform);

	// Characters spawned during play get no controller by default, and can't walk without one
	if (!Boss->GetController())
	{
		Boss->SpawnDefaultController();
	}

	Boss->OnDestroyed.AddDynamic(this, &ALevelGenerator::OnBossGone);
	SpawnedTiles.Add(Boss);
}

void ALevelGenerator::SpawnEnemy(const FVector& Position)
{
	const bool bUseDefault = EnemyClasses.Num() == 0;
	const TSubclassOf<AEnemyBase> EnemyClass = bUseDefault
		? TSubclassOf<AEnemyBase>(AEnemyAI::StaticClass())
		: EnemyClasses[FMath::RandRange(0, EnemyClasses.Num() - 1)];
	if (!EnemyClass)
		return;

	const FTransform Transform(Position);
	AEnemyBase* Enemy = GetWorld()->SpawnActorDeferred<AEnemyBase>(EnemyClass, Transform, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
	if (!Enemy)
		return;

	if (bUseDefault)
	{
		// After the first ten levels, the tougher ones of a group turn up one by one
		const TArray<EEnemyType>& Types = EnemyRoster::GetEnemies(LevelIndex);
		const int32 InGroup = LevelIndex % EnemyRoster::LevelsPerGroup;
		const int32 Known = LevelIndex < EnemyRoster::LevelsPerGroup ? Types.Num() : FMath::Min(Types.Num(), 1 + (InGroup + 2) / 3);
		Enemy->BecomeType(Types[FMath::RandRange(0, Known - 1)]); // its own numbers first, then the level's
	}
	FLevelDifficulty::Of(LevelIndex).ApplyTo(*Enemy);
	Enemy->FinishSpawning(Transform);

	// It can't walk or fall without a controller
	if (!Enemy->GetController())
	{
		Enemy->SpawnDefaultController();
	}
	SpawnedTiles.Add(Enemy);
}

void ALevelGenerator::OnBossGone(AActor* DestroyedActor)
{
	// Also covers a boss that falls off the level or is cleared away, so the exit never stays locked
	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->SetBossAlive(false);
	}
}

void ALevelGenerator::OnExitReached(UPrimitiveComponent* OverlappedComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, int32 OtherBodyIndex, bool bFromSweep, const FHitResult& SweepResult)
{
	if (!Cast<AKaveriCharacter>(OtherActor))
		return;

	if (AKaveriGameMode* GM = Cast<AKaveriGameMode>(GetWorld()->GetAuthGameMode()))
	{
		GM->ReachExit();
	}
}

void ALevelGenerator::ClearLevel()
{
	for (AActor* Tile : SpawnedTiles)
	{
		if (IsValid(Tile))
			Tile->Destroy();
	}
	SpawnedTiles.Empty();

	// Enemies that came during play, such as a boss's helpers
	for (TActorIterator<AEnemyAI> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(AEnemyAI::SummonedTag))
		{
			It->Destroy();
		}
	}

	for (TActorIterator<AItemSpawner> It(GetWorld()); It; ++It)
	{
		It->ClearItems();
	}
}

AActor* ALevelGenerator::SpawnTile(TSubclassOf<AActor> Prefab, FVector Position, FName Tag)
{
	if (!Prefab || !GetWorld())
		return nullptr;

	const FTransform Where(Position);
	AActor* Tile = GetWorld()->SpawnActorDeferred<AActor>(Prefab, Where, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (ALevelTile* LevelTile = Cast<ALevelTile>(Tile))
	{
		LevelTile->Region = GetRegion().Name; // before it picks its picture
	}
	if (Tile)
	{
		Tile->FinishSpawning(Where);
#if WITH_EDITOR
		Tile->SetActorLabel(Tag.ToString());
#endif
		SpawnedTiles.Add(Tile);
	}
	return Tile;
}

FVector ALevelGenerator::GetPlayerStartPosition() const
{
	return GetSpot(Layout.Start.X, Layout.Start.Y) + FVector(50.0f, 0.0f, 50.0f);
}

FVector ALevelGenerator::GetExitPosition() const
{
	return GetSpot(Layout.Exit.X, Layout.Exit.Y) + FVector(0.0f, 0.0f, 50.0f);
}

bool ALevelGenerator::IsBossLevel() const
{
	return Place == EClimbPlace::Level && EnemyRoster::GetBoss(LevelIndex) != nullptr;
}

FString ALevelGenerator::GetRegionTitle() const
{
	return GetRegion().Title;
}
