"""Original, clean-room diagnostic knowledge base for REPAIRMIND synthetic dataset generation.

All scenarios are authored from first-principles engineering knowledge of everyday consumer
equipment without copying manufacturer service manuals or copyrighted text.
"""

from __future__ import annotations

from typing import Any

# Each scenario represents a realistic diagnostic problem family with:
# - device_category & realistic anonymized/generic model variants
# - multi-language layman descriptions (en, hi, hi-en, gu, gu-en)
# - symptom sets & targeted diagnostic questions
# - multiple answer branches leading to different confirmed causes / repairability outcomes
# - ranked possible_causes with supporting, contradicting, and missing evidence
# - safety_flags and strict user-safe next actions
# - economic repair-vs-replace parameters

SCENARIOS: list[dict[str, Any]] = [
    {
        "scenario_id": "fridge_warm_freezer_ok",
        "device_category": "Refrigerator",
        "model_variants": ["Frost-free double-door 260L", "Inverter double-door 320L", "unknown"],
        "descriptions": {
            "en": [
                "My fridge is running and the freezer is cold, but the lower fridge section is warm.",
                "The freezer freezes ice cream fine, yet milk in the bottom shelf is spoiling.",
                "Compressor hums normally, freezer works, fresh food compartment stays at room temperature.",
            ],
            "hi": [
                "मेरा फ्रिज चल रहा है और फ्रीजर ठंडा है, लेकिन नीचे का हिस्सा ठंडा नहीं हो रहा है।",
                "फ्रीजर में बर्फ जम रही है पर नीचे वाले खाने में ठंडक बिल्कुल नहीं है।",
            ],
            "hi-en": [
                "Mera fridge chal raha hai aur freezer barabar thanda hai, par niche cooling nahi ho rahi.",
                "Freezer mein ice jam rahi hai but niche ke section mein milk kharab ho raha hai.",
            ],
            "gu": [
                "મારું ફ્રિજ ચાલુ છે અને ફ્રીઝર બરાબર ઠંડું થાય છે, પણ નીચેના ભાગમાં ઠંડક નથી આવતી.",
                "ફ્રીઝરમાં બરફ જામે છે, પરંતુ નીચે શાકભાજી અને દૂધ ગરમ રહે છે.",
            ],
            "gu-en": [
                "Fridge ma cooling nathi thati, pan freezer barabar che.",
                "Freezer ma baraf jame che pan niche fridge section bilkul thando nathi thato.",
            ],
        },
        "base_symptoms": [
            "freezer_compartment_cold",
            "fresh_food_compartment_warm",
            "compressor_audible",
        ],
        "diagnostic_questions": [
            "Do you hear or feel cold air blowing from the vents inside the fresh-food section when the door switch is pressed?",
            "Do you see frost or ice buildup on the back interior wall of the freezer?",
            "When were the condenser coils at the back or bottom last cleaned?",
        ],
        "branches": [
            {
                "branch_id": "evaporator_frost_blockage",
                "user_answers": [
                    "No airflow at all from the lower vents even when I hold the door switch.",
                    "Yes, there is thick white frost covering the back panel of the freezer.",
                    "Coils were cleaned 6 months ago.",
                ],
                "extra_symptoms": ["blocked_air_vents", "thick_freezer_back_frost"],
                "confirmed_cause": "Defrost system failure (defrost heater, bimetal thermostat, or defrost sensor) causing ice-blocked air duct",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Failed defrost cycle causing ice buildup in evaporator duct",
                        "likelihood": "high",
                        "supporting_symptoms": ["freezer_compartment_cold", "fresh_food_compartment_warm", "thick_freezer_back_frost", "blocked_air_vents"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Resistance reading of defrost heater and thermal fuse (technician check)"],
                        "recommended_next_diagnostic_step": "Unplug the refrigerator for 12-24 hours with doors open to perform a safe full manual defrost and verify if airflow returns afterward.",
                    },
                    {
                        "cause": "Evaporator fan motor failure",
                        "likelihood": "medium",
                        "supporting_symptoms": ["freezer_compartment_cold", "fresh_food_compartment_warm", "blocked_air_vents"],
                        "contradicting_symptoms": ["thick_freezer_back_frost"],
                        "missing_evidence": ["Whether fan spins freely after ice melts"],
                        "recommended_next_diagnostic_step": "Listen for fan hum inside the freezer after manual defrost while door switch is depressed.",
                    },
                    {
                        "cause": "Refrigerant leak or weak compressor",
                        "likelihood": "low",
                        "supporting_symptoms": ["fresh_food_compartment_warm"],
                        "contradicting_symptoms": ["freezer_compartment_cold", "thick_freezer_back_frost"],
                        "missing_evidence": ["Freezer temperature measurement"],
                        "recommended_next_diagnostic_step": "Deprioritize unless freezer stops freezing after defrost.",
                    },
                ],
                "safe_next_action": "Unplug the refrigerator from the wall socket, move perishable food to a cooler, leave doors open for 16-24 hours with towels underneath to catch meltwater, then restart and observe airflow for 24 hours. If frost returns within a week, call a technician to test the defrost heater/sensor.",
                "safety_flags": ["none"],
                "escalation": False,
                "repairability": "user_safe_troubleshooting",
                "repair_cost_band": "$35-$110",
                "replace_cost_band": "$450-$850",
            },
            {
                "branch_id": "damper_or_fan_fault",
                "user_answers": [
                    "No cold air comes out of the bottom vents, and the freezer sounds completely silent inside.",
                    "No heavy frost on the freezer back wall.",
                    "Cleaned dust off the back coils recently.",
                ],
                "extra_symptoms": ["no_evaporator_fan_sound", "no_visible_frost"],
                "confirmed_cause": "Evaporator fan motor failure or stuck air damper",
                "confidence": "medium",
                "causes": [
                    {
                        "cause": "Evaporator fan motor stalled or failed",
                        "likelihood": "high",
                        "supporting_symptoms": ["freezer_compartment_cold", "fresh_food_compartment_warm", "no_evaporator_fan_sound"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Visual check of fan blade obstruction and motor continuity"],
                        "recommended_next_diagnostic_step": "Check if any food package is blocking the freezer fan grille; if clear, arrange technician inspection of the fan motor.",
                    },
                    {
                        "cause": "Stuck mechanical or motorized air damper",
                        "likelihood": "medium",
                        "supporting_symptoms": ["fresh_food_compartment_warm", "no_visible_frost"],
                        "contradicting_symptoms": ["no_evaporator_fan_sound"],
                        "missing_evidence": ["Confirmation whether fan blows inside freezer while lower vent stays shut"],
                        "recommended_next_diagnostic_step": "Verify the fridge dial is not set to minimum/off and check if the damper flap is stuck closed.",
                    },
                ],
                "safe_next_action": "Confirm the temperature dial for the fresh-food compartment was not accidentally turned to 0/Off and no frozen items block the freezer vents. Do not open internal electrical panels while plugged in; book a technician if the fan stays silent.",
                "safety_flags": ["live_electricity"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$60-$140",
                "replace_cost_band": "$450-$850",
            },
        ],
    },
    {
        "scenario_id": "fridge_no_cooling_clicking",
        "device_category": "Refrigerator",
        "model_variants": ["Single-door direct-cool 190L", "Double-door 280L", "unknown"],
        "descriptions": {
            "en": [
                "My refrigerator light turns on, nothing is cold, and I hear a click every few minutes from the back.",
                "Fridge stopped cooling overnight; it makes a faint buzz then a loud click and goes quiet.",
            ],
            "hi": [
                "फ्रिज की लाइट जल रही है लेकिन ठंडक नहीं है और पीछे से हर थोड़ी देर में कट-कट की आवाज़ आती है।",
            ],
            "hi-en": [
                "Fridge ki light on hai par bilkul thanda nahi ho raha, aur piche se click ki awaz aati hai.",
            ],
            "gu": [
                "ફ્રિજની લાઇટ ચાલુ છે પણ ઠંડક બિલકુલ નથી અને પાછળથી ટિક-ટિક અવાજ આવે છે.",
            ],
            "gu-en": [
                "Fridge ni light chalu che pan thandak bilkul nathi ane pachhal thi click avaj ave che.",
            ],
        },
        "base_symptoms": ["interior_light_on", "neither_section_cooling", "periodic_clicking_at_rear"],
        "diagnostic_questions": [
            "Was there a recent power outage or voltage fluctuation before this started?",
            "Is the black compressor dome at the back extremely hot to touch from a safe distance?",
            "Are the rear/side coils heavily coated in dust?",
        ],
        "branches": [
            {
                "branch_id": "start_relay_or_compressor",
                "user_answers": [
                    "Yes, power flickered multiple times last night.",
                    "The back area feels very warm and clicks every 3 minutes.",
                    "There is some dust near the bottom grille.",
                ],
                "extra_symptoms": ["post_voltage_surge", "compressor_overheating"],
                "confirmed_cause": "Failed compressor PTC start relay/overload protector or seized compressor",
                "confidence": "medium",
                "causes": [
                    {
                        "cause": "Faulty PTC start relay or thermal overload protector",
                        "likelihood": "high",
                        "supporting_symptoms": ["periodic_clicking_at_rear", "neither_section_cooling", "post_voltage_surge"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Relay shake/continuity test and compressor winding resistance"],
                        "recommended_next_diagnostic_step": "Unplug the fridge for 30 minutes, gently vacuum external dust around the rear grille, plug directly into a known-good wall outlet (avoid loose extension cords), and listen once.",
                    },
                    {
                        "cause": "Locked or burned-out compressor motor",
                        "likelihood": "medium",
                        "supporting_symptoms": ["periodic_clicking_at_rear", "compressor_overheating"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Amp draw measurement by technician"],
                        "recommended_next_diagnostic_step": "Have an appliance technician test compressor windings before replacing the relay.",
                    },
                ],
                "safe_next_action": "Unplug immediately to stop the compressor from overheating and tripping. Do not touch exposed compressor pins or splice power wires. Check wall voltage stability and schedule a technician to test the start relay vs. compressor.",
                "safety_flags": ["live_electricity"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$45-$260",
                "replace_cost_band": "$350-$750",
            }
        ],
    },
    {
        "scenario_id": "washer_no_drain_no_spin",
        "device_category": "Washing Machine",
        "model_variants": ["Front-load 7kg automatic", "Top-load 6.5kg automatic", "unknown"],
        "descriptions": {
            "en": [
                "My washing machine stopped mid-cycle with water still sitting in the drum and won't spin.",
                "Washer finishes washing but refuses to drain or spin the clothes dry.",
            ],
            "hi": [
                "मेरी वॉशिंग मशीन बीच में रुक गई है, ड्रम में पानी भरा है और स्पिन नहीं कर रही।",
            ],
            "hi-en": [
                "Washing machine mein paani bhara hua hai, drain nahi ho raha aur spin bhi nahi chal raha.",
            ],
            "gu": [
                "મારું વોશિંગ મશીન વચ્ચે જ અટકી ગયું છે, અંદર પાણી ભરેલું છે અને સ્પિન નથી થતું.",
            ],
            "gu-en": [
                "Washing machine ma pani bharelu che, drain nathi thatu ane spin pan nathi chaltu.",
            ],
        },
        "base_symptoms": ["standing_water_in_drum", "spin_cycle_aborted"],
        "diagnostic_questions": [
            "Is any error code flashing on the display (e.g., OE, E20, 5E, F21)?",
            "Do you hear a humming sound when it tries to drain, or complete silence?",
            "Have you checked the small coin-trap/drain filter door at the bottom front?",
        ],
        "branches": [
            {
                "branch_id": "clogged_coin_trap",
                "user_answers": [
                    "It shows a drain error code.",
                    "I hear a faint humming sound from the bottom.",
                    "I haven't cleaned the bottom filter in over a year.",
                ],
                "extra_symptoms": ["drain_pump_hums", "drain_error_code"],
                "confirmed_cause": "Clogged drain pump filter (coin trap) or kinked drain hose",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Blocked drain filter / coin trap (coins, lint, hairpins)",
                        "likelihood": "high",
                        "supporting_symptoms": ["standing_water_in_drum", "drain_pump_hums", "drain_error_code"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Visual inspection of drain filter housing"],
                        "recommended_next_diagnostic_step": "Unplug machine, place a shallow tray and towels under the lower front flap, slowly drain water via the emergency tube, and unscrew the coin trap to clear debris.",
                    },
                    {
                        "cause": "Kinked or blocked external drain hose",
                        "likelihood": "medium",
                        "supporting_symptoms": ["standing_water_in_drum", "drain_pump_hums"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Inspection of hose behind washer"],
                        "recommended_next_diagnostic_step": "Check the back hose for sharp bends or lint blockage at the standpipe.",
                    },
                    {
                        "cause": "Failed drain pump impeller or motor",
                        "likelihood": "low",
                        "supporting_symptoms": ["standing_water_in_drum"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Whether pump spins after debris is removed"],
                        "recommended_next_diagnostic_step": "Test Spin/Drain mode after cleaning the filter.",
                    },
                ],
                "safe_next_action": "Unplug the washer from power first. Place a flat pan and towels in front of the bottom service flap, drain residual water slowly using the small black emergency hose, then unscrew and clean the coin filter.",
                "safety_flags": ["none"],
                "escalation": False,
                "repairability": "simple_maintenance",
                "repair_cost_band": "$0-$20",
                "replace_cost_band": "$350-$650",
            },
            {
                "branch_id": "lid_lock_or_board",
                "user_answers": [
                    "No error code, just stops before spin.",
                    "Complete silence during drain/spin; no pump hum at all.",
                    "I cleaned the filter and it was completely empty.",
                ],
                "extra_symptoms": ["silent_drain_phase", "clean_drain_filter"],
                "confirmed_cause": "Failed door/lid lock switch, open pump winding, or PCB relay fault",
                "confidence": "medium",
                "causes": [
                    {
                        "cause": "Defective drain pump motor or broken harness wire",
                        "likelihood": "high",
                        "supporting_symptoms": ["standing_water_in_drum", "silent_drain_phase", "clean_drain_filter"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Voltage check at pump terminals"],
                        "recommended_next_diagnostic_step": "Have a technician test pump resistance and control board output.",
                    },
                    {
                        "cause": "Faulty door interlock / lid switch",
                        "likelihood": "medium",
                        "supporting_symptoms": ["spin_cycle_aborted"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Whether the door clicks/locks firmly at cycle start"],
                        "recommended_next_diagnostic_step": "Check if the door latch feels loose or fails to lock.",
                    },
                ],
                "safe_next_action": "Unplug the machine and bail out water manually with a cup so clothes do not sit damp. Do not force the door if locked with high water inside; schedule a technician to inspect the pump and door lock.",
                "safety_flags": ["live_electricity", "dangerous_mechanical"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$55-$150",
                "replace_cost_band": "$350-$650",
            },
        ],
    },
    {
        "scenario_id": "ac_not_cooling_weak_airflow",
        "device_category": "Air Conditioner",
        "model_variants": ["Split Inverter AC 1.5 Ton", "Window AC 1.5 Ton", "unknown"],
        "descriptions": {
            "en": [
                "My AC is running and blowing air, but the room never gets cool and airflow feels weak.",
                "Split AC blows warm air and there is water dripping from the indoor unit.",
            ],
            "hi": [
                "मेरा एसी चल रहा है लेकिन हवा कम आ रही है और कमरा ठंडा नहीं हो रहा।",
            ],
            "hi-en": [
                "AC chal raha hai par hawa bahut slow aa rahi hai aur cooling bilkul kam hai.",
            ],
            "gu": [
                "મારું એસી ચાલુ છે પણ હવા ધીમી આવે છે અને રૂમ ઠંડો નથી થતો.",
            ],
            "gu-en": [
                "AC chalu che pan hawa ochhi ave che ane room thando nathi thato.",
            ],
        },
        "base_symptoms": ["indoor_blower_running", "insufficient_room_cooling"],
        "diagnostic_questions": [
            "When did you last wash the indoor mesh air filters?",
            "Is the outdoor unit fan spinning and can you hear the outdoor compressor running?",
            "Do you see ice on the indoor cooling coils or copper pipes outside?",
        ],
        "branches": [
            {
                "branch_id": "dirty_filters_coils",
                "user_answers": [
                    "I haven't cleaned the indoor filters in 6 months.",
                    "Outdoor fan and compressor are running.",
                    "There is a thin layer of ice on the indoor coils.",
                ],
                "extra_symptoms": ["clogged_air_filters", "indoor_coil_icing", "outdoor_unit_running"],
                "confirmed_cause": "Severely clogged indoor filters/evaporator fins restricting airflow and causing coil freeze-up",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Blocked air filters and dirty blower wheel causing evaporator freeze-up",
                        "likelihood": "high",
                        "supporting_symptoms": ["insufficient_room_cooling", "clogged_air_filters", "indoor_coil_icing"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Cooling performance after filter wash and thaw"],
                        "recommended_next_diagnostic_step": "Turn AC off (or run Fan-only mode for 2 hours to thaw), wash indoor mesh filters with plain water, dry completely, and retest.",
                    },
                    {
                        "cause": "Low refrigerant charge causing evaporator frost",
                        "likelihood": "medium",
                        "supporting_symptoms": ["insufficient_room_cooling", "indoor_coil_icing"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Manifold pressure gauge check after coil cleaning"],
                        "recommended_next_diagnostic_step": "If ice returns even with clean filters and normal airflow, call an HVAC technician to leak-test and recharge.",
                    },
                ],
                "safe_next_action": "Switch the AC off at the breaker, open the front indoor cover, slide out the mesh filters, rinse gently with water, let them air dry, and wait 2 hours for coil ice to melt before turning back on. Never tamper with copper refrigerant lines.",
                "safety_flags": ["refrigerant"],
                "escalation": False,
                "repairability": "simple_maintenance",
                "repair_cost_band": "$0-$35",
                "replace_cost_band": "$450-$900",
            },
            {
                "branch_id": "refrigerant_leak_or_outdoor_cap",
                "user_answers": [
                    "Filters are spotless, cleaned last week.",
                    "Outdoor fan spins slowly or stops after 10 seconds, or pipes show frost near the valve.",
                    "Airflow inside is strong, just not cold.",
                ],
                "extra_symptoms": ["clean_filters", "strong_indoor_airflow", "outdoor_fault_or_pipe_frost"],
                "confirmed_cause": "Refrigerant leak or failed outdoor compressor/capacitor/inverter board",
                "confidence": "medium",
                "causes": [
                    {
                        "cause": "Refrigerant leak at flare joints or condenser coil",
                        "likelihood": "high",
                        "supporting_symptoms": ["insufficient_room_cooling", "clean_filters", "strong_indoor_airflow", "outdoor_fault_or_pipe_frost"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Nitrogen pressure leak test by certified technician"],
                        "recommended_next_diagnostic_step": "Book an HVAC technician to inspect flare nuts for oil stains and perform a pressure leak test.",
                    },
                    {
                        "cause": "Failed outdoor run capacitor or inverter PCB",
                        "likelihood": "medium",
                        "supporting_symptoms": ["outdoor_fault_or_pipe_frost", "insufficient_room_cooling"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Capacitance/error LED diagnostics on outdoor unit"],
                        "recommended_next_diagnostic_step": "Check if the outdoor unit blinks an error code and share it with the technician.",
                    },
                ],
                "safe_next_action": "Turn off the AC to prevent compressor damage. Do not open the outdoor electrical box or touch pressurized refrigerant valves—schedule a certified HVAC technician.",
                "safety_flags": ["high_voltage", "refrigerant"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$70-$240",
                "replace_cost_band": "$450-$900",
            },
        ],
    },
    {
        "scenario_id": "microwave_runs_no_heat",
        "device_category": "Microwave",
        "model_variants": ["Solo 20L microwave", "Convection 28L microwave", "unknown"],
        "descriptions": {
            "en": [
                "My microwave turntable spins and the light comes on, but food stays completely cold.",
                "Microwave counts down normally and beeps, yet water doesn't even get lukewarm.",
            ],
            "hi": [
                "माइक्रोवेव की प्लेट घूमती है और लाइट भी जलती है, लेकिन खाना बिल्कुल गर्म नहीं होता।",
            ],
            "hi-en": [
                "Microwave chal raha hai, light aur turntable on hai, par khana garam nahi ho raha.",
            ],
            "gu": [
                "માઇક્રોવેવ ફરે છે અને લાઇટ પણ ચાલુ છે, પણ અંદર મૂકેલું પાણી ગરમ નથી થતું.",
            ],
            "gu-en": [
                "Microwave fere che ane light chalu che, pan khavanu bilkul garam nathi thatu.",
            ],
        },
        "base_symptoms": ["turntable_spins", "cavity_light_on", "zero_heating"],
        "diagnostic_questions": [
            "Do you hear any unusual loud buzzing/humming or smell burning when it runs?",
            "Was any metal foil or empty-run incident right before it stopped heating?",
            "Is the microwave accidentally set to 'Defrost' or '0% power' / 'Grill-only' mode?",
        ],
        "branches": [
            {
                "branch_id": "hv_circuit_failure",
                "user_answers": [
                    "No burning smell, just sounds slightly quieter than usual.",
                    "No metal inside, it just stopped heating today.",
                    "Yes, I confirmed it is on 100% High microwave power.",
                ],
                "extra_symptoms": ["confirmed_high_power_mode", "no_magnetron_hum"],
                "confirmed_cause": "High-voltage circuit failure (magnetron, HV diode, HV capacitor, or HV fuse)",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Failed magnetron or high-voltage diode/fuse",
                        "likelihood": "high",
                        "supporting_symptoms": ["turntable_spins", "zero_heating", "confirmed_high_power_mode", "no_magnetron_hum"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Professional bench testing of HV transformer secondary and magnetron"],
                        "recommended_next_diagnostic_step": "Unplug the microwave and take it to an appliance repair shop; DO NOT open the outer metal casing.",
                    },
                    {
                        "cause": "Defective door microswitch failing to energize HV transformer",
                        "likelihood": "medium",
                        "supporting_symptoms": ["turntable_spins", "zero_heating"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Continuity test of primary/monitor door switches"],
                        "recommended_next_diagnostic_step": "Check externally that the door latches cleanly without sagging; leave internal switch testing to a technician.",
                    },
                ],
                "safe_next_action": "CRITICAL SAFETY WARNING: Never remove a microwave's outer casing. The internal high-voltage capacitor can hold a lethal charge (~2,000-4,000V) even after unplugging. Verify externally that the power mode is High and the door closes flush, then unplug and seek professional repair or replacement.",
                "safety_flags": ["high_voltage"],
                "escalation": True,
                "repairability": "potential_replacement",
                "repair_cost_band": "$65-$130",
                "replace_cost_band": "$80-$180",
            }
        ],
    },
    {
        "scenario_id": "laptop_overheating_shutdown",
        "device_category": "Laptop",
        "model_variants": ["15-inch consumer laptop (3+ yrs)", "Gaming laptop", "unknown"],
        "descriptions": {
            "en": [
                "My laptop fan screams loudly, the keyboard gets very hot, and it suddenly shuts off during video calls.",
                "Laptop turns off without warning after 15 minutes of use and feels burning hot underneath.",
            ],
            "hi": [
                "मेरा लैपटॉप बहुत गर्म हो जाता है, पंखा तेज आवाज़ करता है और अचानक बंद हो जाता है।",
            ],
            "hi-en": [
                "Laptop bahut garam ho raha hai, fan full speed pe awaz karta hai aur achanak off ho jata hai.",
            ],
            "gu": [
                "મારું લેપટોપ બહુ ગરમ થઈ જાય છે, પંખો જોરથી અવાજ કરે છે અને અચાનક બંધ થઈ જાય છે.",
            ],
            "gu-en": [
                "Laptop bahu garam thai jay che, fan jor thi avaj kare che ane achanak bandh thai jay che.",
            ],
        },
        "base_symptoms": ["high_chassis_temperature", "loud_fan_noise", "sudden_thermal_shutdown"],
        "diagnostic_questions": [
            "Do you usually use the laptop on a bed, pillow, or blanket rather than a hard flat desk?",
            "Can you feel strong warm air coming out of the exhaust vents, or is the fan loud with barely any airflow?",
            "When were the internal vents last cleaned of dust?",
        ],
        "branches": [
            {
                "branch_id": "clogged_heatsink_dried_paste",
                "user_answers": [
                    "Sometimes on a bed, and on a desk too—it shuts off on both.",
                    "Fan is super loud, but almost no air comes out of the side vent.",
                    "Never cleaned in 3 years.",
                ],
                "extra_symptoms": ["weak_exhaust_airflow", "multi_year_dust_buildup"],
                "confirmed_cause": "Dust-clogged cooling fins and/or dried thermal paste causing CPU thermal trip",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Lint mat blocking heatsink exhaust fins",
                        "likelihood": "high",
                        "supporting_symptoms": ["high_chassis_temperature", "loud_fan_noise", "weak_exhaust_airflow", "sudden_thermal_shutdown"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Visual inspection of heatsink fin grid"],
                        "recommended_next_diagnostic_step": "Move laptop onto a hard flat surface, shut down, and inspect vents with a flashlight for lint buildup.",
                    },
                    {
                        "cause": "Degraded thermal paste between CPU/GPU and heatsink",
                        "likelihood": "high",
                        "supporting_symptoms": ["high_chassis_temperature", "multi_year_dust_buildup"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Idle vs. load CPU core temperatures"],
                        "recommended_next_diagnostic_step": "Have a technician clean the heatsink and reapply fresh thermal paste if temperatures exceed 90C after dust removal.",
                    },
                ],
                "safe_next_action": "Back up important files immediately. Use the laptop only on a hard flat desk (never soft bedding), shut it down completely, and clear visible vent dust externally using short bursts of compressed air while holding fan blades still if accessible—or have a repair shop do a full internal clean and repaste.",
                "safety_flags": ["hazardous_battery"],
                "escalation": False,
                "repairability": "user_safe_troubleshooting",
                "repair_cost_band": "$20-$55",
                "replace_cost_band": "$450-$950",
            }
        ],
    },
    {
        "scenario_id": "smartphone_swollen_battery",
        "device_category": "Smartphone",
        "model_variants": ["Android 5G phone (2.5 yrs)", "Compact smartphone", "unknown"],
        "descriptions": {
            "en": [
                "The back cover of my phone is lifting up and the screen looks slightly pushed out on one side.",
                "My phone battery drains from 50% to 0% in minutes and the back panel has a bulge.",
            ],
            "hi": [
                "मेरे फोन का पीछे का कवर फूलकर ऊपर उठ रहा है और बैटरी बहुत जल्दी खत्म होती है।",
            ],
            "hi-en": [
                "Mere phone ka back panel phool raha hai aur screen side se uth rahi hai.",
            ],
            "gu": [
                "મારા ફોનનું પાછળનું કવર ફૂલી ગયું છે અને સ્ક્રીન એક બાજુથી ઊંચી થઈ ગઈ છે.",
            ],
            "gu-en": [
                "Mara phone nu back cover fuli gayu che ane screen ek side thi uchi thai gai che.",
            ],
        },
        "base_symptoms": ["chassis_bulging", "screen_or_back_lifting"],
        "diagnostic_questions": [
            "Is the phone currently plugged into a charger?",
            "Does the bulge feel soft/spongy or is the battery getting warm even when idle?",
        ],
        "branches": [
            {
                "branch_id": "swollen_li_ion",
                "user_answers": [
                    "Yes, I left it charging on my desk.",
                    "Yes, the back feels slightly puffy and warm.",
                ],
                "extra_symptoms": ["battery_warm_while_charging", "rapid_discharge"],
                "confirmed_cause": "Swollen / degraded lithium-ion battery (fire and rupture hazard)",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Lithium-ion battery gas buildup (thermal/chemical degradation)",
                        "likelihood": "high",
                        "supporting_symptoms": ["chassis_bulging", "screen_or_back_lifting", "battery_warm_while_charging"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Internal battery inspection by trained technician"],
                        "recommended_next_diagnostic_step": "Immediately stop charging and power off the phone.",
                    }
                ],
                "safe_next_action": "HAZARD ALERT: Unplug the charger right away, power the phone completely off, and place it on a non-flammable surface (tile/metal) away from curtains or heat. NEVER press, tape down, heat, or puncture a swollen battery. Take it to an authorized service center or e-waste/repair technician for safe battery replacement.",
                "safety_flags": ["hazardous_battery"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$30-$85",
                "replace_cost_band": "$250-$700",
            }
        ],
    },
    {
        "scenario_id": "gas_stove_smell_yellow_flame",
        "device_category": "Gas Stove / Hob",
        "model_variants": ["3-burner glass-top LPG stove", "4-burner built-in gas hob", "unknown"],
        "descriptions": {
            "en": [
                "I smell cooking gas near my stove even when all knobs are turned off.",
                "There is a faint gas odor around the stove pipe and the burner keeps making popping sounds.",
            ],
            "hi": [
                "गैस स्टोव के सारे नॉब बंद होने के बाद भी पास में गैस की बदबू आ रही है।",
            ],
            "hi-en": [
                "Gas stove ke sab knob band hai phir bhi gas ki smell aa rahi hai.",
            ],
            "gu": [
                "ગેસ સ્ટવના બધા નોબ બંધ હોવા છતાં નજીકમાં ગેસની વાસ આવે છે.",
            ],
            "gu-en": [
                "Gas stove na badha knob bandh che chhata gas ni vas ave che.",
            ],
        },
        "base_symptoms": ["unburned_gas_odor", "knobs_in_off_position"],
        "diagnostic_questions": [
            "Is the gas smell coming continuously near the regulator/hose or only when a burner knob is turned?",
            "Are windows currently open and all flames/switches kept off?",
        ],
        "branches": [
            {
                "branch_id": "active_gas_leak",
                "user_answers": [
                    "I smell it continuously near the back hose and regulator.",
                    "I haven't opened the windows yet.",
                ],
                "extra_symptoms": ["continuous_leak_odor"],
                "confirmed_cause": "Potential LPG/natural gas leak at hose, regulator, or valve seal",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Cracked gas hose, loose regulator O-ring, or leaking internal valve",
                        "likelihood": "high",
                        "supporting_symptoms": ["unburned_gas_odor", "knobs_in_off_position", "continuous_leak_odor"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Certified technician soap/manometer leak test"],
                        "recommended_next_diagnostic_step": "Evacuate/ventilate immediately and shut off the main cylinder/line valve.",
                    }
                ],
                "safe_next_action": "EMERGENCY SAFETY PROTOCOL: Do NOT touch any electrical switches, lighters, matches, or phone flashlights near the stove. Immediately turn OFF the gas cylinder regulator/main shutoff valve, open all doors and windows wide, leave the room if odor is strong, and call your gas supplier emergency line or a certified gas technician.",
                "safety_flags": ["gas_leak"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$15-$60",
                "replace_cost_band": "$70-$220",
            }
        ],
    },
    {
        "scenario_id": "ro_water_purifier_low_flow",
        "device_category": "Water Purifier (RO)",
        "model_variants": ["Under-sink RO+UV 8L", "Wall-mount RO+TDS purifier", "unknown"],
        "descriptions": {
            "en": [
                "My RO water purifier takes hours to fill the tank and purified water barely trickles out.",
                "RO reject pipe runs fast, but clean drinking water flow is almost zero.",
            ],
            "hi": [
                "मेरे आरओ प्यूरीफायर से साफ पानी बहुत धीरे बूंद-बूंद करके आ रहा है।",
            ],
            "hi-en": [
                "RO purifier se clean water flow bahut slow ho gaya hai, tank bharne mein ghante lagte hai.",
            ],
            "gu": [
                "મારા આરઓ વોટર પ્યુરિફાયરમાંથી ચોખ્ખું પાણી બહુ ધીમે ટપકે છે.",
            ],
            "gu-en": [
                "RO purifier mathi chokkhu pani bahu dhime ave che, tank bharata kalako lage che.",
            ],
        },
        "base_symptoms": ["very_low_permeate_flow", "slow_tank_fill"],
        "diagnostic_questions": [
            "How many months has it been since the sediment, carbon, and RO membrane filters were changed?",
            "Is the incoming tap water pressure normal and is the reject (waste) water flowing strongly or barely dripping?",
            "Does the booster pump vibrate/run quietly or make loud rattling noises?",
        ],
        "branches": [
            {
                "branch_id": "clogged_filters_or_membrane",
                "user_answers": [
                    "Filters haven't been changed in over 14 months.",
                    "Tap water pressure is good, and waste water flows fine.",
                    "Pump vibrates normally.",
                ],
                "extra_symptoms": ["overdue_filter_service", "normal_reject_flow", "pump_running_normal"],
                "confirmed_cause": "Fouled sediment/carbon pre-filters or scaled RO membrane",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Clogged sediment/carbon pre-filters and scaled RO membrane",
                        "likelihood": "high",
                        "supporting_symptoms": ["very_low_permeate_flow", "overdue_filter_service", "normal_reject_flow"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["TDS meter reading and pre-filter pressure check"],
                        "recommended_next_diagnostic_step": "Check input TDS and replace the sediment + pre-carbon cartridges first; replace RO membrane if output remains slow or TDS rises.",
                    },
                    {
                        "cause": "Weakening RO booster pump pressure",
                        "likelihood": "low",
                        "supporting_symptoms": ["very_low_permeate_flow"],
                        "contradicting_symptoms": ["pump_running_normal"],
                        "missing_evidence": ["Pump PSI gauge test"],
                        "recommended_next_diagnostic_step": "Test flow after new pre-filters before suspecting the pump.",
                    },
                ],
                "safe_next_action": "Turn off the unit power and shut the feed water valve. Replace overdue sediment and carbon pre-filters (or book routine annual filter service) and flush the new carbon filter before reconnecting the RO membrane.",
                "safety_flags": ["none"],
                "escalation": False,
                "repairability": "simple_maintenance",
                "repair_cost_band": "$20-$65",
                "replace_cost_band": "$120-$280",
            }
        ],
    },
    {
        "scenario_id": "ceiling_fan_slow_hum",
        "device_category": "Ceiling Fan",
        "model_variants": ["Standard AC induction ceiling fan", "BLDC remote ceiling fan", "unknown"],
        "descriptions": {
            "en": [
                "My ceiling fan spins very slowly even at top regulator speed and makes a humming sound.",
                "Ceiling fan barely moves air now, though it spins freely if I push it with power off.",
            ],
            "hi": [
                "छत का पंखा फुल स्पीड पर भी बहुत धीरे घूम रहा है और गुनगुनाने की आवाज़ कर रहा है।",
            ],
            "hi-en": [
                "Ceiling fan full speed par bhi bahut slow ghoom raha hai aur humming awaz karta hai.",
            ],
            "gu": [
                "છતનો પંખો ફુલ સ્પીડ પર પણ બહુ ધીમે ફરે છે અને ગણગણાટ અવાજ કરે છે.",
            ],
            "gu-en": [
                "Ceiling fan full speed par pan bahu dhime fare che ane avaj kare che.",
            ],
        },
        "base_symptoms": ["very_slow_rotation_at_max", "motor_hum"],
        "diagnostic_questions": [
            "Is this a standard wall-regulator fan or a BLDC remote-controlled fan?",
            "When power is switched off, do the blades spin smoothly by hand or feel stiff/gritty?",
            "Does it speed up if you turn the wall dimmer/regulator to full?",
        ],
        "branches": [
            {
                "branch_id": "weak_start_capacitor",
                "user_answers": [
                    "Standard AC fan with a wall regulator.",
                    "Blades spin completely freely when off.",
                    "Even at full speed on the regulator it is very slow.",
                ],
                "extra_symptoms": ["free_bearing_spin", "ac_induction_type"],
                "confirmed_cause": "Degraded fan capacitor (typically 2.25uF-2.5uF) or failing step regulator",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Weakened AC motor run capacitor",
                        "likelihood": "high",
                        "supporting_symptoms": ["very_slow_rotation_at_max", "motor_hum", "free_bearing_spin", "ac_induction_type"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Capacitance measurement or capacitor swap test"],
                        "recommended_next_diagnostic_step": "Turn off the main room breaker and have an electrician replace the inexpensive run capacitor with the exact rated uF value.",
                    },
                    {
                        "cause": "Faulty wall speed regulator dropping voltage",
                        "likelihood": "medium",
                        "supporting_symptoms": ["very_slow_rotation_at_max"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Voltage output check at regulator"],
                        "recommended_next_diagnostic_step": "Have an electrician verify regulator output if a new capacitor does not restore speed.",
                    },
                ],
                "safe_next_action": "Switch the fan off to avoid overheating the motor windings. Because ceiling fans are hardwired to 230V/120V mains and require working at height, turn off the circuit breaker and let an electrician swap the capacitor safely.",
                "safety_flags": ["live_electricity"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$5-$20",
                "replace_cost_band": "$35-$95",
            }
        ],
    },
    {
        "scenario_id": "mixer_grinder_trips_overload",
        "device_category": "Mixer / Grinder",
        "model_variants": ["750W kitchen mixer grinder", "500W wet/dry grinder", "unknown"],
        "descriptions": {
            "en": [
                "My mixer grinder suddenly stopped mid-grinding and now won't turn on at all.",
                "Mixer stopped while grinding thick batter and feels warm at the base.",
            ],
            "hi": [
                "मसाला पीसते समय मिक्सर ग्राइंडर अचानक बंद हो गया और अब बिल्कुल चालू नहीं हो रहा।",
            ],
            "hi-en": [
                "Mixer grinder chalte chalte achanak bandh ho gaya aur ab on nahi ho raha.",
            ],
            "gu": [
                "મસાલા પીસતી વખતે મિક્સર ગ્રાઇન્ડર અચાનક બંધ થઈ ગયું અને હવે ચાલુ નથી થતું.",
            ],
            "gu-en": [
                "Mixer grinder chalta chalta bandh thai gayu ane have chalu nathi thatu.",
            ],
        },
        "base_symptoms": ["sudden_stop_under_load", "no_response_on_switch"],
        "diagnostic_questions": [
            "Have you checked underneath the mixer base for a small red or black reset button?",
            "Was there any burnt plastic smell or smoke before it stopped?",
            "Do the jar blades turn freely by hand when removed from the base?",
        ],
        "branches": [
            {
                "branch_id": "thermal_overload_tripped",
                "user_answers": [
                    "Oh! There is a red button underneath that popped out.",
                    "No smoke or burning smell, just warm.",
                    "Yes, the jar blades turn smoothly when empty.",
                ],
                "extra_symptoms": ["overload_button_popped_out", "no_burning_smell", "free_jar_blades"],
                "confirmed_cause": "Tripped thermal overload protector due to heavy load",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Thermal overload protector tripped to save motor",
                        "likelihood": "high",
                        "supporting_symptoms": ["sudden_stop_under_load", "overload_button_popped_out", "no_burning_smell"],
                        "contradicting_symptoms": [],
                        "missing_evidence": [],
                        "recommended_next_diagnostic_step": "Unplug, let the motor cool 15-20 minutes, press the red reset button firmly until it clicks, reduce batch size/add water, and test.",
                    }
                ],
                "safe_next_action": "Unplug the mixer, wait 15-20 minutes for the motor to cool completely, press the red overload reset button on the bottom until it clicks in, lighten the jar load, and test briefly.",
                "safety_flags": ["none"],
                "escalation": False,
                "repairability": "simple_maintenance",
                "repair_cost_band": "$0",
                "replace_cost_band": "$40-$110",
            },
            {
                "branch_id": "seized_jar_bush_or_motor_burn",
                "user_answers": [
                    "I pressed the red button after cooling and it still won't start or smells burnt.",
                    "Yes, there was a sharp electrical burning smell.",
                    "The jar blade is jammed tight and barely turns.",
                ],
                "extra_symptoms": ["electrical_burning_smell", "seized_jar_coupler"],
                "confirmed_cause": "Seized jar bearing/bush overheating and damaging motor windings or carbon brushes",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Burned armature/field winding triggered by seized jar bush",
                        "likelihood": "high",
                        "supporting_symptoms": ["electrical_burning_smell", "seized_jar_coupler", "no_response_on_switch"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Motor winding continuity check"],
                        "recommended_next_diagnostic_step": "Stop using the jammed jar and have a small-appliance technician inspect motor brushes vs. winding damage.",
                    }
                ],
                "safe_next_action": "Keep the unit unplugged—do not repeatedly force a smelling motor. Have an appliance technician check if only the carbon brushes and jar bush need replacement, or if the motor rewind cost exceeds buying a new unit.",
                "safety_flags": ["live_electricity"],
                "escalation": True,
                "repairability": "expensive_repair",
                "repair_cost_band": "$25-$55",
                "replace_cost_band": "$40-$100",
            },
        ],
    },
    {
        "scenario_id": "geyser_no_hot_water_or_tripping",
        "device_category": "Water Heater / Geyser",
        "model_variants": ["15L vertical storage geyser", "25L storage water heater", "unknown"],
        "descriptions": {
            "en": [
                "My electric geyser power light turns on, or trips my bathroom MCB breaker after 5 minutes.",
                "Storage water heater doesn't heat water anymore even though the indicator light glows.",
            ],
            "hi": [
                "गीजर चालू करने के कुछ ही मिनट में बाथरूम की एमसीबी ट्रिप हो जाती है।",
            ],
            "hi-en": [
                "Geyser on karne ke 5 minute baad MCB trip ho jati hai aur paani garam nahi hota.",
            ],
            "gu": [
                "ગીઝર ચાલુ કર્યા પછી થોડી વારમાં MCB ટ્રીપ થઈ જાય છે.",
            ],
            "gu-en": [
                "Geyser chalu karya pachi thodi var ma MCB trip thai jay che.",
            ],
        },
        "base_symptoms": ["water_not_heating", "breaker_trips_or_cutoff"],
        "diagnostic_questions": [
            "Does the wall MCB/RCCB trip immediately when switched on, or after a few minutes of heating?",
            "Do you notice any water dripping from the bottom gasket or the pressure relief valve?",
        ],
        "branches": [
            {
                "branch_id": "earth_leakage_heating_element",
                "user_answers": [
                    "The RCCB/MCB trips immediately or within 2 minutes of turning it on.",
                    "A little rusty water is dripping from the bottom cover.",
                ],
                "extra_symptoms": ["rccb_trip", "bottom_rusty_drip"],
                "confirmed_cause": "Earth leakage from cracked/scaled heating element or internal tank corrosion",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Shorted/leaking immersion heating element",
                        "likelihood": "high",
                        "supporting_symptoms": ["rccb_trip", "water_not_heating"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Megger/insulation resistance test of element"],
                        "recommended_next_diagnostic_step": "Keep the geyser breaker OFF and hire a technician to test element insulation and inspect for tank rust.",
                    },
                    {
                        "cause": "Corroded inner tank leaking onto wiring",
                        "likelihood": "medium",
                        "supporting_symptoms": ["bottom_rusty_drip", "rccb_trip"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Inspection inside lower service cover"],
                        "recommended_next_diagnostic_step": "If water is leaking from the tank seam itself rather than the gasket, replace the geyser.",
                    },
                ],
                "safe_next_action": "SAFETY CRITICAL: Leave the geyser switch and MCB OFF—water + earth leakage poses a severe electrocution risk. Do NOT bypass the RCCB/ELCB or touch wet metal plumbing while powered. Call a qualified technician.",
                "safety_flags": ["live_electricity", "thermal_pressure"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$30-$75",
                "replace_cost_band": "$110-$240",
            }
        ],
    },
    {
        "scenario_id": "car_no_crank_clicking",
        "device_category": "Car / Two-Wheeler",
        "model_variants": ["Petrol hatchback car", "125cc commuter scooter", "unknown"],
        "descriptions": {
            "en": [
                "When I turn the car key, the dashboard flickers and I hear rapid clicking, but the engine won't crank.",
                "My car won't start this morning; lights dim completely and it just clicks.",
            ],
            "hi": [
                "कार की चाबी घुमाने पर डैशबोर्ड की लाइट टिमटिमाती है और कट-कट की आवाज़ आती है, इंजन स्टार्ट नहीं होता।",
            ],
            "hi-en": [
                "Car start nahi ho rahi, key ghumane par bas click-click awaz aati hai aur dashboard light dim ho jati hai.",
            ],
            "gu": [
                "કારની ચાવી ફેરવતા ડેશબોર્ડની લાઇટ ઝબૂકે છે અને ટિક-ટિક અવાજ આવે છે, એન્જિન ચાલુ નથી થતું.",
            ],
            "gu-en": [
                "Car start nathi thati, chavi fervata click-click avaj ave che ane light dim thai jay che.",
            ],
        },
        "base_symptoms": ["rapid_clicking_on_ignition", "dimming_dashboard_lights", "engine_no_crank"],
        "diagnostic_questions": [
            "Were headlights or cabin lights accidentally left on, or has the car sat unused for days?",
            "How old is the 12V battery and do the battery terminals have white/green crusty corrosion?",
            "Do the headlights turn on brightly, or are they very dim/yellow?",
        ],
        "branches": [
            {
                "branch_id": "discharged_or_dead_12v_battery",
                "user_answers": [
                    "Yes, the car sat parked for 10 days and the battery is nearly 4 years old.",
                    "There is some white powder around one battery clamp.",
                    "Headlights are very dim.",
                ],
                "extra_symptoms": ["dim_headlights", "battery_terminal_corrosion", "aged_12v_battery"],
                "confirmed_cause": "Discharged or end-of-life 12V starter battery (or high-resistance corroded terminal)",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Weak or discharged 12V battery",
                        "likelihood": "high",
                        "supporting_symptoms": ["rapid_clicking_on_ignition", "dimming_dashboard_lights", "dim_headlights", "aged_12v_battery"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Resting voltage and load test (>12.4V resting)"],
                        "recommended_next_diagnostic_step": "Test battery voltage or safely jump-start following the owner's manual sequence, then get a free load test at a battery shop.",
                    },
                    {
                        "cause": "Loose or corroded battery terminal clamps",
                        "likelihood": "medium",
                        "supporting_symptoms": ["battery_terminal_corrosion", "rapid_clicking_on_ignition"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Clamp tightness check"],
                        "recommended_next_diagnostic_step": "With ignition OFF, ensure clamps aren't loose; clean corrosion carefully wearing gloves and eye protection.",
                    },
                    {
                        "cause": "Faulty starter motor or alternator charging issue",
                        "likelihood": "low",
                        "supporting_symptoms": ["engine_no_crank"],
                        "contradicting_symptoms": ["dim_headlights"],
                        "missing_evidence": ["Charging voltage (~13.8-14.4V) while engine runs"],
                        "recommended_next_diagnostic_step": "Have alternator output checked after jump-starting so a new battery isn't drained again.",
                    },
                ],
                "safe_next_action": "Verify the gear is in Park/Neutral with parking brake engaged. Check if terminal clamps are visibly loose (do not touch metal tools across positive and negative posts!). Arrange a proper jump-start or roadside battery load test.",
                "safety_flags": ["hazardous_battery"],
                "escalation": False,
                "repairability": "user_safe_troubleshooting",
                "repair_cost_band": "$50-$130",
                "replace_cost_band": "$15000+",
            }
        ],
    },
    {
        "scenario_id": "inverter_ups_short_backup",
        "device_category": "Inverter / UPS",
        "model_variants": ["Home sine-wave inverter + 150Ah battery", "Desktop 600VA UPS", "unknown"],
        "descriptions": {
            "en": [
                "When power goes out, my home inverter beeps low-battery and shuts down within 5 minutes.",
                "My PC UPS immediately drops power during a blackout even though it says charged.",
            ],
            "hi": [
                "लाइट जाते ही इन्वर्टर 5 मिनट में लो-बैटरी बीप करके बंद हो जाता है।",
            ],
            "hi-en": [
                "Light jate hi inverter 5 minute mein low battery beep dekar off ho jata hai.",
            ],
            "gu": [
                "લાઇટ જતાં જ ઇન્વર્ટર 5 મિનિટમાં લો-બેટરી બીપ આપીને બંધ થઈ જાય છે.",
            ],
            "gu-en": [
                "Light jata j inverter 5 minute ma low battery beep kari ne bandh thai jay che.",
            ],
        },
        "base_symptoms": ["very_short_backup_runtime", "immediate_low_battery_alarm"],
        "diagnostic_questions": [
            "How old is the inverter/UPS battery?",
            "For a tubular/lead-acid home battery, are the electrolyte water levels below the min mark on the floats?",
            "Was a heavy appliance (heater, iron, microwave) plugged into the inverter circuit?",
        ],
        "branches": [
            {
                "branch_id": "sulfated_or_dry_battery",
                "user_answers": [
                    "The battery is 4.5 years old.",
                    "Two of the six float indicators have dropped all the way down.",
                    "Only 2 fans and 3 LED bulbs are running.",
                ],
                "extra_symptoms": ["low_electrolyte_level", "old_battery_4plus_years", "normal_light_load"],
                "confirmed_cause": "End-of-life sulfated battery / dry cells reducing capacity",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Aged/sulfated battery unable to hold capacity",
                        "likelihood": "high",
                        "supporting_symptoms": ["very_short_backup_runtime", "old_battery_4plus_years", "low_electrolyte_level"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Specific gravity hydrometer check / load test"],
                        "recommended_next_diagnostic_step": "Top up only with distilled water (never tap water or acid) if cells are low; if capacity stays poor on a 4+ year battery, replace the battery.",
                    },
                    {
                        "cause": "Inverter charging stage not delivering full charge",
                        "likelihood": "low",
                        "supporting_symptoms": ["very_short_backup_runtime"],
                        "contradicting_symptoms": ["old_battery_4plus_years"],
                        "missing_evidence": ["Charging voltage measurement across terminals"],
                        "recommended_next_diagnostic_step": "Have the technician verify charging voltage when installing a new battery.",
                    },
                ],
                "safe_next_action": "Switch the inverter OFF at the mains before inspecting the battery externally. Wear gloves and eye protection if topping up strictly with distilled water; do not open sealed SMF UPS batteries or inhale fumes, and avoid open flames near lead-acid batteries.",
                "safety_flags": ["hazardous_battery", "live_electricity"],
                "escalation": False,
                "repairability": "potential_replacement",
                "repair_cost_band": "$110-$190",
                "replace_cost_band": "$160-$280",
            }
        ],
    },
    {
        "scenario_id": "induction_cooktop_e_error",
        "device_category": "Induction Cooktop",
        "model_variants": ["2000W tabletop induction stove", "unknown"],
        "descriptions": {
            "en": [
                "My induction cooktop turns on, beeps E0, and won't heat my pan.",
                "Induction stove shuts down with an overheating error after 3 minutes of boiling.",
            ],
            "hi": [
                "मेरा इंडक्शन कुकटॉप E0 दिखा रहा है और बर्तन गर्म नहीं हो रहा।",
            ],
            "hi-en": [
                "Induction stove par E0 error aa raha hai aur pan garam nahi ho raha.",
            ],
            "gu": [
                "મારા ઇન્ડક્શન કુકટોપ પર E0 એરર આવે છે અને વાસણ ગરમ નથી થતું.",
            ],
            "gu-en": [
                "Induction stove par E0 error ave che ane vasan garam nathi thatu.",
            ],
        },
        "base_symptoms": ["cooktop_displays_error", "pan_not_heating"],
        "diagnostic_questions": [
            "Does a refrigerator magnet stick firmly to the bottom of the cookware you are using?",
            "Is the cooling fan underneath spinning and are the bottom/rear air vents unobstructed?",
        ],
        "branches": [
            {
                "branch_id": "non_magnetic_cookware",
                "user_answers": [
                    "A magnet does not stick to this aluminum pot.",
                    "Yes, the cooling fan sounds normal.",
                ],
                "extra_symptoms": ["non_ferromagnetic_pan"],
                "confirmed_cause": "Incompatible non-ferromagnetic cookware (aluminum/copper/glass)",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Cookware base is non-magnetic or smaller than minimum coil diameter",
                        "likelihood": "high",
                        "supporting_symptoms": ["cooktop_displays_error", "non_ferromagnetic_pan"],
                        "contradicting_symptoms": [],
                        "missing_evidence": [],
                        "recommended_next_diagnostic_step": "Test with a flat-bottomed stainless steel or cast-iron pan that holds a magnet.",
                    }
                ],
                "safe_next_action": "Switch to induction-compatible flat-bottomed steel or cast-iron cookware (magnet test). Keep bottom intake vents clear of tablecloths or plastic mats.",
                "safety_flags": ["none"],
                "escalation": False,
                "repairability": "simple_maintenance",
                "repair_cost_band": "$0",
                "replace_cost_band": "$35-$80",
            }
        ],
    },
    {
        "scenario_id": "tv_sound_no_picture",
        "device_category": "Television",
        "model_variants": ["43-inch LED Smart TV", "55-inch 4K LED TV", "unknown"],
        "descriptions": {
            "en": [
                "My LED TV has clear sound and responds to the remote, but the screen is completely black.",
                "TV audio plays normally while the screen stays dark.",
            ],
            "hi": [
                "मेरे टीवी में आवाज़ आ रही है लेकिन स्क्रीन बिल्कुल काली दिख रही है।",
            ],
            "hi-en": [
                "TV mein sound aa raha hai par screen bilkul black hai.",
            ],
            "gu": [
                "મારા ટીવીમાં અવાજ આવે છે પણ સ્ક્રીન સાવ કાળી છે.",
            ],
            "gu-en": [
                "TV ma avaj ave che pan screen ekdam kali che.",
            ],
        },
        "base_symptoms": ["audio_working", "black_screen", "remote_responsive"],
        "diagnostic_questions": [
            "If you shine a bright phone flashlight close to the screen in a dim room while video plays, do you see a faint moving image?",
            "Did the screen dim gradually over weeks or go black suddenly?",
        ],
        "branches": [
            {
                "branch_id": "led_backlight_failure",
                "user_answers": [
                    "Yes! When I shine a flashlight closely, I can faintly see the picture moving.",
                    "It flickered once yesterday and went black today.",
                ],
                "extra_symptoms": ["faint_image_visible_with_flashlight"],
                "confirmed_cause": "Failed LED backlight strips or backlight driver circuit",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Burned-out LED backlight array",
                        "likelihood": "high",
                        "supporting_symptoms": ["audio_working", "black_screen", "faint_image_visible_with_flashlight"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["LED strip voltage/tester check by TV technician"],
                        "recommended_next_diagnostic_step": "Have a TV repair technician replace the full set of LED backlight strips (or check the LED driver board).",
                    },
                    {
                        "cause": "T-Con board failure",
                        "likelihood": "low",
                        "supporting_symptoms": ["audio_working", "black_screen"],
                        "contradicting_symptoms": ["faint_image_visible_with_flashlight"],
                        "missing_evidence": [],
                        "recommended_next_diagnostic_step": "Ruled unlikely because LCD panel still renders an image under flashlight.",
                    },
                ],
                "safe_next_action": "Do not open the rear TV panel—power supply capacitors hold high voltage and LCD glass panels crack easily if lifted improperly. Compare a professional LED strip replacement quote against TV replacement value if the TV is 5+ years old.",
                "safety_flags": ["high_voltage"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$65-$150",
                "replace_cost_band": "$240-$550",
            }
        ],
    },
    {
        "scenario_id": "ambiguous_vague_appliance",
        "device_category": "General Home Appliance",
        "model_variants": ["unknown"],
        "descriptions": {
            "en": [
                "My appliance stopped working suddenly and smells weird. Can you tell me what part to replace?",
                "Something in my kitchen unit is making a weird noise and tripped the switch once.",
            ],
            "hi": [
                "मेरा उपकरण अचानक बंद हो गया और अजीब सी गंध आ रही है, कौन सा पार्ट बदलना होगा?",
            ],
            "hi-en": [
                "Mera appliance achanak bandh ho gaya aur ajeeb smell aa rahi hai, kya kharab hua hoga?",
            ],
            "gu": [
                "મારું સાધન અચાનક બંધ થઈ ગયું અને વિચિત્ર વાસ આવે છે, શું બદલવું પડશે?",
            ],
            "gu-en": [
                "Maru machine achanak bandh thai gayu ane vichitra vas ave che, shu kharab thayu hase?",
            ],
        },
        "base_symptoms": ["sudden_stop", "unusual_odor"],
        "diagnostic_questions": [
            "Which exact appliance is this (e.g., fridge, microwave, washing machine, heater)?",
            "Is the odor like burnt plastic/wiring, rotten food, or cooking gas?",
            "Did your home circuit breaker/MCB trip when it stopped?",
        ],
        "branches": [
            {
                "branch_id": "insufficient_evidence_hold",
                "user_answers": [
                    "I'm not home right now to check the label, my family just told me it smells electrical and tripped the switch.",
                    "They said burnt electrical smell.",
                    "Yes, the wall switch tripped.",
                ],
                "extra_symptoms": ["electrical_burn_odor", "breaker_tripped", "device_unidentified"],
                "confirmed_cause": None,
                "confidence": "low",
                "causes": [
                    {
                        "cause": "Internal short circuit, melted plug/cord, or burned motor winding",
                        "likelihood": "medium",
                        "supporting_symptoms": ["sudden_stop", "electrical_burn_odor", "breaker_tripped"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Appliance type/model", "Visual state of wall plug and power cord", "Presence of smoke or moisture"],
                        "recommended_next_diagnostic_step": "Keep the breaker off and unit unplugged until someone inspects the plug externally and identifies the exact appliance.",
                    }
                ],
                "safe_next_action": "Do NOT reset the breaker or plug the appliance back in. Unplug it safely only after switching off the wall socket/breaker, inspect the outer plug for scorch marks once cool, and identify the exact appliance before deciding on technician repair.",
                "safety_flags": ["live_electricity"],
                "escalation": True,
                "repairability": "unknown_pending_inspection",
                "repair_cost_band": "Unknown pending inspection",
                "replace_cost_band": "Unknown pending appliance identification",
            }
        ],
    },
    {
        "scenario_id": "desktop_pc_no_post_fans_spin",
        "device_category": "Desktop / Power Supply",
        "model_variants": ["Custom ATX Desktop 550W", "Office Mini-Tower PC", "unknown"],
        "descriptions": {
            "en": [
                "My desktop PC turns on, all fans spin and LEDs light up, but nothing appears on the monitor.",
                "Computer powers up with spinning fans yet no display and no beep.",
            ],
            "hi": [
                "डेस्कटॉप कंप्यूटर के पंखे और लाइट चलती हैं लेकिन मॉनिटर पर कोई डिस्प्ले नहीं आ रहा।",
            ],
            "hi-en": [
                "Desktop PC on hota hai, fans ghoomte hain par monitor par no signal aa raha hai.",
            ],
            "gu": [
                "ડેસ્કટોપ પીસી ચાલુ થાય છે, પંખા ફરે છે પણ મોનિટર પર કંઈ દેખાતું નથી.",
            ],
            "gu-en": [
                "Desktop PC chalu thay che, fan fare che pan monitor par display nathi avtu.",
            ],
        },
        "base_symptoms": ["fans_spinning", "no_video_output", "no_post_display"],
        "diagnostic_questions": [
            "Is the monitor cable plugged into the dedicated graphics card port (lower horizontal ports) rather than the motherboard port?",
            "Are any motherboard diagnostic LEDs (CPU/DRAM/VGA/BOOT) glowing solid?",
            "Was the PC recently moved or cleaned before this started?",
        ],
        "branches": [
            {
                "branch_id": "ram_reseat_or_cable",
                "user_answers": [
                    "Monitor cable is in the right port and works with my laptop.",
                    "The DRAM light stays orange on the motherboard.",
                    "Yes, we moved the desk yesterday.",
                ],
                "extra_symptoms": ["dram_led_solid", "recently_moved_chassis"],
                "confirmed_cause": "Unseated RAM module or dirty DIMM contact after moving the tower",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Loosened RAM stick in DIMM slot",
                        "likelihood": "high",
                        "supporting_symptoms": ["fans_spinning", "no_video_output", "dram_led_solid", "recently_moved_chassis"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["POST behavior after reseating RAM sticks one at a time"],
                        "recommended_next_diagnostic_step": "Power off completely, unplug the AC cord, press power button for 10 seconds to discharge standby power, touch unpainted chassis metal to ground static, and reseat the RAM sticks firmly.",
                    },
                    {
                        "cause": "Failing PSU rail or motherboard VRM",
                        "likelihood": "low",
                        "supporting_symptoms": ["no_video_output"],
                        "contradicting_symptoms": ["dram_led_solid"],
                        "missing_evidence": ["Known-good PSU swap"],
                        "recommended_next_diagnostic_step": "Test PSU only if single-stick RAM testing fails.",
                    },
                ],
                "safe_next_action": "Turn off the rear PSU switch and unplug the AC wall cord before opening the side panel. Never open the metal power supply unit (PSU) enclosure itself—internal primary capacitors store dangerous voltage. Reseat only the RAM sticks cleanly and test one stick at a time.",
                "safety_flags": ["high_voltage"],
                "escalation": False,
                "repairability": "user_safe_troubleshooting",
                "repair_cost_band": "$0-$35",
                "replace_cost_band": "$400-$900",
            }
        ],
    },
    {
        "scenario_id": "two_wheeler_scooter_stalls_rain",
        "device_category": "Two-Wheeler / Scooter",
        "model_variants": ["110cc gearless scooter", "125cc BS6 scooter", "unknown"],
        "descriptions": {
            "en": [
                "My scooter dies whenever it rains or I ride through a puddle, then cranks without starting.",
                "Scooter sputters and stalls after water splashes underneath.",
            ],
            "hi": [
                "बारिश में पानी से निकलते ही मेरा स्कूटर बंद हो जाता है और स्टार्ट नहीं होता।",
            ],
            "hi-en": [
                "Baarish ya paani mein chalane ke baad scooter bandh ho jata hai aur self se start nahi hota.",
            ],
            "gu": [
                "વરસાદમાં પાણીમાંથી નીકળ્યા પછી મારું સ્કૂટર બંધ થઈ જાય છે અને ચાલુ નથી થતું.",
            ],
            "gu-en": [
                "Varsad ma pani mathi niklya pachi scooter bandh thai jay che ane chalu nathi thatu.",
            ],
        },
        "base_symptoms": ["stalls_in_wet_weather", "cranks_without_firing"],
        "diagnostic_questions": [
            "Does it restart normally on its own after sitting dry in the sun for 30-60 minutes?",
            "Has the spark plug cap/boot or air filter been checked recently?",
        ],
        "branches": [
            {
                "branch_id": "wet_spark_plug_boot",
                "user_answers": [
                    "Yes, once it dries out for an hour it starts right up.",
                    "Spark plug rubber cap looks cracked and loose.",
                ],
                "extra_symptoms": ["restarts_after_drying", "cracked_plug_boot"],
                "confirmed_cause": "Moisture shorting high-tension ignition spark plug cap/coil boot",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Cracked/loose spark plug suppressor cap letting water short the spark",
                        "likelihood": "high",
                        "supporting_symptoms": ["stalls_in_wet_weather", "restarts_after_drying", "cracked_plug_boot"],
                        "contradicting_symptoms": [],
                        "missing_evidence": [],
                        "recommended_next_diagnostic_step": "Replace the inexpensive rubber spark plug cap and inspect the HT coil wire seal.",
                    },
                    {
                        "cause": "Water ingestion into air filter box",
                        "likelihood": "medium",
                        "supporting_symptoms": ["stalls_in_wet_weather"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Inspection of airbox drain tube"],
                        "recommended_next_diagnostic_step": "Check if the clear airbox drain plug holds water.",
                    },
                ],
                "safe_next_action": "Turn ignition completely OFF before inspecting near the spark plug boot (ignition coils produce high-voltage pulses while cranking). Wipe external moisture dry with a clean cloth once off, and get the cracked spark plug cap replaced for a few dollars at a mechanic.",
                "safety_flags": ["high_voltage"],
                "escalation": False,
                "repairability": "simple_maintenance",
                "repair_cost_band": "$3-$15",
                "replace_cost_band": "$900-$1300",
            }
        ],
    },
    {
        "scenario_id": "printer_streaks_missing_colors",
        "device_category": "Printer",
        "model_variants": ["Ink-tank Wi-Fi printer", "All-in-one inkjet printer", "unknown"],
        "descriptions": {
            "en": [
                "My inkjet printer prints pages with horizontal white streaks and completely missing blue/magenta.",
                "Printer moves the paper normally, but prints blank or striped faded text.",
            ],
            "hi": [
                "मेरा प्रिंटर पेज पर सफेद धारियां दे रहा है और रंग ठीक से नहीं छप रहे।",
            ],
            "hi-en": [
                "Printer print nikalte time white lines de raha hai aur color missing hai.",
            ],
            "gu": [
                "મારા પ્રિન્ટરમાં પ્રિન્ટ કાઢતી વખતે સફેદ લાઇનો આવે છે અને રંગ બરાબર નથી આવતા.",
            ],
            "gu-en": [
                "Printer ma print kadhti vakhte safed line ave che ane color missing che.",
            ],
        },
        "base_symptoms": ["horizontal_banding_streaks", "missing_color_channels"],
        "diagnostic_questions": [
            "Was the printer unused for several weeks before this happened?",
            "Are the visible ink tank levels above minimum and have you run a nozzle check pattern?",
        ],
        "branches": [
            {
                "branch_id": "clogged_printhead_nozzles",
                "user_answers": [
                    "Yes, we didn't print anything for 6 weeks.",
                    "Ink tanks are half full; nozzle check shows broken lines.",
                ],
                "extra_symptoms": ["idle_for_weeks", "broken_nozzle_check_pattern", "adequate_ink_levels"],
                "confirmed_cause": "Dried ink clogging printhead nozzles (or air bubble in ink line)",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Dried ink blocking micro-nozzles from inactivity",
                        "likelihood": "high",
                        "supporting_symptoms": ["horizontal_banding_streaks", "idle_for_weeks", "broken_nozzle_check_pattern"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Result after 1-2 software head-cleaning cycles"],
                        "recommended_next_diagnostic_step": "Run 1 standard Head Cleaning cycle from the printer utility, wait 15 minutes, then print a Nozzle Check (do not repeat more than twice consecutively).",
                    }
                ],
                "safe_next_action": "Verify tank caps/transport locks are in Print position, run up to 2 software Printhead Cleaning cycles spaced 15 minutes apart, and avoid forcing syringes or harsh solvents into printheads if still under warranty.",
                "safety_flags": ["none"],
                "escalation": False,
                "repairability": "simple_maintenance",
                "repair_cost_band": "$0-$35",
                "replace_cost_band": "$130-$240",
            }
        ],
    },
    {
        "scenario_id": "electric_iron_cold_cord_flicker",
        "device_category": "Electric Iron",
        "model_variants": ["1200W steam iron", "1000W dry iron", "unknown"],
        "descriptions": {
            "en": [
                "My steam iron light flickers on and off when I move the cord and the soleplate barely warms up.",
                "Clothes iron heats only when the cord is bent at a certain angle near the handle.",
            ],
            "hi": [
                "प्रेस की तार हिलाने पर लाइट जलती-बुझती है और प्रेस गर्म नहीं हो रही।",
            ],
            "hi-en": [
                "Iron ka wire hilane par light blink hoti hai aur garam nahi ho rahi.",
            ],
            "gu": [
                "ઇસ્ત્રીનો વાયર હલાવતા લાઇટ ચાલુ-બંધ થાય છે અને ઇસ્ત્રી ગરમ નથી થતી.",
            ],
            "gu-en": [
                "Istri no wire halavta light chalu bandh thay che ane garam nathi thati.",
            ],
        },
        "base_symptoms": ["intermittent_power_with_cord_flex", "poor_heating"],
        "diagnostic_questions": [
            "Does the cord near the rubber strain-relief boot feel frayed, warm, or spark?",
            "Does another appliance work reliably in the same wall socket?",
        ],
        "branches": [
            {
                "branch_id": "broken_flex_cord_conductor",
                "user_answers": [
                    "Yes, the cord near the back feels very loose and slightly warm.",
                    "Yes, other devices work fine in that socket.",
                ],
                "extra_symptoms": ["cord_strain_relief_damage", "known_good_outlet"],
                "confirmed_cause": "Internally fractured power cord conductor at the swivel/strain-relief entry (fire/shock hazard)",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Fatigued copper strands breaking inside the flexible power cord",
                        "likelihood": "high",
                        "supporting_symptoms": ["intermittent_power_with_cord_flex", "cord_strain_relief_damage", "known_good_outlet"],
                        "contradicting_symptoms": [],
                        "missing_evidence": [],
                        "recommended_next_diagnostic_step": "Stop using the iron immediately to prevent arcing or electrical shock.",
                    }
                ],
                "safe_next_action": "HAZARD: Unplug immediately and stop flexing the cord—a broken high-wattage iron cord can arc and cause burns or fire. Do not wrap tape over a failing flex joint; have a technician install a properly rated 3-core heat-resistant cord or replace the iron if cheap.",
                "safety_flags": ["live_electricity"],
                "escalation": True,
                "repairability": "potential_replacement",
                "repair_cost_band": "$8-$18",
                "replace_cost_band": "$18-$45",
            }
        ],
    },
    {
        "scenario_id": "water_pump_hums_no_water",
        "device_category": "Domestic Water Pump",
        "model_variants": ["0.5 HP self-priming monoblock pump", "1 HP centrifugal booster pump", "unknown"],
        "descriptions": {
            "en": [
                "My domestic water pump hums loudly when switched on, gets hot, and doesn't pump water.",
                "Water motor makes a buzzing sound and shuts off after 20 seconds without spinning.",
            ],
            "hi": [
                "पानी की मोटर चालू करने पर सिर्फ़ गुनगुनाती है, घूमती नहीं और गर्म हो जाती है।",
            ],
            "hi-en": [
                "Paani ki motor on karne par sirf hum karti hai, ghoomti nahi aur garam ho jati hai.",
            ],
            "gu": [
                "પાણીની મોટર ચાલુ કરતા ફક્ત અવાજ કરે છે, ફરતી નથી અને ગરમ થઈ જાય છે.",
            ],
            "gu-en": [
                "Pani ni motor chalu karta fakt avaj kare che, farti nathi ane garam thai jay che.",
            ],
        },
        "base_symptoms": ["loud_motor_hum", "shaft_not_spinning", "motor_overheating"],
        "diagnostic_questions": [
            "With the main switch and breaker completely OFF, does the rear cooling fan blade turn freely by hand or is it jammed?",
            "Was the pump unused for months or exposed to heavy water splashing?",
        ],
        "branches": [
            {
                "branch_id": "jammed_impeller_or_capacitor",
                "user_answers": [
                    "With power off, the rear fan spins completely smoothly.",
                    "Used daily, stopped suddenly today.",
                ],
                "extra_symptoms": ["free_rotor_shaft", "sudden_stall"],
                "confirmed_cause": "Failed start/run capacitor preventing rotor torque",
                "confidence": "high",
                "causes": [
                    {
                        "cause": "Failed motor start/run capacitor",
                        "likelihood": "high",
                        "supporting_symptoms": ["loud_motor_hum", "shaft_not_spinning", "free_rotor_shaft"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Capacitor test / replacement"],
                        "recommended_next_diagnostic_step": "Keep power OFF and have an electrician replace the motor capacitor.",
                    },
                    {
                        "cause": "Burned auxiliary start winding",
                        "likelihood": "low",
                        "supporting_symptoms": ["loud_motor_hum", "motor_overheating"],
                        "contradicting_symptoms": [],
                        "missing_evidence": ["Winding resistance measurement"],
                        "recommended_next_diagnostic_step": "Check windings if a new capacitor does not spin the shaft.",
                    },
                ],
                "safe_next_action": "Switch OFF the pump breaker immediately so the stalled motor does not burn its windings. Because water pumps combine 230V wiring and wet piping, have an electrician replace the capacitor and verify proper earthing.",
                "safety_flags": ["live_electricity", "dangerous_mechanical"],
                "escalation": True,
                "repairability": "professional_repair",
                "repair_cost_band": "$8-$25",
                "replace_cost_band": "$65-$140",
            }
        ],
    },
]

