==================================
My Open-Source Contributions, 2026
==================================

:date: 2027-01-02 11:00
:tags: linux, u-boot, yocto, openembedded, risc-v, snagboot, elixir, retroarch, recalbox, open-source, article
:category: Free Software
:slug: open-source-contributions-2026
:authors: tperrot
:summary: 83 commits landed upstream in 2026: a Linux driver series that took
    ten versions, a U-Boot crash fix, BitBake's npm fetchers, the SiFive
    RISC-V layers, Snagboot, Elixir and HDMI hotplug in RetroArch.
:lang: en
:status: published

In 2026, 83 of my commits landed in the repositories below. I counted commits
merged between 1 January and 31 December, whatever the year they were written.

.. list-table::
   :header-rows: 1
   :widths: 60 20

   * - Project
     - Commits
   * - Linux
     - 5
   * - U-Boot
     - 3
   * - openembedded-core
     - 7
   * - BitBake
     - 6
   * - meta-selinux
     - 3
   * - meta-virtualization
     - 2
   * - meta-openembedded
     - 1
   * - meta-sifive
     - 15
   * - freedom-u-sdk
     - 15
   * - Snagboot
     - 12
   * - Elixir
     - 9
   * - Recalbox (release branch)
     - 3
   * - RetroArch (as co-author)
     - 2

Three more are in U-Boot's ``next`` branch. The `contributions page`_ has the
totals for all years.

Linux: ten versions for one microcontroller
===========================================

The AAEON SRG-IMX8P board has a microcontroller on I2C that provides GPIOs and
a watchdog. The series adds its `MFD driver`_, a `GPIO driver`_, a `watchdog
driver`_ and the device tree bindings. I wrote the drivers with Jérémie
Dautheribes.

The first version went out on 12 December 2025 as eight patches, the tenth on
20 November 2026 as five. Lee Jones applied it a week later. It reached Linus
Torvalds' tree after v7.4 was tagged, so it will ship in the next
release.

Two details of the hardware shaped the code:

- The microcontroller wants a STOP between a command and its response, so a read
  is two I2C transfers. Both run under the bus lock, or another device's
  transfer could land in between.
- Its watchdog expires after 25 seconds, and that cannot be changed. The kernel
  pings it in the background to offer a default timeout of 240 seconds.

U-Boot: a backlight that reset the board
========================================

On a 32-bit STM32 timer, the PWM driver computed its divisor as the largest
counter value plus one, in 32 bits. The sum wrapped to zero, and setting up a
backlight on such a timer reset the board. `The fix`_ does the division in 64
bits.

Two smaller fixes landed in October. The ``mvneta`` network driver never gave
back the descriptor of an `oversized frame`_, which blocked its receive queue.
``mtest`` now refuses a range whose start and end are equal.

`BeagleV-Ahead support`_ is in ``next``, with its documentation and the
single-rank memory setup the board needs.

Yocto and OpenEmbedded
======================

**npm in BitBake.** The ``npm`` and ``npmsw`` fetchers had been disabled because
``npm`` took its checksums from the registry. Whoever controls the registry
controls both the archive and its checksum, so the check proved nothing. `They
are enabled again`_, and the ``npm`` checksums now come from the recipe. The
tests that were skipped run again.

**Crates in BitBake.** The version check no longer offers a crate version that
its author has `yanked`_.

**LTO and build paths.** With link-time optimization, some objects kept the path
of the build directory, and the ``buildpaths`` check failed. I disabled LTO for
the four recipes where I met it: ``sqlite3`` in openembedded-core, and
``libsepol``, ``libselinux`` and ``libsemanage`` in meta-selinux.

**Packages.** ``rasdaemon`` can be installed `without Python`_, since the one tool
that needs it has its own package. meta-virtualization has a recipe for
`fuse-overlayfs-snapshotter`_, which lets containerd run where the kernel's
overlayfs is not available. OpenSBI went to 1.8, 1.8.1, then 1.9.

RISC-V: the SiFive layers
=========================

Bootlin maintains meta-sifive and Freedom-U-SDK with SiFive. I prepared two
releases in 2026: 2026.01, on Yocto Whinlatter and Linux 6.18, and 2026.07 LTS,
on Wrynose. I wrote `a post on the Bootlin blog`_ about what changed since 2022.

Tools: Snagboot and Elixir
==========================

Snagboot recovers and flashes boards over USB. It can now start a `T-Head
TH1520`_ from its ROM code, which I tested on a BeagleV-Ahead. This is in Snagboot
3.1.0. Most of the other commits are fixes, among them one that limits
``snagflash`` to a `list of known fastboot commands`_: before, the name given by
the user could call any public method of the object.

Elixir is the source browser behind elixir.bootlin.com. My nine commits there are
small. They fix, among other things, a crash when autocompletion finds nothing, a
query handle left open and test paths broken by an earlier move.

Retro gaming: HDMI on a handheld
================================

On an Anbernic RG353M, a game could not use a television plugged in after boot.
RetroArch could not drive a display that nothing had set up yet, and did not
follow one that was unplugged. The project committed both changes, `the first`_
and `the second`_, with me as co-author. `Another article`_ explains how I found
the two problems.

In Recalbox, three commits for the power button of the same family of consoles
are on the 10.1.2 release branch.

.. _contributions page: {filename}/pages/contributions.rst
.. _MFD driver: https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=001731afc45c
.. _GPIO driver: https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=10237675f88d
.. _watchdog driver: https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/commit/?id=7f99cacfe279
.. _The fix: https://github.com/u-boot/u-boot/commit/50eeecaf6229
.. _oversized frame: https://github.com/u-boot/u-boot/commit/e8aa87c578b9
.. _BeagleV-Ahead support: https://github.com/u-boot/u-boot/commit/bab6676d0e1a
.. _They are enabled again: https://git.openembedded.org/bitbake/commit/?id=9e45e00a2009
.. _yanked: https://git.openembedded.org/bitbake/commit/?id=0d757e8dfff7
.. _without Python: https://git.openembedded.org/meta-openembedded/commit/?id=ad75f0da3e81
.. _fuse-overlayfs-snapshotter: https://git.yoctoproject.org/meta-virtualization/commit/?id=9b278b2a7e19
.. _a post on the Bootlin blog: https://bootlin.com/blog/updated-yocto-support-for-sifive-risc-v-platforms-2/
.. _T-Head TH1520: https://github.com/bootlin/snagboot/commit/7e0eb1d19ce8
.. _list of known fastboot commands: https://github.com/bootlin/snagboot/commit/a824d01214c4
.. _the first: https://github.com/libretro/RetroArch/commit/4c80d2aab0b1
.. _the second: https://github.com/libretro/RetroArch/commit/69d1b857a2a2
.. _Another article: {filename}/articles/2026-10-22_hdmi-hotplug-recalbox-rg353m-retroarch.rst
