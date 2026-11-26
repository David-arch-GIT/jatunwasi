// Jatun Wasi Nawpa Kay - tesis VR Quest 2 - ver JWDanzaPanuelos.h
#include "JWDanzaPanuelos.h"
#include "Components/StaticMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"

AJWDanzaPanuelos::AJWDanzaPanuelos()
{
	PrimaryActorTick.bCanEverTick = true;
	Raiz = CreateDefaultSubobject<USceneComponent>(TEXT("Raiz"));
	SetRootComponent(Raiz);
	for (int32 i = 0; i < 2; ++i)
	{
		UStaticMeshComponent* P = CreateDefaultSubobject<UStaticMeshComponent>(i == 0 ? TEXT("PanueloA") : TEXT("PanueloB"));
		P->SetupAttachment(Raiz);
		P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		P->SetCastShadow(false);
		P->SetCanEverAffectNavigation(false);
		P->SetGenerateOverlapEvents(false);
		if (i == 0) PanueloA = P; else PanueloB = P;
	}
}

void AJWDanzaPanuelos::BeginPlay()
{
	Super::BeginPlay();
	PanueloA->SetVisibility(false);
	PanueloB->SetVisibility(false);
	bActivo = false; bTerminado = false; T = 0.f;
}

static float JWSuave(float A, float B, float X)
{
	const float U = FMath::Clamp((X - A) / FMath::Max(B - A, 1e-3f), 0.f, 1.f);
	return U * U * (3.f - 2.f * U);
}

void AJWDanzaPanuelos::Colocar(UStaticMeshComponent* P, float Tau, bool bVaron, float Aparicion)
{
	// giro de la pareja + acercarse/alejarse; cuando el radio cambia de signo cruzan por el centro y cambian de lado
	const float Theta = 0.6f * Tau + 0.5f * FMath::Sin(0.3f * Tau);
	const float R = Radio * FMath::Cos(0.21f * Tau) * (0.62f + 0.38f * FMath::Cos(0.5f * Tau));
	const FVector2D Dir(FMath::Cos(Theta), FMath::Sin(Theta));
	const FVector2D Perp(-Dir.Y, Dir.X);
	const float S = bVaron ? 1.f : -1.f;
	const FVector2D XY = Dir * (R * S) + Perp * (22.f * S);
	const float Fase = bVaron ? 0.f : 1.5708f;
	const float Z = Altura + (bVaron ? 8.f : -6.f) + 22.f * FMath::Sin(1.7f * Tau + Fase) + 7.f * FMath::Sin(4.3f * Tau + Fase);
	P->SetRelativeLocation(FVector(XY.X, XY.Y, Z));
	// panuelo colgando (vertical) que gira y se mece mientras se agita
	const float Yaw = FMath::RadiansToDegrees(Theta) + (bVaron ? 90.f : -90.f) + 40.f * FMath::Sin(1.3f * Tau + Fase);
	const float Pitch = 90.f + 15.f * FMath::Sin(1.7f * Tau + Fase);
	const float Roll = 25.f * FMath::Sin(2.1f * Tau + Fase);
	P->SetRelativeRotation(FRotator(Pitch, Yaw, Roll));
	P->SetRelativeScale3D(FVector(Escala * FMath::Max(Aparicion, 0.001f)));
}

void AJWDanzaPanuelos::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (bTerminado) return;
	if (!bActivo)
	{
		if (APlayerCameraManager* CM = UGameplayStatics::GetPlayerCameraManager(this, 0))
		{
			const FVector C = CM->GetCameraLocation();
			const FVector A = GetActorLocation();
			if (FVector::Dist2D(C, A) < DistanciaActivacion && FMath::Abs(C.Z - (A.Z + Altura)) < 220.f)
			{
				bActivo = true;
				T = 0.f;
			}
		}
		return;
	}
	T += DeltaSeconds;
	const float Tau = T - RetrasoInicio;
	if (Tau < 0.f) return;
	if (T > DuracionTotal)
	{
		PanueloA->SetVisibility(false); PanueloB->SetVisibility(false);
		bTerminado = true;
		return;
	}
	const float Aparicion = JWSuave(0.f, 2.5f, Tau) * (1.f - JWSuave(DuracionTotal - RetrasoInicio - 3.f, DuracionTotal - RetrasoInicio, Tau));
	PanueloA->SetVisibility(true); PanueloB->SetVisibility(true);
	Colocar(PanueloA, Tau, true, Aparicion);
	Colocar(PanueloB, Tau, false, Aparicion);
}

FString AJWDanzaPanuelos::Estado() const
{
	const FVector A = PanueloA->GetComponentLocation();
	const FVector B = PanueloB->GetComponentLocation();
	return FString::Printf(TEXT("activo=%d fin=%d t=%.1f vis=%d A=%.0f,%.0f,%.0f B=%.0f,%.0f,%.0f esc=%.2f"),
		bActivo ? 1 : 0, bTerminado ? 1 : 0, T, PanueloA->IsVisible() ? 1 : 0, A.X, A.Y, A.Z, B.X, B.Y, B.Z, PanueloA->GetRelativeScale3D().X);
}
