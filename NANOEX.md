# Panasonic S-18PU3TA · Nanoe X

Based on hoangminh1109/PanaAC_v2_ESPHome at 09a4bd6bd543cdd174fa160b3730c88a78b244da.
The source folder and Git patch contain the same change. Choose one installation method.

## Install in an existing fork

Save your current work. From your fork's root, use the patch from the extracted ZIP, adjusting the path below.

    git switch -c s18pu3ta-nanoex
    git apply --check ../S18PU3TA.patch
    git apply ../S18PU3TA.patch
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
ESPHome switch. Its value is the requested preference. It starts false after an ESP reboot, survives AC
power-off in RAM, and updates on accepted remote frames. No independent purifier mode is sent.
An off-state switch change takes effect on the next start. It does not confirm physical AC status.
The switch works with native API or standard ESPHome MQTT discovery. The custom HA card is unchanged.
If discovery is disabled, use the native API or custom MQTT topics described in DESIGN.md.

## Verify on the cassette

1. Start Cool at 25.5 °C with auto fan and auto vertical swing. Enable Nanoe X and check the indicator.
2. At VERBOSE the second frame should be 02 20 E0 04 00 39 33 80 AF 00 00 0E E0 00 00 89 00 04 1C.
3. Try Dry and Fan only, then return to Cool. Fan only uses 0x36 from one capture. Confirm it fits your unit.
4. Change Nanoe X on the physical remote. Check the switch follows when a complete valid packet arrives.
   If the receiver drops the end of a frame, it cannot synchronize. IR timing and validation are unchanged.
5. Turn off from Cool with Nanoe X enabled. The preference should remain on. Change it while off and
   verify the AC stays off. The OFF mode field follows the observed Cool-to-Off frame. OFF directly from
   Dry or Fan only has not been captured. The purpose of byte 5 bit 3 is unknown, but all complete captures set it.

Run python tests/check_nx.py with ESPHome installed and g++ supporting C++20 for the packet checks.
No live AC or broker is involved in those checks. The test extracts the component's packet encoding,
decoding and switch methods into a host harness. It omits timing, GPIO and transport.
