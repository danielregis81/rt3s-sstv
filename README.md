# RT3S-SSTV

**English** | [Português (BR)](README.pt-BR.md)

A small Windows app that downloads the SSTV pictures stored inside a Retevis RT3S
running the SP7TEAM EMCOM firmware, and saves them as PNG files. No command line needed.

> **This is a convenience tool only.** It is a thin GUI around the scripts that already exist in the
> original project, [sptq/opengd77-rt3s-experiments](https://github.com/sptq/opengd77-rt3s-experiments)
> (SP7TQ, a fork of [OpenGD77](https://www.opengd77.com)). All the radio protocol and picture-decoding
> work is theirs. This repository is not affiliated with that project or with OpenGD77.
> The original tool is `MDUV380_firmware/tools/opengd77_sstv.py`.

## What it does

The firmware saves every SSTV picture of 30 lines or more to the radio's SPI flash and keeps the
**8 newest**. This app reads that area over the radio's USB serial port, converts the pictures to PNG
(scaled 3x) and shows them as thumbnails with UTC time, mode and frequency.

- Lists the serial ports, with an "Automatic" mode that picks the radio when only one port looks like it.
- Shows the destination folder before downloading (default `Pictures\RT3S-SSTV`) and lets you change it.
  The choice is remembered.
- Pictures with the same time and mode overwrite each other. The radio keeps only 8, so download regularly.
- Can save the raw store (`.bin`) or open a saved one without a radio.
- Read-only: the app never writes to the radio.

## Screenshots

![Main window](docs/screenshot-main.png)

![Downloaded pictures](docs/screenshot-pictures.png)

## Use

1. Turn the radio on in **normal mode** (not DFU), connect the USB cable, close the CPS and any browser tab using the radio.
2. Run `RT3S-SSTV.exe` (see Releases) or `python RT3S_SSTV.pyw`.
3. Click **Download pictures from the radio** (button text in the app is Portuguese: "Baixar imagens do radio").

Requires the SP7TQ firmware with the SSTV store. Stock OpenGD77 does not have it.

## Run from source / build

```powershell
pip install -r requirements.txt
python RT3S_SSTV.pyw
# single-file exe:
pip install pyinstaller
.\build.ps1
```

The unsigned `.exe` may trigger a Windows SmartScreen warning ("More info" > "Run anyway"), and some
antivirus tools flag PyInstaller executables as false positives. Build it yourself if you prefer.

## Files

| File | Origin |
|---|---|
| `RT3S_SSTV.pyw` | The GUI (this repo) |
| `opengd77_sstv.py`, `opengd77_screenshot.py`, `opengd77_custom_data.py` | Copied unmodified from [sptq/opengd77-rt3s-experiments](https://github.com/sptq/opengd77-rt3s-experiments/tree/main/MDUV380_firmware/tools) |

## License

Non-commercial use only. The files copied from the original project are under the OpenGD77 modified
BSD-3-Clause license, which forbids commercial use (clause 4), and that restriction applies to this
whole repository. See [LICENSE](LICENSE).

Use at your own risk. Not an official tool.
