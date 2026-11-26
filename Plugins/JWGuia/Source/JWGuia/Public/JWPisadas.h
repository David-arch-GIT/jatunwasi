// Jatun Wasi Nawpa Kay - tesis VR Quest 2
// UJWPisadas (2026-11-25): pisadas del visitante segun la superficie. Cada LongitudPaso cm recorridos (solo
// el desplazamiento real del pawn con la palanca) lanza un rayo hacia el suelo, identifica el material que
// pisa (ignorando pisos de colision invisibles) y reproduce un sonido de esa superficie: piedra, baldosa,
// madera, tierra o hierba (4 variantes cada una, tono levemente aleatorio, nunca la misma dos veces).
#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "JWPisadas.generated.h"

class USoundBase;

UCLASS(ClassGroup = (JatunWasi), meta = (BlueprintSpawnableComponent))
class JWGUIA_API UJWPisadas : public UActorComponent
{
	GENERATED_BODY()

public:
	UJWPisadas();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") TArray<TObjectPtr<USoundBase>> Piedra;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") TArray<TObjectPtr<USoundBase>> Baldosa;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") TArray<TObjectPtr<USoundBase>> Madera;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") TArray<TObjectPtr<USoundBase>> Tierra;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") TArray<TObjectPtr<USoundBase>> Hierba;

	/** Distancia horizontal recorrida entre dos pasos (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") float LongitudPaso = 95.f;
	/** Variacion aleatoria de la longitud de cada paso (fraccion). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") float VariacionPaso = 0.07f;
	/** Variacion aleatoria del tono (fraccion) y diferencia pie izquierdo / derecho. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") float VariacionTono = 0.035f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") float DiferenciaPies = 0.025f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") float Volumen = 0.32f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pisadas") bool bActivo = true;

	/** Superficie bajo un punto (para pruebas): Piedra/Baldosa/Madera/Tierra/Hierba + material. */
	UFUNCTION(BlueprintCallable, Category = "Pisadas") FString SuperficieEn(FVector Punto) const;

	/** Pruebas: pasos dados y ultima superficie. */
	UFUNCTION(BlueprintCallable, Category = "Pisadas") FString Estado() const;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	int32 Clasificar(const FVector& Punto, FString* Detalle) const;
	TArray<TObjectPtr<USoundBase>>* Lista(int32 Tipo);

	FVector Previo = FVector::ZeroVector;
	bool bTienePrevio = false;
	float Acumulado = 0.f;
	int32 Pasos = 0;
	int32 UltimaVariante = -1;
	int32 PenultimaVariante = -1;
	int32 UltimoTipo = -1;
	bool bPieDerecho = false;
	float SiguientePaso = 95.f;
	FString UltimaSuperficie;
};
