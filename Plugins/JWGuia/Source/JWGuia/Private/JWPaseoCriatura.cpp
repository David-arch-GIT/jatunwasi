// Jatun Wasi Nawpa Kay - tesis VR Quest 2 - ver JWPaseoCriatura.h
#include "JWPaseoCriatura.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/PlayerCameraManager.h"
#include "Animation/AnimationAsset.h"
#include "Engine/World.h"

UJWPaseoCriatura::UJWPaseoCriatura()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 0.f;
}

UAnimationAsset* UJWPaseoCriatura::AnimDelDueno(const TCHAR* Nombre) const
{
	const AActor* O = GetOwner();
	if (!O) return nullptr;
	if (const FObjectPropertyBase* P = FindFProperty<FObjectPropertyBase>(O->GetClass(), Nombre))
	{
		return Cast<UAnimationAsset>(P->GetObjectPropertyValue_InContainer(O));
	}
	return nullptr;
}

bool UJWPaseoCriatura::DuenoActivado() const
{
	const AActor* O = GetOwner();
	if (!O) return false;
	if (const FBoolProperty* P = FindFProperty<FBoolProperty>(O->GetClass(), TEXT("Activado")))
	{
		return P->GetPropertyValue_InContainer(O);
	}
	return false;
}

bool UJWPaseoCriatura::SueloEn(const FVector& XY, float ZRef, float& OutZ) const
{
	FHitResult H;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(JWPaseoSuelo), false, GetOwner());
	const FVector A(XY.X, XY.Y, ZRef + 120.f);
	const FVector B(XY.X, XY.Y, ZRef - 400.f);
	if (GetWorld()->LineTraceSingleByChannel(H, A, B, ECC_Visibility, Q))
	{
		OutZ = H.ImpactPoint.Z;
		return true;
	}
	return false;
}

void UJWPaseoCriatura::BeginPlay()
{
	Super::BeginPlay();
	AActor* O = GetOwner();
	if (!O) return;
	const FString Nombre = O->GetName() + TEXT(" ") + O->GetActorNameOrLabel();
	bHabilitado = SoloSiNombreContiene.IsEmpty() || Nombre.Contains(SoloSiNombreContiene);
	Malla = O->FindComponentByClass<USkeletalMeshComponent>();
	if (!bHabilitado || !Malla)
	{
		bHabilitado = false;
		SetComponentTickEnabled(false);
		return;
	}
	// El actor se mueve a mano: la CharacterMovement no debe aplicar gravedad ni corregir la posicion.
	if (ACharacter* C = Cast<ACharacter>(O))
	{
		if (UCharacterMovementComponent* M = C->GetCharacterMovement())
		{
			M->StopMovementImmediately();
			M->DisableMovement();
		}
	}
	MallaRelLoc0 = Malla->GetRelativeLocation();
	MallaRelRot0 = Malla->GetRelativeRotation();
	Hogar = O->GetActorLocation();
	float Z = 0.f;
	AlturaSobreSuelo = SueloEn(Hogar, Hogar.Z, Z) ? (Hogar.Z - Z) : 0.f;
	YawObjetivo = O->GetActorRotation().Yaw;
	Espera = FMath::FRandRange(1.f, PausaMax);
	Reproducir(AnimDelDueno(TEXT("IdleAnim")));
}

void UJWPaseoCriatura::Reproducir(UAnimationAsset* Anim)
{
	if (Malla && Anim && Anim != AnimActual)
	{
		Malla->PlayAnimation(Anim, true);
		AnimActual = Anim;
	}
}

void UJWPaseoCriatura::Reanclar()
{
	// Tras el acercamiento del Blueprint la MALLA quedo desplazada/girada respecto del actor: se mueve el
	// ACTOR a donde esta la malla y la malla vuelve a su posicion relativa original (sin salto visible).
	AActor* O = GetOwner();
	if (!O || !Malla) return;
	const FTransform MundoMalla = Malla->GetComponentTransform();
	const FRotator R0 = MallaRelRot0;
	const float YawActor = MundoMalla.Rotator().Yaw - R0.Yaw;
	const FRotator RotActor(0.f, YawActor, 0.f);
	const FVector LocActor = MundoMalla.GetLocation() - RotActor.RotateVector(MallaRelLoc0);
	O->SetActorLocationAndRotation(LocActor, RotActor, false, nullptr, ETeleportType::TeleportPhysics);
	Malla->SetRelativeLocationAndRotation(MallaRelLoc0, MallaRelRot0);
	YawObjetivo = YawActor;
	AnimActual = nullptr;
	Reproducir(AnimDelDueno(TEXT("IdleAnim")));
}

