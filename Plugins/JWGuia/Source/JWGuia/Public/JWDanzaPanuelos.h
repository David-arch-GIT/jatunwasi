// Jatun Wasi Nawpa Kay - tesis VR Quest 2
// AJWDanzaPanuelos (2026-11-26): cierre del recorrido en la Sala de Baile de la hacienda. Cuando el visitante
// entra al salon, aparecen dos panuelos blancos luminosos (el panuelo es el simbolo de la cueca) que "bailan"
// solos en el aire como una pareja: giran uno alrededor del otro, se acercan y se alejan (coqueteo), cruzan
// por el centro cambiando de lado y agitan el panuelo en alto. Es el recuerdo de quienes bailaron ahi.
// Sin personajes ni animaciones: la coreografia se calcula por codigo. Sin colision ni sombra (Quest).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "JWDanzaPanuelos.generated.h"

class UStaticMeshComponent;

UCLASS()
class JWGUIA_API AJWDanzaPanuelos : public AActor
{
	GENERATED_BODY()

public:
	AJWDanzaPanuelos();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Danza") TObjectPtr<USceneComponent> Raiz;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Danza") TObjectPtr<UStaticMeshComponent> PanueloA;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Danza") TObjectPtr<UStaticMeshComponent> PanueloB;

	/** Radio maximo del giro de la pareja (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Danza") float Radio = 95.f;
	/** Altura media de los panuelos sobre el piso del salon (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Danza") float Altura = 150.f;
	/** Escala final de cada panuelo (plano de 100 cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Danza") float Escala = 0.34f;
	/** Se activa cuando la camara del visitante esta a menos de esta distancia horizontal (cm) y a la altura del salon. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Danza") float DistanciaActivacion = 520.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Danza") float RetrasoInicio = 2.5f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Danza") float DuracionTotal = 60.f;

	/** Pruebas: estado legible. */
	UFUNCTION(BlueprintCallable, Category = "Danza") FString Estado() const;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	void Colocar(UStaticMeshComponent* P, float T, bool bVaron, float Aparicion);

	bool bActivo = false;
	bool bTerminado = false;
	float T = 0.f;
};
