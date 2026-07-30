#include "../components/samsung_ac/protocol_non_nasa.h"
#include <cassert>
#include <cstddef>
#include <vector>

using namespace esphome::samsung_ac;

namespace esphome
{
uint32_t millis() { return 0; }
}

static uint8_t checksum(const std::vector<uint8_t> &data)
{
    uint8_t value = data[1];
    for (std::size_t index = 2; index < 12; index++)
        value ^= data[index];
    return value;
}

int main()
{
    NonNasaRequest request;
    request.dst = "00";
    request.room_temp = {TemperatureUnit::Celsius, 21};
    request.room_temp_from_command20 = true;
    request.target_temp = {TemperatureUnit::Celsius, 19};
    request.fanspeed = NonNasaFanspeed::High;
    request.mode = NonNasaMode::Cool;
    request.power = true;
    request.wind_direction = NonNasaWindDirection::Vertical;

    const auto experimental = request.encode();
    const auto normal = request.encode();

    assert(experimental.size() == normal.size());
    for (std::size_t index = 0; index < normal.size(); index++)
    {
        if (index != 5 && index != 12)
            assert(experimental[index] == normal[index]);
    }
    assert(experimental[5] == 23);
    assert(normal[5] == 21);
    assert(experimental[12] != normal[12]);

    assert(checksum(experimental) == experimental[12]);
    assert(checksum(normal) == normal[12]);
}
