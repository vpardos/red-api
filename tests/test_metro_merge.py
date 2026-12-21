from app.metro_client import _merge
from app.metro_cl_parser import MetroClLineStatus, MetroClStation
from app.models import (
    LineStatus,
    MetroLine,
    MetroStation,
    StationStatus,
)


def make_red_line():
    return MetroLine(
        id="l1",
        name="Línea 1",
        line_number="1",
        status=LineStatus.OPERATIVA,
        stations=[
            MetroStation(
                id="san-pablo",
                name="San Pablo",
                status=StationStatus.OPERATIVA,
                detail_url="",
            ),
            MetroStation(
                id="baquedano",
                name="Baquedano",
                status=StationStatus.OPERATIVA,
                detail_url="",
            ),
        ],
    )


def test_unknown_stations_when_line_has_problems_without_details():
    metro_data = [
        MetroClLineStatus(
            line_id="l1",
            status=LineStatus.CON_PROBLEMAS,
            description="Línea 1",
            contingency_message="Servicio con problemas",
            affected_stations=[],
        )
    ]

    source, lines = _merge([make_red_line()], metro_data)

    assert source == "metro.cl + red.cl"
    assert len(lines) == 1

    line = lines[0]

    assert line.status == LineStatus.CON_PROBLEMAS
    assert all(station.status == StationStatus.DESCONOCIDO for station in line.stations)


def test_operational_line_keeps_all_stations_operational():
    metro_data = [
        MetroClLineStatus(
            line_id="l1",
            status=LineStatus.OPERATIVA,
            description="Línea 1",
            affected_stations=[],
        )
    ]

    _, lines = _merge([make_red_line()], metro_data)

    assert all(
        station.status == StationStatus.OPERATIVA for station in lines[0].stations
    )


def test_affected_station_preserves_reported_status():
    metro_data = [
        MetroClLineStatus(
            line_id="l1",
            status=LineStatus.CON_PROBLEMAS,
            description="Línea 1",
            affected_stations=[
                MetroClStation(
                    name="San Pablo",
                    status=StationStatus.CERRADA_TEMPORALMENTE,
                    status_detail="Cierre temporal",
                )
            ],
        )
    ]

    _, lines = _merge([make_red_line()], metro_data)

    stations = {station.name: station for station in lines[0].stations}

    assert stations["San Pablo"].status == StationStatus.CERRADA_TEMPORALMENTE
    assert stations["Baquedano"].status == StationStatus.OPERATIVA
