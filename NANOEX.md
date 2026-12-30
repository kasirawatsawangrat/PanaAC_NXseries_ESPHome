# Panasonic S-18PU3TA · Nanoe X

Based on hoangminh1109/PanaAC_v2_ESPHome at 09a4bd6bd543cdd174fa160b3730c88a78b244da.
The source folder and Git patch contain the same change. Choose one installation method.

## Upgrade from Nanoe X v1

Your device YAML stays the same. From the root of a fork with v1 installed, check and apply the
component-only patch in the extracted folder. Use the actual path to that folder.

    git apply --check ../PanaAC-NX-v2/upgrade-v1-v2.patch
    git apply ../PanaAC-NX-v2/upgrade-v1-v2.patch

Alternatively copy the updated panaac_v2.cpp and panaac_v2.h into esphome/components/panaac_v2.
Keep other edits in your fork. Recompile, install, then reload the HA integration if the presets are missing.

## Install in an unmodified upstream fork

Save your current work. From your fork's root, use the patch from the extracted ZIP, adjusting the path below.

    git switch -c s18pu3ta-nanoex
    git apply --check ../PanaAC-NX-v2/S18PU3TA.patch
    git apply ../PanaAC-NX-v2/S18PU3TA.patch
    git diff --stat

If the check fails, compare your files with the included component and merge the differences manually.
The patch also adds the example and the test. It does not edit your device YAML.

## Install locally

Copy esphome/components/panaac_v2 beside your device YAML under components/panaac_v2.
Use the local external_components block in esphome/s18pu3ta.yaml. Remove any duplicate source for panaac_v2.
If using your own Git source instead, commit and push to the selected branch first and make sure ESPHome
loads that branch and path. Refresh the component cache if the new keys are unknown.

## Configure either installation

Keep your working receiver, transmitter, pin, ir_control, API, sensor and MQTT settings. Add only these
lines inside your existing panaac_v2 block (same indentation as receiver_id).

    s18pu3ta: true
    nanoex:
      name: "Nanoe X"

Remove earlier experimental template switches and any hardcoded Nanoe X bit. The example YAML is a
fragment. Keep your own IDs and device board configuration. Run esphome config and esphome compile
on your own device YAML before flashing. This archive contains no firmware.

The opt-in profile sets Cool, Dry, Fan only and Off, disables HVAC Auto, Heat, Quiet, Powerful, ECO
and horizontal swing, and selects fan Auto + 1–5, vertical Auto + 1–5, 16–30 °C in 0.5 °C steps.
These settings override any conflicting individual options. The separate nanoex block creates a native
ESPHome switch. Keep it configured. Hide its dashboard tile if you prefer the thermostat alone.

## Startup behavior and card

Every observed Off → Cool, Dry or Fan only transition defaults Nanoe X to On. While running you can
turn it off. Changing the setpoint, fan, swing or active mode leaves the selection alone. If an automation
sends an explicit Off preset or nanoex=false in the same command, the explicit setting wins.
Changing just the switch while off sends no IR. The next startup defaults to On again. Reboot does
not transmit. The ESP tries to restore its last custom preset, falling back to On. The displayed
preference is independent of whether the AC has power.

For a physical remote start with Nanoe X disabled the ESP schedules one extra full IR command
400 ms later. This can cause a second beep. It requires the ESP to have seen Off, a complete
valid start frame and a working transmitter. A newer accepted frame or local transmission cancels
the pending correction. The physical remote display cannot be updated by the ESP. Subsequent
remote commands carry that remote's own preference. Missed IR and the actual AC state cannot
be detected reliably. This is not a feedback channel from the cassette.

In Home Assistant, open Developer Tools → States and locate the climate entity that lists
Nanoe X Off and Nanoe X On in preset_modes. In Edit dashboard → Add card → Manual,
paste home-assistant/thermostat.yaml and replace its example entity. To keep an existing thermostat
card, append only the climate-preset-modes item under features. This is a built-in dropdown.
For MQTT use a PanaAC v2 HA integration that reads preset_modes from traits. If your version
does not expose custom presets, use the native API climate with hide_legacy_comps: false.
Keep the separate switch for automations. No HACS card is required.

## Verify on the cassette

1. Start Cool at 25.5 °C with auto fan and auto vertical swing. Check that Nanoe X starts automatically.
2. At VERBOSE the second frame should be 02 20 E0 04 00 39 33 80 AF 00 00 0E E0 00 00 89 00 04 1C.
3. Try Dry and Fan only, then return to Cool. Fan only uses 0x36 from one capture. Confirm it fits your unit.
4. Change Nanoe X on the physical remote. Check the switch follows when a complete valid packet arrives.
   If the receiver drops the end of a frame, it cannot synchronize. IR timing and validation are unchanged.
5. Turn off from Cool with Nanoe X enabled. The preference should remain on. Change it while off and
   verify the AC stays off. Start again and verify Nanoe X returns to On. The OFF mode field follows the observed Cool-to-Off frame. OFF directly from
   Dry or Fan only has not been captured. The purpose of byte 5 bit 3 is unknown, but all complete captures set it.

Run python tests/check_nx.py with ESPHome installed and g++ supporting C++20 for the packet checks.
No live AC or broker is involved in those checks. The test extracts the component's packet encoding,
decoding and switch methods into a host harness. It omits timing, GPIO and transport.
