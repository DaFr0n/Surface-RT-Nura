# Surface RT fixes for Nura pmaports (draft)

The shipped kernel (`linux-postmarketos-grate` 7.3.1-r1) builds libre-tegra
`stable` at eab1ff1 (3 Nov 2026) and carries no patches. Nothing below
has been built or booted yet: every item needs a test on the device.

## Still to add (from your machine)

- `patches/`: `git format-patch` output of the PR #10 and #12 branches,
  plus `b4 am` of PMC v2 (replaces the v1 commit from PR #10)
- `linux-postmarketos-grate/` and `device-nvidia-tegra-armv7/`: the
  current package dirs copied from pmaports (APKBUILD, config, files),
  so changes here can be diffed and sent back as a merge request

## Ready to apply

| Item | File | What it fixes |
|---|---|---|
| Bluetooth driver | `linux-postmarketos-grate/config-changes.txt` | `CONFIG_BT_MRVL(_SDIO)=m`. The DT already describes SDIO Bluetooth but the driver is off |
| CFI interim | same file | `CONFIG_CFI_PERMISSIVE=y` until patch 0002 is carried |
| Wi-Fi power save | `device-nvidia-tegra-armv7/90-mwifiex-no-powersave.conf` | Replaces the per-boot `nmcli`/`iw` workaround. Note: the device package is shared by all Tegra armv7 devices |

## Waiting for patch files

The `APKBUILD.diff` lists them. They need exact copies (the workspace
can't reach codeberg.org / lore.kernel.org yet):

| # | Patch | Source | Status upstream |
|---|---|---|---|
| 0001 | tps65910 shutdown hang | lore, f9060b7b867b | applied, regulator for-7.5 |
| 0002 | kCFI type hashes for Tegra sleep functions | libre-tegra PR #10, e5ff31c2a8 | not yet sent |
| 0003 | PMC LP1 power-good time, **v2** | lore, 18 Dec | on list, no review yet |
| 0004 | DT: `nvidia,suspend-mode = <1>` | PR #10, 23bbd5f43e | to be folded by maintainer |
| 0005-0007 | DT: LDO3 + LDO1 always on, panel from pll_d | PR #12, 43cd887880 | open; LDO3 questioned |

## Testing checklist (on device, U-Boot and UEFI boot paths)

- `poweroff` and `reboot` complete
- `echo 0 > /sys/devices/system/cpu/cpu1/online` and back, 10 rounds
- `rtcwake -m mem -s 20` x10, check `/sys/power/suspend_stats/fail`
- `dmesg | grep -i cfi`: should be empty once 0002 is in
- `hciconfig` / `bluetoothctl show` lists a controller; pair a device
- Wi-Fi survives screen blank + suspend with no `nmcli` step
- Type Cover survives lid-close suspend and detach/re-attach

## Not fixable by config or packaging

- **Microphones**: codec is WM8962 (`sound` node, line ~813). The DT routes
  outputs only. Needs the mic wiring (which WM8962 IN/DMIC pins, bias)
  from the Windows ACPI/driver data (curdbecker/surface-rt-re), then DT
  routing + mixer defaults, tested on hardware.
- **Camera**: Tegra30 VI/CSI capture and both sensor drivers. Driver work.
- **3D**: no upstream Mesa driver for the Tegra 3 GPU (only the
  experimental grate/opentegra work). Not a packaging problem.
- **LP0 deep suspend**: libre-tegra issue #11, kernel work.
- **U-Boot keyboard**: U-Boot driver work.