bool UJWPaseoCriatura::ElegirDestino()
{
	AActor* O = GetOwner();
	const FVector Aqui = O->GetActorLocation();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(JWPaseoPaso), false, O);
	for (int32 i = 0; i < 8; ++i)
	{
		const float Ang = FMath::FRandRange(0.f, 2.f * PI);
		const float Dist = FMath::FRandRange(0.35f, 1.f) * RadioPaseo;
		FVector D = Hogar + FVector(FMath::Cos(Ang) * Dist, FMath::Sin(Ang) * Dist, 0.f);
		if (FVector::Dist2D(D, Aqui) < 80.f) continue;
		float Z = 0.f;
		if (!SueloEn(D, Aqui.Z - AlturaSobreSuelo, Z)) continue;
		const float ZSuelo = Aqui.Z - AlturaSobreSuelo;
		if (FMath::Abs(Z - ZSuelo) > 90.f) continue; // demasiado empinado / encima de algo
		D.Z = Z + AlturaSobreSuelo;
		// camino libre (troncos, muros, rocas) a la altura de la rodilla y del pecho
		FHitResult H;
		const FVector Off1(0, 0, 40.f - AlturaSobreSuelo), Off2(0, 0, 100.f - AlturaSobreSuelo);
		if (GetWorld()->LineTraceSingleByChannel(H, Aqui + Off1, D + Off1, ECC_Visibility, Q)) continue;
		if (GetWorld()->LineTraceSingleByChannel(H, Aqui + Off2, D + Off2, ECC_Visibility, Q)) continue;
		Destino = D;
		return true;
	}
	return false;
}

void UJWPaseoCriatura::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	AActor* O = GetOwner();
	if (!bHabilitado || !O || !Malla) return;

	const bool bAct = DuenoActivado();
	if (bAct)
	{
		bPrevActivado = true;
		bCaminando = false;
		return; // el Blueprint manda (acercamiento al visitante)
	}
	if (bPrevActivado)
	{
		bPrevActivado = false;
		Reanclar();
		Espera = FMath::FRandRange(PausaMin, PausaMax);
	}

	if (APlayerCameraManager* CM = UGameplayStatics::GetPlayerCameraManager(this, 0))
	{
		if (FVector::Dist(CM->GetCameraLocation(), O->GetActorLocation()) > DistanciaActiva) return;
	}

	if (!bCaminando)
	{
		Espera -= DeltaTime;
		if (Espera <= 0.f)
		{
			if (ElegirDestino())
			{
				bCaminando = true;
				Pasos = 0;
				const FVector Dir = (Destino - O->GetActorLocation()).GetSafeNormal2D();
				YawObjetivo = Dir.Rotation().Yaw - (MallaRelRot0.Yaw - YawOffsetMalla);
				Reproducir(AnimDelDueno(TEXT("WalkAnim")));
			}
			else
			{
				Espera = 1.5f;
			}
		}
	}

	// giro suave hacia la direccion de marcha (o la ultima)
	FRotator R = O->GetActorRotation();
	R.Yaw = FMath::FixedTurn(R.Yaw, YawObjetivo, 120.f * DeltaTime);
	R.Pitch = 0.f; R.Roll = 0.f;

	if (bCaminando)
	{
		const FVector Aqui = O->GetActorLocation();
		const FVector Delta2D(Destino.X - Aqui.X, Destino.Y - Aqui.Y, 0.f);
		const float Falta = Delta2D.Size();
		// no avanzar hasta estar casi de frente
		const float Desfase = FMath::Abs(FRotator::NormalizeAxis(R.Yaw - YawObjetivo));
		if (Falta < 6.f || ++Pasos > 2000)
		{
			bCaminando = false;
			Espera = FMath::FRandRange(PausaMin, PausaMax);
			Reproducir(AnimDelDueno(TEXT("IdleAnim")));
			O->SetActorRotation(R);
			return;
		}
		FVector Nuevo = Aqui;
		if (Desfase < 25.f)
		{
			Nuevo += Delta2D / Falta * FMath::Min(Falta, Velocidad * DeltaTime);
			float Z = 0.f;
			if (SueloEn(Nuevo, Aqui.Z - AlturaSobreSuelo, Z))
			{
				const float ZN = Z + AlturaSobreSuelo;
				if (FMath::Abs(ZN - Aqui.Z) < 25.f) Nuevo.Z = FMath::FInterpTo(Aqui.Z, ZN, DeltaTime, 10.f);
				else { bCaminando = false; Espera = 1.f; Reproducir(AnimDelDueno(TEXT("IdleAnim"))); return; }
			}
		}
		O->SetActorLocationAndRotation(Nuevo, R, false, nullptr, ETeleportType::None);
	}
	else
	{
		O->SetActorRotation(R);
	}
}

FString UJWPaseoCriatura::Estado() const
{
	const AActor* O = GetOwner();
	const FVector L = O ? O->GetActorLocation() : FVector::ZeroVector;
	return FString::Printf(TEXT("hab=%d camina=%d act=%d pos=%.0f,%.0f,%.0f hogar_d=%.0f anim=%s espera=%.1f"),
		bHabilitado ? 1 : 0, bCaminando ? 1 : 0, DuenoActivado() ? 1 : 0, L.X, L.Y, L.Z,
		FVector::Dist2D(L, Hogar), AnimActual ? *AnimActual->GetName() : TEXT("-"), Espera);
}
