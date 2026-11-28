#!/system/bin/sh
# 621_visor_guardian_app.sh  (corre DENTRO del visor Quest 2, lo instala INSTALAR_JatunWasi_*.bat)
# Proyecto: Jatun Wasi Nawpa Kay (tesis VR Quest 2) - 2026-11-28
# Proposito: que la experiencia NO quede muerta ni congelada aunque pase algo imprevisto.
#   Cada 10 s:
#   - si la app murio por un ERROR (crash, ANR, memoria, senal del sistema) -> la vuelve a abrir;
#     si la cerraron A PROPOSITO (Salir del menu, cerrar desde Meta) NO la reabre (espera a que la abran de nuevo).
#   - si la app esta al frente pero lleva 60 s sin dibujar un cuadro (congelada) -> la cierra y la reabre.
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
    if [ "$vigilando" = "1" ]; then
      motivo=$(dumpsys activity exit-info $PK 2>/dev/null | grep -o 'reason=[0-9]* ([A-Z_]*)' | head -1)
      log "la app se cerro: $motivo"
      case "$motivo" in
        *EXIT_SELF*|*USER_REQUESTED*|*USER_STOPPED*|*PACKAGE_UPDATED*)
          log "cierre voluntario -> no se reabre"; vigilando=0 ;;
        *)
          evidencia; sleep 3; abrir "tras cierre por error: $motivo" ;;
      esac
    fi
    continue
  fi
  vigilando=1
  [ "$ahora" -lt "$gracia" ] && continue
  # congelada: al frente (resumed) pero sin cuadros nuevos de su proceso en VrApi
  alfrente=$(dumpsys activity activities 2>/dev/null | grep -E 'mResumedActivity|ResumedActivity:' | head -1 | grep -c $PK)
  [ "$alfrente" = "0" ] && continue
  ultimo=$(logcat -d -v epoch -s VrApi:I -t 120 2>/dev/null | grep "FPS=" | grep " $pid " | tail -1 | sed 's/^ *//' | cut -d. -f1)
  [ -z "$ultimo" ] && ultimo=0
  if [ $(( ahora - ultimo )) -gt 60 ]; then
    log "app CONGELADA (al frente, $(( ahora - ultimo )) s sin dibujar) -> se reinicia"
    evidencia
    am force-stop $PK; sleep 3
    abrir "tras congelamiento"
  fi
done
