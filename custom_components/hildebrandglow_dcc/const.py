"""Constants for the Hildebrand Glow (DCC) integration."""

DOMAIN = "hildebrandglow_dcc"

# Virtual Entity Classifiers
ELEC_CONSUMPTION_CLASSIFIER = "electricity.consumption"
GAS_CONSUMPTION_CLASSIFIER = "gas.consumption"
ELEC_COST_CLASSIFIER = "electricity.consumption.cost"
GAS_COST_CLASSIFIER = "gas.consumption.cost"

# Device Types
ELECTRIC_METER = "electric_meter"
GAS_METER = "gas_meter"

# ADD THESE LINES
CONF_DAILY_INTERVAL = "daily_interval"
CONF_TARIFF_INTERVAL = "tariff_interval"

# Lowest refresh intervals the options accept. Hildebrand objected to five
# minute polling; DCC readings are half-hourly at best and tariffs change at
# most daily, so shorter intervals only add load on the Glow API.
MIN_DAILY_INTERVAL = 15
MIN_TARIFF_INTERVAL = 30
