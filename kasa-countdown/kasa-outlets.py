"""Read or switch selected outlets on the countdown's KP303."""
import asyncio
import os
import sys

from kasa import Discover, KasaException
from kasa.iot import IotStrip


async def run(host, power, outlets):
    device = await Discover.discover_single(
        host, discovery_timeout=3, timeout=4,
        username=os.environ["KASA_USERNAME"], password=os.environ["KASA_PASSWORD"],
    )
    if device is None:
        raise RuntimeError("Kasa strip did not respond")
    try:
        # Some KP303 firmware advertises the same device family as a single plug.
        strip = IotStrip(host, protocol=device.protocol)
        await strip.update(update_children=False)
        if (strip.model.split("(")[0].strip() != "KP303"
                or strip.mac.lower().replace(":", "") != "58d812228808"
                or len(strip.children) != 3):
            raise RuntimeError("The device does not match the expected three-outlet KP303")
        if not outlets:
            for number, plug in enumerate(strip.children, start=1):
                print(f"Plug {number}: {plug.alias} ({'on' if plug.is_on else 'off'})")
            return

        if power == "toggle":
            if len(outlets) != 1:
                raise ValueError("Toggle requires exactly one outlet")
            power = "off" if strip.children[outlets[0] - 1].is_on else "on"
        desired_on = power == "on"
        outlets_to_switch = [
            number for number in outlets
            if strip.children[number - 1].is_on != desired_on
        ]
        if not outlets_to_switch:
            print(f"Plugs {', '.join(map(str, outlets))} are already {power}")
            return

        failures = []
        for number in outlets_to_switch:
            try:
                plug = strip.children[number - 1]
                if desired_on:
                    await plug.turn_on()
                else:
                    await plug.turn_off()
            except KasaException:
                failures.append(number)
        await strip.update(update_children=False)
        if failures or any(strip.children[number - 1].is_on != desired_on
                           for number in outlets):
            raise RuntimeError(f"Could not confirm that both selected outlets switched {power}")
        print(f"Verified plugs {', '.join(map(str, outlets))} are {power}")
    finally:
        await device.disconnect()


if __name__ == "__main__":
    try:
        host, power, *numbers = sys.argv[1:]
        if power not in ("on", "off", "toggle"):
            raise ValueError("Power must be on, off, or toggle")
        outlets = [int(number) for number in numbers]
        if outlets and (len(set(outlets)) != len(outlets)
                        or any(number not in (1, 2, 3) for number in outlets)):
            raise ValueError("Specify different plug numbers from 1 to 3")
        asyncio.run(run(host, power, outlets))
    except (KasaException, RuntimeError, ValueError, KeyError) as error:
        sys.exit(f"Kasa: {error}")
