// Copyright 1998-2026 Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class KaveriMonsoonSpireEditorTarget : TargetRules
{
	public KaveriMonsoonSpireEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V5;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_3;
		ExtraModuleNames.AddRange( new string[] { "KaveriMonsoonSpire" } );
	}
}
