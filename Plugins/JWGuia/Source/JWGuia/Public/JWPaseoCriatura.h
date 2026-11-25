// Jatun Wasi Nawpa Kay - tesis VR Quest 2
// UJWPaseoCriatura (2026-11-25): la leyenda (p. ej. el Duende) PASEA por su zona del bosque en vez de
// quedarse quieta. El bosque no tiene NavMesh (solo los caminos), asi que no usa IA: elige un punto cercano
// libre de obstaculos (rayos), camina despacio siguiendo el relieve del suelo con su animacion de caminar
// (la misma WalkAnim del Blueprint) y al llegar se queda en reposo (IdleAnim) unos segundos.
// Mientras el Blueprint hace su "acercamiento" al visitante (variable Activado = true) NO toca nada.
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "JWPaseoCriatura.generated.h"

class USkeletalMeshComponent;
class UAnimationAsset;

UCLASS(ClassGroup = (JatunWasi), meta = (BlueprintSpawnableComponent))
class JWGUIA_API UJWPaseoCriatura : public UActorComponent
{
	GENERATED_BODY()

public:
	UJWPaseoCriatura();

	/** Solo pasea si el nombre del actor contiene este texto (vacio = siempre). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Paseo")
	FString SoloSiNombreContiene = TEXT("Duende");

	/** Radio de la zona de paseo alrededor de su lugar original (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Paseo")
	float RadioPaseo = 280.f;

	/** Velocidad al caminar (cm/s). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Paseo")
	float Velocidad = 55.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Paseo")
	float PausaMin = 3.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Paseo")
	float PausaMax = 7.f;

	/** Igual que el Blueprint: el frente de la malla es +Y (rotacion relativa -90). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Paseo")
	float YawOffsetMalla = -90.f;

	/** Si el visitante esta mas lejos que esto (cm) no se calcula nada (rendimiento). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Paseo")
	float DistanciaActiva = 4500.f;

	/** Pruebas: estado legible. */
	UFUNCTION(BlueprintCallable, Category = "Paseo")
	FString Estado() const;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	bool SueloEn(const FVector& XY, float ZRef, float& OutZ) const;
	bool ElegirDestino();
	void Reproducir(UAnimationAsset* Anim);
	UAnimationAsset* AnimDelDueno(const TCHAR* Nombre) const;
	bool DuenoActivado() const;
	void Reanclar();

	UPROPERTY(Transient) TObjectPtr<USkeletalMeshComponent> Malla = nullptr;
	UPROPERTY(Transient) TObjectPtr<UAnimationAsset> AnimActual = nullptr;

	bool bHabilitado = false;
	bool bCaminando = false;
	bool bPrevActivado = false;
	FVector Hogar = FVector::ZeroVector;
	FVector Destino = FVector::ZeroVector;
	float AlturaSobreSuelo = 0.f;
	float Espera = 2.f;
	float YawObjetivo = 0.f;
	FVector MallaRelLoc0 = FVector::ZeroVector;
	FRotator MallaRelRot0 = FRotator::ZeroRotator;
	int32 Pasos = 0;
};
