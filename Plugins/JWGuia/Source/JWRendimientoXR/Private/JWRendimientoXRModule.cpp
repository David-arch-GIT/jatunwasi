// Jatun Wasi - JWRendimientoXR
// La app pide al runtime de Meta una frecuencia FIJA de 72 Hz mediante la extension OpenXR XR_FB_display_refresh_rate.
// Motivo: el plugin OpenXR de UE 5.7 no pide frecuencia y el Quest 2 corria la app a 90 Hz (presupuesto 11.1 ms en vez
// de 13.9 ms -> GPU al 98 %). El ajuste por adb (setprop debug.oculus.refreshRate 72) se borra al reiniciar el visor;
// esto queda dentro del APK. Se vuelve a pedir cada vez que la sesion pasa a FOCUSED (p. ej. tras quitarse el visor).
#include "Modules/ModuleManager.h"
#include "IOpenXRExtensionPlugin.h"
#include "Features/IModularFeatures.h"
#include "OpenXRCore.h"   // xrGetInstanceProcAddr dinamico (UE compila OpenXR con XR_NO_PROTOTYPES)
#include "Containers/Ticker.h"
#include "Misc/App.h"
#include "Engine/Engine.h"
#include "IXRTrackingSystem.h"
#include "OculusXRFunctionLibrary.h" // 2026-11-27: con el plugin oficial Meta XR (backend OVRPlugin) el HMD activo es
                                     // OculusXRHMD; la frecuencia se pide por su API (las extensiones de abajo solo
                                     // actuan si el HMD activo es el OpenXR generico de UE).

#include "CoreGlobals.h"
#include "HAL/Runnable.h"
#include "HAL/RunnableThread.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CoreDelegates.h"
#include <atomic>
#if PLATFORM_ANDROID
#include "Android/AndroidApplication.h"
#include "Android/AndroidJNI.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogJWRendimientoXR, Log, All);

namespace
{
	constexpr float JW_HZ_OBJETIVO = 72.0f;
}

// ===== 2026-12-02: GUARDIAN DENTRO DEL APK =====
// Antes el guardian (621) lo dejaba corriendo la PC por adb y se perdia al reiniciar el visor. Ahora la propia app vigila
// que siga dibujando: si estando AL FRENTE (no pausada) pasan jw.Guardian.Segundos sin un cuadro nuevo (p. ej. cuelgue de
// GPU), llama a Java (JWGuardianApp_UPL.xml) que abre JWReinicioActivity en otro proceso: termina este y reabre la app.
// No actua con la app en segundo plano (visor dormido, menu del sistema que pausa la actividad) ni al salir.
static TAutoConsoleVariable<int32> CVarJWGuardian(TEXT("jw.Guardian"), 1,
	TEXT("1 = la app se reinicia sola si deja de dibujar estando al frente (guardian dentro del APK). 0 = desactivado."), ECVF_Default);
static TAutoConsoleVariable<float> CVarJWGuardianSegundos(TEXT("jw.Guardian.Segundos"), 25.f,
	TEXT("Segundos sin cuadros nuevos (con la app al frente) antes de reiniciarla. Minimo 10."), ECVF_Default);

static std::atomic<bool> GJWEnSegundoPlano{ false };

class FJWVigilante : public FRunnable
{
public:
	std::atomic<bool> bParar{ false };

