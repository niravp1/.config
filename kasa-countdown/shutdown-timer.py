#!/usr/bin/env python3
"""Start a desktop shutdown countdown. Use --preview to hear the ding."""
import argparse
import fcntl
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
import wave


MINUTES = 5
SECONDS = 5  # 0 to 60
DING_VOLUME = 80  # Percent of the current ding level. Lower for a quieter ding.
DING_COUNT = 2  # Number of dings before shutdown.
DING_LEAD_IN_SECONDS = 4  # Start the audio stream before the first ding.
DING_GAP_SECONDS = 0.55  # Pause between dings.
MONITOR_WAKE_SECONDS = 8  # Wake this many seconds before the dings.
KASA_HOST = "192.168.1.16"  # Local IP address of the KP303. Leave blank to disable.
KASA_OUTLETS = (2, 3)  # Two physical plug numbers.
KASA_LOGIN = Path.home() / ".config/kasa-countdown/login.json"
KASA_PYTHON = Path(__file__).resolve().parents[1] / "work/kasa-venv/bin/python"


def run_kasa(login, outlets=(), *, power="off"):
    helper = Path(__file__).with_name("kasa-outlets.py")
    subprocess.run(
        [str(KASA_PYTHON), str(helper), KASA_HOST, power, *map(str, outlets)],
        env=os.environ | login,
        check=True,
        timeout=20,
    )


def authorize_kasa():
    from getpass import getpass

    login = {
        "KASA_USERNAME": input("Kasa account email: ").strip(),
        "KASA_PASSWORD": getpass("Kasa account password: "),
    }
    if not all(login.values()):
        raise ValueError("Both the Kasa email and password are required.")
    run_kasa(login)
    KASA_LOGIN.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=KASA_LOGIN.parent, delete=False) as file:
        json.dump(login, file)
    Path(file.name).replace(KASA_LOGIN)
    print("Kasa authorization saved. Outlet power was not changed.")


def switch_off_outlets():
    try:
        login = json.loads(KASA_LOGIN.read_text())
    except (OSError, ValueError):
        notify("Kasa authorization needed")
        return
    try:
        run_kasa(login, KASA_OUTLETS)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Kasa outlets: {error}", file=sys.stderr)
        notify("Could not confirm Kasa outlets are off")


def pactl(*args):
    return subprocess.check_output(["pactl", *args], text=True, timeout=5).strip()


def play_ding(sink_name, speaker_port):
    sinks = json.loads(pactl("--format=json", "list", "sinks"))
    candidates = []
    for sink in sinks:
        if sink_name and sink["name"] != sink_name:
            continue
        if sink_name and not speaker_port:
            candidates.append((sink, None))
            continue
        for port in sink.get("ports", []):
            if port["name"] == speaker_port or (
                not speaker_port and "speaker" in port["name"].lower()
            ):
                candidates.append((sink, port["name"]))

    if len(candidates) != 1:
        raise RuntimeError("Could not identify one speaker output. Set --speaker-sink "
                           "and, if needed, --speaker-port using pactl list sinks.")
    sink, port = candidates[0]
    name = sink["name"]
    previous_port = sink.get("active_port")
    if port and not previous_port:
        raise RuntimeError("Could not determine the speaker sink's current port.")
    switch_port = port is not None and port != previous_port

    with tempfile.TemporaryDirectory() as directory:
        ding = Path(directory) / "ding.wav"
        rate = 24000
        duration = 0.45
        gap = DING_GAP_SECONDS
        with wave.open(str(ding), "wb") as wav:
            wav.setparams((2, 2, rate, 0, "NONE", "not compressed"))
            lead_in = bytearray()
            for frame in range(int(rate * DING_LEAD_IN_SECONDS)):
                t = frame / rate
                fade = min(t / 0.05, (DING_LEAD_IN_SECONDS - t) / 0.05, 1)
                sample = int(200 * fade * math.sin(2 * math.pi * 660 * t))
                lead_in.extend(struct.pack("<hh", sample, sample))
            samples = bytearray()
            for frame in range(int(rate * duration)):
                t = frame / rate
                envelope = min(t / 0.02, 1) * (1 - t / duration) ** 2
                tone = math.sin(2 * math.pi * 660 * t)
                tone += 0.2 * math.sin(2 * math.pi * 990 * t)
                sample = int(19440 * envelope * tone * (DING_VOLUME / 100))
                sample = max(-32768, min(32767, sample))
                samples.extend(struct.pack("<hh", sample, sample))
            silence = bytes(int(rate * gap) * 4)
            wav.writeframes(lead_in + (samples + silence) * (DING_COUNT - 1) + samples)

        try:
            if switch_port:
                pactl("set-sink-port", name, port)
            subprocess.run(
                ["paplay", "--device", name, str(ding)],
                check=True,
                timeout=10 + DING_LEAD_IN_SECONDS + DING_COUNT * (duration + gap),
            )
        finally:
            if switch_port:
                pactl("set-sink-port", name, previous_port)


def notify(message):
    try:
        subprocess.run(["notify-send", message], check=True, timeout=5)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Notification failed: {error}", file=sys.stderr)


def poweroff():
    if subprocess.run(["systemctl", "poweroff"]).returncode:
        notify("Shutdown failed")
        raise SystemExit(1)


def wait_until(deadline):
    while (remaining := deadline - time.clock_gettime(time.CLOCK_BOOTTIME)) > 0:
        time.sleep(min(remaining, 1))


