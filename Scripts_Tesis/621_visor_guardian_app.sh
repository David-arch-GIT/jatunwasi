#!/system/bin/sh
# 621_visor_guardian_app.sh  (corre DENTRO del visor Quest 2, lo instala INSTALAR_JatunWasi_*.bat)
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - 2026-11-28
# Proposito: que la experiencia NO quede muerta ni congelada aunque pase algo imprevisto.
#   Cada 10 s:
#   - si la app murio por un ERROR (crash, ANR, memoria, senal del sistema) -> la vuelve a abrir;
#     si la cerraron A PROPOSITO (Salir del menu, cerrar desde Meta) NO la reabre (espera a que la abran de nuevo).
#   - si la app esta al frente, con foco, y despues de haberla visto dibujar lleva 30 s sin cuadros (congelada por GPU hang) -> la reinicia.
#   - registra todo (y el buffer de crash de Android) en /sdcard/JatunWasi_guardian.log para diagnosticar.
#   Se detiene: creando /data/local/tmp/jw_guardian.stop, o al reiniciar el visor.
PK=com.jatunwasi.nawpaqay
ACT=$PK/com.epicgames.unreal.GameActivity
LOG=/sdcard/JatunWasi_guardian.log
STOP=/data/local/tmp/jw_guardian.stop
echo $$ > /data/local/tmp/jw_guardian.pid
rm -f $STOP
log() { echo "$(date '+%m-%d %H:%M:%S') $*" >> $LOG; }
reaperturas=""
abrir() {
  # tope: si se reabrio 5 veces en 10 min, algo esta roto -> no insistir en bucle (queda registrado)
  t=$(date +%s); nuevas=""; n=0
  for r in $reaperturas; do if [ $(( t - r )) -lt 600 ]; then nuevas="$nuevas $r"; n=$(( n + 1 )); fi; done
  if [ $n -ge 5 ]; then log "5 reaperturas en 10 min -> el guardian NO reabre mas (revisar este registro)"; vigilando=0; reaperturas="$nuevas"; return; fi
  reaperturas="$nuevas $t"
  am start -n $ACT > /dev/null 2>&1; gracia=$(( t + 120 )); log "app abierta ($1)"
}
evidencia() {
  log "--- evidencia: buffer crash ---"
  logcat -d -b crash -t 60 >> $LOG 2>/dev/null
  log "--- evidencia: ultimas lineas del sistema ---"
  logcat -d -v time -t 400 2>/dev/null | grep -E "$PK|GPU PAGE FAULT|GPU hang|kgsl|lowmemorykiller|thermal|ANR|FATAL|VrApi.*FPS" | tail -40 >> $LOG
}
vigilando=0
gracia=$(( $(date +%s) + 120 ))
log "guardian iniciado (pid $$)"
while true; do
  sleep 10
  if [ -f $STOP ]; then log "guardian detenido"; rm -f $STOP; exit 0; fi
  ahora=$(date +%s)
  pid=$(pidof $PK | cut -d" " -f1)
  if [ -z "$pid" ]; then
    # 2026-12-01 (visto en el visor): justo despues de reabrir, el proceso nuevo aun no existe y exit-info devuelve el
    # cierre del proceso ANTERIOR (el force-stop del propio guardian = reason 10) -> creia "cierre voluntario" y dejaba
    # de vigilar. Durante la gracia tras abrir se espera a que la app arranque.
    if [ "$vigilando" = "1" ] && [ "$ahora" -lt "$gracia" ]; then continue; fi
    if [ "$vigilando" = "1" ]; then
      # 2026-12-01 (visor real): el texto trae espacios ("reason=10 (USER REQUESTED) subreason=21 (FORCE STOP)") ->
      # se decide por el NUMERO de " reason=" de la primera linea "process=" (la salida mas reciente).
      linea=$(dumpsys activity exit-info $PK 2>/dev/null | grep -m1 ' reason=')
      num=$(echo "$linea" | sed 's/.* reason=\([0-9]*\).*/\1/')
      log "la app se cerro: $(echo "$linea" | grep -o ' reason=[^=]*' | head -1)"
      case "$num" in
        1|10|11|15|16)   # EXIT_SELF, USER_REQUESTED (force-stop), USER_STOPPED, PACKAGE_STATE_CHANGE, PACKAGE_UPDATED
          log "cierre voluntario (reason=$num) -> no se reabre"; vigilando=0 ;;
        *)               # CRASH 4, CRASH_NATIVE 5, ANR 6, LOW_MEMORY 3, SIGNALED 2, OTHER 13, desconocido...
          evidencia; sleep 3; abrir "tras cierre por error (reason=$num)" ;;
      esac
    fi
    continue
  fi
  vigilando=1
  [ "$ahora" -lt "$gracia" ] && continue
  # --- CONGELADA (re-hecho 2026-12-01 con la evidencia del visor real) ---
  # Visto transmitiendo: GPU hang (kgsl) -> 1 s despues "xrWaitFrame timed out" -> la app queda VIVA pero sin dibujar.
  # Cuando la app DIBUJA, VrApi escribe "FPS=" con SU pid; cuando no dibuja (arrancando, dialogo 6DoF, menu) las escribe
  # el sistema (vrshell). Por eso (fallo del 1er intento) solo se considera congelada si:
  #   1) ya la vimos dibujar con ESTE pid, 2) tiene el foco (mCurrentFocus = la app, no el menu de Meta),
  #   3) el visor esta despierto, y 4) lleva > 30 s sin lineas FPS= de su pid.
  # Cuadros de la app en los ULTIMOS 30 s, filtrando por TIEMPO (-t <epoch>). El 2o intento usaba "-t 300", que en este
  # visor cuenta las ultimas 300 lineas de TODO el log antes de filtrar: con la transmision activa (mucho log) las lineas
  # VrApi quedaban fuera y dio un falso "congelada" (16:19:08, la app dibujaba a 62 fps). Verificado en el visor: 31 lineas/30 s.
  recientes=$(logcat -v epoch -s VrApi:I -t "$(( ahora - 30 )).0" 2>/dev/null | grep "FPS=" | grep -c " $pid ")
  if [ "${recientes:-0}" -gt 0 ]; then visto="$pid"; sin=0; continue; fi
  [ "$visto" != "$pid" ] && continue
  [ "$(dumpsys window 2>/dev/null | grep mCurrentFocus | grep -c $PK)" = "0" ] && { sin=0; continue; }
  [ "$(dumpsys power 2>/dev/null | grep -c 'mWakefulness=Awake')" = "0" ] && { sin=0; continue; }
  sin=$(( ${sin:-0} + 1 ))   # doble confirmacion: 2 vueltas seguidas sin cuadros (>= 40 s desde el ultimo cuadro)
  if [ $sin -ge 2 ]; then
    log "app CONGELADA (dibujaba con pid $pid; 0 cuadros en 30 s x2, con foco y visor despierto) -> se reinicia"
    evidencia
    am force-stop $PK; sleep 3; visto=""; sin=0
    abrir "tras congelamiento"
  fi
done