	virtual uint32 Run() override
	{
		uint64 Ultimo = 0;
		double TUltimo = FPlatformTime::Seconds();
		bool bArmado = false;
		while (!bParar.load())
		{
			FPlatformProcess::Sleep(2.0f);
			const double Ahora = FPlatformTime::Seconds();
			const uint64 F = GFrameCounter;
			if (GJWEnSegundoPlano.load() || IsEngineExitRequested() || CVarJWGuardian.GetValueOnAnyThread() == 0)
			{
				Ultimo = F; TUltimo = Ahora;
				continue;
			}
			if (F != Ultimo)
			{
				Ultimo = F; TUltimo = Ahora;
				if (F > 900) { bArmado = true; }   // ya arranco y dibujo ~12 s: recien entonces se vigila
				continue;
			}
			const double Limite = FMath::Max(10.0, (double)CVarJWGuardianSegundos.GetValueOnAnyThread());
			if (bArmado && (Ahora - TUltimo) > Limite)
			{
				FPlatformMisc::LowLevelOutputDebugStringf(TEXT("JW guardian: %.0f s sin cuadros nuevos (cuadro %llu) -> reinicio automatico"), Ahora - TUltimo, (unsigned long long)F);
#if PLATFORM_ANDROID
				if (JNIEnv* Env = FAndroidApplication::GetJavaEnv())
				{
					jmethodID Metodo = FJavaWrapper::FindMethod(Env, FJavaWrapper::GameActivityClassID, "AndroidThunkJava_JWReiniciar", "()V", false);
					if (Metodo)
					{
						FJavaWrapper::CallVoidMethod(Env, FJavaWrapper::GameActivityThis, Metodo);
					}
				}
#endif
				return 0;   // un solo intento: JWReinicioActivity termina este proceso
			}
		}
		return 0;
	}
};

#if !UE_BUILD_SHIPPING
// Solo pruebas: bloquea el hilo del juego N segundos para comprobar que el guardian reinicia la app.
static FAutoConsoleCommand GJWSimularCongelamiento(TEXT("jw.SimularCongelamiento"), TEXT("jw.SimularCongelamiento <segundos> (solo pruebas)"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		const float S = Args.Num() ? FCString::Atof(*Args[0]) : 40.f;
		UE_LOG(LogJWRendimientoXR, Warning, TEXT("JW guardian: simulando congelamiento de %.0f s"), S);
		FPlatformProcess::Sleep(S);
	}));
#endif

