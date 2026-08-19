def simulate_route_consolidation(
    current_vehicles,
    recommended_vehicles,
    cost_per_vehicle=75000
):

    vehicles_saved = (
        current_vehicles -
        recommended_vehicles
    )

    savings = (
        vehicles_saved *
        cost_per_vehicle
    )

    pickup_time_increase = (
        vehicles_saved * 0.8
    )

    employees_over_threshold = 0

    return {

        "current_vehicles":
            current_vehicles,

        "recommended_vehicles":
            recommended_vehicles,

        "vehicles_saved":
            vehicles_saved,

        "estimated_monthly_savings":
            savings,

        "estimated_pickup_time_increase_minutes":
            pickup_time_increase,

        "employees_over_15_min_threshold":
            employees_over_threshold
    }