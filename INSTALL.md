# Installing Nura on a Microsoft Surface RT

From a stock Surface RT to Nura running from a USB drive, and optionally
from the internal storage (eMMC).

**Read first**
- Disabling Secure Boot (the jailbreak) is done at your own risk.
- Installing to the eMMC **erases Windows RT**. Running from USB does not.
- This image is a test build: see the README for what works and what is
  experimental.

## 0. What you need

- Surface RT, charged or on its charger.
- One USB drive for the jailbreak tool (any size, FAT32).
- One USB drive of **8 GB or more** for Nura (everything on it is erased).
  The Surface RT cannot boot from its SD card slot.
- A PC with [balenaEtcher](https://etcher.balena.io) (or `dd`).
- Optional: a USB hub and USB keyboard. The Touch/Type Cover does not work
  in the jailbreak menu, but works in Nura.

## 1. (Optional) Back up Windows

If you may want Windows RT back, make a recovery image first. The OpenRT
guide links Bare Metal Recovery images and how to restore them:
<https://windows-rt-devices.gitbook.io/windows/miscellaneous/bare-metal-recovery>.
The built-in recovery partition is not enough after a jailbreak.

## 2. Disable Secure Boot (jailbreak)

Follow the OpenRT **Tegra Jailbreak USB** guide, which has the download,
screenshots and troubleshooting:
<https://windows-rt-devices.gitbook.io/windows/tools/tegra-jailbreak-usb>

In short:

1. Format the first USB drive as **FAT32** and extract the Tegra Jailbreak
   USB archive onto it (download link in the guide).
2. In Windows RT 8.1, insert the drive and run `Jailbreak_USB_Menu.cmd`
   **as administrator**. (No Windows? Run it on another Windows PC to set
   the defaults, then move the drive to the Surface.)
3. Choose **Install Golden Keys**, then **B** (boot from USB next time) and
   **R** (reboot). On the screen that appears, select *Accept and Install*
   with the volume buttons and confirm with the **Windows** button.
4. Run the menu again, choose **Install Yahallo**, then **B** and **R**.
   When asked, hold **Power** to switch the tablet off.
5. Back in Windows, `msinfo32.exe` should show *Secure Boot State: Off*.

Notes:
- Antivirus may flag `Yahallo.efi`; the guide explains this.
- Windows updates after October 2016 block Golden Keys ("Jailbreak Killing"
  updates). The guide's fixes are removing those updates, restoring a Bare
  Metal Recovery image, or clearing the eMMC (which deletes Windows).
- The "UMCI Audit / Test Mode" step in the guide is only for running
  unsigned apps in Windows; Linux does not need it.

## 3. Download the image

1. Open the [Releases page](https://github.com/DaFr0n/Surface-RT-Nura/releases)
   and find the newest **Surface RT images** release. (The **Surface RT
   packages** releases are updates for a tablet that already runs Nura, not
   images.) Download the `.img.xz` for the interface you want, and its
   `.sha256`.

   No image release yet, or want a newer build? Sign in to GitHub, open
   **Actions → Build Surface RT image**, click the newest run with a green
   check, and download the **nura-surface-rt-xfce4** artifact. Unzip it to
   get the same two files and the kernel patches that were used.
2. Optional check that the download is intact:
   - Windows: `certutil -hashfile nura-surface-rt-xfce4-<date>.img.xz SHA256`
   - macOS / Linux: `shasum -a 256 nura-surface-rt-xfce4-<date>.img.xz`

   The result must match the `.sha256` file.

Want another interface (mate, i3wm, sxmo-de-dwm, console) or the
v26.12 release instead of edge, and it isn't on the Releases page? Build it
yourself: **fork this repo** (GitHub only shows *Run workflow* to people who
can write to a repo), open **Actions** in your fork, enable workflows, then
choose **Build Surface RT image → Run workflow**. Don't enter a private
password there, as anyone can read the build logs of a public fork. Change
it with `passwd` after the first boot.

Setting up a Home Assistant wall panel? Its image comes from its own repo:
[Surfact-RT-HomeAssistant](https://github.com/DaFr0n/Surfact-RT-HomeAssistant#fresh-install-the-panel-image).

## 4. Write the image to the second USB drive

**balenaEtcher:** *Flash from file* → choose the `.img.xz` (no need to
decompress) → *Select target* → your **USB drive** (check name and size)
→ *Flash!* It writes and verifies. If Windows afterwards offers to format the
drive, click **Cancel**.

**Linux/macOS terminal:** find the drive with `lsblk` (or `diskutil list`),
then

    xz -dc nura-surface-rt-xfce4-<date>.img.xz | sudo dd of=/dev/sdX bs=4M status=progress conv=fsync

with `/dev/sdX` the whole USB drive, not a partition.

## 5. Boot Nura from USB

1. Shut the Surface down completely. Plug in the Nura USB drive (the
   full-size port; a hub is fine).
2. Hold **Volume Down**, press **Power** for a second, keep holding Volume
   Down until the Surface logo appears, then release.
3. The first boot takes longer: the root partition is grown to fill the
   drive.
4. Log in as **user**, password **147147** (or what you chose when running
   the workflow), and change it right away:

       passwd

5. Connect to Wi-Fi from the network icon (power saving is already off).

If it boots to Windows instead, Secure Boot is still on (step 2) or the
drive was not detected: try another port or drive.

## 6. First checks

Run the report and send the file it writes:

    sudo surface-rt-diag

and try:

    arecord -D plughw:0 -f S16_LE -r 48000 -c 2 -d 5 /tmp/mic.wav && aplay /tmp/mic.wav
    bluetoothctl show
    grate-run es2gears_x11      # experimental GPU driver, in the desktop (if mesa-demos is installed)
    sudo poweroff               # should switch the tablet fully off

The README lists the full checklist and what each feature needs.

## 7. (Optional) Install to the internal storage

This **erases Windows RT and everything on the eMMC** for good (unless you
made a recovery image in step 1). Do it only once Nura works well from USB.
If it fails to boot, the USB drive still works and you can retry.

While booted from the USB drive, run:

    sudo surface-rt-install-emmc

It finds the internal storage (never the USB drive or an SD card), shows
what it will erase and asks you to type `ERASE`. It then copies the running
system across, with the same partition layout and IDs as the image, so your
password, Wi-Fi networks and files come along. It takes a few minutes.

When it says *Done*:

    sudo poweroff

**Unplug the USB drive** (both now carry the same IDs, so leaving it in can
boot the wrong one), then press **Power** normally, without Volume Down.

Prefer to flash the image file instead? With the `.img.xz` on a stick
mounted at `/mnt/stick`:

    xz -dc /mnt/stick/nura-surface-rt-*.img.xz | sudo dd of=/dev/mmcblk0 bs=4M status=progress conv=fsync

## 8. Updating

Packages from Nura update normally (`sudo apk upgrade`). An upgrade of
`linux-postmarketos-grate` from Nura's repository replaces the patched
kernel from this image with the unpatched one, until the fixes land in Nura.
To keep them, reflash a newer image built here instead of upgrading that
package.

## 9. Troubleshooting

| Problem | What to do |
|---|---|
| Boots straight to Windows | Secure Boot still on: redo step 2 and check `msinfo32`. Hold Volume Down until the logo appears. |
| Black screen after the logo | Wait two minutes (first boot). Then try another USB port or drive, and reflash with verification. |
| "Status 0xc0000428" when installing Yahallo | Jailbreak Killing updates: see step 2 notes. |
| Type Cover not working | Detach and re-attach it; if it stays dead, note it in the `surface-rt-diag` report. |
| Wi-Fi drops after hours | Known issue; `sudo ip link set mlan0 down; sudo ip link set mlan0 up` or reboot, and send a `surface-rt-diag` report taken right after. |
| Tablet does not switch off with `poweroff` | Hold Power for 10 seconds and report it: this image should fix it. |

Sources: [OpenRT Tegra Jailbreak USB guide](https://windows-rt-devices.gitbook.io/windows/tools/tegra-jailbreak-usb),
[Nura wiki: Microsoft Surface RT](https://wiki.nura.eco/wiki/Microsoft_Surface_RT_(microsoft-surface-rt)).
