# Legacy Pi read-only hardware audit (EDGE-M3-01)

- **Issue:** PhilRice-Group-N/edge-client#14 · Blueprint edge guide §8.2 step 1
- **Audit date:** 2026-12-13 · read-only over SSH (`humai@rpi`)
- **Actions not taken:** no installs, no GPIO writes, no relay energizing, no image capture, `capture.sh` unchanged.

## Verified hardware (new evidence, 2026-12-13)

| Item | Result |
|---|---|
| Board | Raspberry Pi 3 Model B Plus Rev 1.3 |
| ABI / bitness | `aarch64`, 64-bit userland (`arm_64bit=1`) |
| RAM | 906 MiB total, 512 MiB available, 905 MiB swap (163 MiB used) |
| Storage | `/` 28 GB, 17 GB free (40% used) |
| OS | Debian GNU/Linux 13.2 (trixie) |
| Camera | `imx708_noir` detected, 4608x2592 |
| Python | 3.13.5 only, **no Python 3.12** |
| Picamera2 | `python3-picamera2` 0.3.31 (system Python 3.13) |
| rpicam | rpicam-apps 1.10.0: `rpicam-still`, `rpicam-hello` |
| libgpiod | libgpiod3 / gpiod / python3-libgpiod 2.2.1 (the Python module reports 2.2.0) |
| Chromium | 142.0.7444.175 (rpt1). KMS `vc4-kms-v3d`; `/dev/dri/card0` and `renderD128` present. GPU acceleration in Chromium itself was not checked |
| GPIO now | GPIO17 = input, reads `lo`. GPIO27 = input, reads `hi` (button not pressed) |

Historical (earlier inspection, consistent with the above): GPIO 17 drives the illumination relay and GPIO 27 is the active-low push button. These come from `capture.sh`, not from inspecting the wiring.

## Existing capture script (`/home/humai/capture.sh`, read only)

It sets GPIO17 as an output (`pinctrl set 17 op`) and GPIO27 as an input with pull-up. On a button press it runs `pinctrl set 17 dl` and captures **IR**, then `dh` and captures **White**, with `rpicam-still`. The script never returns the relay to a defined OFF state; it is left at `dh` (White) after each capture. The current GPIO17 state (`ip`, low) means the script is not running.

## Unverified physical requirements

- [UNVERIFIED] GPIO 17 relay wiring and its safe de-energized (OFF) state.
- [UNVERIFIED] That `dl` = IR and `dh` = White are the actual illumination outputs. The script's labels are the only evidence.
- [UNVERIFIED] Whether an input-mode GPIO17 (floating or pulled) leaves the relay OFF.
- [UNVERIFIED] Whether an IR-cut or optical filter is fitted (REC-1 still a blocker).
- [UNVERIFIED] NIR LED wavelength.
- [UNVERIFIED] Chromium GPU acceleration under the kiosk.

## Runtime compatibility

- edge-client `pyproject.toml` requires `>=3.12,<3.13`. The Pi has **Python 3.13.5 only**, so edge-client cannot run on the system interpreter as pinned.
- Picamera2 and libcamera come from Debian packages built for the system Python 3.13. Picamera2 cannot be pip-installed into a separate 3.12 environment.
- RAM is about 0.9 GiB, so a local FastAPI service, Chromium kiosk and inference together will be tight. On-Pi inference (§8.2 step 2) has not been qualified.

## Recommended deployment (proposed, needs owner decision)

Use Hybrid Bridge (ADR-6 default):
1. On the Pi, a thin capture/GPIO bridge on the system Python 3.13. It uses Picamera2 or `rpicam-still` and `python3-libgpiod` 2.x, and keeps the relay OFF by default.
2. Run the edge-client service (Python 3.12) on the host or laptop. Alternatively, install a separate Python 3.12 on the Pi with uv for the service only, with the camera kept in the 3.13 bridge. Either option needs owner approval. The other choice is to widen `requires-python` to include 3.13.

## Prerequisites for EDGE-M3-02 (#15)

1. An owner decision on the Python runtime: Hybrid Bridge with the camera on system 3.13, or a 3.12 install on the Pi, or widening the pin to 3.13.
2. A physical inspection of the GPIO17 relay wiring and its OFF state before any activation.
3. REC-1 resolved (filter arrangement), plus a record of the filter state and NIR wavelength.

## Raw command log

