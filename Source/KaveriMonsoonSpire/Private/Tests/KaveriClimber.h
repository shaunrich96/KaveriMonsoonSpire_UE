#pragma once

// Finds its way through a level that goes in all directions, with Kaveri's real keys: it knows her jumps, tries them out
// on the drawing of the level and takes the quickest way to the bells and then to the door

#include "KaveriPlay.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "EnemyBase.h"
#include "LevelGenerator.h"
#include "LevelTraps.h"
#include "Async/ParallelFor.h"
#include "Components/CapsuleComponent.h"
#include "EngineUtils.h"

namespace KaveriPlayTests
{
	class FClimber
	{
	public:
		int32 Mishaps = 0; // jumps that ended somewhere else than planned
		float Highest = 0.0f;
		float Lowest = 0.0f;
		TSet<FIntPoint> Visited; // blocks she has stood in

		FClimber()
		{
			for (TActorIterator<ALevelGenerator> It(FPlay::World()); It; ++It)
			{
				Generator = *It;
			}
			Layout = Generator->GetLayout();
			for (TActorIterator<AMovingPlatform> It(FPlay::World()); It; ++It)
			{
				Platforms.Add(*It);
			}
		}

		~FClimber()
		{
			if (FPlay::Controller())
			{
				Stop();
			}
		}

