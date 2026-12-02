// Jatun Wasi - diagnostico de componentes instanciados (ISM/HISM) en el visor. SOLO builds no-Shipping.
// 2026-12-01 noche: caminando al templo + transmitiendo desde el celular -> GPU PAGE FAULT; con
// ShowFlag.InstancedStaticMeshes 0 la misma caminata PASA. Estos comandos permiten, sin recompilar,
// encontrar QUE grupo instanciado y QUE propiedad (culling por instancia, LOD) dispara la falla:
//   jw.ListarISM                     -> registra cada ISM: actor, etiquetas, malla, materiales, instancias, culling
//   jw.OcultarISM <filtro|*>         -> oculta los ISM cuyo actor/etiqueta/componente/malla/material contiene <filtro>
//   jw.MostrarISM                    -> vuelve a mostrar todos
//   jw.CullISM <inicio> <fin> [filtro] -> fija la distancia de culling POR INSTANCIA (0 0 = sin culling por instancia)
//   jw.LODMinISM <lod> [filtro]      -> fija el LOD minimo (ForcedLodModel = lod+1; 0 = automatico)
#include "CoreMinimal.h"
#include "HAL/IConsoleManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"

#if !UE_BUILD_SHIPPING

DEFINE_LOG_CATEGORY_STATIC(LogJWDiagISM, Log, All);

namespace JWDiagISM
{
	static FString Descripcion(UInstancedStaticMeshComponent* C)
	{
		AActor* A = C->GetOwner();
		FString Tags;
		if (A)
		{
			for (const FName& T : A->Tags) { Tags += T.ToString() + TEXT(","); }
		}
		FString Mats;
		for (int32 i = 0; i < C->GetNumMaterials(); ++i)
		{
			if (UMaterialInterface* M = C->GetMaterial(i)) { Mats += M->GetName() + TEXT(","); }
		}
		return FString::Printf(TEXT("actor=%s tags=%s comp=%s clase=%s malla=%s mats=%s"),
			A ? *A->GetName() : TEXT("-"), *Tags, *C->GetName(), *C->GetClass()->GetName(),
			C->GetStaticMesh() ? *C->GetStaticMesh()->GetName() : TEXT("-"), *Mats);
	}

	static bool Coincide(UInstancedStaticMeshComponent* C, const FString& Filtro)
	{
		if (Filtro.IsEmpty() || Filtro == TEXT("*")) { return true; }
		return Descripcion(C).Contains(Filtro, ESearchCase::IgnoreCase);
	}

	template <typename F>
	static int32 ParaCada(UWorld* World, const FString& Filtro, F&& Fn)
	{
		int32 N = 0;
		if (!World) { return 0; }
		for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It)
		{
			UInstancedStaticMeshComponent* C = *It;
			if (!C || C->GetWorld() != World || !C->IsRegistered()) { continue; }
			if (!Coincide(C, Filtro)) { continue; }
			Fn(C);
			++N;
		}
		return N;
	}
}

static FAutoConsoleCommandWithWorldAndArgs GJWListarISM(TEXT("jw.ListarISM"), TEXT("Lista los ISM/HISM del mundo"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const FString Filtro = Args.Num() ? Args[0] : TEXT("*");
		const int32 N = JWDiagISM::ParaCada(World, Filtro, [](UInstancedStaticMeshComponent* C)
		{
			UE_LOG(LogJWDiagISM, Warning, TEXT("JWISM %s inst=%d cull=%d..%d visible=%d lodforz=%d"), *JWDiagISM::Descripcion(C),
				C->GetInstanceCount(), C->InstanceStartCullDistance, C->InstanceEndCullDistance, C->IsVisible() ? 1 : 0, C->ForcedLodModel);
		});
		UE_LOG(LogJWDiagISM, Warning, TEXT("JWISM total=%d filtro=%s"), N, *Filtro);
	}));

static FAutoConsoleCommandWithWorldAndArgs GJWOcultarISM(TEXT("jw.OcultarISM"), TEXT("Oculta ISM que coinciden con el filtro"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const FString Filtro = Args.Num() ? Args[0] : TEXT("*");
		const int32 N = JWDiagISM::ParaCada(World, Filtro, [](UInstancedStaticMeshComponent* C) { C->SetVisibility(false); });
		UE_LOG(LogJWDiagISM, Warning, TEXT("JWISM ocultados=%d filtro=%s"), N, *Filtro);
	}));

static FAutoConsoleCommandWithWorldAndArgs GJWMostrarISM(TEXT("jw.MostrarISM"), TEXT("Muestra todos los ISM"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const int32 N = JWDiagISM::ParaCada(World, TEXT("*"), [](UInstancedStaticMeshComponent* C) { C->SetVisibility(true); });
		UE_LOG(LogJWDiagISM, Warning, TEXT("JWISM mostrados=%d"), N);
	}));

static FAutoConsoleCommandWithWorldAndArgs GJWCullISM(TEXT("jw.CullISM"), TEXT("jw.CullISM <inicio> <fin> [filtro]"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const int32 Ini = Args.Num() > 0 ? FCString::Atoi(*Args[0]) : 0;
		const int32 Fin = Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0;
		const FString Filtro = Args.Num() > 2 ? Args[2] : TEXT("*");
		const int32 N = JWDiagISM::ParaCada(World, Filtro, [Ini, Fin](UInstancedStaticMeshComponent* C) { C->SetCullDistances(Ini, Fin); });
		UE_LOG(LogJWDiagISM, Warning, TEXT("JWISM cull %d..%d en %d componentes filtro=%s"), Ini, Fin, N, *Filtro);
	}));

static FAutoConsoleCommandWithWorldAndArgs GJWLODMinISM(TEXT("jw.LODMinISM"), TEXT("jw.LODMinISM <lod> [filtro]  (0 = automatico)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const int32 Lod = Args.Num() > 0 ? FCString::Atoi(*Args[0]) : 0;
		const FString Filtro = Args.Num() > 1 ? Args[1] : TEXT("*");
		const int32 N = JWDiagISM::ParaCada(World, Filtro, [Lod](UInstancedStaticMeshComponent* C)
		{
			C->SetForcedLodModel(Lod <= 0 ? 0 : Lod + 1);
		});
		UE_LOG(LogJWDiagISM, Warning, TEXT("JWISM LOD forzado=%d en %d componentes filtro=%s"), Lod, N, *Filtro);
	}));

#endif
