# Nura for the Microsoft Surface RT, with fixes

## ⬇ [Download the image (XFCE desktop)](https://github.com/DaFr0n/Surface-RT-Nura/releases/latest/download/nura-surface-rt-xfce4.img.xz)

**New here?** Download it, then follow [INSTALL.md](INSTALL.md).
([Checksum](https://github.com/DaFr0n/Surface-RT-Nura/releases/latest/download/nura-surface-rt-xfce4.img.xz.sha256) ·
[latest release](https://github.com/DaFr0n/Surface-RT-Nura/releases/latest))

**Already running it?** Update with `sudo surface-rt-update`.

**Want a Home Assistant wall panel?** Its image is in
[Surfact-RT-HomeAssistant](https://github.com/DaFr0n/Surfact-RT-HomeAssistant).

---

GitHub Actions builds a flashable Nura image for the Surface RT
(`microsoft-surface-rt`) with fixes that aren't in the official images yet.
The official v26.12 images build libre-tegra `stable` at eab1ff1 with no
extra patches.

## What's in the image

| Change | Fixes | Source / upstream status |
|---|---|---|
| tps65910 shutdown patch | `poweroff`/`reboot` hang on a black screen | Jerome Berclaz, [lore](https://lore.kernel.org/r/20261122-tps65910-shutdown-ext-control-v1-1-e86b284e8c6c@proton.me); [applied for 7.5](https://git.kernel.org/broonie/regulator/c/f9060b7b867b) |
| kCFI type hashes for Tegra sleep code | CPU hotplug, cpuidle CC6 and suspend crash (kernel is clang + `CONFIG_CFI=y`) | Jerome Berclaz, [libre-tegra PR #10](https://codeberg.org/libre-tegra/linux/pulls/10) ([commit](https://codeberg.org/libre-tegra/linux/commit/e5ff31c2a828e30ce682d265c113158e0878449f)) |
| PMC LP1 power-good timer, v2 | LP1 suspend never wakes | Jerome Berclaz, [lore, v2 18 Dec](https://lore.kernel.org/r/20261217-tegra-pmc-lp1-cpu-good-time-v2-1-c654a2177d71@proton.me) |
| DT `nvidia,suspend-mode = <1>` | LP1 suspend (~33 mA) instead of LP2 (~63 mA); U-Boot boots only | Jerome Berclaz, [PR #10](https://codeberg.org/libre-tegra/linux/pulls/10) ([commit](https://codeberg.org/libre-tegra/linux/commit/23bbd5f43e5661cde8f953b858e0c537389dd4df)) |
| DT LDO3 + LDO1 always on | Type Cover dead after suspend or re-attach | Jerome Berclaz, [PR #12](https://codeberg.org/libre-tegra/linux/pulls/12) |
| DT panel from pll_d | panel ran at 61.8 Hz while reporting 60 Hz | Jerome Berclaz, [PR #12](https://codeberg.org/libre-tegra/linux/pulls/12) |
| `surface-rt-tweaks`: `surface-rt-bt-firmware` + `surface-rt-bluetooth.service` | Bluetooth: extracts the BT_UART Wi-Fi firmware from Microsoft's driver on your device, then attaches the UART controller at boot | this repo; firmware © Marvell, not redistributed |
| `0105-ASoC-wm8962-restore-SYSCLK-after-runtime-resume.patch` | Sound: after the codec's first runtime suspend/resume its clock stayed off (resume cleared SYSCLK_ENA in the register cache), so nothing played or recorded and "DC servo timed out". Tested on a device: speakers and the internal mic work, no DC servo timeouts | this repo; not sent upstream yet |
| `0103-ASoC-wm8962-don-t-switch-off-a-SYSCLK-that-DAPM-enabled.patch` | Sound: closes a second path that can clear SYSCLK (hw_params before bias ON). Found by reading the code; not shown to trigger on this device | this repo |
| `surface-rt-tweaks`: ALSA UCM profile | speaker/headphones with jack switching, internal and headset mic in PulseAudio/PipeWire (there was no profile, so the desktop had no input device) | this repo |
| `0104-wifi-mwifiex-use-the-wake-IRQ-trigger-type-from-the-device-tree.patch` | Suspend: mwifiex forced its wake IRQ to level-low; on the Surface RT the line is active-high (DT and ACPI agree), so it fired when armed and aborted every suspend. Tested on a device: suspend and resume work with Wi-Fi loaded | this repo; not sent upstream yet |
| `surface-rt-tweaks`: `surface-rt-resume-display` | after resume the backlight stayed powered down and X left the panel off; this systemd-sleep hook switches both back on; tested on a device | this repo |
| `0102-wifi-mwifiex-fall-back-to-legacy-scan-without-SCAN_EXT.patch` | Wi-Fi keeps working with that older firmware | this repo, tested on a device; not sent upstream yet |
| DT: digital mic on WM8962 GPIO3/5, headset mic on IN3R | microphones: nothing was routed for capture. Internal mic confirmed on a device (with 0105) | this repo, `patches/local/` (see [Sources](#sources-and-credits)) |
| `surface-rt-tweaks`: Wi-Fi power save off | mwifiex drops out after screen blank | this repo; workaround from the [Nura wiki](https://wiki.nura.eco/wiki/Microsoft_Surface_RT_(microsoft-surface-rt)) |
| `surface-rt-tweaks`: `surface-rt-mic` | manual mic switching (`internal`, `headset`, `status`); the UCM profile does this automatically | this repo |
| `mesa-grate`: grate 3D driver (**demo**, `grate-run`) | Tegra 3 GPU for untextured OpenGL ES 2 drawing only; no textures, so not usable for apps (see GPU below) | [grate-driver/mesa](https://github.com/grate-driver/mesa/tree/22.2.4) + 2 fixes in this repo |
| `surface-rt-tweaks`: XFCE defaults | Windows key opens the app menu; Onboard pops up in text fields; first login: no compositing, one workspace | this repo |
| kernel config: debug checks off, MGLRU on | faster: Nura's config has `DEBUG_MUTEXES`, `DEBUG_VM`, `DEBUG_SG` on; MGLRU reclaims memory better on 2 GB. `DEBUG_INFO` off makes the kernel build faster (no runtime cost either way) | this repo, `config/` |
| `surface-rt-tweaks`: zram + journal settings | `vm.page-cluster=0`, `vm.swappiness=100` for swap in compressed RAM; journal capped at 50 MB | this repo |
| `dts/surface-rt-boost.dtsi` + `surface-rt-boost` | **optional** CPU boost to 1.5 / 1.6 GHz (default 1.4 GHz), off until you turn it on; see CPU boost below | this repo |
| `surface-rt-tweaks`: `surface-rt-update` | `sudo surface-rt-update` installs the newest packages: kernel and tweaks from this repo, and the Home Assistant panel (if installed) from Surfact-RT-HomeAssistant; optional packages such as mesa-grate only if already installed | this repo |
| `surface-rt-tweaks`: `surface-rt-install-emmc` | one command to move Nura from USB to the internal storage | this repo |

## Getting an image

The ready-made image is linked at the top of this page. To build another
interface or a newer version, fork this repo (GitHub only shows *Run workflow*
to people who can write to a repo), then in your fork: Actions →
**Build Surface RT image** → *Run workflow* (pick the UI; edge is the
default). It also runs on every push that changes the build. The kernel
build takes about an hour. The artifact holds `nura-surface-rt-<ui>-<date>.img.xz`,
its sha256 and the patches used.

Default login: user `user`, password `147147` (or what you entered).
Change it with `passwd` after the first login.

## Updating an installed Surface

Every successful standard build publishes the image and its packages together
as the latest GitHub release.
On the Surface:

    wget -qO /tmp/surface-rt-update https://raw.githubusercontent.com/DaFr0n/Surface-RT-Nura/main/tools/surface-rt-update
    sudo sh /tmp/surface-rt-update          # --check only compares versions
    sudo reboot

It downloads the kernel (with all patches), `mesa-grate` and
`surface-rt-tweaks`, verifies each against the release's SHA256SUMS and
installs them. Nura's own packages update as usual with `sudo apk upgrade`.

## Installing

**Full step-by-step guide: [INSTALL.md](INSTALL.md)** (jailbreak, flashing,
first boot, moving to the eMMC, troubleshooting). In short:

1. Disable Secure Boot with Golden Keys + Yahallo
   ([OpenRT guide](https://windows-rt-devices.gitbook.io/windows/tools/tegra-jailbreak-usb)).
2. Write the image to a **USB drive** (the SD slot can't boot) with
   balenaEtcher or `dd`.
3. Power off, plug in the USB drive, hold **Volume Down**, press **Power**,
   release Volume Down when the Surface logo appears.
4. Optional, erases Windows: `sudo surface-rt-install-emmc` copies the
   running system to the internal storage.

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

## Sound and microphones (work)

Tested on a device: speakers, internal digital microphone (peaks near full
scale with a phone playing next to it), no "DC servo timed out". Three
pieces were needed:

- **0105**: the WM8962 lost its clock (SYSCLK) after its first runtime
  suspend/resume, so nothing played or recorded.
- **0101**: routes the digital mic (DMICCLK on GPIO3, DMICDAT on GPIO5,
  as Windows' `nvawave.inf` and the Wolfson reference wiring suggest) and
  the headset mic on IN3R.
- **UCM profile** in `surface-rt-tweaks`: gives PulseAudio/PipeWire a
  speaker, headphones (switched by the jack), the internal mic and the
  headset mic. Without it the desktop showed no input device.

To check:

    speaker-test -D pulse -c 2 -t wav -l 1
    parecord --channels=2 --file-format=wav /tmp/mic.wav   # Ctrl+C, then: paplay /tmp/mic.wav

## Bluetooth (works, one setup step)

Tested on a device: Marvell controller, Bluetooth 4.0, scanning works.

    sudo surface-rt-bt-firmware install     # then power off and on again

How it works, and why the step is needed:

- The ACPI tables put Bluetooth on **UART-C** (`\_SB.UAR3`, HID `NVDAF000`)
  with GPIO PD1 and a wake interrupt on PU6, not on SDIO (the card only has
  SDIO function 1). The Windows driver is Marvell's `mbtu97w8arm`
  ("UART_H4") and loads no firmware of its own.
- The Bluetooth core is started by the **Wi-Fi firmware**. Linux's
  `mrvl/sd8797_uapsta.bin` is the `BT_SDIO` build (14.68.29.p59), so
  Bluetooth stays silent. The Windows Wi-Fi driver `mwls97w8arm.sys` embeds
  the `BT_UART` build (14.62.17.p215) at offset 722992, 434264 bytes
  (sha256 `97cc4df3…`). Marvell's licence doesn't allow redistributing it,
  so `surface-rt-bt-firmware` downloads Microsoft's package from the
  Internet Archive and extracts it on your device into
  `/lib/firmware/updates/mrvl/` (`remove` undoes it).
- That older firmware lacks the extended scan command, so patch 0102 makes
  mwifiex fall back to the classic scan; Wi-Fi works with either firmware.
- The controller answers plain **H4 at 3,000,000 baud with RTS/CTS** (the
  115200 in ACPI is not used); PD1 doesn't matter.
  `surface-rt-bluetooth.service` runs `btattach` at boot when the firmware
  is installed and unblocks rfkill the first time.

## CPU boost (optional, off by default)

The Surface RT's Tegra 3 is a T30 (SKU 129, CPU speedo ID 2, CPU process
3). Linux stops that bin at 1.4 GHz / 1.100 V. Process-3 silicon in the
faster Tegra 3 bins runs 1.6 GHz at 1.237 V, and the CPU regulator allows
up to 1.250 V, so `dts/surface-rt-boost.dtsi` adds two **turbo** steps for
this chip only: 1.5 GHz at 1.200 V and 1.6 GHz at 1.237 V. Turbo steps are
not used until boost is switched on, and a reboot switches it off again.

    surface-rt-boost            # speeds, temperatures, throttling
    sudo surface-rt-boost on 1500   # 1.5 GHz, kept after reboot (plain "on" = 1.6 GHz until reboot)
    # or click the speed label on the right of the panel (no terminal or password)
    sudo surface-rt-boost off
    surface-rt-boost watch      # live view while you test

Safety net seen on the device: the hardware halves the CPU clock at 85 C
(tsensor "hot" trip) and the tablet shuts down at 90 C. Software throttling
on this board only slows the memory, so nothing reins in the CPU below
85 C. This is overclocking: every chip differs, more speed means more heat
and less battery, and instability shows as crashes or freezes under load.
If that happens, `sudo surface-rt-boost off` or a reboot goes back to
1.4 GHz. Gain: up to about 14 % in CPU-bound work.

## GPU (3D): demo only, not usable for apps

The image includes `mesa-grate`: Mesa 22.2 with the grate driver for the
Tegra 3 GPU, installed in `/usr/lib/mesa-grate` beside the normal Mesa and
used only by programs started with `grate-run`. The desktop renders in
software (plus 2D acceleration from `xf86-video-opentegra`), which is the
right default.

Tested on a device: the driver loads, renders correctly on screen and is
fast for **untextured** drawing (es2gears ~45 FPS; glmark2 `build` 171 FPS
full screen against 16 FPS in software). But the grate Mesa driver is a
proof of concept on every branch (2020-2022): the fragment-shader compiler
only handles `MOV` ("output this colour"), there is no texture support
(`set_sampler_views` is a stub, no sampler views, `// TODO: TEX`), and
fences/flush are stubs. Anything that uses textures or per-pixel maths
(browsers, video, games, glmark2 `texture`) crashes or can't run.
Making it usable means writing the Tegra 3 fragment compiler and texture
support. The hardware registers are already documented in `tgr_3d.xml.h`.

    DISPLAY=:0 grate-run es2gears_x11   # demo that works
    GRATE_DEBUG=1 grate-run eglinfo      # see which driver loaded

Our fixes to it: building with Python 3.12+, and not reusing buffers the
GPU may still use (the mainline kernel lacks the `GEM_CPU_PREP` call grate
relied on). That second fix costs speed.

## Still not working

- **3D acceleration for apps**: see GPU above.
- **Cameras**: the Windows camera driver ships ISP tuning for OV9726 (1 MP,
  720p, I2C address 0x10, matching the "cams at 0x10" note in the DT),
  among other sensors. Linux has no OV9726 driver, and the kernel's Tegra
  video driver has Tegra30 CSI but only Tegra20/Tegra210 VI. Needs a new
  sensor driver plus Tegra30 VI support, written and tested on the device.
- **LP0 deep suspend** (libre-tegra #11), **keyboard in U-Boot**: kernel and
  U-Boot work.

## Sending fixes upstream

`upstream/` has the kernel patches prepared for the mailing lists (WM8962
clock fix; mwifiex wake IRQ and scan fixes) and
[UPSTREAM.md](upstream/UPSTREAM.md), a step-by-step guide: what to test
first, the kernel's rules for AI-assisted patches, recipients, and how to
send them with `git send-email`.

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

## Sources and credits

This repo only collects and packages work by others, plus small fixes of
its own. Everything downloaded during a build comes from the places below;
each keeps its own licence (Linux kernel patches: GPL-2.0, Mesa: MIT and
others, Nura/pmaports: see that project).

**Licence of this repo:** the scripts, workflows, package files and docs
are MIT ([LICENSE](LICENSE)). Patches keep the licence of the project they
change: `patches/local/*` modify the Linux kernel and are GPL-2.0, and
`packages/mesa-grate/*.patch` modify Mesa and are under its licences (MIT
and others). Nothing third-party
is relicensed.

**Base system**
- [Nura](https://nura.eco) (formerly postmarketOS):
  [pmaports](https://gitlab.nura.eco/nura/pmaports) (device package
  `device-microsoft-surface-rt`, kernel package `linux-postmarketos-grate`)
  and [pmbootstrap](https://gitlab.nura.eco/nura/pmbootstrap), which builds
  the image.
- Kernel: [libre-tegra/linux](https://codeberg.org/libre-tegra/linux)
  (`stable` at `eab1ff1`), maintained by Svyatoslav Ryhel; the Surface RT
  device tree is by Jonas Schwöbel.
- Device status and the Wi-Fi power-save workaround:
  [Nura wiki, Microsoft Surface RT](https://wiki.nura.eco/wiki/Microsoft_Surface_RT_(microsoft-surface-rt)).

**Kernel patches** (downloaded by `scripts/fetch-patches.sh`)
- 0001-0005: Jerome Berclaz, from
  [libre-tegra PR #10](https://codeberg.org/libre-tegra/linux/pulls/10),
  [PR #12](https://codeberg.org/libre-tegra/linux/pulls/12) and the
  linux-tegra / regulator mailing lists (links in the table above).
- 0101 (microphones, this repo): uses the WM8962 `gpio-cfg` binding from
  Linux ([wlf,wm8962.yaml](https://github.com/torvalds/linux/blob/master/Documentation/devicetree/bindings/sound/wlf%2Cwm8962.yaml))
  with the pin functions of the Wolfson reference design given there. That
  the internal mic is digital comes from the Windows RT audio driver
  description (see Research data). The pin choice is not confirmed.

**GPU driver**
- [grate-driver](https://github.com/grate-driver) project (Dmitry Osipenko
  and contributors): [mesa](https://github.com/grate-driver/mesa/tree/22.2.4)
  branch `22.2.4` at `4621b88`, built unchanged except for
  `packages/mesa-grate/0001-*` (build with Python 3.12+) and `0002-*` (no BO
  reuse without `GEM_CPU_PREP`), both from this repo.
- The packaged kernel's grate host1x and Tegra DRM staging interface come
  from libre-tegra (above).

**Installation**
- Jailbreak and Secure Boot bypass:
  [OpenRT GitBook](https://windows-rt-devices.gitbook.io/windows/tools/tegra-jailbreak-usb)
  and the [Open Surface RT project](https://openrt.gitbook.io/open-surfacert).

**Research data** (read by the `inspect-*` workflows; nothing is stored here)
- ACPI tables (WM8962 at I2C 0x1a, GPIOs PW2/PW3/PS3, camera and Wi-Fi
  resources): [curdbecker/surface-rt-re](https://github.com/curdbecker/surface-rt-re).
- Windows RT driver package (audio driver description, camera ISP tuning
  names): [Internet Archive, windows-rt-drivers](https://archive.org/details/windows-rt-drivers),
  `Extracted/Microsoft_Surface_RT_Drivers.zip`.
- Linux WM8962 codec driver and Tegra ASoC machine driver (control and
  widget names): [torvalds/linux](https://github.com/torvalds/linux) and
  libre-tegra.

## AI assistance

This project is by [DaFr0n](https://github.com/DaFr0n). Claude, an AI assistant
made by Anthropic, was used to help write its code and documentation.