		void Step()
		{
			AKaveriCharacter* Kaveri = FPlay::Kaveri();
			const FVector At = Kaveri->GetActorLocation();
			const double Feet = At.Z - Kaveri->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
			Highest = FMath::Max<float>(Highest, Feet);
			Lowest = FMath::Min<float>(Lowest, Feet);
			const bool bGate = HasShutGate();
			if (bGate != bGateShut)
			{
				bGateShut = bGate;
				Ways.Reset();
				bLeaping = false;
			}

			if (!FPlay::OnGround())
			{
				FramesDown = 0;
				++FramesUp;
				if (bLeaping)
				{
					const double Rise = Kaveri->GetVelocity().Z;
					if (Rise <= 0.0 && FramesUp > 3)
					{
						if (Leap.bDouble && !bSecondJump)
						{
							// Up and down again on the next frame
							if (bJump)
							{
								Hold(EKeys::SpaceBar, bJump, false);
							}
							else
							{
								Hold(EKeys::SpaceBar, bJump, true);
								bSecondJump = true;
								FramesUp = 0;
							}
						}
						else
						{
							Hold(EKeys::SpaceBar, bJump, false);
						}
					}
					Steer(Want(Leap, At.X, Feet, Kaveri->GetVelocity().X, 0.0));
				}
				return;
			}
			if (bLeaping && bJump && ++FramesAsked < 12 && FramesUp == 0)
			{
				return; // the jump is only just asked for
			}
			if (bLeaping && Leap.Kind == EKind::Fall && FramesUp == 0 && ++FramesAsked < 40)
			{
				Steer(Leap.Out > At.X ? 1 : -1); // not over the edge yet
				return;
			}
			FramesUp = 0;
			const int32 Here = NodeAt(At.X, Feet, Kaveri);
			if (Here < 0)
			{
				if (CellZ(Feet) < 1)
				{
					// Down in a pit that a test has made harmless. Out again on the nearer side
					const int32 X = FMath::RoundToInt32(At.X / 100.0);
					int32 Away = 1;
					while (!CanStand(X - Away, 1) && !CanStand(X + Away, 1) && Away < Layout.Width)
					{
						++Away;
					}
					Steer(CanStand(X + Away, 1) ? 1 : -1);
					Hold(EKeys::SpaceBar, bJump, !bJump);
					if (bLeaping)
					{
						Fail(); // or she would try the same jump for ever
					}
					bLeaping = false;
					return;
				}
				// On the very edge of something
				Hold(EKeys::SpaceBar, bJump, false);
				Steer(Layout.IsSolid(FMath::RoundToInt32(At.X / 100.0) + 1, CellZ(Feet) - 1) ? 1 : -1);
				return;
			}
			if (bLeaping)
			{
				bLeaping = false;
				Hold(EKeys::SpaceBar, bJump, false);
				if (Here != Leap.To && !(IsFloor(Here) && IsFloor(Leap.To) && FMath::Abs(Here - Leap.To) <= 2))
				{
					Fail();
				}
				Waited = 0;
			}
			if (IsFloor(Here))
			{
				Visited.Add(Cell(Here));
			}
			if (++FramesDown < 3)
			{
				return;
			}
			if (GFrameCounter % 20 == 0 && EnemyNear(At, IsFloor(Here)))
			{
				Attack();
			}

			TArray<FWay> Path;
			if (!FindPath(Here, Path))
			{
				Steer(0);
				if (Waited++ % 600 == 0)
				{
					UE_LOG(LogTemp, Display, TEXT("Climber: no way on from %s"), *Name(Here));
				}
				return;
			}
			if (Path.Num() == 0)
			{
				// At the bell. She turns to it and strikes
				const FIntPoint Bell = NearestBell(Cell(Here));
				const int32 Side = Bell.X * 100.0 > At.X ? 1 : -1;
				Steer(Facing != Side || FMath::Abs(Bell.X * 100.0 - At.X) > 115.0 ? Side : 0);
				if (GFrameCounter % 40 == 0)
				{
					Attack();
				}
				return;
			}

			const FWay& Next = Path[0];
			if (Next.Kind == EKind::Walk)
			{
				Waited = 0;
				Steer(Cell(Next.To).X * 100.0 > At.X ? 1 : -1);
				return;
			}
			const int32 Landing = TryOut(Next, At.X, Feet, Kaveri->GetVelocity().X, 0.0, nullptr, Here);
			if (Landing == Next.To || (IsFloor(Landing) && IsFloor(Next.To) && Cell(Landing).Y == Cell(Next.To).Y && IsSameFloor(Cell(Landing).X, Cell(Next.To).X, Cell(Landing).Y)))
			{
				Leap = Next;
				bLeaping = true;
				bSecondJump = false;
				FramesAsked = 0;
				UE_LOG(LogTemp, Verbose, TEXT("Climber: %s to %s"), *Name(Here), *Name(Next.To));
				if (Next.Kind == EKind::Jump)
				{
					Hold(EKeys::SpaceBar, bJump, true);
				}
				Steer(Want(Leap, At.X, Feet, Kaveri->GetVelocity().X, 0.0));
				return;
			}
			// Not from here, or not yet
			++Waited;
			const bool bTimed = !IsFloor(Here) || !IsFloor(Next.To);
			double Middle = IsFloor(Here) ? Cell(Here).X * 100.0 : Platforms[PlatformOf(Here)]->GetActorLocation().X;
			const double Reach = IsFloor(Here) ? 35.0 : HalfWidth(PlatformOf(Here)) - 45.0;
			const int32 Turn = (Waited / (bTimed ? 150 : 40)) % 3;
			Middle += (Turn == 1 ? -Reach : Turn == 2 ? Reach : 0.0);
			Steer(FMath::Abs(At.X - Middle) < 8.0 ? 0 : At.X < Middle ? 1 : -1);
			if (Next.Kind == EKind::Fall && Waited > 60)
			{
				Steer(Next.Out > Middle ? 1 : -1); // just off the edge
			}
			if (Waited > (bTimed ? 1500 : 240))
			{
				Leap = Next;
				Fail();
				Waited = 0;
			}
		}

		void Stop()
		{
			Steer(0);
			Hold(EKeys::SpaceBar, bJump, false);
		}

