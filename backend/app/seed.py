"""
Seeds the database with a larger, more realistic dataset:
- 10 properties across different unit types and issue scenarios
- 24 vendors across 8 trades, each with a distinct free-text profile
- ~20 historical vendor jobs for reliability scoring
 
Run with: python -m app.seed
Trades are just strings matched against Vendor.trade -- nothing hardcodes
this project to plumbing/electrical/hvac. Add a new trade by: (1) seeding
vendors with that trade + a profile, (2) adding it to TRADES in the
frontend's RequestForm.tsx.
"""
from datetime import datetime, timedelta
from database.db import init_db, session_scope
from database.models import Property, Vendor, VendorJob
 
 
def seed():
    init_db()
    with session_scope() as db:
        if db.query(Property).first():
            print("Already seeded, skipping.")
            return
 
        # -----------------------------------------------------------------
        # Properties -- varied unit types, appliances, and access constraints
        # so there's real diversity for RAG retrieval to work with.
        # -----------------------------------------------------------------
        properties = [
            Property(address="221B Baker St, Unit 4B",
                     unit_details="2-bed apartment. Water heater: Rheem 40-gal, installed 2019. "
                                   "Tenant-occupied, needs 2hr access notice."),
            Property(address="12 Elm St, Unit 1A",
                     unit_details="Studio. HVAC: Carrier split unit, installed 2021. "
                                   "Landlord has spare key, no notice required."),
            Property(address="88 Oak Ave, Unit 3C",
                     unit_details="3-bed house. Electrical panel: 100A, last inspected 2022. "
                                   "Tenant-occupied, prefers morning appointments."),
            Property(address="45 Birch Rd, Unit 2B",
                     unit_details="1-bed apartment. Dishwasher: Bosch, installed 2020, currently not "
                                   "draining. Tenant-occupied, needs 24hr notice, prefers evenings."),
            Property(address="300 Maple Dr, Unit 5",
                     unit_details="2-bed townhouse. Central AC: Trane XR13, installed 2018, blowing "
                                   "warm air, filter changed last month. Vacant, lockbox code on file."),
            Property(address="77 Cedar Ln, Unit 2",
                     unit_details="Studio. Electrical panel: 60A (older, pre-2000 building), kitchen "
                                   "outlet sparked with microwave plugged in. Tenant-occupied, mornings only."),
            Property(address="19 Willow Ct, Unit 1",
                     unit_details="4-bed house, large yard. Roof: asphalt shingle, installed 2015, "
                                   "visible water stain on ceiling after last storm. Vacant, agent has key."),
            Property(address="502 Pine Grove, Unit 8",
                     unit_details="1-bed apartment, ground floor. Tenant reports ants near the kitchen "
                                   "sink and baseboards. Tenant-occupied, any time works."),
            Property(address="14 Ashford Way, Unit 3",
                     unit_details="Studio. Tenant locked out, lost keys, needs a rekey. Vacant unit "
                                   "between tenants, property manager on-site can grant access."),
            Property(address="960 Harbor View, Unit 12",
                     unit_details="2-bed condo. Refrigerator: LG, installed 2017, not cooling, "
                                   "compressor makes a clicking noise. Tenant-occupied, 4hr notice needed."),
        ]
        db.add_all(properties)
        db.flush()
 
        # -----------------------------------------------------------------
        # Vendors -- 8 trades, each with 2-3 vendors carrying distinct
        # free-text capability profiles for semantic matching.
        # -----------------------------------------------------------------
        vendor_specs = [
            # plumbing
            dict(name="Rapid Rooter Plumbing", trade="plumbing", phone_number="+15550100001",
                 service_area="citywide",
                 profile="Full-service residential plumbing. Specializes in water heater repair and "
                         "replacement, including Rheem and AO Smith units. Comfortable coordinating "
                         "access with tenant-occupied properties. Same-day emergency service available."),
            dict(name="ClearFlow Plumbing Co", trade="plumbing", phone_number="+15550100002",
                 service_area="north side",
                 profile="Budget-friendly plumbing for drain clogs, leaks, and fixture installs. "
                         "Does not carry premium parts brands. Standard scheduling, no emergency line."),
            dict(name="Precision Pipe Works", trade="plumbing", phone_number="+15550100005",
                 service_area="citywide",
                 profile="High-end plumbing contractor specializing in tankless and high-efficiency "
                         "water heaters, gas line work, and full re-pipes. Licensed for commercial work. "
                         "Requires 24hr scheduling notice, no same-day service."),
 
            # hvac
            dict(name="Arctic Air HVAC", trade="hvac", phone_number="+15550100003",
                 service_area="citywide",
                 profile="HVAC specialist for split units and central air, strong experience with "
                         "Carrier and Daikin systems. Offers maintenance contracts and same-week "
                         "emergency repair."),
            dict(name="Comfort Zone Heating & Cooling", trade="hvac", phone_number="+15550100007",
                 service_area="citywide",
                 profile="Residential HVAC installs and repairs, all major brands including Trane. "
                         "Slower response time (typically 3-5 days out) but competitive pricing on parts."),
            dict(name="RapidChill HVAC Emergency", trade="hvac", phone_number="+15550100008",
                 service_area="north side",
                 profile="24/7 emergency HVAC response. Premium pricing but can dispatch same day "
                         "for no-cool or no-heat emergencies. Not a fit for routine maintenance."),
 
            # electrical
            dict(name="Bright Spark Electric", trade="electrical", phone_number="+15550100004",
                 service_area="citywide",
                 profile="Licensed electrician for panel work, breaker issues, and rewiring. "
                         "Experienced with older 60A/100A panels and code-compliance upgrades. "
                         "Comfortable working around tenants."),
            dict(name="VoltWorks Electrical", trade="electrical", phone_number="+15550100009",
                 service_area="citywide",
                 profile="Electrical contractor focused on new installs, EV chargers, and panel "
                         "upgrades. Less experienced with older wiring and legacy panels."),
            dict(name="SafeCircuit Residential", trade="electrical", phone_number="+15550100010",
                 service_area="south side",
                 profile="Small residential electrical outfit. Handles outlet repairs, fixture "
                         "installs, and minor troubleshooting. Refers panel-level work to larger firms."),
 
            # appliance_repair
            dict(name="ApplianceFix Pro", trade="appliance_repair", phone_number="+15550100013",
                 service_area="citywide",
                 profile="Repairs major kitchen and laundry appliances -- refrigerators, dishwashers, "
                         "washers/dryers. Certified for LG, Samsung, and Bosch. Carries common parts on "
                         "the truck, often same-visit repair."),
            dict(name="Budget Appliance Repair", trade="appliance_repair", phone_number="+15550100014",
                 service_area="citywide",
                 profile="General appliance repair, all brands, lower cost. Often needs to special-order "
                         "parts, so repairs can take a follow-up visit. Good for non-urgent issues."),
            dict(name="Metro Refrigeration Specialists", trade="appliance_repair", phone_number="+15550100015",
                 service_area="citywide",
                 profile="Specializes in refrigerator and freezer compressor and cooling system repair. "
                         "Higher cost but strong diagnostic accuracy on cooling failures specifically."),
 
            # pest_control
            dict(name="Guardian Pest Solutions", trade="pest_control", phone_number="+15550100016",
                 service_area="citywide",
                 profile="Full pest control: ants, roaches, rodents, termites. Offers a follow-up "
                         "treatment included in the initial price. Same-week scheduling."),
            dict(name="EcoShield Pest Control", trade="pest_control", phone_number="+15550100017",
                 service_area="citywide",
                 profile="Pet- and child-safe treatments, slightly higher cost. Good for tenant-occupied "
                         "units where chemical exposure is a concern. Requires 48hr scheduling notice."),
 
            # locksmith
            dict(name="24hr KeyMasters", trade="locksmith", phone_number="+15550100018",
                 service_area="citywide",
                 profile="Emergency locksmith, 24/7 dispatch, rekeys and lockouts. Premium pricing for "
                         "after-hours calls but typically on-site within an hour."),
            dict(name="Neighborhood Lock & Key", trade="locksmith", phone_number="+15550100019",
                 service_area="south side",
                 profile="Standard business-hours locksmith. Rekeys, lock replacement, lower cost than "
                         "emergency services. No after-hours availability."),
 
            # roofing
            dict(name="Summit Roofing Co", trade="roofing", phone_number="+15550100020",
                 service_area="citywide",
                 profile="Residential roof repair and replacement, asphalt shingle specialists. Handles "
                         "insurance-claim documentation for storm damage. Requires a scheduled inspection "
                         "before quoting."),
            dict(name="QuickPatch Roofing", trade="roofing", phone_number="+15550100021",
                 service_area="citywide",
                 profile="Fast turnaround for leak patches and minor repairs, not a fit for full "
                         "replacements. Can often quote from photos without an in-person visit."),
 
            # general
            dict(name="AllFix Handyman Services", trade="general", phone_number="+15550100011",
                 service_area="citywide",
                 profile="General handyman for minor repairs across trades -- not licensed for "
                         "gas, major electrical, or structural work. Fast response, low cost, good "
                         "for small fixes."),
            dict(name="Reliable Property Maintenance Co", trade="general", phone_number="+15550100012",
                 service_area="citywide",
                 profile="Property management maintenance contractor. Handles a broad range of "
                         "minor repairs and coordinates well with landlords on recurring work. "
                         "Not specialized in any single trade."),
 
            # landscaping (example of a trade with only one vendor -- fine, selection just has less choice)
            dict(name="GreenScape Grounds Crew", trade="landscaping", phone_number="+15550100022",
                 service_area="citywide",
                 profile="Lawn care, tree trimming, and general grounds maintenance for rental "
                         "properties. Offers recurring maintenance contracts."),
 
            # cleaning
            dict(name="Fresh Turn Cleaning Services", trade="cleaning", phone_number="+15550100023",
                 service_area="citywide",
                 profile="Move-in/move-out deep cleaning and post-repair cleanup. Bonded and insured "
                         "for entering vacant units. Same-week scheduling typical."),
            dict(name="SparkleWorks Residential Cleaning", trade="cleaning", phone_number="+15550100024",
                 service_area="north side",
                 profile="Standard residential cleaning, recurring or one-time. Lower cost than deep-clean "
                         "specialists but not equipped for post-construction debris."),
        ]
 
        vendors = [Vendor(**spec) for spec in vendor_specs]
        db.add_all(vendors)
        db.flush()
 
        by_name = {v.name: v for v in vendors}
 
        # -----------------------------------------------------------------
        # Historical jobs -- feeds both the reliability scoring and the
        # cross-vendor market-rate context used as negotiating leverage.
        # -----------------------------------------------------------------
        jobs = [
            VendorJob(vendor_id=by_name["Rapid Rooter Plumbing"].id,
                      summary="Fixed water heater leak at a similar 2-bed unit, replaced pressure valve",
                      price=420.0, on_time=True, quality_rating=4.5, response_time=18,
                      job_date=datetime.utcnow() - timedelta(days=40)),
            VendorJob(vendor_id=by_name["Rapid Rooter Plumbing"].id,
                      summary="Cleared kitchen sink clog, same-day service",
                      price=180.0, on_time=True, quality_rating=5.0, response_time=4,
                      job_date=datetime.utcnow() - timedelta(days=90)),
 
            VendorJob(vendor_id=by_name["ClearFlow Plumbing Co"].id,
                      summary="Fixed a similar water heater leak, budget parts used",
                      price=340.0, on_time=False, quality_rating=3.0, response_time=30,
                      job_date=datetime.utcnow() - timedelta(days=60)),
            VendorJob(vendor_id=by_name["ClearFlow Plumbing Co"].id,
                      summary="Cleared bathroom drain, arrived 2 hours late",
                      price=140.0, on_time=False, quality_rating=3.5, response_time=36,
                      job_date=datetime.utcnow() - timedelta(days=120)),
 
            VendorJob(vendor_id=by_name["Precision Pipe Works"].id,
                      summary="Replaced a tankless water heater unit, premium parts",
                      price=650.0, on_time=True, quality_rating=4.9, response_time=48,
                      job_date=datetime.utcnow() - timedelta(days=70)),
 
            VendorJob(vendor_id=by_name["Arctic Air HVAC"].id,
                      summary="Repaired Carrier split unit compressor, same model as target property",
                      price=380.0, on_time=True, quality_rating=4.8, response_time=12,
                      job_date=datetime.utcnow() - timedelta(days=30)),
            VendorJob(vendor_id=by_name["Arctic Air HVAC"].id,
                      summary="Annual HVAC maintenance and filter replacement",
                      price=120.0, on_time=True, quality_rating=4.5, response_time=20,
                      job_date=datetime.utcnow() - timedelta(days=200)),
 
            VendorJob(vendor_id=by_name["Comfort Zone Heating & Cooling"].id,
                      summary="Fixed a Trane central AC unit blowing warm air, refrigerant recharge",
                      price=290.0, on_time=True, quality_rating=4.0, response_time=96,
                      job_date=datetime.utcnow() - timedelta(days=55)),
 
            VendorJob(vendor_id=by_name["Bright Spark Electric"].id,
                      summary="Diagnosed and fixed breaker tripping issue on 100A panel",
                      price=250.0, on_time=True, quality_rating=4.2, response_time=15,
                      job_date=datetime.utcnow() - timedelta(days=50)),
            VendorJob(vendor_id=by_name["Bright Spark Electric"].id,
                      summary="Fixed sparking outlet on an older 60A panel, replaced outlet and breaker",
                      price=210.0, on_time=True, quality_rating=4.4, response_time=10,
                      job_date=datetime.utcnow() - timedelta(days=25)),
 
            VendorJob(vendor_id=by_name["ApplianceFix Pro"].id,
                      summary="Repaired an LG refrigerator not cooling, replaced compressor start relay",
                      price=280.0, on_time=True, quality_rating=4.6, response_time=14,
                      job_date=datetime.utcnow() - timedelta(days=35)),
            VendorJob(vendor_id=by_name["ApplianceFix Pro"].id,
                      summary="Fixed a Bosch dishwasher not draining, cleared pump blockage",
                      price=160.0, on_time=True, quality_rating=4.7, response_time=8,
                      job_date=datetime.utcnow() - timedelta(days=15)),
 
            VendorJob(vendor_id=by_name["Metro Refrigeration Specialists"].id,
                      summary="Diagnosed refrigerator compressor clicking noise, replaced compressor",
                      price=410.0, on_time=True, quality_rating=4.9, response_time=20,
                      job_date=datetime.utcnow() - timedelta(days=45)),
 
            VendorJob(vendor_id=by_name["Guardian Pest Solutions"].id,
                      summary="Treated ant infestation near kitchen, included follow-up visit",
                      price=180.0, on_time=True, quality_rating=4.3, response_time=48,
                      job_date=datetime.utcnow() - timedelta(days=60)),
 
            VendorJob(vendor_id=by_name["24hr KeyMasters"].id,
                      summary="Emergency rekey after tenant lockout, on-site within 45 minutes",
                      price=150.0, on_time=True, quality_rating=4.5, response_time=1,
                      job_date=datetime.utcnow() - timedelta(days=20)),
 
            VendorJob(vendor_id=by_name["Summit Roofing Co"].id,
                      summary="Patched a storm-damaged asphalt shingle roof, documented for insurance",
                      price=850.0, on_time=True, quality_rating=4.6, response_time=72,
                      job_date=datetime.utcnow() - timedelta(days=80)),
 
            VendorJob(vendor_id=by_name["AllFix Handyman Services"].id,
                      summary="Patched drywall and fixed a sticking door",
                      price=110.0, on_time=True, quality_rating=4.1, response_time=10,
                      job_date=datetime.utcnow() - timedelta(days=80)),
 
            VendorJob(vendor_id=by_name["Fresh Turn Cleaning Services"].id,
                      summary="Move-out deep clean before new tenant move-in",
                      price=220.0, on_time=True, quality_rating=4.7, response_time=24,
                      job_date=datetime.utcnow() - timedelta(days=10)),
        ]
        db.add_all(jobs)
        db.flush()
 
        print(f"Seeded {len(properties)} properties, {len(vendors)} vendors, {len(jobs)} vendor jobs.")
 
 
if __name__ == "__main__":
    seed()