"""solar-toolkit: solar geometry and PV yield calculations."""

from .cables import STANDARD_SECTIONS, DropResult, Selection, ac_drop, conductor_resistance, dc_drop, resistivity, select_cross_section
from .climate import IRAQ_CENTRAL, Climate
from .clearsky import ClearSky, air_mass, clear_sky, extraterrestrial_irradiance
from .geometry import angle_of_incidence, cos_angle_of_incidence, panel_normal
from .inverter import (
    ClippingResult,
    InverterSpec,
    ModuleSpec,
    StringLimits,
    clipping_loss,
    dc_ac_ratio,
    inverter_size_for,
    string_limits,
    vmp_at,
    voc_at,
)
from .poa import PlaneOfArray, plane_of_array
from .sun import SunPosition, SunTimes, declination, equation_of_time, hour_angle, sun_position, sun_times
from .tilt import (
    Orientation,
    annual_energy,
    clear_sky_months,
    clear_sky_year,
    facing_equator,
    optimal_orientation,
    optimal_tilt,
)
from .timeutils import julian_century, julian_day
from .yield_model import MonthResult, cell_temperature, dc_power, monthly_energy

__version__ = "0.4.0"

__all__ = [
    "ClearSky",
    "Climate",
    "ClippingResult",
    "DropResult",
    "IRAQ_CENTRAL",
    "InverterSpec",
    "ModuleSpec",
    "MonthResult",
    "Orientation",
    "PlaneOfArray",
    "STANDARD_SECTIONS",
    "Selection",
    "StringLimits",
    "SunPosition",
    "SunTimes",
    "ac_drop",
    "air_mass",
    "angle_of_incidence",
    "annual_energy",
    "cell_temperature",
    "clear_sky",
    "clear_sky_months",
    "clear_sky_year",
    "clipping_loss",
    "conductor_resistance",
    "cos_angle_of_incidence",
    "dc_ac_ratio",
    "dc_drop",
    "dc_power",
    "declination",
    "equation_of_time",
    "extraterrestrial_irradiance",
    "facing_equator",
    "hour_angle",
    "inverter_size_for",
    "julian_century",
    "julian_day",
    "monthly_energy",
    "optimal_orientation",
    "optimal_tilt",
    "panel_normal",
    "plane_of_array",
    "resistivity",
    "select_cross_section",
    "string_limits",
    "sun_position",
    "sun_times",
    "vmp_at",
    "voc_at",
]
