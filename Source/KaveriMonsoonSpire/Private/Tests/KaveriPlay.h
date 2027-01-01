#pragma once

// Plays the game without a player: opens a map, presses the real keys and checks what happens.
// Tests go in .cpp files in this folder, named Kaveri.Play.<Something>.
// Run with UnrealEditor <project> /Engine/Maps/Entry -game -nullrhi -ExecCmds="Automation RunTests Kaveri.Play;Quit"

#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "KaveriCharacter.h"
#include "KaveriEnemy.h"
#include "KaveriGameMode.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "SceneView.h"

namespace KaveriPlayTests
{
	constexpr double FrameTime = 1.0 / 60.0;
	constexpr float FloorHalfLength = 5000.0f;
	constexpr float FloorZ = 20000.0f; // far above anything the game builds in the map by itself

	constexpr auto Flags = EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter;

	// Runs one step of a test each frame until it says it is done. Time is counted in frames,
	// because the game clock stands still while the game is paused
	class FStep : public IAutomationLatentCommand
	{
	public:
		FStep(FAutomationTestBase& InTest, TSharedRef<bool> InStopped, FString InWaitingFor, float InSeconds, TFunction<bool()> InIsDone)
			: Test(InTest), Stopped(InStopped), WaitingFor(MoveTemp(InWaitingFor)), Seconds(InSeconds), IsDone(MoveTemp(InIsDone))
		{
		}

		virtual bool Update() override
		{
			if (*Stopped)
			{
				return true;
			}
			if (FirstFrame == 0)
			{
				FirstFrame = GFrameCounter;
			}
			if (IsDone())
			{
				return true;
			}
			if ((GFrameCounter - FirstFrame) * FrameTime < Seconds)
			{
				return false;
			}
			if (!WaitingFor.IsEmpty())
			{
				Test.AddError(FString::Printf(TEXT("Waited %.1f seconds, but this didn't happen: %s"), Seconds, *WaitingFor));
				*Stopped = true; // the steps after this one would only fail for the same reason
			}
			return true;
		}

	private:
		FAutomationTestBase& Test;
		TSharedRef<bool> Stopped;
		FString WaitingFor; // empty for a plain wait, which can't fail
		float Seconds;
		TFunction<bool()> IsDone;
		uint64 FirstFrame = 0;
	};

	class FPlay : public TSharedFromThis<FPlay>
	{
	public:
		explicit FPlay(FAutomationTestBase& InTest) : Test(InTest)
		{
			AKaveriGameMode::bSkipTitle = true; // only the test of the title screen wants it
			// Unreal itself can log these when a map loads, before the new player controller has its input.
			// Any other logged error still fails the test
			for (const TCHAR* Message : {TEXT("[RemoveTagsFromInputMode] Null player input"), TEXT("[AppendTagsToInputMode] Null player input")})
			{
				Test.AddExpectedMessage(Message, ELogVerbosity::Error, EAutomationExpectedMessageFlags::Contains, -1, false);
			}
		}

		FAutomationTestBase& Test;
		TWeakObjectPtr<AKaveriEnemy> Enemy;
		float StartX = 0.0f;
		float StartZ = 0.0f;
		float PeakZ = 0.0f;

		static UWorld* World()
		{
			for (const FWorldContext& Context : GEngine->GetWorldContexts())
			{
				if (Context.WorldType == EWorldType::Game)
				{
					return Context.World();
				}
			}
			return nullptr;
		}

		static APlayerController* Controller() { return World() ? World()->GetFirstPlayerController() : nullptr; }
		static AKaveriCharacter* Kaveri() { return Controller() ? Cast<AKaveriCharacter>(Controller()->GetPawn()) : nullptr; }
		static AKaveriGameMode* Game() { return World() ? World()->GetAuthGameMode<AKaveriGameMode>() : nullptr; }
		static bool OnGround() { return Kaveri()->GetCharacterMovement()->IsMovingOnGround(); }

		// The middle of the picture in a 16:9 window. Not the camera manager's location: Unreal can still move the view after that.
		// Worked out as ULocalPlayer::GetProjectionData does, which needs a real window
		static FVector View()
		{
			FMinimalViewInfo Info = Controller()->PlayerCameraManager->GetCameraCacheView();
			const FIntRect Window(0, 0, 1280, 720);
			FSceneViewProjectionData Projection;
			Projection.ViewOrigin = Info.Location;
			Projection.SetViewRectangle(Window);
			Projection.ViewRotationMatrix = FInverseRotationMatrix(Info.Rotation) * FMatrix(FPlane(0, 0, 1, 0), FPlane(1, 0, 0, 0), FPlane(0, 1, 0, 0), FPlane(0, 0, 0, 1));
			FMinimalViewInfo::CalculateProjectionMatrixGivenViewRectangle(Info, AspectRatio_MaintainXFOV, Window, Projection);
			return Projection.ViewOrigin;
		}

		static void SendKey(const FKey& Key, EInputEvent Event)
		{
			Controller()->InputKey(FInputKeyEventArgs::CreateSimulated(Key, Event, Event == IE_Pressed ? 1.0f : 0.0f, -1, INPUTDEVICEID_NONE, false, nullptr));
		}

		void Do(TFunction<void()> Action)
		{
			AddStep(FString(), 0.0f, [Action = MoveTemp(Action)]() { Action(); return true; });
		}

