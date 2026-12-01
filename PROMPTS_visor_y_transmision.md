# Prompts – JatunWasi en el visor (Quest 2) y transmisión

## PROMPT 1 — Descripción del problema

```
Proyecto: JatunWasiNawpakay (C:\UnrealProjects\JatunWasiNawpakay), tesis VR de UNIFRANZ. Unreal Engine 5.7.4,
APK Shipping Android (Vulkan, multiview) para Meta Quest 2, paquete com.jatunwasi.nawpaqay, instalado por USB con adb
("Fuentes desconocidas"). Plugin oficial Meta XR v201 en Plugins/MetaXR (backend OVRPluginOpenXR, Focus Aware).

PROBLEMA: la app tiene que funcionar HORAS seguidas en el visor, transmitiendo al celular/tele y sin transmitir,
sin colgarse ni cerrarse por ningún motivo (avisos del sistema, batería baja, menú de Meta, quitarse/ponerse el visor,
calor, reiniciar el recorrido). Historial real:
1. Defensa 26-nov: la app se colgó delante del jurado mientras se transmitía. Con el OpenXR genérico de UE se vio
   "GPU PAGE FAULT" al empezar a transmitir, y un deadlock en onSurfaceDestroyed al perder la ventana.
2. Transmisión desde el celular (app Meta, red WiFi 2.4 GHz) se cortó a los ~40 s. Causa no confirmada (¿app/GPU o WiFi?).
3. La app murió al salir el aviso de batería 15 %. Causa encontrada en el código del plugin Meta (OculusXRHMD.cpp ~1151):
   al perder el foco VR difundía ApplicationWillEnterBackground -> destruía la ventana de distorsión y al volver no se
   recuperaba. Parcheado (script 620, diff en Scripts_Tesis/620_parche_metaxr_foco_sesion.diff). NO probado en visor.
4. "Reiniciar" del menú cerraba la app: puntero crudo estático a MPC_Final en UJWGuiaComponent::ComprobarCierre.
   Arreglado (puntero débil) y PROBADO en juego standalone -game: 16 reinicios sin fallo. NO probado en visor.
5. Al quitarse/ponerse el visor (sensor real) la app queda viva pero sin dibujar: logcat muestra cada cuadro
   "XrEventDataSessionStateChanged SYNCHRONIZED->STOPPING ... running 1 visible 0" y miles de
   "CompositorOpenXR::BeginFrame() failed - !m_waitFrameCalled" (logcat_610_..._FINAL_1127.txt en Saved/ClaudeBackups).
   Causa de raíz SIN resolver. Mitigado con modo kiosco (adb prox_close) y un guardián dentro del visor
   (Scripts_Tesis/621_visor_guardian_app.sh) que reabre la app si se cierra o pasa 60 s sin dibujar.
6. Rendimiento: medido en visor, la GPU tarda ~18 ms por cuadro (presupuesto 13.9 ms a 72 Hz) => ~45 fps; el
   perfilador (ovrgpuprofiler -r) indica 83 % del tiempo en fragmentos y ~5x de sobredibujado (follaje enmascarado,
   translúcidos). Bajar la resolución no tuvo efecto porque BP_XRPawn ejecuta en BeginPlay
   "xr.SecondaryScreenPercentage.HMDRenderTarget 100". Se activaron Application SpaceWarp (vr.SupportMobileSpaceWarp,
   xr.OpenXRFrameSynthesis, r.Velocity.DirectlyRenderOpenXRMotionVectors) y resolución dinámica de Meta
   (bDynamicResolution, 0.7–1.0) para dejar margen a la transmisión. NO probado en visor.
7. El USB de la PC no alcanza a cargar el visor con la app corriendo; con 0–2 % de batería el visor se apaga.

ESTADO: ninguna versión desde el 27-nov se probó en el visor. Versiones actuales:
Saved/ClaudeBackups/APKs/JatunWasiNawpakay-Shipping_ROBUSTO_1201.apk (con SpaceWarp) y _SEGURO_1201.apk (sin SpaceWarp).
Instalador verificado: Escritorio\JatunWasi_Proyectar_en_TV\INSTALAR_JatunWasi_FINAL.bat -> Scripts_Tesis/632_instalar_visor.ps1
(instala, verifica MD5, kiosco 72 Hz, guardián, abre la app). El canal Alfa de la Meta Store tiene una versión de AGOSTO
con todos los errores: no usarla.
```

