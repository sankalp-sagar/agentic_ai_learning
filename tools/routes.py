def get_utilization(city):

    data = {

        "Bangalore": {
            "previous_utilization": 76,
            "current_utilization": 54
        },

        "Mumbai": {
            "previous_utilization": 72,
            "current_utilization": 69
        },

        "Hyderabad": {
            "previous_utilization": 70,
            "current_utilization": 68
        }

    }

    result = data.get(city)

    if result is None:

        return {
            "city": city,
            "error": "No utilization data"
        }

    return {
        "city": city,
        **result
    }


def get_demand_change(city):

    data = {

        "Bangalore": {
            "previous_demand": 5000,
            "current_demand": 4100,
            "change_percentage": -18
        },

        "Mumbai": {
            "previous_demand": 4200,
            "current_demand": 4150,
            "change_percentage": -1.2
        },

        "Hyderabad": {
            "previous_demand": 3500,
            "current_demand": 3480,
            "change_percentage": -0.6
        }

    }

    result = data.get(city)

    if result is None:

        return {
            "city": city,
            "error": "No demand data"
        }

    return {
        "city": city,
        **result
    }


def get_underutilized_routes(city):

    if city != "Bangalore":

        return {
            "city": city,
            "routes": []
        }

    return {

        "city": city,

        "threshold": 50,

        "routes": [

            {
                "route_id": "BLR-101",
                "capacity": 20,
                "employees": 8,
                "utilization": 40
            },

            {
                "route_id": "BLR-102",
                "capacity": 20,
                "employees": 7,
                "utilization": 35
            },

            {
                "route_id": "BLR-103",
                "capacity": 30,
                "employees": 12,
                "utilization": 40
            }

        ]
    }