		// What is wrong with the way through, by the drawing alone: places she can't get away from, a bell out of her reach, a way around the gate
		TArray<FString> FindFaults()
		{
			TArray<FString> Faults;
			const auto IsWayOut = [this](int32 Place) { return IsFloor(Place) && Cell(Place) == Layout.Exit; };
			bGateShut = HasShutGate();
			if (bGateShut)
			{
				Ways.Reset();
				TMap<int32, TArray<int32>> Back;
				const TSet<int32> Seen = FindReachable(Back);
				for (const int32 Place : Seen)
				{
					if (IsWayOut(Place))
					{
						Faults.Add(TEXT("she gets around the gate"));
						break;
					}
				}
				for (TActorIterator<ATempleBell> It(FPlay::World()); It; ++It)
				{
					const FIntPoint Bell = BellAt(**It);
					FindStuck(Seen, Back, [this, Bell](int32 Place) { return IsFloor(Place) && IsBeside(Cell(Place), Bell); }, TEXT("to the bell at ") + Bell.ToString(), Faults);
				}
			}
			bGateShut = false;
			Ways.Reset();
			TMap<int32, TArray<int32>> Back;
			const TSet<int32> Seen = FindReachable(Back);
			FindStuck(Seen, Back, IsWayOut, TEXT("to the door"), Faults);
			return Faults;
		}

	private:
		enum class EKind : uint8 { Walk, Fall, Jump };

		struct FWay
		{
			int32 To = -1;
			EKind Kind = EKind::Walk;
			bool bDouble = false;
			double Out = 0.0; // she keeps to this until her feet are as high as Over
			double Over = -UE_BIG_NUMBER;
			double Target = 0.0; // and then goes here, unless it is a platform
			double Cost = 0.0;
		};

		static constexpr int32 FirstPlatform = 1000000;

		ALevelGenerator* Generator = nullptr;
		FLevelLayout Layout;
		TArray<AMovingPlatform*> Platforms;
		TMap<int32, TArray<FWay>> Ways;
		TMap<FIntPoint, double> Trouble; // extra cost of a way that has failed

		int32 Facing = 1;
		bool bLeft = false;
		bool bRight = false;
		bool bJump = false;
		bool bLeaping = false;
		bool bSecondJump = false;
		bool bGateShut = false;
		FWay Leap;
		int32 FramesAsked = 0;
		int32 FramesUp = 0;
		int32 FramesDown = 0;
		int32 Waited = 0;

		TSet<int32> FindReachable(TMap<int32, TArray<int32>>& Back)
		{
			TSet<int32> Seen = { Node(Layout.Start.X, Layout.Start.Y) };
			TArray<int32> Open = Seen.Array();
			while (Open.Num() > 0)
			{
				// Trying out every jump takes time, so several at once
				TArray<TArray<FWay>> Found;
				Found.SetNum(Open.Num());
				ParallelFor(Open.Num(), [this, &Found, &Open](int32 i) { Found[i] = ComputeWays(Open[i]); });
				TArray<int32> Next;
				for (int32 i = 0; i < Open.Num(); ++i)
				{
					for (const FWay& Way : Found[i])
					{
						Back.FindOrAdd(Way.To).Add(Open[i]);
						bool bKnown = false;
						Seen.Add(Way.To, &bKnown);
						if (!bKnown)
						{
							Next.Add(Way.To);
						}
					}
					Ways.Add(Open[i], MoveTemp(Found[i]));
				}
				Open = MoveTemp(Next);
			}
			return Seen;
		}

		void FindStuck(const TSet<int32>& Seen, const TMap<int32, TArray<int32>>& Back, TFunctionRef<bool(int32)> IsThere, const FString& Where, TArray<FString>& Faults) const
		{
			TSet<int32> Good;
			TArray<int32> Open;
			for (const int32 Place : Seen)
			{
				if (IsThere(Place))
				{
					Good.Add(Place);
					Open.Add(Place);
				}
			}
			if (Good.Num() == 0)
			{
				// The highest place she gets to tells where to look
				int32 Top = Seen.Array()[0];
				for (const int32 Place : Seen)
				{
					Top = IsFloor(Place) && (!IsFloor(Top) || Cell(Place).Y > Cell(Top).Y) ? Place : Top;
				}
				Faults.Add(TEXT("there is no way ") + Where + TEXT(", she gets up to ") + Name(Top));
				return;
			}
			while (Open.Num() > 0)
			{
				if (const TArray<int32>* Before = Back.Find(Open.Pop()))
				{
					for (const int32 From : *Before)
					{
						bool bKnown = false;
						Good.Add(From, &bKnown);
						if (!bKnown)
						{
							Open.Add(From);
						}
					}
				}
			}
			for (const int32 Place : Seen)
			{
				if (!Good.Contains(Place))
				{
					Faults.Add(FString::Printf(TEXT("from %s there is no way %s"), *Name(Place), *Where));
				}
			}
		}

