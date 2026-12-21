const TARIFFS = {
  2022: {
    'Wing 1 / 2': {
      heatingBase: 7.835,
      heatingConsumption: 0.415,
      additionalHeating: 0,
      warmWaterBase: 4.034,
      warmWaterConsumption: 28.025,
      coldWater: 4.908,
      sewage: 5.805,
      deviceRent: 0,
      coldWaterLogging: 0
    },
    'Wing 3 / 4': {
      heatingBase: 1.666,
      heatingConsumption: 0.123,
      additionalHeating: 0,
      warmWaterBase: 2.154,
      warmWaterConsumption: 25.670,
      coldWater: 4.111,
      sewage: 0,
      deviceRent: 0,
      coldWaterLogging: 0
    },
    'Wing 5': {
      heatingBase: 2.024,
      heatingConsumption: 0.076,
      additionalHeating: 0,
      warmWaterBase: 2.370,
      warmWaterConsumption: 22.629,
      coldWater: 13.366,
      sewage: 0,
      deviceRent: 0,
      coldWaterLogging: 0
    },
    'Wing 6 / 7': {
      heatingBase: 4.601,
      heatingConsumption: 0.206,
      additionalHeating: 0,
      warmWaterBase: 2.805,
      warmWaterConsumption: 16.976,
      coldWater: 1.384,
      sewage: 2.246,
      deviceRent: 0,
      coldWaterLogging: 0
    },
    'Wing 8 / 9': {
      heatingBase: 4.507,
      heatingConsumption: 0.214,
      additionalHeating: 0,
      warmWaterBase: 3.110,
      warmWaterConsumption: 22.282,
      coldWater: 1.114,
      sewage: 0.890,
      deviceRent: 0,
      coldWaterLogging: 0
    }
  },
  2023: {
    'Wing 1 / 2': {
      heatingBase: 3.264,
      heatingConsumption: 0.175,
      additionalHeating: 1.739,
      warmWaterBase: 3.193,
      warmWaterConsumption: 15.816,
      coldWater: 1.711,
      sewage: 2.017,
      deviceRent: 0.431,
      coldWaterLogging: 0.299
    },
    'Wing 3 / 4': {
      heatingBase: 3.131,
      heatingConsumption: 0.185,
      additionalHeating: 0.911,
      warmWaterBase: 2.643,
      warmWaterConsumption: 16.504,
      coldWater: 4.614,
      sewage: 0,
      deviceRent: 0,
      coldWaterLogging: 0
    },
    'Wing 5': {
      heatingBase: 3.849,
      heatingConsumption: 0.172,
      additionalHeating: 0.934,
      warmWaterBase: 3.442,
      warmWaterConsumption: 17.917,
      coldWater: 5.090,
      sewage: 0,
      deviceRent: 0,
      coldWaterLogging: 0
    },
    'Wing 6 / 7': {
      heatingBase: 3.472,
      heatingConsumption: 0.180,
      additionalHeating: 0.679,
      warmWaterBase: 2.485,
      warmWaterConsumption: 14.914,
      coldWater: 1.717,
      sewage: 4.123,
      deviceRent: 0,
      coldWaterLogging: 0
    },
    'Wing 8 / 9': {
      heatingBase: 3.116,
      heatingConsumption: 0.185,
      additionalHeating: 1.501,
      warmWaterBase: 2.623,
      warmWaterConsumption: 18.867,
      coldWater: 2.006,
      sewage: 3.702,
      deviceRent: 0,
      coldWaterLogging: 0
    }
  },
  // additionalHeating is the facade heating (Fassadenheizung)
  2025: {
    'Wing 3 / 4': {
      heatingBase: 2.991434,
      heatingConsumption: 0.180872,
      additionalHeating: 1.058002,
      warmWaterBase: 2.223363,
      warmWaterConsumption: 14.213525,
      coldWater: 1.974183,
      sewage: 2.329580,
      deviceRent: 0.543548,
      coldWaterLogging: 0.401826
    },
    // Heating and warm water are worked out from the totals on the statement of wings 3 to 5: wing 5's costs, its
    // share of the areas and of the warm water, and as much heat lost on the way to the flats as in wings 3 and 4.
    // Replace them with the real ones once somebody from wing 5 has a statement at hand. The water prices are exact.
    'Wing 5': {
      estimated: true,
      heatingBase: 4.6255,
      heatingConsumption: 0.1809,
      additionalHeating: 1.4666,
      warmWaterBase: 2.7757,
      warmWaterConsumption: 15.6532,
      coldWater: 1.974183,
      sewage: 2.329580,
      deviceRent: 0.543548,
      coldWaterLogging: 0.401826
    }
  }
};

// The wings that share prices
const WING_TARIFF = {
  1: 'Wing 1 / 2', 2: 'Wing 1 / 2', 3: 'Wing 3 / 4', 4: 'Wing 3 / 4', 5: 'Wing 5',
  6: 'Wing 6 / 7', 7: 'Wing 6 / 7', 8: 'Wing 8 / 9', 9: 'Wing 8 / 9'
};

// In these years coldWater and sewage are prices for all the water used, cold and warm: warm water starts out
// as cold water, and its own price is only for the heat. That is how the 2025 statement calculates it. The
// years before are calculated as they always were here, until somebody checks them against a statement.
const ALL_WATER_YEARS = [2025];

// Cold water used in a year for each m² of living area: 7,307 m³ on 9,410 m² in wings 3 to 5 in 2025.
// For everybody who does not know their own number (bill.typical).
const COLD_WATER_PER_M2 = 0.777;

// Operational costs (Betriebskosten), in the order of the statement: the year's total in euros and what it is
// shared by. area = living area of all the wings on the statement, wing = living area of one wing (with a total
// for each), tax = each flat's own amount, alarm = smoke alarms, cooling = units with air conditioning.
// The names are in _data/calculator.yml. Left out: Wartung Luefter, which only some flats pay.
const OPERATING_COSTS = {
  2025: {
    area: 9410.35,
    wings: { 3: 3749.38, 4: 3092.21, 5: 2568.76 },
    alarms: 496,
    cooling: 44,
    lines: [
      { id: 'tax', by: 'tax', total: 54917.96 },
      { id: 'snow', by: 'area', total: 1262.54 },
      { id: 'street', by: 'area', total: 939.24 },
      { id: 'waste', by: 'area', total: 37085.15 },
      { id: 'recycling', by: 'area', total: 1528.44 },
      { id: 'lifts', by: 'area', total: 7952.77 },
      { id: 'garden', by: 'area', total: 21655.41 },
      { id: 'cleaning', by: 'wing', total: { 3: 14279.44, 4: 11859.82, 5: 9876.44 } },
      { id: 'caretaker', by: 'wing', total: { 3: 26555.88, 4: 22136.88, 5: 18548.16 } },
      { id: 'lights', by: 'wing', total: { 3: 1093.71, 4: 1016.43, 5: 1359.30 } },
      { id: 'yard', by: 'area', total: 61.44 },
      { id: 'pump', by: 'wing', total: { 4: 420.18 } },
      { id: 'insurance', by: 'area', total: 73088.54 },
      { id: 'lifting', by: 'area', total: 4237.36 },
      { id: 'alarms', by: 'alarm', total: 1292.63 },
      { id: 'roof', by: 'area', total: 9461.44 },
      { id: 'heating_care', by: 'area', total: 1130.50 },
      { id: 'smoke_vents', by: 'area', total: 7285.18 },
      { id: 'maintenance', by: 'area', total: 5161.51 },
      { id: 'cooling', by: 'cooling', total: 8389.64 }
    ]
  }
};