## PROMPT 2 — Arreglarlo con el visor conectado

```
Tengo el visor Quest 2 CONECTADO por USB a esta PC, cargado (>= 40 %), encendido, con luz en el cuarto.
Proyecto: C:\UnrealProjects\JatunWasiNawpakay (lee primero la memoria: metaxr-plugin-integracion,
acceso-escenarios-instrucciones, visor-validacion-2411, quest-kiosk-antihang). Objetivo: que la app funcione en el visor
HORAS, transmitiendo y sin transmitir, sin colgarse ni cerrarse por ningún motivo. Trabaja con MEDICIONES REALES del
visor, no supongas; si algo falla, busca la causa en el logcat antes de cambiar nada. Pasos y criterios:

1. Evidencia previa: corre Scripts_Tesis/619_visor_transmision_diagnostico.ps1 -Modo evidencia (cierres anteriores,
   dropbox, tombstones, GPU faults, registro del guardián).
2. Instala con Scripts_Tesis/632_instalar_visor.ps1 -Apk ...ROBUSTO_1201.apk. Debe decir VERSION CORRECTA INSTALADA y
   GUARDIAN ACTIVO.
3. Línea base (visor quieto, prox_close): VrApi 60 s -> Hz, FPS, ms de GPU (App=), GPU%, temperatura. Confirma que
   SpaceWarp está activo (FPS ~36/72 con cuadros sintetizados) y que la resolución dinámica actúa. Revisa visualmente
   (scrcpy) que no haya artefactos en luciérnagas/neblina; si los hay, usa SEGURO_1201.
4. Avisos del sistema: abre/cierra el menú de Meta y provoca notificaciones 5 veces; la app debe seguir dibujando
   (buscar "JW: foco VR perdido/recuperado" y VrApi de su pid).
5. Quitar/poner el visor x5 con el sensor real (am broadcast com.oculus.vrpowermanager.automation_disable ↔ prox_close,
   esperar 25 s). Si vuelve a quedar en "SYNCHRONIZED->STOPPING" con "BeginFrame failed - !m_waitFrameCalled", arregla
   la causa de raíz en Plugins/MetaXR (OculusXRHMD.cpp: manejo del estado STOPPING / fin y reinicio de sesión) o prueba
   XrApi=NativeOpenXR, compilando un APK de prueba y midiendo; guarda el parche como diff en Scripts_Tesis.
6. Transmisión: 30 min con scrcpy por cable y luego 30 min transmitiendo desde el celular con el visor puesto
   (619 -Modo wifi y -Modo vigilar). Criterio: 0 GPU PAGE FAULT/hang, la app viva todo el tiempo, FPS estable,
   temperatura < 45 C. Si se corta la transmisión pero la app sigue viva, documenta que es la red WiFi.
7. Si la GPU sigue al límite: quita "xr.SecondaryScreenPercentage.HMDRenderTarget 100" de BP_XRPawn (respaldo antes) y
   reduce el sobredibujado (follaje enmascarado/translúcidos) midiendo con ovrgpuprofiler -r (NUNCA -e) por bisección con
   APK Development; cada cambio, medido en el visor antes/después.
8. Prueba final de 60+ min con todo (recorrido completo, cartelas, Reiniciar, menú, transmisión) y registro del guardián
   sin reaperturas. Deja instalada la versión que pase todo, actualiza el .bat y la memoria.

Reglas: respaldo antes de tocar mapas/config/plugin; scripts nuevos numerados en Scripts_Tesis con cabecera; no gastar
cuota de Convai sin permiso (400 convai_off/on en PIE); pausar el Guardian (límites) del visor solo con mi permiso y
restaurarlo; no hacer push sin mi sí; batería >= 40 % (si baja, detente); reporta con números y sin prometer lo que no
se midió.
```