		void Fail()
		{
			++Mishaps;
			const int32 From = LastFrom;
			Trouble.FindOrAdd(FIntPoint(From, Leap.To)) += 4.0;
			UE_LOG(LogTemp, Display, TEXT("Climber: %s to %s didn't work, she is at %s"), *Name(From), *Name(Leap.To), *FPlay::Kaveri()->GetActorLocation().ToCompactString());
		}
		int32 LastFrom = -1;

		static void Hold(const FKey& Key, bool& bHeld, bool bWanted)
		{
			if (bHeld != bWanted)
			{
				bHeld = bWanted;
				FPlay::SendKey(Key, bWanted ? IE_Pressed : IE_Released);
			}
		}

		void Steer(int32 Side)
		{
			Facing = Side != 0 ? Side : Facing;
			Hold(EKeys::A, bLeft, Side < 0);
			Hold(EKeys::D, bRight, Side > 0);
		}

		static void Attack()
		{
			FPlay::SendKey(EKeys::Z, IE_Pressed);
			FPlay::SendKey(EKeys::Z, IE_Released);
		}

		static bool HasShutGate()
		{
			for (TActorIterator<ASealedGate> It(FPlay::World()); It; ++It)
			{
				if (!It->IsOpen())
				{
					return true;
				}
			}
			return false;
		}

		bool EnemyNear(const FVector& At, bool bOnFloor) const
		{
			for (TActorIterator<AEnemyBase> It(FPlay::World()); It; ++It)
			{
				const FVector Away = It->GetActorLocation() - At;
				if (bOnFloor && FMath::Abs(Away.X) < 170.0 && FMath::Abs(Away.Z) < 120.0)
				{
					return true;
				}
			}
			return false;
		}

		// ------------------------------------------------ places

		int32 Node(int32 X, int32 Z) const { return Z * Layout.Width + X; }
		bool IsFloor(int32 Place) const { return Place >= 0 && Place < FirstPlatform; }
		int32 PlatformOf(int32 Place) const { return Place - FirstPlatform; }
		FIntPoint Cell(int32 Place) const { return FIntPoint(Place % Layout.Width, Place / Layout.Width); }
		int32 CellZ(double Feet) const { return FMath::RoundToInt32((Feet + 50.0) / 100.0) + Layout.Below; }
		double FeetAt(int32 Z) const { return (Z - Layout.Below) * 100.0 - 50.0; }
		FString Name(int32 Place) const { return Place < 0 ? TEXT("nowhere") : IsFloor(Place) ? Cell(Place).ToString() : FString::Printf(TEXT("platform %d"), PlatformOf(Place)); }

		bool IsSolid(int32 X, int32 Z) const
		{
			if (X < 0 || X >= Layout.Width || Z < 0)
			{
				return true;
			}
			const TCHAR Mark = Layout.At(X, Z);
			return Layout.IsSolid(X, Z) || Mark == TEXT('~') || Mark == TEXT('b') || (Mark == TEXT('G') && bGateShut);
		}

		bool CanStand(int32 X, int32 Z) const
		{
			const TCHAR Mark = Layout.At(X, Z);
			return Z > 0 && X >= 0 && X < Layout.Width && IsSolid(X, Z - 1) && !IsSolid(X, Z) && !IsSolid(X, Z + 1) && Mark != TEXT('^') && Mark != TEXT('x');
		}

