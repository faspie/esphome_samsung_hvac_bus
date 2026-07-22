// log.cpp
#include "log.h"
#include "esphome/core/hal.h"
#include <map>
#include <cmath>

namespace esphome {
namespace samsung_ac {

bool debug_log_raw_bytes = false;
bool debug_log_messages = false;
bool debug_log_undefined_messages = false;

// NEW:
bool debug_log_messages_on_change = false;

static bool is_complete_non_nasa_frame(const std::vector<uint8_t> &data) {
  return data.size() == 14 && data[0] == 0x32 && data[13] == 0x34;
}

static bool non_nasa_checksum_valid(const std::vector<uint8_t> &frame) {
  uint8_t checksum = frame[1];
  for (size_t index = 2; index < 12; index++)
    checksum ^= frame[index];
  return checksum == frame[12];
}

std::string format_non_nasa_raw_record(const char *direction, uint32_t timestamp_ms,
                                       const std::vector<uint8_t> &frame) {
  if (!is_complete_non_nasa_frame(frame))
    return "";

  std::string record = "NONNASA_RAW ts_ms=" + std::to_string(timestamp_ms);
  record += " dir=" + std::string(direction);
  record += " src=" + long_to_hex(frame[1]);
  record += " dst=" + long_to_hex(frame[2]);
  record += " cmd=" + long_to_hex(frame[3]);
  record += non_nasa_checksum_valid(frame) ? " checksum=OK" : " checksum=BAD";
  record += " frame=" + bytes_to_hex(frame);
  return record;
}

bool log_non_nasa_raw(const char *direction, uint32_t timestamp_ms,
                      const std::vector<uint8_t> &data) {
  if (!debug_log_raw_bytes)
    return false;

  const std::string record = format_non_nasa_raw_record(direction, timestamp_ms, data);
  if (record.empty())
    return false;

  LOGI("%s", record.c_str());
  return true;
}

struct DedupEntry {
  double last = 0.0;
  uint32_t last_ms = 0;
  bool has = false;
};

static std::map<uint32_t, DedupEntry> s_dedup;
static constexpr size_t MAX_DEDUP_ENTRIES = 256;

uint32_t fnv1a_32(const char *data, size_t len) {
  uint32_t h = 2166136261u;
  for (size_t i = 0; i < len; i++) {
    h ^= (uint8_t)data[i];
    h *= 16777619u;
  }
  return h;
}

uint32_t fnv1a_32(const std::string &s) {
  return fnv1a_32(s.data(), s.size());
}

uint32_t log_dedup_key(const std::string &source, const std::string &dest, uint16_t id) {
  // Simple stable key: hash(src) ^ rot(hash(dst)) ^ id
  uint32_t hs = fnv1a_32(source);
  uint32_t hd = fnv1a_32(dest);
  uint32_t rot = (hd << 1) | (hd >> 31);
  return hs ^ rot ^ (uint32_t)id;
}

static void evict_if_needed() {
  if (s_dedup.size() <= MAX_DEDUP_ENTRIES) return;
  // Cheap eviction: remove oldest map entry (not perfect LRU, but good enough for debug)
  s_dedup.erase(s_dedup.begin());
}

bool log_should_print(uint32_t key, double value, double epsilon, uint32_t min_interval_ms) {
  const uint32_t now = millis();

  auto &e = s_dedup[key];
  evict_if_needed();

  if (!e.has) {
    e.has = true;
    e.last = value;
    e.last_ms = now;
    return true;
  }

  const bool changed = std::fabs(e.last - value) > epsilon;
  const bool due = (min_interval_ms > 0) && ((uint32_t)(now - e.last_ms) >= min_interval_ms);

  if (changed || due) {
    e.last = value;
    e.last_ms = now;
    return true;
  }
  return false;
}

} // namespace samsung_ac
} // namespace esphome