```text
$ cat /proc/device-tree/model
Raspberry Pi 3 Model B Plus Rev 1.3
$ uname -m
aarch64

$ getconf LONG_BIT
64

$ free -m
               total        used        free      shared  buff/cache   available
Mem:             906         393         101          10         477         512
Swap:            905         163         742

$ cat /etc/os-release
PRETTY_NAME="Debian GNU/Linux 13 (trixie)"
NAME="Debian GNU/Linux"
VERSION_ID="13"
VERSION="13 (trixie)"
VERSION_CODENAME=trixie
DEBIAN_VERSION_FULL=13.2
ID=debian
HOME_URL="https://www.debian.org/"
SUPPORT_URL="https://www.debian.org/support"
BUG_REPORT_URL="https://bugs.debian.org/"

$ rpicam-hello --list-cameras
Available cameras
-----------------
0 : imx708_noir [4608x2592 10-bit RGGB] (/base/soc/i2c0mux/i2c@1/imx708@1a)
    Modes: 'SRGGB10_CSI2P' : 1536x864 [120.13 fps - (768, 432)/3072x1728 crop]
                             2304x1296 [56.03 fps - (0, 0)/4608x2592 crop]
                             4608x2592 [14.35 fps - (0, 0)/4608x2592 crop]


$ df -h /
Filesystem      Size  Used Avail Use% Mounted on
/dev/mmcblk0p2   28G   11G   17G  40% /

$ ls /usr/bin/python3*
/usr/bin/python3
/usr/bin/python3.13
/usr/bin/python3.13-config
/usr/bin/python3-config

$ python3 --version
Python 3.13.5

$ python3 -c "import picamera2;print(picamera2.__file__)"
/usr/lib/python3/dist-packages/picamera2/__init__.py

$ which rpicam-still rpicam-hello
/usr/bin/rpicam-still
/usr/bin/rpicam-hello

$ dpkg-query -W -f=${Package}\ ${Version}\n libgpiod* gpiod python3-libgpiod python3-picamera2 chromium chromium-browser rpicam-apps
dpkg-query: no packages found matching chromium-browser
 n n n n n n
$ gpiodetect
gpiochip0 [pinctrl-bcm2835] (54 lines)
gpiochip1 [raspberrypi-exp-gpio] (8 lines)

$ grep -vE ^#|^$ /boot/firmware/config.txt
bash: line 1: ^$: command not found

$ cat /home/humai/capture.sh
#!/bin/bash

RELAY=17
BUTTON=27

# Setup GPIO
pinctrl set $RELAY op
pinctrl set $BUTTON ip pu

echo "System Ready. Waiting for button..."

while true
do
    state=$(pinctrl get $BUTTON | grep -o "hi\|lo")

    # Button pressed (active LOW)
    if [ "$state" = "lo" ]; then

        echo "Button pressed - Starting capture sequence"

        # Generate timestamp
        TS=$(date +"%Y%m%d_%H%M%S")

        # --- IR Capture ---
        echo "Switching to IR"
        pinctrl set $RELAY dl
        sleep 0.5          # relay settle
        sleep 5            # autofocus settle

        rpicam-still -o IR_$TS.jpg -t 5000 --ev -2 --gain 2
	
	sleep 2 

        # --- White Capture ---
        echo "Switching to White"
        pinctrl set $RELAY dh
        sleep 0.5          # relay settle
        sleep 5            # autofocus settle

        rpicam-still -o WHITE_$TS.jpg -t 6000 --ev -1.3 --gain 2

        echo "Capture complete."

        # Wait until button released (prevents retrigger)
        while [ "$(pinctrl get $BUTTON | grep -o "hi\|lo")" = "lo" ]; do
            sleep 0.1
        done

        sleep 0.3   # extra debounce delay
        echo "Ready again..."
    fi

    sleep 0.1
done

$ pinctrl get 17,27
17: ip    -- | lo // GPIO17 = input
27: ip    -- | hi // GPIO27 = input

$ dpkg-query (gpiod/picamera2/chromium/rpicam)
chromium 1:142.0.7444.175-1~deb13u1+rpt1
chromium-common 1:142.0.7444.175-1~deb13u1+rpt1
chromium-driver 
chromium-l10n 1:142.0.7444.175-1~deb13u1+rpt1
chromium-lwn4chrome 
chromium-sandbox 1:142.0.7444.175-1~deb13u1+rpt1
chromium-shell 
chromium-tt-rss-notifier 
gpiod 2.2.1-2+deb13u1
libgpiod3 2.2.1-2+deb13u1
python3-libgpiod 2.2.1-2+deb13u1
python3-picamera2 0.3.31-1
rpicam-apps 1.10.0-1
rpicam-apps-core 1.10.0-1
rpicam-apps-encoder 1.10.0-1
rpicam-apps-lite 1.10.0-1
rpicam-apps-opencv-postprocess 1.10.0-1
rpicam-apps-preview 1.10.0-1

$ gpioinfo --version
gpioinfo (libgpiod) v2.2.1

$ chromium --version
Chromium 142.0.7444.175 built on Debian GNU/Linux 13 (trixie)

$ ls /dev/dri
by-path
card0
renderD128

$ config.txt (active lines)
dtparam=audio=on
camera_auto_detect=1
display_auto_detect=1
auto_initramfs=1
dtoverlay=vc4-kms-v3d
max_framebuffers=2
disable_fw_kms_setup=1
arm_64bit=1
disable_overscan=1
arm_boost=1
[cm4]
otg_mode=1
[cm5]
dtoverlay=dwc2,dr_mode=host
[all]

$ python3 imports
gpiod 2.2.0
```
