// Jatun Wasi - modulo JWGuia
#include "Modules/ModuleManager.h"
#include "HAL/IConsoleManager.h"
#include "Engine/World.h"
#include "UObject/UObjectIterator.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"

// 2026-12-01 noche - cuelgue de GPU al transmitir: la causa es el culling POR INSTANCIA en GPU de los ISM/HISM
// (se corrige con r.CullInstances=0 en DefaultEngine.ini). Sin ese culling la GPU dibuja todas las instancias de cada
// grupo -> para recuperar fluidez se fija UN LOD liviano en todos los ISM/HISM al iniciar el mundo de juego (medido en el
// visor transmitiendo y caminando: 37 -> 41 FPS con LOD 2). Mismo efecto que el comando de diagnostico jw.LODMinISM.
static TAutoConsoleVariable<int32> CVarJWISMLODFijo(
	TEXT("jw.ISM.LODFijo"),
	-1,
	TEXT("Si >= 0: al iniciar cada mundo de juego fija ese LOD (indice, limitado al ultimo LOD de cada malla) en todos los\n")
	TEXT("componentes ISM/HISM con mas de un LOD. -1 = no tocar (comportamiento normal del motor)."),
	ECVF_Default);

class FJWGuiaModule : public IModuleInterface
{
public:
	virtual void StartupModule() override
	{
		Handle = FWorldDelegates::OnWorldInitializedActors.AddStatic(&FJWGuiaModule::AplicarLODFijo);
	}

	virtual void ShutdownModule() override
	{
		FWorldDelegates::OnWorldInitializedActors.Remove(Handle);
	}

private:
	static void AplicarLODFijo(const FActorsInitializedParams& Params)
	{
		UWorld* World = Params.World;
		if (!World || !World->IsGameWorld())
		{
			return;
		}
		const int32 Lod = CVarJWISMLODFijo.GetValueOnGameThread();
		if (Lod < 0)
		{
			return;
		}
		int32 N = 0;
		for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It)
		{
			UInstancedStaticMeshComponent* C = *It;
			if (!IsValid(C) || C->GetWorld() != World)
			{
				continue;
			}
			UStaticMesh* SM = C->GetStaticMesh();
			if (!SM)
			{
				continue;
			}
			const int32 NumLods = SM->GetNumLODs();
			if (NumLods <= 1)
			{
				continue;
			}
			C->SetForcedLodModel(FMath::Clamp(Lod, 0, NumLods - 1) + 1);
			++N;
		}
		UE_LOG(LogTemp, Log, TEXT("JW: LOD fijo %d aplicado a %d componentes ISM/HISM (jw.ISM.LODFijo)"), Lod, N);
	}

	FDelegateHandle Handle;
};

IMPLEMENT_MODULE(FJWGuiaModule, JWGuia)