		double HalfWidth(int32 Index) const { return Platforms[Index]->Shape->Bounds.BoxExtent.X; }
		double TopOf(int32 Index, const FVector& Place) const
		{
			const FBoxSphereBounds& Bounds = Platforms[Index]->Shape->Bounds;
			return Place.Z + Bounds.Origin.Z + Bounds.BoxExtent.Z - Platforms[Index]->GetActorLocation().Z;
		}
		FVector PlaceOf(int32 Index, double Seconds) const { return Platforms[Index]->GetPlaceAt(Platforms[Index]->Clock + Seconds); }

		int32 NodeAt(double X, double Feet, const AKaveriCharacter* Kaveri) const
		{
			if (Kaveri->GetMovementBase())
			{
				const int32 Index = Platforms.IndexOfByKey(Kaveri->GetMovementBase()->GetOwner());
				if (Index != INDEX_NONE)
				{
					return FirstPlatform + Index;
				}
			}
			const int32 Z = CellZ(Feet);
			const int32 Middle = FMath::RoundToInt32(X / 100.0);
			const int32 Side = X > Middle * 100.0 ? 1 : -1;
			for (const int32 Try : { Middle, Middle + Side, Middle - Side })
			{
				if (CanStand(Try, Z))
				{
					return Node(Try, Z);
				}
			}
			return -1;
		}

		FIntPoint BellAt(const ATempleBell& Bell) const
		{
			return FIntPoint(FMath::RoundToInt32(Bell.GetActorLocation().X / 100.0), FMath::RoundToInt32(Bell.GetActorLocation().Z / 100.0) + Layout.Below);
		}

		// Where her blade reaches it
		static bool IsBeside(const FIntPoint& Spot, const FIntPoint& Bell)
		{
			return FMath::Abs(Bell.X - Spot.X) == 1 && Bell.Y - Spot.Y >= 0 && Bell.Y - Spot.Y <= 1;
		}

		FIntPoint NearestBell(const FIntPoint& Spot) const
		{
			FIntPoint Best(-1000, -1000);
			for (TActorIterator<ATempleBell> It(FPlay::World()); It; ++It)
			{
				const FIntPoint Bell = BellAt(**It);
				if (!It->HasRung() && (Bell - Spot).SizeSquared() < (Best - Spot).SizeSquared())
				{
					Best = Bell;
				}
			}
			return Best;
		}

		bool IsGoal(int32 Place) const
		{
			if (!IsFloor(Place))
			{
				return false;
			}
			const FIntPoint Spot = Cell(Place);
			if (!bGateShut)
			{
				return Spot == Layout.Exit;
			}
			return IsBeside(Spot, NearestBell(Spot));
		}

		// ------------------------------------------------ her jumps, tried out on the drawing

		int32 Want(const FWay& Way, double X, double Feet, double Speed, double Seconds) const
		{
			double Goal = Way.Target;
			if (Feet < Way.Over)
			{
				Goal = Way.Out;
			}
			else if (!IsFloor(Way.To))
			{
				const int32 Index = PlatformOf(Way.To);
				const double Middle = PlaceOf(Index, Seconds + 0.15).X;
				const double Half = HalfWidth(Index) - 50.0;
				Goal = FMath::Clamp(X, Middle - Half, Middle + Half);
			}
			const double Away = Goal - X;
			const double Brake = Speed * Speed / (2.0 * 1800.0);
			if (Speed * Away > 0.0 && Brake >= FMath::Abs(Away))
			{
				return 0;
			}
			return FMath::Abs(Away) < 10.0 ? 0 : Away > 0.0 ? 1 : -1;
		}