		void Wait(float Seconds)
		{
			AddStep(FString(), Seconds, []() { return false; });
		}

		void Until(const TCHAR* What, float Seconds, TFunction<bool()> IsDone)
		{
			AddStep(What, Seconds, MoveTemp(IsDone));
		}

		void Press(const FKey& Key) { Do([Key]() { SendKey(Key, IE_Pressed); }); }
		void Release(const FKey& Key) { Do([Key]() { SendKey(Key, IE_Released); }); }

		void Tap(const FKey& Key)
		{
			Press(Key);
			Wait(0.05f);
			Release(Key);
			Wait(0.05f);
		}

		// For the next game. The one that is closing still writes to its own, so two take turns
		static void UseEmptySave()
		{
			static bool bSecondSlot = false;
			bSecondSlot = !bSecondSlot;
			AKaveriGameMode::SaveSlotName = bSecondSlot ? TEXT("KaveriTestB") : TEXT("KaveriTestA");
			UGameplayStatics::DeleteGameInSlot(AKaveriGameMode::SaveSlotName, 0);
		}

		// A fresh game with Kaveri standing still at X = 0 on a long flat floor
		void Start()
		{
			TSharedRef<FPlay> Self = AsShared();
			Do([Self]()
			{
				// The same steps on every machine, as fast as it can run them
				FApp::SetFixedDeltaTime(FrameTime);
				FApp::SetUseFixedTimeStep(true);
				UseEmptySave();
				Self->OldWorld = World();
				UGameplayStatics::OpenLevel(World(), TEXT("/Engine/Maps/Entry"));
			});
			StandInNewMap();
		}

		// Leaves the game and comes back to it, with only the save file to go by
		void QuitAndPlayAgain()
		{
			ExpectNewMap();
			Do([]() { UGameplayStatics::OpenLevel(World(), TEXT("/Engine/Maps/Entry")); });
			StandInNewMap();
		}

		void OwnSkill(const TCHAR* Id)
		{
			TSharedRef<FPlay> Self = AsShared();
			Do([Self, Id = FString(Id)]() { Self->Test.TestTrue(TEXT("She gets the skill ") + Id, Game()->PurchaseSkill(Id, 0)); });
		}

		void UntilNewMap()
		{
			TSharedRef<FPlay> Self = AsShared();
			Until(TEXT("the map loads with Kaveri in it"), 60.0f, [Self]()
			{
				return World() && World() != Self->OldWorld.Get() && Kaveri() && Kaveri()->HasActorBegunPlay();
			});
			Wait(0.2f); // the game mode finishes setting up a frame later
		}

		// The engine's empty map has no floor, so one is needed after every load
		void StandInNewMap()
		{
			UntilNewMap();
			Do([]()
			{
				AStaticMeshActor* Floor = World()->SpawnActor<AStaticMeshActor>(FVector(0.0f, 0.0f, FloorZ - 50.0f), FRotator::ZeroRotator);
				Floor->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable);
				Floor->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
				Floor->SetActorScale3D(FVector(FloorHalfLength / 50.0f, 4.0f, 1.0f));
				Floor->GetStaticMeshComponent()->SetCollisionProfileName(TEXT("BlockAllDynamic")); // like a level's tiles
				Kaveri()->SetCameraBounds(0.0f, 0.0f, FloorZ); // the level's own would keep the camera away from this floor
				Kaveri()->StartLevelAt(FVector(0.0f, 0.0f, FloorZ + 120.0f));
			});
			Until(TEXT("Kaveri stands on the floor"), 3.0f, []() { return OnGround(); });
			Wait(0.5f);
		}

		// Remembers the world that is about to be replaced
		void ExpectNewMap()
		{
			TSharedRef<FPlay> Self = AsShared();
			Do([Self]() { Self->OldWorld = World(); });
		}

		void SpawnEnemy(TSubclassOf<AKaveriEnemy> Class, float X, bool bCanAct)
		{
			TSharedRef<FPlay> Self = AsShared();
			Do([Self, Class, X, bCanAct]()
			{
				FActorSpawnParameters Params;
				Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
				const FVector Location(X, 0.0f, Kaveri()->GetActorLocation().Z);
				AKaveriEnemy* Spawned = World()->SpawnActor<AKaveriEnemy>(Class, Location, FRotator::ZeroRotator, Params);
				Spawned->StunChance = 0.0f; // the only thing left to luck
				if (bCanAct)
				{
					Spawned->SpawnDefaultController();
				}
				else
				{
					Spawned->SetActorTickEnabled(false);
				}
				Self->Enemy = Spawned;
			});
		}

		void Finish()
		{
			AddStepAlways([]() { FApp::SetUseFixedTimeStep(false); });
		}

	private:
		TSharedRef<bool> Stopped = MakeShared<bool>(false);
		TWeakObjectPtr<UWorld> OldWorld;

		void AddStep(FString What, float Seconds, TFunction<bool()> IsDone)
		{
			FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShareable(new FStep(Test, Stopped, MoveTemp(What), Seconds, MoveTemp(IsDone))));
		}

		void AddStepAlways(TFunction<void()> Action)
		{
			FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShareable(new FStep(Test, MakeShared<bool>(false), FString(), 0.0f, [Action = MoveTemp(Action)]() { Action(); return true; })));
		}
	};
}

#endif // WITH_DEV_AUTOMATION_TESTS