class FJWRendimientoXRModule : public IModuleInterface, public IOpenXRExtensionPlugin
{
public:
	virtual void StartupModule() override
	{
		RegisterOpenXRExtensionModularFeature();
		// Cada 2 s: si el visor no esta a 72 Hz (p. ej. tras quitarse/ponerse el visor), se vuelve a pedir 72 Hz.
		TickerHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateRaw(this, &FJWRendimientoXRModule::VigilarHz), 2.0f);
#if PLATFORM_ANDROID
		// Guardian dentro del APK (2026-12-02): solo en el visor.
		FondoHandle = FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddLambda([]() { GJWEnSegundoPlano.store(true); });
		FrenteHandle = FCoreDelegates::ApplicationHasEnteredForegroundDelegate.AddLambda([]() { GJWEnSegundoPlano.store(false); });
		Vigilante = new FJWVigilante();
		HiloVigilante = FRunnableThread::Create(Vigilante, TEXT("JWGuardianApp"), 0, TPri_BelowNormal);
#endif
	}

	virtual void ShutdownModule() override
	{
		if (Vigilante) { Vigilante->bParar.store(true); }
		if (HiloVigilante) { HiloVigilante->WaitForCompletion(); delete HiloVigilante; HiloVigilante = nullptr; }
		if (Vigilante) { delete Vigilante; Vigilante = nullptr; }
		FCoreDelegates::ApplicationWillEnterBackgroundDelegate.Remove(FondoHandle);
		FCoreDelegates::ApplicationHasEnteredForegroundDelegate.Remove(FrenteHandle);
		FTSTicker::GetCoreTicker().RemoveTicker(TickerHandle);
		IModularFeatures::Get().UnregisterModularFeature(GetModularFeatureName(), this);
	}

	bool VigilarHz(float)
	{
#if PLATFORM_ANDROID
		// Proteccion: la libreria de Meta usa GEngine->XRSystem sin comprobar nulos. Solo actuar cuando el motor ya
		// existe y el sistema XR activo es el de Meta (OculusXRHMD); si no, no hacer nada (p. ej. durante el arranque).
		static const FName NombreMeta(TEXT("OculusXRHMD"));
		if (!GEngine || !GEngine->XRSystem.IsValid() || GEngine->XRSystem->GetSystemName() != NombreMeta) { return true; }
		// 2026-11-28: con un aviso del sistema delante (bateria, menu Meta, transmision) no se toca la frecuencia;
		// se vuelve a comprobar cuando la app recupera el foco.
		if (FApp::UseVRFocus() && !FApp::HasVRFocus()) { return true; }
		const float Actual = UOculusXRFunctionLibrary::GetCurrentDisplayFrequency();
		if (Actual > 1.f && !FMath::IsNearlyEqual(Actual, JW_HZ_OBJETIVO, 0.5f))
		{
			UOculusXRFunctionLibrary::SetDisplayFrequency(JW_HZ_OBJETIVO);
			UE_LOG(LogJWRendimientoXR, Log, TEXT("JW 72Hz (MetaXR): estaba en %.0f Hz -> pedido 72"), Actual);
		}
#endif
		return true;
	}

	virtual FString GetDisplayName() override { return TEXT("JWRendimientoXR"); }

	virtual bool GetOptionalExtensions(TArray<const ANSICHAR*>& OutExtensions) override
	{
		OutExtensions.Add(XR_FB_DISPLAY_REFRESH_RATE_EXTENSION_NAME);
		// Niveles de rendimiento CPU/GPU (2026-11-26): el runtime arranca con relojes dinamicos bajos y la GPU va
		// "al filo" (98-100 %) antes de que el sistema suba el reloj. SUSTAINED_HIGH = el nivel mas alto que el visor
		// puede SOSTENER sin sobrecalentarse (no es BOOST). Mismo contenido, mas margen por cuadro.
		OutExtensions.Add(XR_EXT_PERFORMANCE_SETTINGS_EXTENSION_NAME);
		return true;
	}

	virtual void PostCreateInstance(XrInstance InInstance) override
	{
		PfnRequest = nullptr;
		PfnEnumerate = nullptr;
		PfnGet = nullptr;
		// Si la extension no quedo habilitada, xrGetInstanceProcAddr falla y los punteros quedan nulos (no se hace nada).
		if (XR_FAILED(xrGetInstanceProcAddr(InInstance, "xrRequestDisplayRefreshRateFB", (PFN_xrVoidFunction*)&PfnRequest))) { PfnRequest = nullptr; }
		if (XR_FAILED(xrGetInstanceProcAddr(InInstance, "xrEnumerateDisplayRefreshRatesFB", (PFN_xrVoidFunction*)&PfnEnumerate))) { PfnEnumerate = nullptr; }
		if (XR_FAILED(xrGetInstanceProcAddr(InInstance, "xrGetDisplayRefreshRateFB", (PFN_xrVoidFunction*)&PfnGet))) { PfnGet = nullptr; }
		PfnPerf = nullptr;
		if (XR_FAILED(xrGetInstanceProcAddr(InInstance, "xrPerfSettingsSetPerformanceLevelEXT", (PFN_xrVoidFunction*)&PfnPerf))) { PfnPerf = nullptr; }
		UE_LOG(LogJWRendimientoXR, Log, TEXT("JW 72Hz: extension %s; niveles CPU/GPU %s"), PfnRequest ? TEXT("disponible") : TEXT("NO disponible"),
			PfnPerf ? TEXT("disponible") : TEXT("NO disponible"));
	}

	virtual void PostCreateSession(XrSession InSession) override
	{
		Session = InSession;
		PedirFrecuencia(TEXT("sesion creada"));
	}

	virtual void OnEvent(XrSession InSession, const XrEventDataBaseHeader* InHeader) override
	{
		if (!InHeader) { return; }
		if (InHeader->type == XR_TYPE_EVENT_DATA_SESSION_STATE_CHANGED)
		{
			const XrEventDataSessionStateChanged* Ev = reinterpret_cast<const XrEventDataSessionStateChanged*>(InHeader);
			if (Ev->state == XR_SESSION_STATE_READY || Ev->state == XR_SESSION_STATE_FOCUSED)
			{
				Session = InSession;
				PedirFrecuencia(Ev->state == XR_SESSION_STATE_READY ? TEXT("READY") : TEXT("FOCUSED"));
			}
			else if (Ev->state == XR_SESSION_STATE_EXITING || Ev->state == XR_SESSION_STATE_LOSS_PENDING)
			{
				Session = XR_NULL_HANDLE;
			}
		}
		else if (InHeader->type == XR_TYPE_EVENT_DATA_DISPLAY_REFRESH_RATE_CHANGED_FB)
		{
			const XrEventDataDisplayRefreshRateChangedFB* Ev = reinterpret_cast<const XrEventDataDisplayRefreshRateChangedFB*>(InHeader);
			UE_LOG(LogJWRendimientoXR, Log, TEXT("JW 72Hz: el visor cambio de %.0f a %.0f Hz"), Ev->fromDisplayRefreshRate, Ev->toDisplayRefreshRate);
		}
	}

