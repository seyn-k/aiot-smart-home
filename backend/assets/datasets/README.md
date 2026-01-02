# 📊 Datasets Folder

This folder is for storing dataset files used by the AIoT Smart Home system.

## Supported File Formats
- `.csv` - Comma-separated values (recommended)
- `.xlsx` - Excel spreadsheets
- `.json` - JSON data files
- `.parquet` - Apache Parquet (for large datasets)

## Expected Dataset Structure

Your energy monitoring dataset should include columns like:

### Energy Device Readings
| Column | Description | Unit |
|--------|-------------|------|
| Kitchen 14 | Kitchen device 1 power | kW |
| Kitchen 38 | Kitchen device 2 power | kW |
| Barn [kW] | Barn power consumption | kW |
| Well [kW] | Well pump power | kW |
| Microwave | Microwave power | kW |
| Living room | Living room power | kW |
| Solar [kW] | Solar panel generation | kW |

### Weather Data
| Column | Description | Unit |
|--------|-------------|------|
| temperature | Current temperature | °C/°F |
| humidity | Humidity level | % |
| visibility | Visibility distance | km |
| pressure | Atmospheric pressure | hPa |
| windSpeed | Wind speed | m/s |
| cloudCover | Cloud coverage | % |
| windBearing | Wind direction | degrees |
| precipIntensity | Precipitation intensity | mm/h |
| dewPoint | Dew point temperature | °C/°F |
| precipProbability | Chance of precipitation | % |
| apparentTemp | "Feels like" temperature | °C/°F |
| summary | Weather summary | text |
| icon | Weather icon code | text |

## Usage

1. Place your dataset file here (e.g., `energy_data.csv`)
2. Run the import script:
   ```bash
   docker-compose exec backend python -m app.scripts.import_dataset
   ```

## Note
- Large files are excluded from Git (see .gitignore)
- Keep a backup of your original data
