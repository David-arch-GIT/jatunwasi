// Jatun Wasi - JWRendimientoXR
// La app pide al runtime de Meta una frecuencia FIJA de 72 Hz mediante la extension OpenXR XR_FB_display_refresh_rate.
// Motivo: el plugin OpenXR de UE 5.7 no pide frecuencia y el Quest 2 corria la app a 90 Hz (presupuesto 11.1 ms en vez
// de 13.9 ms -> GPU al 98 %). El ajuste por adb (setprop debug.oculus.refreshRate 72) se borra al reiniciar el visor;
// esto queda dentro del APK. Se vuelve a pedir cada vez que la sesion pasa a FOCUSED (p. ej. tras quitarse el visor).
#include "Modules/ModuleManager.h"
#include "IOpenXRExtensionPlugin.h"
#include "Features/IModularFeatures.h"
#include "OpenXRCore.h"   // xrGetInstanceProcAddr dinamico (UE compila OpenXR con XR_NO_PROTOTYPES)

DEFINE_LOG_CATEGORY_STATIC(LogJWRendimientoXR, Log, All);

namespace
{
	constexpr float JW_HZ_OBJETIVO = 72.0f;
}

class FJWRendimientoXRModule : public IModuleInterface, public IOpenXRExtensionPlugin
{
public:
	virtual void StartupModule() override
	{
		RegisterOpenXRExtensionModularFeature();
	}

	virtual void ShutdownModule() override
	{
		IModularFeatures::Get().UnregisterModularFeature(GetModularFeatureName(), this);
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

	XrSession Session = XR_NULL_HANDLE;
	PFN_xrRequestDisplayRefreshRateFB PfnRequest = nullptr;
	PFN_xrEnumerateDisplayRefreshRatesFB PfnEnumerate = nullptr;
	PFN_xrGetDisplayRefreshRateFB PfnGet = nullptr;
	PFN_xrPerfSettingsSetPerformanceLevelEXT PfnPerf = nullptr;
};

IMPLEMENT_MODULE(FJWRendimientoXRModule, JWRendimientoXR)
