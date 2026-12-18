#!/bin/sh
# LX06 小智语音门卫：本地 Porcupine 待机监听「hey google」，命中后才开启一轮小智对话。
#（原 sherpa-onnx KWS「小智小智/你好小智」版本备份在 gate.sh.kws.bak）
BASE=/data/lx06-xz
RUN=/tmp/lx06-xz
PVD=/data/lx06-pv
PVLOG=/tmp/open-xiaoai/kws.log
LOG=$RUN/gate.log
mkdir -p "$RUN" /tmp/open-xiaoai 2>/dev/null

exec 9>"$RUN/gate.lock"
flock -n 9 || exit 0

log() { echo "$(date '+%F %T') $*" >> "$LOG"; }

kill_pattern() {
  for p in $(ps w | awk -v pat="$1" '$0 ~ pat && !/awk/ {print $1}'); do
    kill -9 "$p" 2>/dev/null
  done
}

start_kws() {
  rm -f "$PVLOG"
  arecord -D noop -q -f S16_LE -r 16000 -c 1 -t raw --buffer-size 480 --period-size 160 2>>"$RUN/pv_feed.err" \
    | "$PVD/pv_gate" "$PVD/libpv_porcupine.so" 3 "$PVD/porcupine_params.pv" 0.5 "$PVD/hey-google.ppn" "$PVLOG" >>"$RUN/pvgate.out" 2>&1 &
  KWS_PID=$!
}

ensure_pv() {
  for f in "$PVD/pv_gate" "$PVD/libpv_porcupine.so" "$PVD/porcupine_params.pv" "$PVD/hey-google.ppn"; do
    if [ ! -f "$f" ]; then log "pv missing: $f"; return 1; fi
  done
  chmod 755 "$PVD/pv_gate" 2>/dev/null
  return 0
}

run_session() {
  log "wake hit: $1"
  if [ -f /data/lx06/apps/meow_music.sh ]; then sh /data/lx06/apps/meow_music.sh --music-internal pause_for_wake >> "$RUN/music_gate.log" 2>&1; fi
  rm -f "$RUN/mic.fifo"
  mkfifo "$RUN/mic.fifo" || return 1
  ( arecord -D noop -f S32_LE -r 16000 -c 1 -t raw --buffer-size 480 --period-size 160 2>>"$RUN/feed.err" \
      | "$BASE/mic_conv" > "$RUN/mic.fifo" ) &
  FEED=$!
  cd "$BASE" || return 1
  amixer -c 0 sset notifyvol 130 >/dev/null 2>&1
  export LD_LIBRARY_PATH=/usr/lib
  export XZ_WS_URL='wss://api.tenclass.net/xiaozhi/v1/'
  export XZ_CLIENT_ID_FILE="$BASE/client_id"
  export XZ_MIC_FIFO="$RUN/mic.fifo"
  export XZ_ALSA_DEVICE=notify
  export XZ_HOME="$BASE"
  export XZ_TOKEN_SCRIPT="$BASE/ota_token.sh"
  export XZ_LOCAL_AEC=1
  export XZ_FULL_DUPLEX=0
  export XZ_BARGE_IN=0
  export XZ_IDLE_TIMEOUT_MS=90000
  export XZ_TIMELINE_FILE="$RUN/timeline.log"
  export XZ_TALK_LOG="$RUN/talk.log"
  export XZ_WAKE_TEXT='hey google'
  export XZ_GOODBYE_TEXT='小智再见,再见小智,拜拜了哦,结束对话'
  export XZ_MCP_SCRIPTS='[{"id":"meow_music","fields":{"script":"meow_music.sh"}}]'
  "$BASE/xz_client" >> "$RUN/client.out" 2>&1
  RC=$?
  kill $FEED 2>/dev/null
  kill_pattern 'arecord -D noop'
  kill_pattern "$BASE/mic_conv"
  log "session end rc=$RC"
  if [ -f /data/lx06/apps/meow_music.sh ]; then sh /data/lx06/apps/meow_music.sh --music-internal resume_after_session >> "$RUN/music_gate.log" 2>&1; fi
}

ensure_pv || exit 1
log "gate started"
while :; do
  kill_pattern "$BASE/mic_conv"
  kill_pattern 'arecord -D noop'
  kill_pattern 'pv_gate'
  start_kws
  # 等日志出现命中（不是 __STARTED__ 行）
  HIT=""
  while kill -0 $KWS_PID 2>/dev/null; do
    HIT=$(grep -v '__STARTED__' "$PVLOG" 2>/dev/null | tail -n 1)
    [ -n "$HIT" ] && break
    sleep 0.2 2>/dev/null || sleep 1
  done
  kill -9 $KWS_PID 2>/dev/null
  wait $KWS_PID 2>/dev/null
  kill_pattern 'pv_gate'
  kill_pattern 'arecord -D noop'
  if [ -n "$HIT" ]; then
    run_session "$HIT"
  else
    log "pv_gate exited unexpectedly, restarting"
    sleep 2
  fi
done
