// Jatun Wasi Nawpa Kay - tesis VR Quest 2 - ver JWPisadas.h
#include "JWPisadas.h"
#include "Kismet/GameplayStatics.h"
#include "Components/PrimitiveComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundBase.h"
#include "Engine/World.h"

namespace JWPisadasPriv
{
	enum ETipo : int32 { TPiedra = 0, TBaldosa, TMadera, TTierra, THierba };
	static const TCHAR* Nombres[] = { TEXT("Piedra"), TEXT("Baldosa"), TEXT("Madera"), TEXT("Tierra"), TEXT("Hierba") };

	// Palabras clave en el nombre del material (o de la malla). El orden importa.
	static int32 PorNombre(const FString& N)
	{
		const FString L = N.ToLower();
		auto Tiene = [&L](std::initializer_list<const TCHAR*> Ks) { for (const TCHAR* K : Ks) { if (L.Contains(K)) return true; } return false; };
		if (Tiene({ TEXT("wood"), TEXT("madera"), TEXT("plank"), TEXT("tabla"), TEXT("parquet") })) return TMadera;
		if (Tiene({ TEXT("mosaic"), TEXT("tile"), TEXT("baldosa"), TEXT("floor_colonial"), TEXT("terracot"), TEXT("ladrillo"), TEXT("brick"), TEXT("marble") })) return TBaldosa;
		if (Tiene({ TEXT("stone"), TEXT("cobble"), TEXT("piedra"), TEXT("plazaground"), TEXT("plazapath"), TEXT("rock"), TEXT("paving"), TEXT("empedrado") })) return TPiedra;
		if (Tiene({ TEXT("earth"), TEXT("grass"), TEXT("pasto"), TEXT("moss"), TEXT("forest"), TEXT("leaf"), TEXT("hierba"), TEXT("rlv_") })) return THierba;
		if (Tiene({ TEXT("path"), TEXT("ground"), TEXT("dirt"), TEXT("soil"), TEXT("grava"), TEXT("gravel"), TEXT("sendero"), TEXT("tierra"), TEXT("mud") })) return TTierra;
		return -1;
	}
}

UJWPisadas::UJWPisadas()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UJWPisadas::BeginPlay()
{
	Super::BeginPlay();
	bTienePrevio = false;
	Acumulado = 0.f;
	SiguientePaso = LongitudPaso;
}

int32 UJWPisadas::Clasificar(const FVector& Punto, FString* Detalle) const
{
	using namespace JWPisadasPriv;
	UWorld* W = GetWorld();
	if (!W) return TTierra;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(JWPisadas), true, GetOwner());
	Q.bReturnFaceIndex = true;
	const FVector A = Punto + FVector(0, 0, 60.f);
	const FVector B = Punto - FVector(0, 0, 140.f);
	for (int32 Intento = 0; Intento < 5; ++Intento)
	{
		FHitResult H;
		if (!W->LineTraceSingleByChannel(H, A, B, ECC_Visibility, Q)) break;
		UPrimitiveComponent* C = H.GetComponent();
		if (!C) break;
		UMaterialInterface* M = nullptr;
		int32 Seccion = 0;
		if (H.FaceIndex >= 0) M = C->GetMaterialFromCollisionFaceIndex(H.FaceIndex, Seccion);
		if (!M) M = C->GetMaterial(0);
		const FString NM = M ? M->GetName() : FString();
		// pisos de colision invisibles (cubos con WorldGridMaterial, ocultos en juego): se atraviesan
		if (!C->IsVisible() || C->bHiddenInGame || NM.Contains(TEXT("WorldGrid")))
		{
			Q.AddIgnoredComponent(C);
			continue;
		}
		FString NMalla;
		if (const UStaticMeshComponent* S = Cast<UStaticMeshComponent>(C)) { if (S->GetStaticMesh()) NMalla = S->GetStaticMesh()->GetName(); }
		int32 T = PorNombre(NM);
		if (T < 0) T = PorNombre(NMalla);
		if (T < 0) T = TTierra;
		if (Detalle) *Detalle = FString::Printf(TEXT("%s (%s / %s)"), Nombres[T], *NM, *NMalla);
		return T;
	}
	if (Detalle) *Detalle = TEXT("Tierra (sin suelo)");
	return TTierra;
}

TArray<TObjectPtr<USoundBase>>* UJWPisadas::Lista(int32 Tipo)
{
	switch (Tipo)
	{
	case 0: return &Piedra;
	case 1: return &Baldosa;
	case 2: return &Madera;
	case 4: return &Hierba;
	default: return &Tierra;
	}
}

void UJWPisadas::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	AActor* O = GetOwner();
	if (!bActivo || !O) return;
	const FVector P = O->GetActorLocation();
	if (!bTienePrevio) { Previo = P; bTienePrevio = true; return; }
	const float D = FVector::Dist2D(P, Previo);
	Previo = P;
	if (D > 150.f) { Acumulado = 0.f; return; } // salto (reinicio, menu): no es un paso
	Acumulado += D;
	if (Acumulado < SiguientePaso) return;
	Acumulado = 0.f;
	SiguientePaso = LongitudPaso * FMath::FRandRange(1.f - VariacionPaso, 1.f + VariacionPaso);

	FString Det;
	const int32 T = Clasificar(P, &Det);
	UltimaSuperficie = Det;
	TArray<TObjectPtr<USoundBase>>* L = Lista(T);
	if (!L || L->Num() == 0) L = &Tierra;
	if (L->Num() == 0) return;
	// variante al azar evitando las dos ultimas (si cambia la superficie se reinicia la memoria)
	if (T != UltimoTipo) { UltimaVariante = -1; PenultimaVariante = -1; UltimoTipo = T; }
	int32 V = FMath::RandRange(0, L->Num() - 1);
	for (int32 k = 0; k < 6 && L->Num() > 2 && (V == UltimaVariante || V == PenultimaVariante); ++k) V = FMath::RandRange(0, L->Num() - 1);
	PenultimaVariante = UltimaVariante; UltimaVariante = V;
	bPieDerecho = !bPieDerecho;
	const float Tono = (1.f + (bPieDerecho ? DiferenciaPies : -DiferenciaPies) * 0.5f) * FMath::FRandRange(1.f - VariacionTono, 1.f + VariacionTono);
	if (USoundBase* S = (*L)[V])
	{
		UGameplayStatics::PlaySound2D(this, S, Volumen * FMath::FRandRange(0.82f, 1.f), Tono);
		++Pasos;
	}
}

FString UJWPisadas::SuperficieEn(FVector Punto) const
{
	FString Det;
	Clasificar(Punto, &Det);
	return Det;
}

FString UJWPisadas::Estado() const
{
	return FString::Printf(TEXT("pasos=%d ultima=%s"), Pasos, *UltimaSuperficie);
}