		bool IsFree(double X, double Feet) const
		{
			const int32 Left = FMath::RoundToInt32((X - 32.0) / 100.0);
			const int32 Right = FMath::RoundToInt32((X + 32.0) / 100.0);
			const int32 Low = FMath::RoundToInt32((Feet + 4.0) / 100.0) + Layout.Below;
			const int32 Mid = FMath::RoundToInt32((Feet + 88.0) / 100.0) + Layout.Below;
			const int32 High = FMath::RoundToInt32((Feet + 174.0) / 100.0) + Layout.Below;
			for (const int32 Side : { Left, Right })
			{
				if (IsSolid(Side, Low) || IsSolid(Side, Mid) || IsSolid(Side, High))
				{
					return false;
				}
			}
			return true;
		}

		// Where she comes down, or -1
		int32 TryOut(const FWay& Way, double X, double Feet, double Speed, double Start, double* Time, int32 From = -1) const
		{
			constexpr double Tick = 1.0 / 60.0;
			double Rise = Way.Kind == EKind::Jump ? 1300.0 : 0.0;
			if (From >= FirstPlatform)
			{
				// What carries her gives her its own speed
				const FVector Carried = (PlaceOf(PlatformOf(From), Start + 0.02) - PlaceOf(PlatformOf(From), Start)) / 0.02;
				Rise += Carried.Z;
				Speed += Carried.X;
			}
			double Push = 4200.0;
			bool bSecond = false;
			for (double Seconds = 0.0; Seconds < 2.6; Seconds += Tick)
			{
				if (Rise <= 0.0 && Way.bDouble && !bSecond)
				{
					bSecond = true;
					Rise = 1400.0;
				}
				const int32 Side = Want(Way, X, Feet, Speed, Start + Seconds);
				if (Side != 0)
				{
					Push += (1800.0 - Push) * FMath::Min(1.0, 10.0 * Tick);
					Speed = FMath::Clamp(Speed + Side * 0.35 * Push * Tick, -480.0, 480.0);
				}
				else
				{
					Speed = FMath::Sign(Speed) * FMath::Max(0.0, FMath::Abs(Speed) - 1800.0 * Tick);
				}
				const double NewX = X + Speed * Tick;
				if (IsFree(NewX, Feet))
				{
					X = NewX;
				}
				else
				{
					Speed = 0.0;
				}
				const double Fell = Rise * Tick - 0.5 * 2156.0 * Tick * Tick;
				const double NewFeet = Feet + Fell;
				Rise = FMath::Max(-4000.0, Rise - 2156.0 * Tick);

				if (Fell < 0.0)
				{
					for (int32 Index = 0; Index < Platforms.Num(); ++Index)
					{
						const FVector Place = PlaceOf(Index, Start + Seconds);
						const double Top = TopOf(Index, Place);
						if (FMath::Abs(Place.X - X) < HalfWidth(Index) && NewFeet <= Top + 4.0 && Feet >= TopOf(Index, PlaceOf(Index, Start + Seconds - Tick)) - 6.0
							&& (Seconds > 0.3 || Way.Kind == EKind::Jump))
						{
							if (Time)
							{
								*Time = Seconds;
							}
							return FirstPlatform + Index;
						}
					}
				}
				if (IsFree(X, NewFeet))
				{
					Feet = NewFeet;
					continue;
				}
				if (Fell > 0.0)
				{
					Rise = 0.0;
					continue;
				}
				// On a floor. Its top is at the next block's edge
				const int32 Z = CellZ(Feet);
				const int32 Middle = FMath::RoundToInt32(X / 100.0);
				if (Time)
				{
					*Time = Seconds;
				}
				if (Way.Kind == EKind::Fall && Seconds < 0.2)
				{
					// Still on the floor she walks off
					Speed = FMath::Clamp(Speed + Side * 4200.0 * Tick, -480.0, 480.0);
					Rise = 0.0;
					continue;
				}
				return CanStand(Middle, Z) ? Node(Middle, Z) : -1;
			}
			return -1;
		}

		const TArray<FWay>& GetWays(int32 From)
		{
			if (const TArray<FWay>* Known = Ways.Find(From))
			{
				return *Known;
			}
			return Ways.Add(From, ComputeWays(From));
		}

