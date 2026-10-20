"""Config flow for Alexa Organizer — a single, account-free instance.

Phase 1 has nothing to configure (the policy is hardcoded); it just needs to be
enabled once. Stored per-type/per-entity policy state arrives with the Phase 2
UI, at which point this grows an OptionsFlow.

The one question it asks: whether to turn OFF Home Assistant's own "expose new
entities to Alexa" default. That setting belongs to HA core, so we only change it
with the admin's explicit consent here, once — never silently at every setup (which
would also undo it if they later turn it back on in Voice assistants settings).
"""
from __future__ import annotations

import logging

import voluptuous as vol
from homeassistant import config_entries

from . import exposure
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
CONF_DISABLE_EXPOSE_NEW = "disable_expose_new"


class AlexaCuratorConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Single-instance setup."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            if user_input[CONF_DISABLE_EXPOSE_NEW]:
                try:
                    exposure.set_expose_new(self.hass, False)
                except exposure.ExposureUnavailable as err:
                    _LOGGER.warning(
                        "Alexa Organizer: couldn't turn off expose-new (%s); continuing", err
                    )
            return self.async_create_entry(
                title="Alexa Organizer",
                data={CONF_DISABLE_EXPOSE_NEW: user_input[CONF_DISABLE_EXPOSE_NEW]},
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_DISABLE_EXPOSE_NEW, default=True): bool}),
        )
