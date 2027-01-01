#pragma once

#include "LevelWeather.h"

enum class EWeatherDepth : uint8
{
	Sky,  // behind everything but the far picture
	Back, // behind her
	Front // in front of her
};

// Many copies of one picture that move alike
struct FWeatherLayer
{
	const TCHAR* Picture;
	int32 Pictures; // how many versions of it there are
	EWeatherDepth Depth;
	int32 Count;
	FVector2D Speed;
	float Opacity = 1.0f;
	float Sway = 0.0f;       // how far it swings to and fro
	bool bTinted = false;    // takes the colour of the place
	bool bTumbles = false;   // its versions are the steps of a turn
	bool bSlants = false;    // drawn upright, and turned to where it is going
	bool bHugsGround = false;
	bool bBlinks = false;
};

struct FWeatherKind
{
	TArray<FWeatherLayer> Layers;
	FLinearColor Shade = FLinearColor::Transparent; // laid over the scenery
	float SplashesPerSecond = 0.0f;
	float BoltEvery = 0.0f; // seconds on average, 0 for none
};

const FWeatherKind& GetWeatherKind(EWeather Kind);
