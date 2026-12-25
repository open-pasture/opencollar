"""Kestrel's data path in numbers: samples, buses, card, buffer, files, time and energy. Standard library only, but for Falcon's energy figures.

    cd platform && ~/pannier-venv/bin/python -B ../kestrel/data_budget.py

Marks: [D] data sheet or standard, [B] board file, [C] choice for the firmware, [A] assumed: measure it.
    DS13012  ST ISM330DHCX data sheet rev 7        https://cdn.sparkfun.com/assets/d/4/6/d/f/ism330dhcx_Datasheet.pdf
    SDOEM    SanDisk microSD OEM Product Manual 3.1 https://cdn-shop.adafruit.com/product-files/1294/P1294+C11713-001SDSDQM-008G-Z35+%281%29.pdf
             It is not this card's own manual. SanDisk publishes no current figures for the High Endurance card that I could find.
    SDA      SD Physical Layer Simplified Specification 3.01, section 4.6.2.2
    MDK      Nordic nrf9120_peripherals.h and nrf_modem_gnss.h, nRF Connect SDK v3.4.1 on this machine
    WORLD    SanDisk High Endurance 32 GB: 2,500 h of Full HD at 26 Mbit/s, retail and maker listings
"""
import math
from pathlib import Path
import sys

DAY = 86400
# ---------------------------------------------------------------- the sensor
SLOW, FAST = 52.0, 208.0            # [D] DS13012 Table 2. There is no 50 Hz setting: "50 Hz" is 52. The real rate is a few percent off and is measured, not trusted
BURST_S, EVERY_S = 60, 600          # [C] one minute of 208 Hz on every tenth minute of UTC, so that an observer knows when from a watch
WORD, FIFO_WORDS = 7, 3072 // 7     # [D] 6.5 and 6.5.7: 3 kB of FIFO, 7-byte words. The 9 kB figure needs compression
WATERMARK_S = {SLOW: 1.0, FAST: .25}                                # [C]
# ---------------------------------------------------------------- the I2C bus
I2C = 400e3                         # [D] MDK: the nRF9151's I2C stops at 400 kHz
PULLUPS = [4700, 10000, 10000, 10000, 10000]        # [B] carrier; IMU, SHT40 and two INA228 boards
BEHIND = [10000, 10000]             # [B] second pull-ups behind the level shifters of the IMU and SHT40 boards. A low bus pulls on them too
BUS_PF = 130                        # [A] five boards at 10 to 15 pF, sockets, 150 mm of cable, carrier tracks
# ---------------------------------------------------------------- the card
SPI = 8e6                           # [D] MDK SPIM_MAX_DATARATE
BLOCK, HEADER, SAMPLE = 512, 32, 12 # [C] block = 32 bytes (mark, collar, number, UTC, tick, rate, filter, temperature, CRC-32) + 40 samples of six 16-bit values
WRITE = 4096                        # [C] written and closed at once
BUSY_MAX = .250                     # [D] SDA and SDOEM Table 3, SDHC write. SDA advises a 500 ms host limit
BUSY_TYP = .010                     # [A]
BUFFER = 32768                      # [C] RAM
CARD = 32e9 * .95                   # [A] usable after formatting
ENDURE = 2500 * 3600 * 26e6 / 8     # [D] WORLD, as bytes
CARD_WRITE_MA, CARD_SLEEP_MA = 100.0, .35           # [D] SDOEM Tables 2 and CSD: write maximum, sleep typical
# ---------------------------------------------------------------- energy
IMU_MA = {"typical": 1.2, "most": 1.5}              # [D] DS13012 Table 3, both sensors, high-performance mode. The same at every rate
IMU_BOARD_MA = .13 + .055           # [B] its light, (3.3 - 2.0) V over 10 k, and its regulator's own draw [A]
MCU_MA, MCU_ON = 4.0, .05           # [A] processor, bus and SPI running, share of the time
RAIL = 3.3 / (3.7 * .9)             # 3.3 V load to battery current: 90% converter, as carrier SPEC.md section 9
SYNC_GNSS_H = 10 / 60               # [C] GNSS on 25 s an hour for the clock
# ---------------------------------------------------------------- time
CRYSTAL_PPM = 50                    # [A] the Kit's 32.768 kHz crystal, whole range


def rate(hz):
    """Bytes a second on the card."""
    return hz / ((BLOCK - HEADER) / SAMPLE) * BLOCK


def i2c_share(hz):
    """Share of the bus used at a rate: two words a sample, one time word per 32, 3 status and address bytes and 2 of status a read."""
    reads = 1 / WATERMARK_S[hz]
    sensor = (2 * hz + hz / 32) * WORD + reads * 10
    slow = 2 * 28 + 9 / 60 + 40 / 60                # two INA228 (volts, amps, energy, charge) at 1 Hz; SHT40 and gauge once a minute
    return (sensor + slow) * 9 / I2C


def seconds(b, hz):
    return b / rate(hz)


