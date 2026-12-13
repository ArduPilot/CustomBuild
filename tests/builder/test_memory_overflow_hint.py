"""Tests for the build log hint shown when firmware does not fit in memory."""
from builder.builder import memory_overflow_hint

LINKER_FLASH_OVERFLOW = """\
[1234/1240] Linking build/CubeOrangePlus/bin/arducopter
/usr/lib/gcc/arm-none-eabi/10.2.1/../../../arm-none-eabi/bin/ld: \
build/CubeOrangePlus/bin/arducopter section `.text' will not fit in region `flash'
/usr/lib/gcc/arm-none-eabi/10.2.1/../../../arm-none-eabi/bin/ld: \
region `flash' overflowed by 4232 bytes
collect2: error: ld returned 1 exit status
"""


def test_no_hint_for_successful_build():
    log = "[1240/1240] Linking build/CubeOrangePlus/bin/arducopter\nTotal Flash Used: 1923456\n"
    assert memory_overflow_hint(log) is None


def test_no_hint_for_unrelated_failure():
    log = "libraries/AP_Foo/AP_Foo.cpp:12:5: error: 'bar' was not declared in this scope\n"
    assert memory_overflow_hint(log) is None


def test_flash_overflow_reports_size_and_what_to_do():
    hint = memory_overflow_hint(LINKER_FLASH_OVERFLOW)
    assert hint is not None
    assert "4232 bytes too large" in hint
    assert "flash memory" in hint
    assert "Deselect some features" in hint


def test_hint_does_not_look_like_a_successful_build():
    # The progress updater treats "Total Flash Used" in the log as success.
    assert "Total Flash Used" not in memory_overflow_hint(LINKER_FLASH_OVERFLOW)


def test_largest_flash_overflow_wins():
    log = (
        "ld: region `flash' overflowed by 100 bytes\n"
        "ld: region `flash' overflowed by 2500 bytes\n"
    )
    assert "2500 bytes too large" in memory_overflow_hint(log)


def test_flash_preferred_over_ram_region():
    log = (
        "ld: region `ram0' overflowed by 9000 bytes\n"
        "ld: region `flash' overflowed by 300 bytes\n"
    )
    hint = memory_overflow_hint(log)
    assert "300 bytes too large" in hint
    assert "flash memory" in hint


def test_other_region_is_named():
    hint = memory_overflow_hint("ld: region `ram0' overflowed by 512 bytes\n")
    assert "'ram0' memory region" in hint
    assert "512 bytes too large" in hint


def test_straight_quotes_are_accepted():
    hint = memory_overflow_hint("ld: region 'flash' overflowed by 64 bytes\n")
    assert "64 bytes too large" in hint
