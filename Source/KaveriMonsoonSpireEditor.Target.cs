// Copyright 1998-2026 Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class KaveriMonsoonSpireEditorTarget : TargetRules
{
	public KaveriMonsoonSpireEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange( new string[] { "KaveriMonsoonSpire" } );
	}
}
