
# CTRL MIXBUS

![CTRL MixBus Banner](https://tonyalonso.tech/wiki/plugins/gfx/ctrlMixbus/preview.png)

Plugin documentation

## User Manual

CTRL MixBus is a professional stereo mixing and processing effect that brings essential mixing tools together in one streamlined plugin. It combines input control, stereo manipulation, equalization, filtering, dynamics, and loudness maximization.

Each applicable processing stage has an independent ON/OFF bypass control, so you can enable or bypass individual stages without interrupting the rest of the signal chain.

Version 2.3.0 adds the new CTRL skin system and adds 3 more slopes to the Filters.

[Download for Gen 2](https://tonyalonso.tech/wiki/plugins/download/CTRL-MixBus-2.3.0-Gen2.zip)

[Download for Gen 1](https://tonyalonso.tech/wiki/plugins/download/CTRL-MixBus-2.3.0-Gen1.zip)

---

## MPC Installation

On the MPC, CTRL MixBus can be installed in three ways: via CTRL Manager, Open-MPC Plugin Manager, or manually by copying the plugin folder to your MPC.

**Note:** Your MPC must be running **MPC OS 3.10.1** or later with **External Plugin Support** turned on (Menu → Preferences → Enhancements). To install with CTRL Manager or Plugin Manager, it must be installed on your device first. CTRL Manager: follow the [CTRL Manager installation instructions](CTRL-Manager.html#installation). Plugin Manager: follow the [Plugin Manager installation instructions](https://open-mpc.github.io/install.html). Step-by-step setup instructions are also on the [Beta Info](Beta-Test-Tips.html) page.

### Option 1: Install with CTRL Manager

Your MPC must be connected to the internet to browse CTRL Manager's online catalog.

1. Save your currently open MPC project.
2. Open **CTRL Manager** on the MPC.
3. Tap the **PLUGINS** tab.
4. Tap **INSTALL** next to **CTRL MixBus**.
5. Tap **APPLY**.
6. Tap **OK, RESTART**.

Your device will restart to complete the installation.

### Option 2: Install with Plugin Manager

Your MPC must be connected to the internet to browse Plugin Manager's online catalog.

1. Save your currently open MPC project.
2. Open **Plugin Manager** on the MPC.
3. Tap the **magnifying glass** to search.
4. Type **CTRL** to display all available CTRL plugins.
5. Tap **Done** in the bottom right.
6. Tap **Install** next to **CTRL MixBus**.
7. Tap **Apply**.
8. Tap **Restart & Apply**.
9. Tap **Restart & Apply** once more.

Your device will restart to complete the installation.

### Option 3: Install Manually

1. Download the ZIP archive that matches your MPC:
   - [**Gen 2**](https://tonyalonso.tech/wiki/plugins/download/CTRL-MixBus-2.3.0-Gen2.zip): MPC Live III, MPC One G2, MPC Key G2, MPC XL, and Akai Force G2.
   - [**Gen 1**](https://tonyalonso.tech/wiki/plugins/download/CTRL-MixBus-2.3.0-Gen1.zip): MPC Live, Live II, One, X, Key 61, Key 37, and the Akai Force.
2. Extract the ZIP archive. It contains one folder named **CTRL - VST - CTRL MixBus**.
3. Connect your MPC to your computer with a USB cable.
4. Put your MPC into **Controller Mode**.
5. Open your file manager and locate the **MPC User** drive.
6. If it does not already exist, create a folder named **VST2 Plugins** in the root directory of the MPC User drive. The name must match exactly.
7. Copy the **CTRL - VST - CTRL MixBus** folder into **VST2 Plugins**. Copy the folder itself, not the files inside it.
8. Safely eject the MPC User drive from your computer.
9. On your MPC, tap **Standalone** to return to Standalone Mode.
10. Restart the MPC so the plugin is listed. A restart is needed the first time a plugin is installed, but not when updating.

To update later, use CTRL Manager's or Plugin Manager's update button. For a manual installation, delete the old **CTRL - VST - CTRL MixBus** folder from **VST2 Plugins** before copying in the new one.

### Find CTRL MixBus

Once the device has restarted, CTRL MixBus is available in the effects plugin list under **External Plugins → CTRL**.

---

## Windows Installation

On Windows, CTRL MixBus is a 64-bit VST3 plugin. Your DAW finds it by scanning the standard VST3 folder. The plugin needs to be copied to that location.

### Copy the Plugin to the VST3 Folder

1. Download and extract the CTRL MixBus ZIP archive.
2. Open the extracted **Windows** folder.
3. Copy the **CTRL MixBus.vst3** folder.
4. Open File Explorer and go to `C:\Program Files\Common Files\VST3`. If the **VST3** folder does not exist, create it.
5. Paste **CTRL MixBus.vst3** into the **VST3** folder. Windows may ask for administrator permission; click **Continue**.

**Note:** Copy the whole **CTRL MixBus.vst3** folder, not just the file inside it. The folder is the plugin.

### Register the Plugin in Your DAW

1. Open your DAW. Close and reopen it if it was already running.
2. If CTRL MixBus does not appear, run a plugin rescan from your DAW's plugin settings.
3. Add **CTRL MixBus** as a VST3 effect on a track or bus.

---

## Linux Installation

On Linux, CTRL MixBus is a 64-bit VST3 plugin. Your DAW finds it by scanning the standard VST3 folders. The plugin needs to be copied to one of them.

### Copy the Plugin to the VST3 Folder

1. Download and extract the CTRL MixBus ZIP archive.
2. Open the extracted **Linux** folder.
3. Copy the **CTRL MixBus.vst3** folder to one of these locations:
   - `~/.vst3` for your user only. This is a hidden folder in your home directory. Create it if it does not exist.
   - `/usr/lib/vst3` for all users on the system. This may require sudo access.

To install for your user from a terminal, run this from the extracted **Linux** folder:

```bash
mkdir -p ~/.vst3 && cp -r "CTRL MixBus.vst3" ~/.vst3/
```

**Note:** Copy the whole **CTRL MixBus.vst3** folder, not just the files inside it. The folder is the plugin.

### Register the Plugin in Your DAW

1. Open your DAW. Close and reopen it if it was already running.
2. If CTRL MixBus does not appear, run a plugin rescan from your DAW's plugin settings.
3. Add **CTRL MixBus** as a VST3 effect on a track or bus.

---

## Pages & Signal Chain

CTRL MixBus is organized into four pages:

- **INPUT:** Gain, phase, stereo width, balance, transient shaping, and gate.
- **FILTER:** Low-pass filter, high-pass filter, and the DJ EQ.
- **OUTPUT:** Compressor, maximizer, and output level.
- **UTILITY:** DSP load, signal readings, and plugin information.

Audio passes through the following stages in order:

1. **Input Gain**
2. **Phase Invert**
3. **Stereo Width**
4. **Bass Mono**
5. **Balance**
6. **Transient Shaper**
7. **Gate**
8. **Low-Pass Filter**
9. **High-Pass Filter**
10. **DJ EQ**
11. **Compressor**
12. **Maximizer**
13. **Output Level**

### Q-Links

The Q-Links follow the on-screen layout. An orange outline marked **Q** shows which controls the Q-Links are currently controlling.

### Meters

The **IN** and **OUT** meters stand side by side at the far left of the INPUT, FILTER, and UTILITY pages, so they stay visible while MPC's Q-Link overlay is active. The number under each meter shows its peak level. When a meter reaches 0.0 dB or above, a red border lights around it.

---

## Input & Stereo Controls

![INPUT Page](https://tonyalonso.tech/wiki/plugins/gfx/ctrlMixbus/input.png)

These controls are on the **INPUT** page.

### Gain + Phase

- **GAIN:** Sets the signal level entering the processing chain, from -∞ dB to +24 dB.
- **PHASE INVERT:** Inverts the polarity of both the left and right channels.

### Width + Bass Mono

- **WIDTH:** Adjusts the stereo width using Mid/Side processing, from full stereo (100%) down to mono.
- **WIDTH ON/OFF:** Turns stereo width processing on or off.
- **BASS FREQ:** Sets the crossover frequency. Low-frequency content below it is summed to mono, while stereo information above it is kept.
- **BASS MONO ON/OFF:** Turns Bass Mono processing on or off.

### Balance

- **BALANCE:** Shifts the signal toward the left or right channel. **C** (center) keeps both channels at equal levels.
- **BALANCE ON/OFF:** Turns balance processing on or off.

---

## Transient

### Transient

- **ATTACK:** Adjusts the attack time of the transient processor.
- **PUMP:** Ducks the audio immediately following the transient.
- **SUSTAIN:** Boosts or ducks the body and tail of the sound after the initial transient.
- **SPEED:** Controls the reaction time and envelope curve of the transient detection.
- **CLIP ON/OFF:** Cuts off any output peaks exceeding 0.0DB.
- **-3DB:** Lowers the output level by 3DB.
- **-6DB:** Lowers the output level by 6DB.
- **-9DB:** Lowers the output level by 9DB. This is enabled by engaging both the -3DB and -6DB buttons.
- **ON/OFF:** Turns transient processing on or off.

---

## Noise Gate

The **GATE** is on the **OUTPUT** page. This stereo-linked noise gate reduces unwanted low-level audio when the incoming signal falls below the selected threshold.

- **THRESHOLD:** Sets the signal level at which the gate operates. At its lowest setting it reads **OFF**, and the gate has no effect.
- **ATTACK:** Controls how quickly the gate opens when the signal exceeds the threshold.
- **HOLD:** Determines how long the gate remains open before beginning to close.
- **RELEASE:** Controls how quickly the gate closes after the hold period.

**Note:** Stereo-linked detection helps maintain a stable stereo image by keeping both channels responsive to the same detection signal.

---

## Filtering

![FILTER Page](https://tonyalonso.tech/wiki/plugins/gfx/ctrlMixbus/filter.png)

The **LOW-PASS** and **HIGH-PASS** filters are on the **FILTER** page, each in its own column. The low-pass filter reduces frequencies above its cutoff, and the high-pass filter reduces frequencies below its cutoff.

Each filter column provides, from top to bottom:

- **Curve display:** Shows the filter's response. It reads **BYPASSED** when the filter is off, or when its cutoff is at the end of its range (20 kHz for the low-pass, 20 Hz for the high-pass).
- **Slope buttons:** A 3 × 2 grid of buttons under the curve display that selects the filter slope.
- **CUTOFF:** Sets the filter's operating frequency.
- **RESONANCE:** Adjusts emphasis around the cutoff frequency.
- **LP ON/OFF** / **HP ON/OFF:** Turns each filter on or off.

### Available Filter Curves

| Filter Slope | Low-Pass | High-Pass |
|---|---|---|
| 12 dB/octave | ![Low-pass 12 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/lp_12.png) | ![High-pass 12 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/hp_12.png) |
| 24 dB/octave | ![Low-pass 24 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/lp_24.png) | ![High-pass 24 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/hp_24.png) |
| 36 dB/octave | ![Low-pass 36 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/lp_36.png) | ![High-pass 36 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/hp_36.png) |
| 48 dB/octave | ![Low-pass 48 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/lp_48.png) | ![High-pass 48 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/hp_48.png) |
| 96 dB/octave | ![Low-pass 96 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/lp_96.png) | ![High-pass 96 dB/octave curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/hp_96.png) |
| Brickwall | ![Low-pass Brickwall curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/lp_brick.png) | ![High-pass Brickwall curve](https://tonyalonso.tech/wiki/plugins/gfx/ctrlDuck/curves/hp_brick.png) |

---

## DJ EQ

The DJ EQ is on the **FILTER** page. Its **HIGH**, **MID**, and **LOW** knobs adjust each band, and **EQ ON/OFF** turns the EQ on or off. Use the **EQ** and **ISOLATOR** buttons to choose between two modes.

### ISOLATOR Mode

*DJ-style EQ*

Uses phase-aligned Linkwitz-Riley fourth-order (LR4) crossovers to divide the signal into three frequency bands. Each band can be cut to full silence or boosted by up to +6 dB.

| Band | Frequency Range |
|---|---|
| LOW | Below 250 Hz |
| MID | 250 Hz to 2,500 Hz |
| HIGH | Above 2,500 Hz |

Ideal for DJ-style mixing, frequency isolation, and dramatic tonal adjustments.

### EQ Mode

*Traditional EQ*

Uses a low shelf, mid bell, and high shelf for conventional three-band equalization. Each band can be reduced by up to -26 dB or boosted by up to +6 dB.

| Band | Filter Type | Frequency |
|---|---|---|
| LOW | Low Shelf | 250 Hz |
| MID | Bell, Q 0.5 | 1,000 Hz |
| HIGH | High Shelf | 2,500 Hz |

Use this mode for general-purpose equalization and tonal correction.

---

## Compressor

![OUTPUT Page](https://tonyalonso.tech/wiki/plugins/gfx/ctrlMixbus/output.png)

The **COMPRESSOR** is also on the **OUTPUT** page. It provides dynamic range control, helping manage loud peaks while maintaining overall level consistency.

- **THRESHOLD:** Determines when the Compressor begins processing the signal.
- **ATTACK:** Controls how quickly the Compressor responds to incoming peaks.
- **RELEASE:** Controls how quickly gain reduction recovers.
- **RATIO:** Determines the proportion of input-to-output volume reduction once a signal crosses the threshold.
- **CLIP ON/OFF:** Cuts off any output peaks exceeding -0.1DB and lowers output level by -1DB.
- **RMS:** References the average energy of an audio signal over time.
- **PEAK:** References the highest amplitude of an audio signal.
- **ON/OFF:** Enables or disables the Compressor.

---

## Maximizer

The **MAXIMIZER** is also on the **OUTPUT** page. It provides loudness maximization and output level control, helping increase perceived loudness while managing signal peaks.

- **THRESHOLD:** Determines when the Maximizer begins processing the signal.
- **ATTACK:** Controls how quickly the Maximizer responds to incoming peaks.
- **RELEASE:** Controls how quickly gain reduction recovers.
- **OUTPUT:** Adjusts the final output level.
- **ON/OFF:** Enables or disables the Maximizer.

Between the Compressor and MAXIMIZER columns, three meters show the Maximizer at work: **IN** (the level going into the Compressor), **COMP** (signal level reduced by the compressor), **MAX** (how hard the Maximizer is working), and **OUT** (the final output). The number under each meter shows its peak level.

---

## ON/OFF Buttons

Each applicable processing stage has its **ON/OFF** button. The button is lit while the stage is processing and dimmed while it is off.

Turning a stage off bypasses its processing while the signal continues through the rest of the chain. This makes it easy to compare processed and unprocessed signals, experiment with individual effects, and shape your sound without interrupting the entire signal path.

---

## Utility Page

![CTRL MixBus Utility Page](https://tonyalonso.tech/wiki/plugins/gfx/ctrlMixbus/utility.png)

Every CTRL plugin has a UTILITY page. It provides the details needed for debugging and reporting issues, and in synthesizer plugins it also holds settings that change the plugin's overall behavior.

On CTRL MixBus, the UTILITY page shows how the plugin is performing on your device, along with signal readings and plugin information. It is also the page to record when reporting issues.

- **IN / OUT meters:** The plugin's incoming and outgoing signal levels.

### DSP

- **DSP LOAD:** How much processing power CTRL MixBus is currently using.
- **DSP PEAK:** The highest DSP load reached since the last reset.
- **OVERLOADS:** A counter of how many times processing has overloaded.
- **BUILD:** The plugin's version number and the MPC generation (Gen 1 or Gen 2) the build is for.
- **RESET PEAK:** Clears the DSP PEAK reading.

### SIGNAL

- **INPUT PEAK:** The highest input level reached since the last reset.
- **OUTPUT PEAK:** The highest output level reached since the last reset.
- **CLIPS:** A counter of how many times the signal has clipped.
- **MAX REDUCTION:** The largest amount of gain reduction applied since the last reset.
- **RESET PEAKS:** Clears the SIGNAL section's peak readings.

### ABOUT

Shows the CTRL MixBus logo and plugin name, who it was created by (TonyAlonso.Tech), and the plugin's version number.

The **Skin** button allows you to change plugin theme. Once changed, you will need to save, then re-open your project for the new skin to take effect.
