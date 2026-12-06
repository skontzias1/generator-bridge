# Home Assistant setup

![Architecture](images/architecture.svg)

The bridge itself is dumb on purpose: it passes bytes between Wi-Fi and the controller's serial port.
**GenMon** does the talking (Modbus RTU, 9600 8N1) and decoding, and the **genmon-ha** integration turns that
into Home Assistant entities.

## 1. Bridge (ESPHome)

1. Flash `esphome/generator-bridge.yaml` (see the README). Set `genmon_host` to the IP of the machine that runs
   GenMon: with the GenMon Home Assistant app that is your Home Assistant host.
2. Give the bridge a DHCP reservation, then add it in **Settings → Devices & services → ESPHome**.
3. You get bridge-health entities: **WiFi Signal**, **Uptime**, **GenMon Connected**, **IP Address**,
   **ESPHome Version**, and a **Restart** button.

`allowed_ips` means only the GenMon host can open the serial port. The `uart_tcp` server accepts one client at a time.
No firewall change is usually needed: GenMon opens the connection *to* the bridge.

## 2. GenMon (Home Assistant app)

1. **Settings → Apps → App store → ⋮ → Repositories**, add `https://github.com/jgyates/genmon-ha-addon`, install
   **Genmon**, start it, turn on *Start on boot* and *Watchdog*.
2. Open its web UI (Ingress). In GenMon's **Settings**, choose serial over TCP/IP and enter
   `<bridge-ip>` and port `6638`. Leave the app's own *Serial port* option empty.
3. Save; GenMon restarts and should identify the controller (model, firmware, serial number on its status page).

> ⚠️ The app container can see USB serial devices (e.g. Zigbee/Z-Wave sticks). Never point GenMon's local
> serial-port option at one; use serial over TCP only.

## 3. Integration (genmon-ha)

1. In GenMon, enable **Home Assistant Integration (Native)** and copy the API key it shows.
2. Install **genmon-ha** from HACS (<https://github.com/jgyates/genmon-ha>), restart if asked, then
   **Settings → Devices & services → Add integration → Genmon**, enter the GenMon host and the API key.
3. The integration pushes updates over a WebSocket (no polling interval to tune).

## What you get

Entity names below are as the integration creates them (prefixed with your device name).

| Type | Entities |
|---|---|
| Binary sensors | Generator Running, System In Outage, Utility Power Present, Transfer To Generator, Switch In Auto, Exercising, Alarm Active |
| Status | Engine State, Switch State, Outage Status, Active Alarms, Outage Log, Monitor Health |
| Electrical | Utility Voltage (+ min/max), Utility Threshold Voltage, Output Voltage, Output Frequency, RPM, Battery Voltage |
| Running and service | Total Run Hours, Oil And Filter / Air Filter / Spark Plug / Battery Service Due, Exercise Time |
| Unit info | Model, Serial Number, Controller, Firmware/Hardware Version, Rated Power, Fuel Type, Nominal Voltage/Frequency/RPM |
| Link health | Communication Success, CRC Errors, Timeout/Invalid Data/Modbus Exceptions, Packets Per Second, Comm Restarts |
| Controls | Buttons: Start, Stop, Start Transfer, Start Exercise, Set Generator Time. Selects/numbers: exercise day, frequency, hour, minute |

### Recommended right after setup

- **Disable the Start, Stop, Start Transfer and Start Exercise buttons** (entity settings → *Enabled* off) unless
  you really want remote control of the engine and transfer switch. A dashboard tap or a bad automation could
  otherwise start the engine or move your house load.
- Don't expose any generator entity to voice assistants.
- A few clock/uptime sensors (System Time, Monitor Time, System Uptime, Monitor Run Time, Communication Success)
  change every few seconds and flood the logbook and recorder. Disable them, or exclude them from the recorder,
  if you don't need them.
- Rename the device once the controller is identified: before that, entities may be created as `unknown_*`.

## Example alerts

Replace `gen_` with your entity prefix and `notify.mobile_app_phone` with your notifier. Add hold times so a
restart or a brief blip doesn't alert.

```yaml
alias: Generator - outage, generator running
triggers:
  - trigger: state
    entity_id: binary_sensor.gen_system_in_outage
    to: "on"
    for: "00:00:30"
conditions:
  - condition: state
    entity_id: binary_sensor.gen_generator_running
    state: "on"
actions:
  - action: notify.mobile_app_phone
    data:
      title: Power outage
      message: Utility power is out; the generator is running.
mode: single
```

Other useful alerts:

| Alert | Trigger |
|---|---|
| Utility out, generator **not** running | System In Outage on for 2 min and Generator Running off |
| Power restored | System In Outage turns off (include the outage duration) |
| Controller alarm | Alarm Active on (send Active Alarms text) |
| Left out of AUTO | Switch In Auto off for 30 min |
| Weak battery | Battery Voltage below ~12.2 V for 1 h |
| Bridge lost | GenMon Connected off, or Communication Success low, for 30 min |

Skip an alert for the weekly exercise run; the Exercising sensor can be used to suppress the others during it.
