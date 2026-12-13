from movies.models import Movie


def make_movie(
    title="Фильм",
    year=2020,
    duration_min=100,
    is_series=False,
    archived=False,
    genres=(),
):
    movie = Movie.objects.create(
        title=title,
        year=year,
        duration_min=duration_min,
        is_series=is_series,
        archived=archived,
    )
    if genres:
        movie.genres.set(genres)
    return movie