def main():
    duty = BURST_S / EVERY_S
    print("Sensor")
    for hz in (SLOW, FAST):
        print(f"  {hz:.0f} Hz: accelerometer to {hz / 2:.0f} Hz, or {hz / 4:.0f} with its second filter; gyro to {({SLOW: 16.7, FAST: 67.0})[hz]:g} Hz (Tables 17, 58, 61). FIFO full in {FIFO_WORDS / (2 * hz + hz / 32):.1f} s")
    print("I2C, one bus for IMU, two INA228, SHT40 and gauge")
    for hz in (SLOW, FAST):
        print(f"  {hz:.0f} Hz: {i2c_share(hz):.1%} of 400 kHz")
    r = 1 / sum(1 / x for x in PULLUPS)
    all_r = 1 / sum(1 / x for x in PULLUPS + BEHIND)
    rise = .8473 * r * BUS_PF * 1e-12
    print(f"  pull-ups together {r:.0f} ohm; a low bus must sink {(3.3 - .4) / all_r * 1e3:.1f} mA. Rise {rise * 1e9:.0f} ns at {BUS_PF} pF (limit 300 ns)")
    print("Card, SPI on P0.16 to P0.19")
    for hz in (SLOW, FAST):
        t = WRITE * 8 / SPI
        print(f"  {hz:.0f} Hz: {rate(hz):.0f} B/s, a 4 kB write every {seconds(WRITE, hz):.1f} s, {t * 1e3:.1f} ms on the wire + busy; {rate(hz) * 8 / SPI:.2%} of the bus")
        print(f"         longest allowed stall 250 ms makes {BUSY_MAX * rate(hz):.0f} B. {BUFFER // 1024} kB of RAM rides out {seconds(BUFFER, hz):.0f} s, and the FIFO {FIFO_WORDS / (2 * hz + hz / 32):.1f} s more")
        assert seconds(BUFFER, hz) > 20 * BUSY_MAX
        loss = 2 * seconds(WRITE, hz) + WATERMARK_S[hz]
        print(f"         power cut: up to {loss:.0f} s lost, half-written 4 kB and the next one filling")
    slow, both, fast = (x * DAY / 1e6 for x in (rate(SLOW), (1 - duty) * rate(SLOW) + duty * rate(FAST), rate(FAST)))
    print("Files")
    for name, mb in (("52 Hz only", slow), (f"52 Hz and {BURST_S} s of 208 Hz every {EVERY_S // 60} min", both), ("208 Hz all day", fast)):
        print(f"  {name}: {mb:.0f} MB a day, card full in {CARD / 1e6 / mb:.0f} days, worn out in {ENDURE / 1e6 / mb / 365:.0f} years at one byte written per byte kept")
    print(f"  the carrier's 16 MB flash would hold the last {16.7e6 / (both * 1e6 / 24):.1f} h if the card fails [an idea, firmware only]")
    print(f"  sending a day by LTE-M at 300 kbit/s: {both * 8e6 / 300e3 / 3600:.1f} h of transmitting [A]")
    print("Energy, mAh a day from the battery")
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "platform" / "cad"))
    from study import GNSS_1HZ, SMALL, USABLE                       # Falcon's: LTE reports and two INA228 boards; GNSS; usable charge
    writes = both * 1e6 / WRITE
    card = writes * (WRITE * 8 / SPI + BUSY_TYP) * CARD_WRITE_MA / 3600 * RAIL + CARD_SLEEP_MA * 24 * RAIL
    mcu = MCU_MA * MCU_ON * 24
    total = {}
    for k, ma in IMU_MA.items():
        imu = (ma + IMU_BOARD_MA) * 24 * RAIL
        total[k] = imu + card + mcu
        print(f"  IMU, gyro always on, {k}: {imu:.0f}; card {card:.0f}; processor {mcu:.0f}; together {total[k]:.0f}")
    print(f"  the rest of the collar, Falcon's figure: {SMALL:.0f}, plus {GNSS_1HZ} mA while GNSS runs")
    for name, h in (("GNSS for the clock only", SYNC_GNSS_H), ("GNSS 4 h a day at 1 Hz", 4), ("GNSS all day at 1 Hz", 24)):
        day = SMALL + total["typical"] + GNSS_1HZ * h
        print(f"  {name}: {day:.0f} a day, {USABLE / day:.0f} days without sun. Falcon without its motion log: {USABLE / (SMALL + GNSS_1HZ * h):.0f}")
    print("  not counted, because nobody has measured it: the Kit's own idle draw. Each 1 mA costs 24 a day")
    print("Time: motion against video, knocks heard in the video's own sound")
    for name, hz, frame, apart in (("knocks in a 208 Hz burst, sound track", FAST, .001, 20), ("knocks in the 52 Hz stream, by eye at 30 frames/s", SLOW, 1 / 30, 20)):
        parts = {"motion sample": .5 / hz, "filter delay, unless calibrated": 1 / (2 * math.pi * hz / 4), "video": frame / 2, "sound to picture in the phone [A]": .020 if frame < .01 else 0, "drift between knocks, 1 h apart [A 5 ppm left]": .018}
        print(f"  {name}: about +-{1e3 * math.sqrt(sum(v * v for v in parts.values())):.0f} ms  ({', '.join(f'{k} {v * 1e3:.0f}' for k, v in parts.items())})")
    print(f"  no knocks, clock only: GNSS time stamps through the modem +-100 ms [A] and a phone's clock +-100 ms [A]: about +-{math.hypot(100, 100):.0f} ms")
    print(f"  one knock only, then {CRYSTAL_PPM} ppm: {CRYSTAL_PPM * 3600 / 1e3:.0f} ms an hour, {CRYSTAL_PPM * DAY / 1e6:.1f} s a day")


if __name__ == "__main__":
    main()