def monitor_countdown(deadline, sink, port, *, shut_down=False):
    def xset(*args):
        return subprocess.check_output(["xset", *args], text=True, timeout=5)

    dpms_was_disabled = "DPMS is Disabled" in xset("q")
    black_screen = subprocess.Popen(["i3lock", "-n", "-u", "-c", "000000"])
    shutdown_requested = False
    try:
        time.sleep(0.25)
        if black_screen.poll() is not None:
            raise RuntimeError("Could not open the black lock screen")
        xset("+dpms")
        xset("dpms", "force", "off")
        wait_until(deadline - MONITOR_WAKE_SECONDS)
        xset("dpms", "force", "on")
        wait_until(deadline)
        play_ding(sink, port)
        if shut_down:
            poweroff()
            shutdown_requested = True
    finally:
        if not shutdown_requested:
            try:
                xset("dpms", "force", "on")
            finally:
                try:
                    if dpms_was_disabled:
                        xset("-dpms")
                finally:
                    if black_screen.poll() is None:
                        black_screen.terminate()
                        black_screen.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", type=float, help="Override the countdown duration in minutes")
    parser.add_argument("--speaker-sink", help="PulseAudio sink name")
    parser.add_argument("--speaker-port", help="PulseAudio speaker port name")
    parser.add_argument("--preview", action="store_true", help="Play the ding now")
    parser.add_argument("--test", action="store_true", help="Run the countdown without changing power")
    parser.add_argument("--display-test", action="store_true",
                        help="Preview standby, black-screen wake, and dings without shutting down")
    parser.add_argument("--full-test", action="store_true",
                        help="Switch off the outlets and preview the display sequence without shutting down")
    parser.add_argument("--authorize-kasa", action="store_true", help="Save a verified Kasa login")
    parser.add_argument("--restore-kasa", action="store_true", help="Turn on the configured Kasa outlets")
    parser.add_argument("--poweroff-now", action="store_true", help="Turn off the outlets and power off without a countdown")
    parser.add_argument("--lights-off", action="store_true", help="Turn off the lamp on outlet 3")
    parser.add_argument("--toggle-lamp", action="store_true", help="Toggle the lamp on outlet 3")
    args = parser.parse_args()
    if args.lights_off or args.toggle_lamp:
        if KASA_HOST and not args.test:
            lock_path = Path(os.environ["XDG_RUNTIME_DIR"]) / "kasa-lamp.lock"
            with lock_path.open("a") as lock:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    return
                run_kasa(
                    json.loads(KASA_LOGIN.read_text()), (3,),
                    power="toggle" if args.toggle_lamp else "off",
                )
        return
    if args.full_test:
        args.display_test = True
    if args.display_test:
        if args.authorize_kasa or args.restore_kasa or args.poweroff_now or args.preview:
            parser.error("--display-test must be used as a standalone mode")
        args.test = True
    if args.authorize_kasa:
        authorize_kasa()
        return
    if KASA_HOST and not args.preview and (args.restore_kasa or args.full_test or not args.test):
        if (len(KASA_OUTLETS) != 2
                or any(type(outlet) is not int or outlet not in (1, 2, 3)
                       for outlet in KASA_OUTLETS)
                or KASA_OUTLETS[0] == KASA_OUTLETS[1]):
            parser.error("KASA_OUTLETS must contain two different plug numbers from 1 to 3")

    if args.restore_kasa:
        if KASA_HOST and not args.test:
            run_kasa(json.loads(KASA_LOGIN.read_text()), KASA_OUTLETS, power="on")
        return

    if args.poweroff_now:
        if not args.test:
            if KASA_HOST:
                switch_off_outlets()
            poweroff()
        return

    if args.display_test and args.minutes is None:
        seconds = 15
    elif args.minutes is None:
        if not isinstance(MINUTES, int) or MINUTES < 0:
            parser.error("MINUTES must be a nonnegative integer")
        if not isinstance(SECONDS, int) or not 0 <= SECONDS <= 60:
            parser.error("SECONDS must be an integer from 0 to 60")
        seconds = MINUTES * 60 + SECONDS
    else:
        seconds = args.minutes * 60
    if not math.isfinite(seconds) or seconds <= 0:
        parser.error("Countdown duration must be positive and finite")
    if not math.isfinite(DING_VOLUME) or DING_VOLUME < 0:
        parser.error("DING_VOLUME must be nonnegative and finite")
    if not isinstance(DING_COUNT, int) or DING_COUNT < 1:
        parser.error("DING_COUNT must be a positive integer")

    if args.preview:
        play_ding(args.speaker_sink, args.speaker_port)
        return

    lock_path = Path(os.environ["XDG_RUNTIME_DIR"]) / "i3-shutdown-timer.lock"
    with lock_path.open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            notify("Countdown already started")
            return

        deadline = time.clock_gettime(time.CLOCK_BOOTTIME) + seconds
        if KASA_HOST and (args.full_test or not args.test):
            switch_off_outlets()
        if args.display_test:
            monitor_countdown(deadline, args.speaker_sink, args.speaker_port)
            if args.full_test:
                print("Test complete. This is where the PC would shut down.")
                notify("Test complete. PC would shut down now.")
            return
        if not args.test:
            try:
                monitor_countdown(deadline, args.speaker_sink, args.speaker_port, shut_down=True)
                return
            except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as error:
                print(f"Monitor countdown failed: {error}", file=sys.stderr)
        wait_until(deadline)

        try:
            play_ding(args.speaker_sink, args.speaker_port)
        except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as error:
            if args.test:
                raise
            print(f"Ding failed: {error}", file=sys.stderr)

        if args.test:
            return

        poweroff()


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as error:
        sys.exit(str(error))
