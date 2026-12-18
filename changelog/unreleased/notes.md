## Changed

- `PUMP_SIMULATIONS`: a pump with no rate is reported as stopped. Its outlet pressure is its inlet pressure, with no choke pressure drop and no pressure shortfall. Before, the choke lowered the pressure to `OUTLET_PRESSURE`, and a shortfall was reported when `OUTLET_PRESSURE` was above the inlet pressure, although the pump did not run.
- `PUMP_SIMULATIONS`: `OUTLET_PRESSURE` may be 0 in periods where the pump pipeline receives no rate. Before, such a model passed validation and then failed when it was run. Where the pump pipeline may run, `OUTLET_PRESSURE` must still be above 0. A negative value, or an empty time-series cell, is rejected when the model is loaded.
