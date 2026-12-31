"""Groundwater recharge estimation and recharge-pit sizing."""
from dataclasses import dataclass

LAND_USE = {  # fraction of rainfall becoming recharge
    "forest":0.25,"grassland":0.18,"cropland":0.15,"urban_paved":0.05,
    "urban_green":0.12,"sandy_soil":0.30,"clay_soil":0.08,"rocky":0.06,
}

@dataclass
class Catchment:
    area_m2: float
    land_use: str
    annual_rainfall_mm: float
    @property
    def recharge_m3(self):
        coeff = LAND_USE.get(self.land_use, 0.10)
        return self.annual_rainfall_mm / 1000.0 * self.area_m2 * coeff
    @property
    def rainfall_m3(self):
        return self.annual_rainfall_mm / 1000.0 * self.area_m2

def pit_capacity_m3(diameter_m, depth_m, void_ratio=0.35):
    """Gravel-filled pit stores water only in its voids."""
    import math
    return math.pi * (diameter_m/2)**2 * depth_m * void_ratio

def pits_needed(runoff_m3_per_storm, pit_m3, storms_per_year=25):
    per_storm_capacity = pit_m3  # pit drains between storms
    import math
    return math.ceil(runoff_m3_per_storm / per_storm_capacity) if per_storm_capacity else 0

def water_table_rise_m(recharge_m3, aquifer_area_m2, specific_yield=0.10):
    return recharge_m3 / (aquifer_area_m2 * specific_yield)

def sustainability(recharge_m3, extraction_m3):
    ratio = extraction_m3 / recharge_m3 if recharge_m3 else float("inf")
    stage = "Safe" if ratio < 0.7 else "Semi-critical" if ratio < 0.9 else \
            "Critical" if ratio <= 1.0 else "Over-exploited"
    return ratio * 100, stage

def main():
    print("Aquifer Recharge Estimator (800 mm annual rainfall)")
    zones = [Catchment(50000,"forest",800), Catchment(120000,"cropland",800),
             Catchment(80000,"urban_paved",800), Catchment(30000,"sandy_soil",800)]
    total = 0.0
    for z in zones:
        total += z.recharge_m3
        print(f"  {z.land_use:<14} {z.area_m2/10000:>6.1f} ha  rain {z.rainfall_m3:>10,.0f} m3"
              f"  recharge {z.recharge_m3:>9,.0f} m3/year")
    print(f"Total recharge: {total:,.0f} m3/year")
    rise = water_table_rise_m(total, aquifer_area_m2=280000)
    print(f"Potential water-table rise (no pumping): {rise:.2f} m/year")
    for extraction in (20000, 35000, 50000):
        pct, stage = sustainability(total, extraction)
        print(f"  Extraction {extraction:,} m3 -> {pct:.0f}% of recharge: {stage}")
    pit = pit_capacity_m3(1.5, 3.0)
    print(f"\nOne 1.5 m x 3 m recharge pit stores {pit:.2f} m3 per storm")
    print(f"Pits for a 40 m3 roof-runoff storm: {pits_needed(40, pit)}")

if __name__ == "__main__":
    main()
