# WaxID for Home Assistant

A [HACS](https://hacs.xyz) custom integration that connects your [WaxID](https://github.com/leolobato/waxid) vinyl fingerprinting server to Home Assistant.

## Features

- **Media Player** — shows the currently playing track with artist, album, cover art, and playback position
- **Status Sensor** — exposes the server state (`idle`, `listening`, `playing`) for use in automations
- **Listening Switch** — start and stop audio capture on the companion listening app

## Installation

### HACS (recommended)

1. Open HACS in your Home Assistant instance
2. Go to **Integrations** and click the three-dot menu
3. Select **Custom repositories** and add this repository URL as an **Integration**
4. Search for "WaxID" and install it
5. Restart Home Assistant

### Manual

Copy the `custom_components/waxid` directory into your Home Assistant `config/custom_components/` directory and restart.

## Configuration

1. Go to **Settings > Devices & Services > Add Integration**
2. Search for **WaxID**
3. Enter your **Server URL** (e.g., `http://192.168.1.100:8457`)
4. Enter your **Listening app URL** (e.g., `http://192.168.1.101:8458`)

Both endpoints are validated during setup.

## Entities

All entities are grouped under a single **WaxID** device.

| Entity | Type | Description |
|--------|------|-------------|
| `media_player.waxid` | Media Player | Current track info, cover art, playback position |
| `sensor.waxid_status` | Sensor | Server status: `idle`, `listening`, or `playing` |
| `switch.waxid_listening` | Switch | Toggle audio capture on the listening app |

### Extra attributes (media player)

Available for automations via `state_attr()`:

- `side` — vinyl side (A/B)
- `position` — track position on side
- `track_number` — track number
- `year` — release year
- `score` — match strength
- `confidence` — match confidence ratio
- `discogs_url` — Discogs release URL
- `tracks_on_side` — number of tracks on the current vinyl side
- `is_last_on_side` — `true` when the playing track is the last on its side

## Events

The integration fires a single event, `waxid_track_finished`, on the Home
Assistant bus when a track **plays through to (essentially) its end** — so
automations can react to the moment a track completes, with the finished track's
metadata attached.

It fires only on genuine completion. It does **not** fire when playback is paused
or the needle is lifted mid-track, when a track is stopped before ~90% of its
length, or when music was never confidently identified. This is determined by the
server (which knows how far the track actually progressed), not guessed from a
state change.

Event data:

| Field | Description |
|-------|-------------|
| `track`, `artist`, `album` | Finished track |
| `album_id`, `track_id`, `track_number`, `year` | Identifiers |
| `side`, `position` | Vinyl side and position |
| `tracks_on_side` | Number of tracks on that side |
| `is_last_on_side` | `true` when this was the last track on the side — flip the record |
| `sides` | Per-side track counts for the release, e.g. `{"A": 5, "B": 4}` |

> Requires a WaxID server v1.3 or newer (it reports the completion signal and
> side metadata). Against older servers the event does not fire.

## Automation examples

```yaml
# Notify when a new track starts playing
automation:
  - alias: "WaxID now playing"
    trigger:
      - platform: state
        entity_id: media_player.waxid
        to: "playing"
    action:
      - service: notify.mobile_app
        data:
          title: "Now Playing"
          message: >
            {{ state_attr('media_player.waxid', 'media_artist') }} —
            {{ state_attr('media_player.waxid', 'media_title') }}

# Notify when a record side finishes — go flip it
  - alias: "WaxID flip the record"
    trigger:
      - platform: event
        event_type: waxid_track_finished
    condition:
      - "{{ trigger.event.data.is_last_on_side }}"
    action:
      - service: notify.mobile_app
        data:
          title: "Side {{ trigger.event.data.side }} finished"
          message: >
            {{ trigger.event.data.album }} — flip the record 🔁
```

## Requirements

- Home Assistant 2024.1.0 or newer
- A running WaxID server
- The WaxID listening app (iOS/Android) on the same network

## License

[MIT](LICENSE)
