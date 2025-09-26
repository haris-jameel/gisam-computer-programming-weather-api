import requests
from django.conf import settings
from ..exceptions import ExternalAPIError, ExternalAPIResponseError
import logging
logger = logging.getLogger(__name__)
BASE = settings.OPENWEATHER_BASE_URL
API_KEY = settings.OPENWEATHER_API_KEY
TIMEOUT = 10
def _call(path, params):
    url = f"{BASE}/{path}"
    params = params.copy()
    params['appid'] = API_KEY
    try:
        resp = requests.get(url, params=params, timeout=TIMEOUT)
    except requests.RequestException as exc:
        logger.exception('Network error when calling OpenWeather')
        raise ExternalAPIError('Network error') from exc
    if resp.status_code != 200:
        logger.error('OpenWeather returned error code %s: %s', resp.status_code, resp.text)
        raise ExternalAPIResponseError(f'OpenWeather returned {resp.status_code}')
    try:
        return resp.json()
    except ValueError as exc:
        logger.exception('Invalid JSON from OpenWeather')
        raise ExternalAPIResponseError('Invalid JSON') from exc
def get_current_weather_by_city(city_name, units='metric'):
    params = {'q': city_name, 'units': units}
    return _call('weather', params)
def get_forecast_by_city(city_name, units='metric'):
    params = {'q': city_name, 'units': units}
    return _call('forecast', params)