		TArray<FWay> ComputeWays(int32 From) const
		{
			TArray<FWay> Found;
			const auto Offer = [&Found](const FWay& Way, double Cost)
			{
				FWay* Old = Found.FindByPredicate([&Way](const FWay& Other) { return Other.To == Way.To; });
				if (!Old)
				{
					Found.Add_GetRef(Way).Cost = Cost;
				}
				else if (Cost < Old->Cost)
				{
					*Old = Way;
					Old->Cost = Cost;
				}
			};

			FBox2D Around(ForceInit); // places she can set out from
			TArray<double> Times;
			TArray<double> Spots;
			if (IsFloor(From))
			{
				const FIntPoint Spot = Cell(From);
				for (const int32 Side : { -1, 1 })
				{
					FWay Way;
					Way.To = Node(Spot.X + Side, Spot.Y);
					if (CanStand(Spot.X + Side, Spot.Y))
					{
						Offer(Way, 0.21);
					}
					else if (!IsSolid(Spot.X + Side, Spot.Y) && !IsSolid(Spot.X + Side, Spot.Y + 1))
					{
						// Off the edge, and then to either side
						for (const int32 Away : { 1, 2, 3 })
						{
							Way.Kind = EKind::Fall;
							Way.Out = (Spot.X + Side) * 100.0;
							Way.Over = -UE_BIG_NUMBER;
							Way.Target = (Spot.X + Side * Away) * 100.0;
							double Time = 0.0;
							Way.To = Node(Spot.X + Side, Spot.Y);
							const int32 Landing = TryOut(Way, Spot.X * 100.0 + Side * 45.0, FeetAt(Spot.Y), Side * 200.0, 0.0, &Time);
							if (IsFloor(Landing) && Cell(Landing).Y < Spot.Y)
							{
								Way.To = Landing;
								Offer(Way, Time + 0.3);
							}
						}
					}
				}
				Around += FVector2D(Spot.X * 100.0, FeetAt(Spot.Y));
				Spots = { Spot.X * 100.0 };
				Times = { 0.0 };
			}
			else
			{
				const int32 Index = PlatformOf(From);
				const double Round = Platforms[Index]->GetRound();
				for (int32 i = 0; i < 16; ++i)
				{
					const FVector Place = PlaceOf(Index, Round * i / 16.0);
					Around += FVector2D(Place.X, TopOf(Index, Place));
				}
				const double Edge = HalfWidth(Index) - 45.0;
				Spots = { 0.0, -Edge, Edge };
				for (double Seconds = 0.0; Seconds < Round; Seconds += Round / 12.0)
				{
					Times.Add(Seconds);
				}
			}

			const auto Begin = [this, From, &Spots](double Seconds, int32 Which, double& X, double& Feet)
			{
				X = Spots[Which];
				Feet = IsFloor(From) ? FeetAt(Cell(From).Y) : 0.0;
				if (!IsFloor(From))
				{
					const FVector Place = PlaceOf(PlatformOf(From), Seconds);
					X += Place.X;
					Feet = TopOf(PlatformOf(From), Place);
				}
			};

			// To other floors
			const int32 Left = FMath::FloorToInt32(Around.Min.X / 100.0) - 7;
			const int32 Right = FMath::CeilToInt32(Around.Max.X / 100.0) + 7;
			for (int32 Z = FMath::Max(1, CellZ(Around.Min.Y) - 10); Z <= CellZ(Around.Max.Y) + 6; ++Z)
			{
				for (int32 X = Left; X <= Right; ++X)
				{
					if (!CanStand(X, Z) || (IsFloor(From) && Z == Cell(From).Y && IsSameFloor(Cell(From).X, X, Z)))
					{
						continue;
					}
					bool bFound = false;
					for (int32 Try = 0; Try < 14 && !bFound; ++Try)
					{
						FWay Way;
						Way.Kind = EKind::Jump;
						Way.bDouble = Try >= 7;
						Way.To = Node(X, Z);
						Way.Target = X * 100.0;
						const int32 Out = Try % 7;
						if (Out > 0)
						{
							Way.Out = (X + (Out <= 3 ? -Out : Out - 3)) * 100.0;
							Way.Over = FeetAt(Z) + 5.0;
						}
						for (const double Seconds : Times)
						{
							for (int32 Which = 0; Which < Spots.Num() && !bFound; ++Which)
							{
								double FromX, Feet, Time = 0.0;
								Begin(Seconds, Which, FromX, Feet);
								if (TryOut(Way, FromX, Feet, 0.0, Seconds, &Time, From) == Way.To)
								{
									bFound = true;
									Offer(Way, Time + 0.4 + (Way.bDouble ? 0.3 : 0.0) + (Times.Num() > 1 ? 1.0 : 0.0));
								}
							}
						}
					}
				}
			}

			// To platforms, whenever they come by
			for (int32 Index = 0; Index < Platforms.Num(); ++Index)
			{
				if (From == FirstPlatform + Index || FMath::Abs(Platforms[Index]->GetActorLocation().X - Around.GetCenter().X) > 1900.0)
				{
					continue;
				}
				bool bFound = false;
				for (int32 Try = 0; Try < 2 && !bFound; ++Try)
				{
					FWay Way;
					Way.Kind = EKind::Jump;
					Way.bDouble = Try == 1;
					Way.To = FirstPlatform + Index;
					for (double Seconds = 0.0; Seconds < 20.0 && !bFound; Seconds += 0.3)
					{
						for (int32 Which = 0; Which < Spots.Num() && !bFound; ++Which)
						{
							double FromX, Feet, Time = 0.0;
							Begin(Seconds, Which, FromX, Feet);
							if (TryOut(Way, FromX, Feet, 0.0, Seconds, &Time, From) == Way.To)
							{
								bFound = true;
								Offer(Way, Time + 2.5 + (Way.bDouble ? 0.3 : 0.0));
							}
						}
					}
				}
			}
			return Found;
		}

