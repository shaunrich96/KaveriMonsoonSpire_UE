#pragma once

#include "LevelRegions.h"

// Ten places each, in the order she reaches them
void AddWaterRegions(TArray<FLevelRegion>& Regions);
void AddHillRegions(TArray<FLevelRegion>& Regions);
void AddFestivalRegions(TArray<FLevelRegion>& Regions);
void AddEclipseRegions(TArray<FLevelRegion>& Regions);

// The way through each of them, added to regions that are already there
void AddDryMaps(TArray<FLevelRegion>& Regions);
void AddWaterMaps(TArray<FLevelRegion>& Regions);
void AddHillMaps(TArray<FLevelRegion>& Regions);
void AddFestivalMaps(TArray<FLevelRegion>& Regions);
void AddEclipseMaps(TArray<FLevelRegion>& Regions);
