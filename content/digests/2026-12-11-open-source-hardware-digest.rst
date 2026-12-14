.. SPDX-FileCopyrightText: 2026 Thomas Perrot <thomas.perrot@tupi.fr>
.. SPDX-License-Identifier: CC-BY-SA-4.0

===========================================
Open-Source Hardware Digest — Week 50, 2026
===========================================

:date: 2026-12-11 09:44
:category: Hardware
:tags: open-source, hardware, oshw, digest
:slug: open-source-hardware-digest-week-50-2026
:authors: tperrot
:summary: Weekly roundup of Open-Source Hardware news.
:lang: en
:status: published

Open-Source Silicon and Virtual Hardware
----------------------------------------

The push toward open, inspectable silicon continues on two fronts this week: virtual hardware platforms that let software teams (and their AI agents) test code before a chip exists, and coalition-building around open-source security silicon.

- Silicon Labs and Antmicro are collaborating on virtual hardware so developers can validate code, network behaviour, and AI agent workflows without waiting for physical devices, according to Manish Kothari's remarks in the announcement: `Silicon Labs and Antmicro Enable Virtual Hardware to Accelerate Software Development, Network Testing, and AI Agent Workflows <https://www.prnewswire.com/news-releases/silicon-labs-and-antmicro-enable-virtual-hardware-to-accelerate-software-development-network-testing-and-ai-agent-workflows-302962712.html>`_ — prnewswire.com
- The OpenTitan ecosystem keeps expanding, with Graz University of Technology joining the coalition to advance open-source silicon security: `Newsroom - lowRISC <https://lowrisc.org/news>`_ — lowrisc.org

Open-Source Tooling, Firmware, and Design Software
--------------------------------------------------

A strong week for tools you can read, fork, and reflash — from electromagnetic simulation for PCB designers to debug probe firmware written because a vendor said no.

- FieldForge, from 0xSufi, is an open-source, GPU-first electromagnetic simulation tool for KiCad aimed at signal integrity work up to 50 GHz: `An open-source, GPU-first EM simulation for KiCad <https://blog.adafruit.com/2026/12/09/an-pen-source-gpu-first-em-simulation-for-kicad/>`_ — Adafruit Industries – Makers, hackers, artists, designers and engineers!
- cnlohr's new GitHub readme collects embedded programming notes, code snippets, and single-file C header libraries that drop features into a project: `CNLohr’s embedded tricks repository <https://blog.adafruit.com/2026/12/09/cnlohrs-embedded-tricks-repository/>`_ — Adafruit Industries – Makers, hackers, artists, designers and engineers!
- After ST declined, STM32World released Hybridlink, open-source debug probe firmware that acts as an ST-Link/V2-1 or a CMSIS-DAP probe, switchable over USB: `ST said no – so a team wrote open source ST-Link compatible firmware <https://blog.adafruit.com/2026/12/09/st-said-no-so-a-team-wrote-open-source-st-link-compatible-firmware/>`_ — Adafruit Industries – Makers, hackers, artists, designers and engineers!
- Noise Engineering has opened up more of its ecosystem, publishing open-source support for Gamut Repetitor, Univer Inter, Legio, and Versio to encourage custom firmware development: `Noise Engineering : Open-source for Gamut Repetitor, Univer Inter, Legio, and Versio <https://noiseengineering.us/blogs/loquelic-literitas-the-blog/open-source-gamut-repetitor-univer-inter-versio-legio>`_ — noiseengineering.us

Boards, SBCs, and Evaluation Kits
---------------------------------

New hardware this week spans the range from a pricey post-quantum-ready FPGA kit to industrial 3.5-inch boards and Raspberry Pi display accessories — plus a local LLM running on an Arduino.

- AMD's Spartan UltraScale+ FPGA SCU200 evaluation kit arrives at $2,599 with advanced I/O, high-speed transceivers, and integrated LPDDR4X/5/5X memory controllers, targeting post-quantum security, industrial automation, and medical equipment: `$2,599 AMD Spartan UltraScale+ FPGA SCU200 Evaluation Kit targets post-quantum security, industrial automation, medical equipment, and more <https://www.cnx-software.com/2026/12/11/2599-amd-spartan-ultrascale-fpga-scu200-evaluation-kit-targets-post-quantum-security-industrial-automation-medical-equipment-and-more/>`_ — CNX Software – Embedded Systems News
- The Jetway F35-TWL3 is a 3.5-inch SBC built on a quad-core Intel N150 Twin Lake SoC with up to 32GB of DDR5, aimed at industrial control, factory automation, and digital signage: `Jetway F35-TWL3 – A 3.5-inch Intel N150 SBC for industrial control, factory automation, and digital signage <https://www.cnx-software.com/2026/12/10/jetway-f35-twl3-a-3-5-inch-intel-n150-sbc-for-industrial-control-factory-automation-and-digital-signage/>`_ — CNX Software – Embedded Systems News
- Waveshare's RPI-HMI-21.5H-ACCE packs a 1920×1080 panel into a 21.5-inch all-in-one touch display for Raspberry Pi SBCs and Compute Modules via an adapter board: `The “21.5-inch HMI All-in-One Touch Display” is made for the Raspberry Pi SBCs and Compute Modules <https://www.cnx-software.com/2026/12/11/the-21-5-inch-hmi-all-in-one-touch-display-is-made-for-the-raspberry-pi-sbcs-and-compute-modules/>`_ — CNX Software – Embedded Systems News
- A hands-on project walks through running a local LLM on the Arduino UNO Q using Arduino App Lab, turning the board from a sensor reader into something that can explain and interpret what it sees: `Running a local LLM on the Arduino® UNO™ Q board: a hands-on project using Arduino® App Lab <https://blog.arduino.cc/2026/12/09/running-a-local-llm-on-the-arduino-uno-q-board-a-hands-on-project-using-arduino-app-lab/>`_ — Arduino Blog

Maker Culture and Community Projects
------------------------------------

From Shenzhen's maker scene to a hackable yellow touchscreen finding new life as a signal generator, the community side of open hardware is as lively as the tooling.

- Maker Faire Shenzhen 2026 showcased the region's role as a place where ideas become prototypes and prototypes become products: `The Maker Renaissance At Maker Faire Shenzhen 2026 <https://makezine.com/article/maker-news/the-maker-renaissance-at-maker-faire-shenzhen-2026/>`_ — Make: DIY Projects and Ideas for Makers
- The Cheap Yellow Display — the ubiquitous Chinese smart-home controller board — gets repurposed into a frequency generator: `The Cheap Yellow Display Becomes A Frequency Generator <https://hackaday.com/2026/12/10/the-cheap-yellow-display-becomes-a-frequency-generator/>`_ — Hackaday
- This week's crowdfunding roundup covers multi-material and metal printers plus boards that squeeze more out of an old iPod or a CYD: `Cool Crowdfunding: Multi-Materials, Metal, Music <https://makezine.com/article/maker-news/cool-crowdfunding-multi-materials-metal-music/>`_ — Make: DIY Projects and Ideas for Makers

Open-Source Infrastructure for the Homelab
------------------------------------------

One project worth flagging for anyone building out a home lab: open-source, rack-mountable chassis and rack designs built from commodity parts.

- Mountlet offers customizable server chassis, accessories, and racks that accommodate everything from Mini PCs and Raspberry Pis to full-size ATX motherboards: `Open-Source Server Racks & Chassis for Homelabs | Mountlet <https://invirtuate.com/projects/mountlet>`_ — invirtuate.com