		bool IsSameFloor(int32 A, int32 B, int32 Z) const
		{
			for (int32 X = FMath::Min(A, B); X <= FMath::Max(A, B); ++X)
			{
				if (!CanStand(X, Z))
				{
					return false;
				}
			}
			return true;
		}

		bool FindPath(int32 From, TArray<FWay>& Path)
		{
			struct FStop
			{
				double Cost = 0.0;
				int32 Before = -1;
				FWay Way;
				bool bDone = false;
			};
			LastFrom = From;
			TMap<int32, FStop> Stops;
			Stops.Add(From);
			TArray<TPair<double, int32>> Open;
			const auto Sooner = [](const TPair<double, int32>& A, const TPair<double, int32>& B) { return A.Key < B.Key; };
			Open.HeapPush(TPair<double, int32>(0.0, From), Sooner);
			while (Open.Num() > 0)
			{
				TPair<double, int32> Top;
				Open.HeapPop(Top, Sooner);
				if (Stops[Top.Value].bDone)
				{
					continue;
				}
				Stops[Top.Value].bDone = true;
				if (IsGoal(Top.Value))
				{
					for (int32 At = Top.Value; At != From; At = Stops[At].Before)
					{
						Path.Insert(Stops[At].Way, 0);
					}
					return true;
				}
				const TArray<FWay> Next = GetWays(Top.Value);
				for (const FWay& Way : Next)
				{
					const double* Extra = Trouble.Find(FIntPoint(Top.Value, Way.To));
					const double Cost = Top.Key + Way.Cost + (Extra ? *Extra : 0.0);
					FStop* Known = Stops.Find(Way.To);
					if (!Known || Cost < Known->Cost)
					{
						FStop& Stop = Known ? *Known : Stops.Add(Way.To);
						Stop.Cost = Cost;
						Stop.Before = Top.Value;
						Stop.Way = Way;
						Open.HeapPush(TPair<double, int32>(Cost, Way.To), Sooner);
					}
				}
			}
			return false;
		}
	};
}

#endif
