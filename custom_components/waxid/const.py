"""Constants for the WaxID integration."""

DOMAIN = "waxid"

CONF_SERVER_URL = "server_url"
CONF_LISTENER_URL = "listener_url"

DEFAULT_SERVER_URL = "http://localhost:8457"
DEFAULT_LISTENER_URL = "http://localhost:8458"

from homeassistant.const import Platform

PLATFORMS = [Platform.MEDIA_PLAYER, Platform.SENSOR, Platform.SWITCH]

RECONNECT_INTERVAL = 5  # seconds
LISTENER_POLL_INTERVAL = 5  # seconds
SSE_HEARTBEAT_TIMEOUT = 60  # seconds

# Bus event fired for automations when a track finishes playing
EVENT_TRACK_FINISHED = f"{DOMAIN}_track_finished"
