#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
g++ -std=c++17 -DEXPERIMENT_EXTERNAL_ROOM_TEMP \
  test/main_test_non_nasa_external_room_temp_experiment.cpp \
  components/samsung_ac/protocol.cpp components/samsung_ac/protocol_nasa.cpp \
  components/samsung_ac/protocol_non_nasa.cpp components/samsung_ac/util.cpp \
  components/samsung_ac/debug_mqtt.cpp components/samsung_ac/log.cpp \
  -Itest -o test-experiment.exe
./test-experiment.exe
