# Dataset Contract

This document maps the typical columns from a Hugging Face Zomato dataset to the internal fields used by our recommendation system.

| Hugging Face Dataset Column | Internal Field Name | Data Type | Description |
| :--- | :--- | :--- | :--- |
| `name` | `restaurant_name` | String | Name of the restaurant |
| `location` | `location` | String | General area or city |
| `address` | `address` | String | Full street address |
| `cuisines` | `cuisines` | Array of Strings | Types of food served |
| `average_cost_for_two` | `avg_cost_for_two` | Integer | Approximate cost for two people |
| `rating` | `aggregate_rating` | Float | Overall user rating (e.g., out of 5.0) |
| `votes` | `votes` | Integer | Number of user votes/reviews |
| `has_online_delivery` | `has_online_delivery` | Boolean | Indicates if delivery is available |
| `has_table_booking` | `has_table_booking` | Boolean | Indicates if reservations are possible |

*Note: This mapping is a general guide and may need adjustment based on the specific dataset chosen.*