private:
	void PedirNiveles(const TCHAR* Motivo)
	{
		if (!PfnPerf || Session == XR_NULL_HANDLE) { return; }
		const XrResult RC = PfnPerf(Session, XR_PERF_SETTINGS_DOMAIN_CPU_EXT, XR_PERF_SETTINGS_LEVEL_SUSTAINED_HIGH_EXT);
		const XrResult RG = PfnPerf(Session, XR_PERF_SETTINGS_DOMAIN_GPU_EXT, XR_PERF_SETTINGS_LEVEL_SUSTAINED_HIGH_EXT);
		UE_LOG(LogJWRendimientoXR, Log, TEXT("JW niveles: CPU/GPU SUSTAINED_HIGH (%s) -> CPU %d, GPU %d"), Motivo, (int32)RC, (int32)RG);
	}

	void PedirFrecuencia(const TCHAR* Motivo)
	{
		PedirNiveles(Motivo);
		if (!PfnRequest || Session == XR_NULL_HANDLE) { return; }
		float Objetivo = JW_HZ_OBJETIVO;
		// Solo pedir una frecuencia que el visor declare soportada (Quest 2: 60/72/80/90/120).
		if (PfnEnumerate)
		{
			uint32_t N = 0;
			if (XR_SUCCEEDED(PfnEnumerate(Session, 0, &N, nullptr)) && N > 0)
			{
				TArray<float> Rates; Rates.SetNumZeroed(N);
				if (XR_SUCCEEDED(PfnEnumerate(Session, N, &N, Rates.GetData())))
				{
					bool bHay = false;
					for (float R : Rates) { if (FMath::IsNearlyEqual(R, JW_HZ_OBJETIVO, 0.5f)) { Objetivo = R; bHay = true; } }
					if (!bHay) { UE_LOG(LogJWRendimientoXR, Warning, TEXT("JW 72Hz: 72 Hz no soportado; no se cambia")); return; }
				}
			}
		}
		const XrResult Res = PfnRequest(Session, Objetivo);
		float Actual = 0.f;
		if (PfnGet) { PfnGet(Session, &Actual); }
		UE_LOG(LogJWRendimientoXR, Log, TEXT("JW 72Hz: pedido %.0f Hz (%s) -> resultado %d, actual %.0f Hz"), Objetivo, Motivo, (int32)Res, Actual);
	}

	FTSTicker::FDelegateHandle TickerHandle;
	FJWVigilante* Vigilante = nullptr;
	FRunnableThread* HiloVigilante = nullptr;
	FDelegateHandle FondoHandle;
	FDelegateHandle FrenteHandle;
	XrSession Session = XR_NULL_HANDLE;
	PFN_xrRequestDisplayRefreshRateFB PfnRequest = nullptr;
	PFN_xrEnumerateDisplayRefreshRatesFB PfnEnumerate = nullptr;
	PFN_xrGetDisplayRefreshRateFB PfnGet = nullptr;
	PFN_xrPerfSettingsSetPerformanceLevelEXT PfnPerf = nullptr;
};

IMPLEMENT_MODULE(FJWRendimientoXRModule, JWRendimientoXR)
