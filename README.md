# Nura for the Microsoft Surface RT, with fixes

GitHub Actions builds a flashable Nura image for the Surface RT
(`microsoft-surface-rt`) with fixes that aren't in the official images yet.
The official v26.12 images build libre-tegra `stable` at eab1ff1 with no
extra patches.

## What's in the image

| Change | Fixes | Upstream status |
|---|---|---|
| tps65910 shutdown patch | `poweroff`/`reboot` hang on a black screen | applied for 7.5 |
| kCFI type hashes for Tegra sleep code | CPU hotplug, cpuidle CC6 and suspend crash (kernel is clang + `CONFIG_CFI=y`) | libre-tegra PR #10 |
| PMC LP1 power-good timer, v2 | LP1 suspend never wakes | on linux-tegra, 18 Dec |
| DT `nvidia,suspend-mode = <1>` | LP1 suspend (~33 mA) instead of LP2 (~63 mA); U-Boot boots only | PR #10 |
| DT LDO3 + LDO1 always on | Type Cover dead after suspend or re-attach | PR #12 |
| DT panel from pll_d | panel ran at 61.8 Hz while reporting 60 Hz | PR #12 |
| `CONFIG_BT_MRVL(_SDIO)=m` | Bluetooth: device tree had it, driver wasn't built | not sent yet |
| `surface-rt-tweaks` package | Wi-Fi power save off (mwifiex drops out after screen blank) | not sent yet |

## Getting an image

Actions → **Build Surface RT image** → *Run workflow* (pick the UI; edge is
the default). It also runs on every push that changes the build. The kernel
build takes about an hour. The artifact holds `nura-surface-rt-<ui>-<date>.img.xz`,
its sha256 and the patches used.

Default login: user `user`, password `147147` (or what you entered).
Change it with `passwd` after the first login.

## Installing (from the Nura wiki)

1. Jailbreak: enable test signing and install Yahallo to disable Secure
   Boot ([OpenRT guide](https://windows-rt-devices.gitbook.io/windows/tools/tegra-jailbreak-usb)).
2. Write the image to a **USB drive** (the SD slot can't boot):
   `xz -dc nura-surface-rt-*.img.xz | sudo dd of=/dev/sdX bs=4M status=progress conv=fsync`
3. Power off, plug in the USB drive, hold **Volume Down**, press **Power**,
   release Volume Down when the Surface logo appears.
4. To move to the eMMC later, follow the wiki's "Installation on eMMC".

## After first boot, please check

- `poweroff` and `reboot` complete
- `for i in 1 2 3; do echo 0 > /sys/devices/system/cpu/cpu$i/online; done`, then back to 1
- `rtcwake -m mem -s 20` a few times; `cat /sys/power/suspend_stats/fail`
- `dmesg | grep -iE 'cfi|btmrvl|mwifiex'`
- `bluetoothctl show` lists a controller; pair something
- Wi-Fi survives screen blank and suspend
- Type Cover survives lid-close suspend and detach/re-attach

## Still not working (needs driver work)

- **Microphones**: WM8962 codec, the DT routes outputs only
- **Camera**: Tegra30 VI/CSI and sensor drivers
- **3D**: no Mesa driver for the Tegra 3 GPU beyond experimental grate work
- **LP0 deep suspend** (libre-tegra #11), **keyboard in U-Boot**

## Layout

- `scripts/fetch-patches.sh`: downloads the kernel patches into `patches/`
- `scripts/apply.sh PMAPORTS`: adds them to `linux-postmarketos-grate`,
  applies `config/*.fragment`, copies `packages/*` into pmaports
- `.github/workflows/build-image.yml`: pmbootstrap build and image export
