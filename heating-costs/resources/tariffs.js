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
  // Only wings 3 and 4 so far. additionalHeating is the facade heating (Fassadenheizung).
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
    }
  }
};

// In these years coldWater and sewage are prices for all the water used, cold and warm: warm water starts out
// as cold water, and its own price is only for the heat. That is how the 2025 statement calculates it. The
// years before are calculated as they always were here, until somebody checks them against a statement.
const ALL_WATER_YEARS = [2025];
