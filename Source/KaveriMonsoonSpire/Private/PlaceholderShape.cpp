#include "PlaceholderShape.h"
#include "Components/SkinnedMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "PaperFlipbookComponent.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"
#include "UObject/ConstructorHelpers.h"

void PlaceholderShape::Setup(UStaticMeshComponent* Shape, const TCHAR* ShapeName, const FVector& Scale)
{
	const FString MeshPath = FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), ShapeName, ShapeName);
	ConstructorHelpers::FObjectFinder<UStaticMesh> Mesh(*MeshPath);
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	Shape->SetStaticMesh(Mesh.Object);
	Shape->SetMaterial(0, Material.Object);
	Shape->SetRelativeScale3D(Scale);
	Shape->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Shape->SetGenerateOverlapEvents(false);
}

bool PlaceholderShape::HasArt(const AActor* Actor, const UStaticMeshComponent* Placeholder)
{
	TInlineComponentArray<UMeshComponent*> Meshes(Actor);
	for (UMeshComponent* Mesh : Meshes)
	{
		if (Mesh == Placeholder)
			continue;

		if (UPaperFlipbookComponent* Flipbook = Cast<UPaperFlipbookComponent>(Mesh))
		{
			if (Flipbook->GetFlipbook())
				return true;
		}
		else if (UPaperSpriteComponent* Sprite = Cast<UPaperSpriteComponent>(Mesh))
		{
			if (Sprite->GetSprite())
				return true;
		}
		else if (const UStaticMeshComponent* StaticMesh = Cast<UStaticMeshComponent>(Mesh))
		{
			if (StaticMesh->GetStaticMesh())
				return true;
		}
		else if (const USkinnedMeshComponent* Skinned = Cast<USkinnedMeshComponent>(Mesh))
		{
			if (Skinned->GetSkinnedAsset())
				return true;
		}
	}
	return false;
}

void PlaceholderShape::SetColor(UStaticMeshComponent* Shape, const FLinearColor& Color)
{
	UMaterialInstanceDynamic* Material = Cast<UMaterialInstanceDynamic>(Shape->GetMaterial(0));
	if (!Material)
	{
		Material = Shape->CreateDynamicMaterialInstance(0);
	}
	if (Material)
	{
		Material->SetVectorParameterValue(TEXT("Color"), Color);
	}
}

TSoftObjectPtr<UPaperSprite> PlaceholderShape::LevelPicture(const TCHAR* Name)
{
	return TSoftObjectPtr<UPaperSprite>(FSoftObjectPath(FString::Printf(TEXT("/Game/Level/Frames/Temple_%s.Temple_%s"), Name, Name)));
}

UPaperSprite* PlaceholderShape::InRegion(const TSoftObjectPtr<UPaperSprite>& TemplePicture, FName Region)
{
	const FString TemplePath = TemplePicture.ToSoftObjectPath().ToString();
	const FString Name = Region.ToString();
	const FString Path = TemplePath
		.Replace(TEXT("/Game/Level/Frames/Temple_"), *FString::Printf(TEXT("/Game/Level/%s/Frames/%s_"), *Name, *Name))
		.Replace(TEXT(".Temple_"), *FString::Printf(TEXT(".%s_"), *Name));
	if (Region != TEXT("Temple") && Path != TemplePath && FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(Path)))
	{
		if (UPaperSprite* Picture = LoadObject<UPaperSprite>(nullptr, *Path))
			return Picture;
	}
	return TemplePicture.LoadSynchronous();
}

void PlaceholderShape::MakeSeeThrough(UMeshComponent* Sprite)
{
	Sprite->SetMaterial(0, LoadObject<UMaterialInterface>(nullptr, TEXT("/Paper2D/TranslucentUnlitSpriteMaterial.TranslucentUnlitSpriteMaterial")));
}
