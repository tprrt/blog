.. SPDX-FileCopyrightText: 2026 Thomas Perrot <thomas.perrot@tupi.fr>
.. SPDX-License-Identifier: CC-BY-SA-4.0

=====================================
Embedded Linux Digest — Week 50, 2026
=====================================

:date: 2026-12-11 08:47
:category: Linux
:tags: embedded, linux, digest
:slug: embedded-linux-digest-week-50-2026
:authors: tperrot
:summary: Weekly roundup of Embedded Linux news.
:lang: en
:status: published

Hardware Platforms and Single-Board Computers
---------------------------------------------

A busy week for board-level announcements, with new SBCs, evaluation kits and display solutions aimed at industrial, medical and AI workloads. Ubuntu also continues its push into vendor silicon through a fresh Canonical collaboration.

* `Grinn, Canonical Bring Ubuntu to MediaTek Genio SBCs <https://www.embedded.com/grinn-canonical-bring-ubuntu-to-mediatek-genio-sbcs>`_ — embedded.com
* `$2,599 AMD Spartan UltraScale+ FPGA SCU200 Evaluation Kit targets post-quantum security, industrial automation, medical equipment, and more <https://www.cnx-software.com/2026/12/11/2599-amd-spartan-ultrascale-fpga-scu200-evaluation-kit-targets-post-quantum-security-industrial-automation-medical-equipment-and-more/>`_ — CNX Software – Embedded Systems News
* `The “21.5-inch HMI All-in-One Touch Display” is made for the Raspberry Pi SBCs and Compute Modules <https://www.cnx-software.com/2026/12/11/the-21-5-inch-hmi-all-in-one-touch-display-is-made-for-the-raspberry-pi-sbcs-and-compute-modules/>`_ — CNX Software – Embedded Systems News
* `Jetway F35-TWL3 – A 3.5-inch Intel N150 SBC for industrial control, factory automation, and digital signage <https://www.cnx-software.com/2026/12/10/jetway-f35-twl3-a-3-5-inch-intel-n150-sbc-for-industrial-control-factory-automation-and-digital-signage/>`_ — CNX Software – Embedded Systems News
* `Banana Pi BPI-M8 demonstrates AI acceleration under Armbian <https://linuxgizmos.com/banana-pi-bpi-m8-demonstrates-ai-acceleration-under-armbian/>`_ — LinuxGizmos.com
* `Altera Expands Defense-Grade FPGA Portfolio <https://www.embedded.com/altera-expands-defense-grade-fpga-portfolio/>`_ — Embedded

Kernel and Core Platform Development
------------------------------------

Upstream work this week spans the boot stack, security primitives and vendor kernels. PREEMPT_RT's mainline status gets a fresh look, the TPM subsystem preps for post-quantum cryptography, and driver overriding looks set to be disabled by default to cut down on noisy bug reports. Azure Linux, meanwhile, reached a 4.0 GA milestone and shipped a 3.0 update fixing 247 CVEs.

* `Embedded Linux: Boot Stack, Hardware and Build Systems <https://www.wevolver.com/article/embedded-linux-boot-stack-hardware-and-build-systems>`_ — wevolver.com
* `Linux 7.5 TPM Code Preps For Post-Quantum Cryptography <https://www.phoronix.com/news/Linux-7.5-TPM-Preps-PQC>`_ — Phoronix
* `Linux 7.5 Plans To Disable Driver Overriding By Default To Help Reduce Bug Report Noise <https://www.phoronix.com/news/Linux-Disable-Driver-Override>`_ — Phoronix
* `Azure Linux 4.0 Reaches GA, Azure Linux 3.0.20261207 Brings Fixes For 247 CVEs <https://www.phoronix.com/news/Azure-Linux-3.0.20261207>`_ — Phoronix

Simulation, Tooling and Platform Selection
------------------------------------------

Virtual hardware is moving into wireless SoC development, with Silicon Labs extending Antmicro's Renode framework so that developers and AI agents can test without physical boards. On the decision-making side, one contributor argues that platform choice should follow product requirements rather than the processor selection.

* `Silicon Labs, Antmicro Bring Virtual Hardware Testing to Wireless SoCs <https://www.embedded.com/silicon-labs-antmicro-bring-virtual-hardware-testing-to-wireless-socs/>`_ — Embedded
* `Embedded Linux or an RTOS? Questions to settle before choosing the processor | Pacton Technologies <https://www.pacton.tech/tech-news/post?slug=embedded-linux-or-rtos-platform-choice>`_ — pacton.tech

Security and Fielded Device Risk
--------------------------------

Security coverage this week focuses on what happens after devices ship. One analysis argues the industry is drawing the wrong lessons from embedded attacks, pointing to a lack of continuous visibility into product risk once hardware is in the field.

* `Embedded Devices Under Attack: Are We Learning the Wrong Security Lessons? <https://www.embedded.com/embedded-devices-under-attack-are-we-learning-the-wrong-security-lessons/>`_ — Embedded

Community, Events and Ecosystem Growth
--------------------------------------

The ecosystem side of the week brings the Embedded Linux Conference Asia to Tokyo and continued membership growth at the Zephyr Project, both signs of sustained demand for embedded open-source software.

* `Embedded Linux Conference Asia <https://events.linuxfoundation.org/embedded-linux-conference-asia>`_ — events.linuxfoundation.org
* `Zephyr Project Expands Membership As Demand For Embedded ... <https://www.pmtoday.co.uk/zephyr-project-expands-membership-as-demand-for-embedded-software-grows>`_ — pmtoday.co.uk
