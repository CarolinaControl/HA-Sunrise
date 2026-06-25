# SunsetHue Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Home%20Assistant-blue.svg?style=for-the-badge)](https://www.home-assistant.io)

An elegant custom integration for **Home Assistant** that fetches sunrise and sunset quality forecasts, cloud coverage, and timing from the [SunsetHue API](https://sunsethue.com).

This integration automatically tracks your Home Assistant instance's location coordinates, queries the forecast models, and exposes them as localized sensors.

---

## 🌟 Features

*   **📍 Dynamic Coordinates Tracking**: Automatically reads the latitude and longitude configured in your Home Assistant settings. If you update your home location in Home Assistant, the integration dynamically updates without needing configuration changes.
*   **💳 Credit-Friendly Updates**: 
    *   *Setup Validation*: Uses a lightweight (`model_data=false`) API request during setup, validating your API key for only **1 credit**.
    *   *Polling Interval*: Updates are polled every **2 hours** in production (totaling only 60 credits/day, keeping your usage safely inside the **1,000 daily free tier**).
*   **⏰ Timezone Localization**: Magic hours (Golden and Blue hours) and event times are parsed into UTC timezone-aware objects, letting Home Assistant automatically format them to your exact local timezone.

---

## 📊 Exposing Sensors

The integration exposes a single device containing the following **6 sensors**:

| Entity Name | State | Attributes | Description |
| :--- | :--- | :--- | :--- |
| **Sunrise Time** | `Timestamp` | `golden_hour_start`, `golden_hour_end`, `blue_hour_start`, `blue_hour_end`, `direction` | Time of sunrise, including golden/blue hour ranges and compass direction. |
| **Sunrise Quality** | `0% - 100%` | `quality_text` (e.g. "Good", "Great") | Quality rating of the upcoming/recent sunrise. |
| **Sunrise Cloud Cover** | `0% - 100%` | *None* | Expected cloud coverage during sunrise. |
| **Sunset Time** | `Timestamp` | `golden_hour_start`, `golden_hour_end`, `blue_hour_start`, `blue_hour_end`, `direction` | Time of sunset, including golden/blue hour ranges and compass direction. |
| **Sunset Quality** | `0% - 100%` | `quality_text` (e.g. "Good", "Great") | Quality rating of the upcoming/recent sunset. |
| **Sunset Cloud Cover** | `0% - 100%` | *None* | Expected cloud coverage during sunset. |

---

## 🚀 Installation & Setup

### Option 1: Manual Installation (Recommended)

1.  Download the repository.
2.  Copy the `custom_components/sunsethue` directory to your Home Assistant `config/custom_components/` directory (create the folder if it doesn't exist).
3.  Restart Home Assistant.
4.  In the Home Assistant UI, navigate to **Settings > Devices & Services > Add Integration**.
5.  Search for **SunsetHue** and select it.
6.  Enter your **SunsetHue API Key** (register for free at [sunsethue.com](https://sunsethue.com) if you do not have one).

### Option 2: Add as a Custom HACS Repository

1.  Open **HACS** in your Home Assistant sidebar.
2.  Click the three dots in the top right corner and select **Custom repositories**.
3.  Add the URL of your GitHub repository, set the category to **Integration**, and click **Add**.
4.  Find **SunsetHue** in HACS, click **Download**, and restart Home Assistant.
5.  Go to **Settings > Devices & Services > Add Integration** to configure.

---

## 🛠 Development & Testing

A verification script is included in the project to test response parsing:

```bash
# Verify parsing logic with mock payloads
python3 custom_components/sunsethue/test_parser.py
```

To run syntax compiler validation:
```bash
python3 -m py_compile custom_components/sunsethue/*.py
```

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
