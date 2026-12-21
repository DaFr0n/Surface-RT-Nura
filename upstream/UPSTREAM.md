# Sending the fixes upstream

The patches in this folder are ready to be sent to the Linux kernel. They
were written with an AI assistant, so they follow the kernel's rules for
that (`Documentation/process/coding-assistants.rst` and
`generated-content.rst`):

- **A human must submit them.** You add your own `Signed-off-by:`, which
  certifies the Developer's Certificate of Origin, and you take
  responsibility for the patches. The assistant must not add it, and must
  never send anything itself.
- **Be open about the AI's part.** Each changelog has a paragraph saying
  what the assistant did and how the fix was tested. Keep it.
- **Understand what you send.** Maintainers may ask you to explain the
  change, ask for more testing, review it with extra scrutiny or reject it.
  Read each patch and its changelog until you could explain it yourself.

## What's here and when to send it

| Folder | Patch | Send to | Ready? |
|---|---|---|---|
| `linux-asoc/` | ASoC: wm8962: Restore SYSCLK after runtime resume | sound / ASoC | **tested**: speakers and internal mic work on the Surface RT with 0105 (kernel r22 and later) |
| `linux-wireless/` | 0/2 cover letter, 1/2 wake IRQ trigger type, 2/2 legacy scan fallback | wireless | **tested**: suspend/resume with Wi-Fi loaded (1/2) and scanning with the BT_UART firmware (2/2) work on the Surface RT |

The changelogs say "I reviewed it and tested it on a Surface RT". The tests
are done (December 2026); the review part is yours: read each patch first. If a test fails, tell Claude and
don't send that patch.

**Don't send our 0103** (`wm8962_configure_bclk` SYSCLK toggle). The same
change was already posted by Sebastian Krzyszkowiak (Purism, Librem 5) in
January 2026 as "ASoC: wm8962: Don't disable SYSCLK if it's enabled via
DAPM", and wasn't applied: the reviewer asked what keeps SYSCLK on before
the bias level reaches ON. On the Surface RT the clock is lost in a
different place (runtime resume), which is what our patch fixes, and its
changelog answers that question (mic detection). So CC the people from
that thread.

All three fix ordinary functional bugs (no sound or mic, suspend aborted,
scans that return nothing). None crosses a user or permission boundary, so under
`Documentation/process/threat-model.rst` they're regular bugs, sent
publicly. That's your call to confirm as the submitter.

## One-time setup

1. **An email account that can send plain-text mail through SMTP.** Kernel
   lists reject HTML and attachments. Gmail works with an app password
   (Google Account → Security → App passwords).
2. **Tools** (on any Linux PC, or on the Surface):

       sudo apk add git git-email perl    # Alpine/Nura; on Debian/Ubuntu: apt install git git-email
       git config --global user.name  "Your Real Name"
       git config --global user.email "you@example.com"
       git config --global sendemail.smtpServer smtp.gmail.com
       git config --global sendemail.smtpServerPort 587
       git config --global sendemail.smtpEncryption tls
       git config --global sendemail.smtpUser you@example.com

3. **A kernel tree to apply them to.** A shallow clone is enough:

       git clone --depth 50 https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git
       cd linux

   Rebase onto the subsystem tree if a maintainer asks (sound: Mark Brown's
   `sound.git` `for-next`; wireless: `wireless.git` for fixes).

## Sending the ASoC patch

    git am --3way ../Surface-RT-Nura/upstream/linux-asoc/*.patch
    git commit --amend --reset-author --no-edit -s        # your name, your Signed-off-by
    git show --stat                                        # read it once more
    ./scripts/checkpatch.pl -g HEAD                        # must report 0 errors, 0 warnings
    ./scripts/get_maintainer.pl -f sound/soc/codecs/wm8962.c
    git send-email --annotate -1 \
        --to=broonie@kernel.org --to=lgirdwood@gmail.com \
        --cc=linux-sound@vger.kernel.org --cc=patches@opensource.cirrus.com \
        --cc=perex@perex.cz --cc=tiwai@suse.com --cc=linux-kernel@vger.kernel.org \
        --cc=ckeepax@opensource.cirrus.com --cc=sebastian.krzyszkowiak@puri.sm

Check the recipients against what `get_maintainer.pl` prints at that time;
maintainers change. `--annotate` opens the mail in an editor first, so you
can look at it before it goes out.

## Sending the wireless series

    git am --3way ../Surface-RT-Nura/upstream/linux-wireless/000[12]-*.patch
    git rebase -i HEAD~2 --exec 'git commit --amend --reset-author --no-edit -s'
    ./scripts/checkpatch.pl -g HEAD~2..HEAD
    git format-patch --cover-letter --subject-prefix="PATCH wireless" -o out HEAD~2

Copy the text of `upstream/linux-wireless/0000-cover-letter.patch` (subject
and blurb) into `out/0000-cover-letter.patch`, and put your name where it
says `YOUR NAME`. Then:

    git send-email --annotate \
        --to=briannorris@chromium.org --to=linux-wireless@vger.kernel.org \
        --cc=francesco@dolcini.it --cc=linux-kernel@vger.kernel.org out/*.patch

## After sending

- Replies come to your mail. Answer in plain text, inline (below the quoted
  lines), not on top. If you're unsure about a question, ask Claude, but
  answer in your own words. The rules expect you to understand the change.
- If a maintainer asks for changes, make them, then send a **v2**:
  `git format-patch -v2 ...` and add a short "Changes in v2:" note below the
  `---` line of each patch.
- When a patch is applied, the maintainer usually replies "Applied, thanks".
  Then the matching patch in `patches/local/` can be dropped here once Nura's
  kernel includes it.

## Other upstreams (no mailing list needed)

| Where | What | How |
|---|---|---|
| [alsa-ucm-conf](https://github.com/alsa-project/alsa-ucm-conf) | Surface RT audio profile (`packages/surface-rt-tweaks/Microsoft-Surface-RT*.conf`, `Tegra/wm8962/`, link `conf.d/tegra/Microsoft-SurfacewithWindowsRT-PV.conf`) | GitHub pull request, after speaker, headphones and both mics are tested |
| Nura ([gitlab.nura.eco](https://gitlab.nura.eco)) | XFCE menu button still points at `postmarketos-logo.svg`; Surface RT Bluetooth (BT_UART firmware from the Windows driver, H4 at 3 Mbaud on UART-C); Wi-Fi power saving off; the UCM profile | issues or merge requests; Nura has its own AI usage policy for contributors, so read that first |
| libre-tegra ([codeberg.org/libre-tegra/linux](https://codeberg.org/libre-tegra/linux)) | the kernel patches above, for their tree too; the mic routing in the device tree (0101), once the mic is confirmed | pull request or mail to the maintainer |

Not covered here: patch 0101 (mic routing in the device tree). It's a guess
from the Windows driver until the internal mic is shown to work.
