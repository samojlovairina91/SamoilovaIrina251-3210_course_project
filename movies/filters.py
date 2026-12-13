"""п. 4: пять фильтров каталога. Каждое условие применяется отдельно."""
from rest_framework.exceptions import ValidationError


def _parse_int(name, raw):
    try:
        return int(raw)
    except (TypeError, ValueError):
        raise ValidationError({name: "Нужно целое число."}) from None


def _parse_bool(name, raw):
    value = raw.strip().lower()
    if value in ("true", "1"):
        return True
    if value in ("false", "0"):
        return False
    raise ValidationError({name: "Допустимые значения: true или false."})


def apply_catalog_filters(queryset, params):
    genre = params.get("genre")
    if genre not in (None, ""):
        queryset = queryset.filter(genres__id=_parse_int("genre", genre))

    year = params.get("year")
    if year not in (None, ""):
        queryset = queryset.filter(year=_parse_int("year", year))

    min_duration = params.get("min_duration")
    if min_duration not in (None, ""):
        queryset = queryset.filter(duration_min__gte=_parse_int("min_duration", min_duration))

    is_series = params.get("is_series")
    if is_series not in (None, ""):
        queryset = queryset.filter(is_series=_parse_bool("is_series", is_series))

    archived = params.get("archived")
    if archived not in (None, ""):
        queryset = queryset.filter(archived=_parse_bool("archived", archived))

    return queryset