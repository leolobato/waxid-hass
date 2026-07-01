# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A [HACS](https://hacs.xyz) custom integration for Home Assistant that surfaces a [WaxID](https://github.com/leolobato/waxid) vinyl fingerprinting server (and its companion listening app) as HA entities. All integration code lives under `custom_components/waxid/`. There is no build step, package manifest, or test suite — it's pure Python loaded by Home Assistant at runtime.

## Two external services

The integration talks to two independent endpoints, configured during the config flow:

- **WaxID server** (default `http://localhost:8457`) — pushes now-playing state via SSE at `GET /now-playing/stream`, with `GET /now-playing` for the initial fetch and `GET /health` for config validation.
- **Listening app** (default `http://localhost:8458`) — an iOS/Android app polled at `GET /status`; controlled via `POST /start` and `POST /stop`.

Failures of the two services are isolated: if the server drops, the media player and sensor go `unavailable` but the switch stays live (and vice versa). Preserve this independence when editing `coordinator.py`.

## Architecture

`WaxIDCoordinator` (`coordinator.py`) is the single source of truth. It extends `DataUpdateCoordinator` with `update_interval=None` because state is **push-based, not polled**:

- `_sse_loop` holds a long-lived SSE connection to the server, parses `data:` lines as JSON into `_now_playing`, and calls `_push_update()` (→ `async_set_updated_data`) on each event. It auto-reconnects every `RECONNECT_INTERVAL` (5s) and treats silence longer than `SSE_HEARTBEAT_TIMEOUT` (60s) as a dead connection.
- `_listener_poll_loop` is a separate `asyncio.Task` polling the listening app every `LISTENER_POLL_INTERVAL` (5s) for the `is_listening` flag.
- Both tasks are spawned by `async_start()` (called from `async_setup_entry`) and cancelled by `async_stop()` (called from `async_unload_entry`).
- `_build_data()` merges `_now_playing` with the derived flags `is_listening`, `listener_available`, `server_available` into the dict every entity reads via `self.coordinator.data`.

The three entity platforms (`media_player.py`, `sensor.py`, `switch.py`) are all thin `CoordinatorEntity` subclasses — they only read `coordinator.data` and, for the switch, delegate commands back to coordinator methods. They share one `DeviceInfo` keyed on the server URL so everything groups under a single "WaxID" device. `const.py` lists the enabled `PLATFORMS`.

## Key conventions

- **Status → state mapping** lives in `STATE_MAP` (`media_player.py`) and `_attr_options`/`ICON_MAP` (`sensor.py`). Server statuses are `idle`, `listening`, `playing`, `starting`. When the server adds a status, update all three places or the sensor's ENUM validation will reject it.
- **Track fields are `None` when not playing** — this is the HA convention; don't fabricate defaults.
- **`media_position_updated_at`** is stamped with `utcnow()` on each update carrying `elapsed_s` (see `_handle_coordinator_update`); the HA UI needs it to interpolate playback progress between SSE events.
- **`entity_picture`** is built as `{server_url}{cover_url}` — cover URLs from the server are relative paths.
- **Unique ID** for the config entry is the server URL (trailing slash stripped); re-adding the same server aborts as already-configured. There is no options/reconfigure flow — changing the server address means delete + re-add.

## Versioning & release

Bump the `version` in `custom_components/waxid/manifest.json` for every release (HACS reads it). `hacs.json` and `manifest.json` at the top level drive HACS/marketplace metadata.

## Testing changes

There is no automated test harness. Validate by copying `custom_components/waxid/` into a Home Assistant `config/custom_components/` directory and restarting HA, watching the logs (logger namespace `custom_components.waxid`).

## Note on the design doc

`docs/superpowers/specs/…` and `docs/superpowers/plans/…` describe the original design under the working name **"Grooveprint"**. The project was renamed to **WaxID** (domain `waxid`); treat the docs as historical design intent, not current naming.
