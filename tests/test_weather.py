from datetime import datetime

import pytest

from custom_components.srf_weather.weather import ForecastSrf, SrfForecastData


@pytest.mark.parametrize(
    ("now", "yesterday", "today", "tomorrow"),
    [
        (
            "2024-04-13T12:00:00+00:00",
            "2024-04-12T00:00:00+02:00",
            "2024-04-13T00:00:00+02:00",
            "2024-04-14T00:00:00+02:00",
        ),
        (
            "2024-03-31T22:30:00+00:00",
            "2024-03-31T00:00:00+01:00",
            "2024-04-01T00:00:00+02:00",
            "2024-04-02T00:00:00+02:00",
        ),
        (
            "2024-10-27T22:30:00+00:00",
            "2024-10-26T00:00:00+02:00",
            "2024-10-27T00:00:00+02:00",
            "2024-10-28T00:00:00+01:00",
        ),
    ],
)
def test_daily_forecast_includes_current_swiss_calendar_day(
    now: str, yesterday: str, today: str, tomorrow: str
) -> None:
    data = SrfForecastData(
        name="Bern",
        hourly=[],
        daily=[ForecastSrf(datetime=ts) for ts in (yesterday, today, tomorrow)],
    )

    forecasts = data.iter_daily(datetime.fromisoformat(now))

    assert [forecast["datetime"] for forecast in forecasts] == [today, tomorrow]


def test_hourly_forecast_excludes_intervals_that_have_ended() -> None:
    ended = ForecastSrf(datetime="2024-04-13T14:00:00+02:00")
    upcoming = ForecastSrf(datetime="2024-04-13T15:00:00+02:00")
    data = SrfForecastData(name="Bern", hourly=[ended, upcoming], daily=[])

    now = datetime.fromisoformat("2024-04-13T12:00:00+00:00")

    assert list(data.iter_hourly(now)) == [upcoming]
