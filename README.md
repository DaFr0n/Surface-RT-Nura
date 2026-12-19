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
| DT: digital mic on WM8962 GPIO3/5, headset mic on IN3R (**experimental**) | microphones: nothing was routed for capture | ours, `patches/local/` |
| `surface-rt-tweaks`: Wi-Fi power save off | mwifiex drops out after screen blank | ours |
| `surface-rt-tweaks`: `surface-rt-mic` + udev rule | picks the internal mic at boot; `surface-rt-mic headset` for a headset | ours |
| `mesa-grate`: experimental 3D driver (**opt-in**, `grate-run`) | GPU acceleration for OpenGL ES 2 programs | grate Mesa 22.2 + 2 fixes of ours |
| `surface-rt-tweaks`: XFCE defaults | Windows key opens the app menu; Onboard pops up in text fields | ours |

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

Quickest: run `sudo surface-rt-diag` and send the file it writes. It only
reads (dmesg, suspend stats, audio mixer, Wi-Fi/Bluetooth state, I2C buses,
GPU/EGL info) and changes nothing. Then, by hand:

- `poweroff` and `reboot` complete
- `for i in 1 2 3; do echo 0 > /sys/devices/system/cpu/cpu$i/online; done`, then back to 1
- `rtcwake -m mem -s 20` a few times; `cat /sys/power/suspend_stats/fail`
- `dmesg | grep -iE 'cfi|btmrvl|mwifiex'`
- `bluetoothctl show` lists a controller; pair something
- Microphones: see below
- XFCE: Windows key opens the menu; tapping a text field shows Onboard
- Wi-Fi survives screen blank and suspend
- Type Cover survives lid-close suspend and detach/re-attach

## Microphones (experimental)

Windows' audio driver (`nvawave.inf`) registers the internal microphone as a
*digital* microphone on the WM8962. The exact pins are not in any readable
file, so the device tree uses the Wolfson reference wiring (DMICCLK on GPIO3,
DMICDAT on GPIO5; headset mic on IN3R). To test:

    surface-rt-mic status
    arecord -D plughw:0 -f S16_LE -r 48000 -c 2 -d 5 /tmp/mic.wav && aplay /tmp/mic.wav
    surface-rt-mic headset    # with a headset plugged in, then record again

If the internal mic is silent, `dmesg | grep -i wm8962` and the output of
`surface-rt-mic status` tell us which pin guess to change.

## GPU acceleration (experimental, opt-in)

The image includes `mesa-grate`: Mesa 22.2 with the grate driver for the
Tegra 3 GPU, installed in `/usr/lib/mesa-grate` beside the normal Mesa, so
the desktop keeps working if the driver misbehaves. The packaged kernel
already has what it needs (grate host1x, `CONFIG_DRM_TEGRA_STAGING`).

    grate-run es2gears_x11          # in the desktop
    grate-run kmscube               # from a text console (Ctrl+Alt+F2)
    GRATE_DEBUG=1 grate-run eglinfo # see which driver loaded

Expect OpenGL ES 2 only, missing features and possible GPU hangs; desktop
OpenGL programs fall back to software. Our fixes: building with Python 3.12+
and not reusing buffers the GPU may still use (the mainline kernel lacks the
`GEM_CPU_PREP` call grate relied on).

## Still not working

- **Cameras**: the Windows camera driver ships ISP tuning for OV9726 (1 MP,
  720p, I2C address 0x10, matching the "cams at 0x10" note in the DT),
  among other sensors. Linux has no OV9726 driver, and the kernel's Tegra
  video driver has Tegra30 CSI but only Tegra20/Tegra210 VI. Needs a new
  sensor driver plus Tegra30 VI support, written and tested on the device.
- **LP0 deep suspend** (libre-tegra #11), **keyboard in U-Boot**: kernel and
  U-Boot work.

## Research helpers

`inspect-windows-drivers` and `inspect-kernel` (Actions → Run workflow)
print the relevant parts of the Windows RT driver package and of the
packaged kernel to the job log. Nothing from them is stored in this repo.

## Layout

- `scripts/fetch-patches.sh`: downloads the kernel patches into `patches/`
- `patches/local/`: our own kernel patches, applied after the downloaded ones
- `scripts/apply.sh PMAPORTS`: adds them to `linux-postmarketos-grate`,
  applies `config/*.fragment`, copies `packages/*` into pmaports
- `.github/workflows/build-image.yml`: pmbootstrap build and image export
