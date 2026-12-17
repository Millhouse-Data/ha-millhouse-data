# Millhouse Data for Home Assistant (HACS)

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![Millhouse Data Status](https://img.shields.io/endpoint?url=https://millhousedata.com/badges/network.json)](https://millhousedata.com/api-status/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Monitor live public-data observatories from **[Millhouse Data](https://millhousedata.com/)** directly inside Home Assistant — **no API key, no account, and zero rate-limit headaches**.

One integration gives you multi-select access to 75+ official trackers across **16 countries** (fuel prices, electricity grid carbon intensity, earthquakes, weather warnings, rail/subway alerts, flight delays, border wait times, product recalls, rocket launches, aurora forecasts, and more), powered by the cached [`/network-data.json`](https://millhousedata.com/network-data.json) feed.

---

## Features

- **Zero API key**: reads [`https://millhousedata.com/network-data.json`](https://millhousedata.com/network-data.json) over HTTPS behind edge caching.
- **Friendly polling**: configurable `30–60` minute interval (default `45` minutes).
- **Multi-select UI & Options Flow**: pick any combination of observatories during setup and add or remove them anytime from **Configure**.
- **Rich `details_url` attribute**: every sensor links directly to its full regional/local observatory page on `millhousedata.com`.
- **Automatic hub icons**: sensors automatically pick an appropriate `mdi:*` icon based on topic hub.

---

## Installation (HACS Custom Repository)

1. Open **HACS** in Home Assistant → **Integrations**.
2. Open the top-right menu (`⋮`) → **Custom repositories**.
3. Add `https://github.com/Millhouse-Data/ha-millhouse-data` with category **Integration**.
4. Search for **Millhouse Data**, click **Download**, and restart Home Assistant.
5. Go to **Settings → Devices & Services → Add Integration → Millhouse Data**.
6. Select the observatories you want to track and choose your polling interval (`30–60` minutes).

---

## Sensor Attributes

Each selected observatory creates a `sensor.millhouse_data_<slug>` entity:

| Attribute | Description |
|---|---|
| State (`native_value`) | Latest synthetic reading (e.g. `Kp 2.67 · Scale G0 · NOAA SWPC`, `160 gCO₂/kWh`), or active alert count, or feed status (`operational` / `delayed`). |
| `details_url` | Direct URL to the full observatory page on `millhousedata.com`. |
| `slug` | Observatory identifier. |
| `country` | ISO country code (`IT`, `US`, `FR`, `GB`, `CA`, `DE`, `AU`, `NZ`, `CH`, `IE`, `NO`, `FI`, `AT`, `ES`, `NL`, or `XX` for global). |
| `hub` | Topic hub slug (`energy-fuel`, `weather-earthquakes`, `flights-trains-strikes`, `recalls-safety`, `schools-colleges`, `housing-money`, `space-sky`). |
| `source_status` | Upstream feed status (`operational` or `delayed`). |
| `latest_reading` | Raw synthetic headline from `/network-data.json`. |
| `alert_count` | Numeric active item/alert count when applicable, otherwise `null`. |
| `last_good_date` | Last verified upstream date (`YYYY-MM-DD`). |
| `update_frequency` | Upstream refresh cadence (`hourly` or `daily`). |
| `pages` | Published pages in the observatory. |
| `network_updated_utc` | UTC timestamp of the `/network-data.json` snapshot. |

---

## Lovelace & Automation Examples

### Markdown Card with `details_url` link

```yaml
type: markdown
title: Public Data Pulse
content: >
  **Earthquakes:** {{ states('sensor.millhouse_data_earthquakes_worldwide') }}
  ([Full report]({{ state_attr('sensor.millhouse_data_earthquakes_worldwide', 'details_url') }}))

  **UK Grid:** {{ states('sensor.millhouse_data_great_britain_electricity_grid_carbon_intensity') }}
  ([Live mix]({{ state_attr('sensor.millhouse_data_great_britain_electricity_grid_carbon_intensity', 'details_url') }}))
```

### Notification Automation on High Alert Count

```yaml
alias: Notify on high earth/weather alerts
trigger:
  - platform: state
    entity_id: sensor.millhouse_data_earthquakes_worldwide
condition:
  - condition: template
    value_template: >
      {{ (state_attr('sensor.millhouse_data_earthquakes_worldwide', 'alert_count') | int(0)) >= 25 }}
action:
  - action: notify.mobile_app_phone
    data:
      title: "Millhouse Data Alert"
      message: >
        {{ states('sensor.millhouse_data_earthquakes_worldwide') }} —
        {{ state_attr('sensor.millhouse_data_earthquakes_worldwide', 'details_url') }}
```

---

## Related Millhouse Data Resources

- **Portal:** [https://millhousedata.com/](https://millhousedata.com/)
- **Live Feed Health & Badges:** [https://millhousedata.com/api-status/](https://millhousedata.com/api-status/)
- **Official License Directory:** [https://millhousedata.com/sources/](https://millhousedata.com/sources/)
- **Open-Source Field Guide:** [`Millhouse-Data/open-public-data-sources`](https://github.com/Millhouse-Data/open-public-data-sources)
- **Daily Flat Data Snapshots & Colab:** [`Millhouse-Data/live-public-snapshots`](https://github.com/Millhouse-Data/live-public-snapshots)

---

## License

MIT License — see [`LICENSE`](LICENSE). Underlying public data summaries are published under **CC BY 4.0** by [Millhouse Data](https://millhousedata.com/) (with ODbL extracts linked on their respective observatory pages).
