import asyncio
import json
import re
from collections.abc import Collection
from json import JSONDecodeError
from typing import Self
from urllib.parse import parse_qs, unquote, urlparse

import asyncio_atexit
import requests
from bs4 import BeautifulSoup
from httpx import AsyncClient, HTTPStatusError, RequestError
from rich import print
from simplejustwatchapi.justwatch import details, search
from simplejustwatchapi.tuples import MediaEntry, Offer

from tmdbwrapper.imdb import get_imdb_movie
from tmdbwrapper.tmdbmovie import Provider, ProviderName, TMDBMovie

_active_clients = []
_registered_loops: set[asyncio.AbstractEventLoop] = set()
_COLLAPSE_WHITESPACE_RE = re.compile(r"\s+")


class TMDBClient:
    def __init__(self, api_key: str, proxy: str | None = None, concurrent_requests: int = 10) -> None:
        self.api_key = api_key
        self.proxy = proxy
        self._client: AsyncClient | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._semaphore: asyncio.Semaphore = None
        self.concurrent_requests = concurrent_requests

    @property
    def client(self) -> AsyncClient:
        if self._client is None or self._client.is_closed:
            loop = asyncio.get_running_loop()

            self._client = AsyncClient(
                http2=True,
                proxy=self.proxy,
                timeout=30,
                trust_env=False,
            )
            self._loop = loop

            if self not in _active_clients:
                _active_clients.append(self)
            if loop not in _registered_loops:
                asyncio_atexit.register(_cleanup_clients)
                _registered_loops.add(loop)

        return self._client

    @property
    def semaphore(self) -> asyncio.Semaphore:
        if self._semaphore is None:
            self._semaphore = asyncio.Semaphore(self.concurrent_requests)
        return self._semaphore

    async def close(self) -> None:
        """Close async resources held by the TMDB Client."""
        try:
            if self._client and not self._client.is_closed:
                await self._client.aclose()
        finally:
            if self in _active_clients:
                _active_clients.remove(self)

    async def __aenter__(self) -> Self:
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.close()

    async def _fetch(self, url: str, params: dict, timeout: int = 15) -> dict | None:
        async with self.semaphore:
            response = await self.client.get(url, params=params, timeout=timeout)
            try:
                response.raise_for_status()
                return response.json()
            except HTTPStatusError as e:
                if e.response.status_code == 404:
                    return None
                raise
            except JSONDecodeError:
                text = response.text
                if not text:
                    return None
                if text.lstrip().startswith("{"):
                    try:
                        return json.loads(text)
                    except JSONDecodeError:
                        return None

                # JSONP / Angular wrapper when tmdb api randomly returns javascript ????
                match = re.search(r"\((\{.*\})\)\s*$", text, re.DOTALL)
                if match:
                    return json.loads(match.group(1))
                return None

    async def search(self, query: str, year: int | None = None, region: str | None = None) -> list[TMDBMovie]:
        """
        Search the TMDB search endpoint with a query.
        Optionally provide a year and/or region to narrow results.
        Returns a list of TMDBMovie objects.

        Args:
            query (str): The search query.
            year (int | None): The year to filter results by. Defaults to None.
            region (str | None): The region to filter results by. Defaults to None.
        Returns:
            list[TMDBMovie]: A list of TMDBMovie objects if results are found, otherwise an empty list.
        """
        url = "https://api.themoviedb.org/3/search/movie"
        params = {
            "api_key": self.api_key,
            "query": query,
        }
        if year:
            params["year"] = year
        if region:
            params["region"] = region.lower()

        data: dict = await self._fetch(url, params=params, timeout=15)
        results: list[dict] = data.get("results", []) if data else []

        if not results:
            return []

        async def sem_get_movie(movie_id: str) -> TMDBMovie | None:
            async with self.semaphore:
                return await self.get_movie(movie_id)

        # create tasks only for results that have an id
        tasks = [asyncio.create_task(sem_get_movie(str(r["id"]))) for r in results if r and r.get("id") is not None]
        if not tasks:
            return []

        movies = await asyncio.gather(*tasks)
        # filter out None results (failed fetches)
        movies = [m for m in movies if m is not None]

        return movies if movies else []

    async def get_movie(
        self,
        movie_id: int | str,
        get_alternative_titles: bool = False,
        get_credits: bool = False,
        get_imdb_data: bool = True,
    ) -> TMDBMovie | None:
        """
        Build a TMDBMovie object from TMDB API data for the given movie ID.

        Args:
            movie_id (int | str): The TMDB movie ID to fetch data for.
            get_alternative_titles (bool): Whether to fetch alternative titles data (additional API call cost). Defaults to False.
            get_credits (bool): Whether to fetch credits data (additional API call cost). Defaults to False.
            get_imdb_data (bool): Whether to fetch IMDb data (additional API call cost). Defaults to True.
        Returns:
            TMDBMovie | None: The TMDBMovie object if the movie is found, otherwise None.
        """
        movie_url = f"https://api.themoviedb.org/3/movie/{movie_id}"
        params = {"append_to_response": "release_dates,watch/providers", "api_key": self.api_key}
        if get_alternative_titles:
            params["append_to_response"] += ",alternative_titles"
        if get_credits:
            params["append_to_response"] += ",credits"

        data: dict = await self._fetch(movie_url, params)
        if data is None:
            return None

        imdb_movie = await get_imdb_movie(data.get("imdb_id"), self.client) if get_imdb_data and data.get("imdb_id") else None

        details: dict = self._parse_movie_details(data)
        release_dates: list[int] = self._parse_release_dates(data.get("release_dates") or {})
        release_year: int | None = min(release_dates) if release_dates else None
        alternative_titles: list[dict] = self._parse_alternative_titles(data.get("alternative_titles") or {})
        providers: list[Provider] = self._parse_providers(data.get("watch/providers") or {})
        credits: list[dict] = self._parse_credits(data.get("credits") or {})

        return TMDBMovie(
            id=movie_id,
            imdb_id=details.get("imdb_id"),
            title=details.get("title"),
            original_title=details.get("original_title"),
            alternative_titles=alternative_titles,
            year=release_year or details.get("year"),
            duration=details.get("duration"),
            original_language=details.get("original_language"),
            spoken_languages=details.get("spoken_languages"),
            origin_countries=details.get("origin_countries"),
            overview=details.get("overview"),
            genres=details.get("genres"),
            vote_average=details.get("vote_average"),
            providers=providers,
            credits=credits,
            imdb_movie=imdb_movie,
        )

    def _parse_movie_details(self, data: dict) -> dict | None:
        """
        Parse movie data from TMDB API response and return a dictionary of movie attributes.

        Args:
            data (dict): The raw JSON from the TMDB API response for a movie.
        Returns:
            dict | None: A dict of the movie attributes.
        """
        if not data:
            return None

        imdb_id: str = data.get("imdb_id") or None
        title: str = data.get("title") or None
        original_title: str = data.get("original_title") or None
        duration: int = data.get("runtime") or None
        if duration:
            duration = duration * 60  # convert duration to seconds

        release_date = data.get("release_date") or data.get("first_air_date") or None
        year = None
        if release_date:
            match = re.match(r"(\d{4})", release_date)
            if match:
                year = int(match.group(1))

        original_language: str = data.get("original_language") or None
        spoken_languages: list[str] = []
        for spoken_lang in data.get("spoken_languages", []):
            lang_code = spoken_lang.get("iso_639_1")
            if lang_code:
                spoken_languages.append(lang_code.lower())

        origin_countries: list[str] = data.get("origin_country", [])

        genre_objects = data.get("genres", [])
        genres: list[str] = []
        for genre in genre_objects:
            genres.append(genre.get("name") or None)

        overview: str = data.get("overview") or None
        vote_average: float = data.get("vote_average") or None

        return {
            "imdb_id": imdb_id,
            "title": title,
            "original_title": original_title,
            "year": year,
            "duration": duration,
            "original_language": original_language,
            "spoken_languages": spoken_languages,
            "origin_countries": origin_countries,
            "genres": genres,
            "overview": overview,
            "vote_average": vote_average,
        }

    def _parse_alternative_titles(self, data: dict) -> list[dict]:
        """
        Parse alternative titles data from TMDB API response and return a list of alternative titles.

        Args:
            data (dict): The raw JSON from the TMDB API response for alternative titles.
        Returns:
            list[dict]: A list of alternative titles for the movie.
        """
        alternative_titles = []
        if data:
            for t in data.get("titles", []):
                t: dict
                alt_title = t.get("title")
                if not alt_title:
                    continue

                region = t.get("iso_3166_1", "unknown").lower()
                alternative_titles.append(
                    {
                        "region": region,
                        "title": alt_title,
                    }
                )

        return alternative_titles

    def _parse_providers(self, data: dict) -> list[Provider]:
        """
        Parse watch providers data from TMDB API response and return a list of Provider objects.

        Args:
            data (dict): The raw JSON from the TMDB API response for watch providers.
        Returns:
            list[Provider]: A list of Provider objects for the movie.
        """
        results: dict = data.get("results", {})
        buckets: dict[str, Provider] = {}

        for region_code, info in results.items():
            region_code: str
            info: dict
            for key in ("buy", "rent", "flatrate", "free", "ads"):
                for item in info.get(key, []) or []:
                    item: dict
                    provider_name = item.get("provider_name")
                    if not provider_name:
                        continue
                    canonical = Provider.normalize_name(provider_name)
                    bucket = buckets.setdefault(canonical, Provider(canonical_name=canonical))
                    bucket.names.add(provider_name)
                    region_entry = {region_code.lower(): key}
                    if not any(region_entry == existing for existing in bucket.regions):
                        bucket.regions.append(region_entry)

        return list(buckets.values())

    def _parse_credits(self, data: dict) -> list[dict]:
        """
        Parse credits data from TMDB API response and return a dictionary of credits information.

        Args:
            data (dict): The raw JSON from the TMDB API response for credits.
        Returns:
            list[dict]: A list of dicts with the keys: name, original_name, role, character_name, gender.
        """
        credits: list[dict] = []
        if not data:
            return credits
        for cast_member in data.get("cast", []):
            cast_member: dict
            if not cast_member:
                continue
            credits.append(
                {
                    "name": cast_member.get("name"),
                    "original_name": cast_member.get("original_name"),
                    "role": cast_member.get("known_for_department"),
                    "character_name": cast_member.get("character"),
                    "gender": "female" if cast_member.get("gender") == 1 else "male",
                }
            )
        for crew_member in data.get("crew", []):
            crew_member: dict
            if not crew_member:
                continue
            credits.append(
                {
                    "name": crew_member.get("name"),
                    "original_name": crew_member.get("original_name"),
                    "role": crew_member.get("job"),
                    "character_name": None,
                    "gender": "female" if crew_member.get("gender") == 1 else "male",
                }
            )
        return credits

    def _parse_release_dates(self, data: dict) -> list[int]:
        if not data:
            return []
        release_dates: list[int] = []
        for entry in data.get("results", []):
            entry: dict
            if not entry:
                continue
            for release_info in entry.get("release_dates", []):
                release_info: dict
                if not release_info:
                    continue
                release_date = release_info.get("release_date")
                if not release_date:
                    continue

                try:
                    release_year = int(release_date[:4])
                    release_dates.append(release_year)
                except ValueError:
                    continue

        return release_dates

    def _get_justwatch_node_id(self, movie: TMDBMovie, country: str) -> str | None:
        """
        Search JustWatch for the given TMDBMovie and get its node ID.
        Unused function for now, may be needed in the future.
        """
        if not movie.title:
            return None

        # search with title and country
        results = search(movie.title, country.upper(), "en", count=10, best_only=True, object_types=["MOVIE"])

        if results is None or not results:
            return None

        for entry in results:
            if not entry:
                continue
            # check TMDB ID and IMDB ID for matching
            imdb_match = str(entry.imdb_id) == str(movie.imdb_id) if entry.imdb_id else False
            tmdb_match = str(entry.tmdb_id) == str(movie.id) if entry.tmdb_id else False
            release_year_match = entry.release_year == movie.year if entry.release_year and movie.year else False
            if (tmdb_match or imdb_match) and release_year_match:
                return entry.entry_id

            runtime_match = int(entry.runtime_minutes * 60) == movie.duration if entry.runtime_minutes and movie.duration else False
            title_match = entry.title.lower() == movie.title.lower() if entry.title and movie.title else False
            tmdb_score_match = entry.scoring.tmdb_score == movie.vote_average if entry.scoring else False
            if title_match and release_year_match and runtime_match and tmdb_score_match:
                return entry.entry_id

        return None

    def _parse_provider_url(self, offers: Collection[Offer], provider_name: ProviderName) -> str | None:
        """
        Parse the provider URL for a given `ProviderName` and list of `Offer` objects.

        Args:
            offers (Collection[Offer]): A collection of `Offer` objects to search through.
            provider_name (ProviderName): The `ProviderName` to match against the offers.
        Returns:
            str | None: The URL of the matching provider offer, or None if no match is found.
        """

        if not offers or not provider_name:
            return None

        # get all alises for the given ProviderName
        canonical_name = provider_name.value
        all_provider_names = {canonical_name.lower()}

        if canonical_name in Provider.ALIASES:
            all_provider_names.update(Provider.ALIASES[canonical_name])
            all_provider_names = {_COLLAPSE_WHITESPACE_RE.sub(" ", n.lower().strip()) for n in all_provider_names}

        # look through offers for matching provider and return the URL if a match is found
        for offer in offers:
            offer_name = offer.package.name if hasattr(offer, "package") else None
            if not offer_name:
                continue

            offer_name_lower = _COLLAPSE_WHITESPACE_RE.sub(" ", offer_name.lower().strip())
            if any(provider_name == offer_name_lower for provider_name in all_provider_names):
                url = getattr(offer, "url", None)
                if not url:
                    continue

                return url

        return None

    def _fetch_provider_url_watch_page(self, movie_id: str, provider_name: ProviderName, region: str) -> str | None:
        provider_map = {
            ProviderName.MERCADO_PLAY: "on Mercado Play",
            ProviderName.SOONER: "on Sooner",
            ProviderName.THREECAT: "on 3Cat",
            ProviderName.CLUB_ILLICO: "on Club Illico",
        }
        if provider_name == ProviderName.THREECAT:
            region = "ES"
        if provider_name == ProviderName.CLUB_ILLICO:
            region = "CA"

        tmdb_page_url = f"https://www.themoviedb.org/movie/{movie_id}/watch?translate=false&locale={region.upper() if region else 'US'}"
        raw_html = requests.get(tmdb_page_url, proxies={"http": self.proxy, "https": self.proxy}, timeout=15).text
        soup = BeautifulSoup(raw_html, "lxml")
        links = soup.find_all("a", href=True)
        for link in links:
            link_title = link.get("title", "").strip()
            if not link_title.endswith(provider_map[provider_name]):
                continue
            href = link["href"]
            query_params = parse_qs(urlparse(href).query)
            values = query_params.get("r")
            if values:
                return unquote(values[0])
        return None

    def _parse_justwatch_node_id(self, justwatch_url: str, justwatch_html: str) -> str | None:
        """
        Parse the JustWatch node ID from the given JustWatch URL and HTML content.

        Args:
            justwatch_url (str): The JustWatch URL to parse the node ID from.
            justwatch_html (str): The HTML content of the JustWatch page.
        Returns:
            str | None: The JustWatch node ID if found, otherwise None.
        """
        path = unquote(urlparse(justwatch_url).path)
        soup = BeautifulSoup(justwatch_html, "lxml")

        script = soup.find("script", id="__NUXT_DATA__")
        if script:
            blob_text: str = script.string or script.get_text()

            # Flattened Nuxt/Apollo state with integer references.
            try:
                data = json.loads(blob_text)
            except JSONDecodeError:
                data = None

            if isinstance(data, list):

                def resolve(index: int) -> object:
                    if type(index) is int and 0 <= index < len(data):
                        return data[index]
                    return None

                for entry in data:
                    if not isinstance(entry, dict):
                        continue

                    if "fullPath" not in entry or "node" not in entry:
                        continue

                    full_path = resolve(entry["fullPath"])
                    if not isinstance(full_path, str) or unquote(full_path) != path:
                        continue

                    node = resolve(entry["node"])
                    if not isinstance(node, dict):
                        continue

                    ref = resolve(node.get("__ref"))
                    if isinstance(ref, str) and ref.startswith(("Movie:", "Show:")):
                        return ref.split(":", 1)[1]

            # Older Nuxt layout with serialized GraphQL cache keys.
            escaped_path = re.escape(path).replace("/", r"\\u002F")
            pattern = re.compile(
                r'urlV2\(\{\\"fullPath\\":\\"' + escaped_path + r'\\"(?:,\\"site\\":\\"\w+\\")?\}\).*?'
                r'node\(\{\\"id\\":\\"([^"\\]+)\\"\}\)',
                re.DOTALL,
            )
            match = pattern.search(blob_text)
            if match:
                return match.group(1)

        # Legacy Apollo state.
        for script in soup.find_all("script"):
            text = script.string or script.get_text()
            if not text or "window.__APOLLO_STATE__=" not in text:
                continue

            try:
                apollo_state, _ = json.JSONDecoder().raw_decode(text.split("window.__APOLLO_STATE__=", 1)[1].lstrip())
                query_key = (
                    "urlV2("
                    + json.dumps(
                        {"fullPath": path, "site": "www"},
                        ensure_ascii=False,
                        separators=(",", ":"),
                    )
                    + ")"
                )
                url_ref = apollo_state["ROOT_QUERY"][query_key]["id"]
                movie_ref = apollo_state[url_ref]["node"]["id"]
                return apollo_state[movie_ref]["id"]
            except (ValueError, KeyError, TypeError):
                pass

            # Legacy Apollo regex fallback.
            pattern = re.compile(
                r'"fullPath":"' + re.escape(path) + r'".*?"node":\{"type":"id","generated":false,"id":"(?:Movie|Show):([^"]+)"',
                re.DOTALL,
            )
            match = pattern.search(text)
            if match:
                return match.group(1)

        return None

    async def get_provider_url_jw(self, justwatch_url: str, provider_name: ProviderName, region: str = None) -> str | None:
        """
        Get the deep link for the given JustWatch URL on the specified provider.
        Optionally provide a region to get the deep link from that region.
        If no region is provided, defaults to the region found in the JustWatch URL.

        Args:
            justwatch_url (str): The JustWatch URL to get the provider URL for.
            provider_name (ProviderName): The `ProviderName` of the provider to get the URL for.
            region (str, optional): The region to get the URL from. Defaults to None.
        Returns:
            str | None: The provider deep link for the given JustWatch URL if found, otherwise None.
        """
        justwatch_url = unquote(justwatch_url)  # unquote the URL to handle any percent-encoded characters
        parsed = urlparse(justwatch_url)
        parts = parsed.path.split("/")  # ['', 'ph', 'movie', 'john-wick-chapter-4']
        if len(parts) < 2 or not parts[1]:
            raise ValueError(f"Invalid JustWatch URL path: {parsed.path}")
        # if no region is given, get it from the URL
        if not region:
            url_region = parts[1].lower()
            if url_region == "uk":  # simplejustwatchapi uses "gb" for uk region
                url_region = "gb"
            region = url_region

        headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "en-US,en;q=0.9",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:152.0) Gecko/20100101 Firefox/152.0",
        }
        resp = await self.client.get(justwatch_url, headers=headers)
        resp.raise_for_status()
        jw_html = resp.text
        node_id = self._parse_justwatch_node_id(justwatch_url, jw_html)

        media_entry: MediaEntry = details(node_id=node_id, country=region.upper())
        return self._parse_provider_url(media_entry.offers, provider_name) if media_entry else None

    def get_provider_url(
        self,
        movie: TMDBMovie,
        provider_name: ProviderName,
        region: str = None,
        year: int = None,
        fuzzy_match: bool = False,
    ) -> str | None:
        """
        Get the deep link for the given TMDBMovie on the specified provider.
        Optionally provide a region to get the deep link from that region.

        Args:
            movie (TMDBMovie): The TMDBMovie to get the provider URL for.
            provider_name (ProviderName): The provider to get the URL for.
            region (str, optional): The region to get the URL from. Defaults to None.
            year (int, optional): The release year of the movie. Defaults to None.
                                  Providing a year will exclude all search results outside +/- 2 years of the given year.
            fuzzy_match (bool, optional): Whether to allow matching by title, year, runtime, and TMDB vote average instead of TMDB/IMDB ID. Defaults to False.
        Returns:
            str | None: The provider deep link for the movie if found, otherwise None.
        """
        if not movie or not provider_name:
            return None
        # some providers are not exposed in the public GraphQL API and require scraping the TMDB page for the deep link
        match provider_name:
            case ProviderName.MERCADO_PLAY:
                return self._fetch_provider_url_watch_page(movie.id, provider_name, region)
            case ProviderName.SOONER if region and region.upper() == "DE":
                return self._fetch_provider_url_watch_page(movie.id, provider_name, region)
            case ProviderName.THREECAT:
                return self._fetch_provider_url_watch_page(movie.id, provider_name, region)
            case ProviderName.CLUB_ILLICO:
                return self._fetch_provider_url_watch_page(movie.id, provider_name, region)
            case _:
                pass

        min_year = None
        max_year = None
        if year:
            min_year = year - 2
            max_year = year + 2
        provider = movie.get_provider(provider_name)
        regions = [region] if region else list(provider.regions if provider else [])
        for r in regions:
            region_name = region or next(iter(r.keys())).upper()
            # search with title and region to get MediaEntry's
            results = search(
                movie.title,
                country=region_name.upper(),
                language="en",
                count=10,
                best_only=True,
                min_release_year=min_year,
                max_release_year=max_year,
                object_types=["MOVIE"],
            )
            if not results:
                continue

            # check each entry for a match to the given movie
            # if a match is found, look through offers and to find the URL for the given provider
            for entry in results:
                if not entry:
                    continue
                offers = entry.offers

                # check TMDB ID and IMDB ID + (title or year) and (runtime or overview)
                # due to justwatch frequently having mismatched or out-of-date data,
                # adding the 2 additional checks prevents many false positives when the TMDB or IMDB ID's match but lead to the wrong movie deep link
                imdb_match: bool = str(entry.imdb_id) == str(movie.imdb_id) if (entry.imdb_id and movie.imdb_id) else False
                tmdb_match: bool = str(entry.tmdb_id) == str(movie.id) if (entry.tmdb_id and movie.id) else False
                title_match: bool = (entry.title and movie.title and entry.title.lower() == movie.title.lower()) or (
                    entry.title and movie.original_title and entry.title.lower() == movie.original_title.lower()
                )
                release_year_match: bool = int(entry.release_year) == int(movie.year) if entry.release_year and movie.year else False
                runtime_match: bool = (
                    int(entry.runtime_minutes * 60) == int(movie.duration) if entry.runtime_minutes and movie.duration else False
                )
                overview_match: bool = (
                    str(entry.short_description).lower() == str(movie.overview).lower()
                    if entry.short_description and movie.overview
                    else False
                )
                tmdb_score_match: bool = (
                    round(float(entry.scoring.tmdb_score), 1) == round(float(movie.vote_average), 1)
                    if entry.scoring and entry.scoring.tmdb_score and movie.vote_average
                    else False
                )

                number_of_matches: int = sum([title_match, release_year_match, runtime_match, overview_match, tmdb_score_match])
                if ((tmdb_match or imdb_match) and number_of_matches >= 2) or (tmdb_match and imdb_match and number_of_matches >= 1):
                    url = self._parse_provider_url(offers, provider_name)
                    if url:
                        return url

                # check by title, year, runtime, and (tmdb vote average or overview) if fuzzy_match is True
                # this can help catch matches which have bad TMDB/IMDB ID's from JustWatch but are otherwise correct
                # however, it can lead to false positives in some cases
                if fuzzy_match and title_match and release_year_match and runtime_match and tmdb_score_match or overview_match:
                    url = self._parse_provider_url(offers, provider_name)
                    if url:
                        return url

        return None

    async def get_all_watch_providers(self, tmdb_id: str) -> list[Provider]:
        """
        Returns a list of Provider objects which the given TMDB ID is available on.

        Args:
            tmdb_id (str): The TMDB movie ID to fetch providers for.
        Returns:
            list[Provider]: List of Provider objects if the movie is available on any providers, otherwise an empty list.
        Raises:
            httpx.HTTPStatusError: If the TMDB API request fails with a status other than 404.
                                   A 404 status is treated as "movie not found" and results in an empty list being returned.
        """
        url = f"https://api.themoviedb.org/3/movie/{tmdb_id}/watch/providers"
        params = {"api_key": self.api_key}

        data = await self._fetch(url, params)
        if not data:
            return []
        return self._parse_providers(data)

    async def get_ids_for_provider(
        self,
        provider_name: ProviderName,
        region: str | None = None,
        *monetization_types: str,
    ) -> list[str]:
        """
        Get TMDB movie IDs available on the given provider
        in the specified region.

        Args:
            provider_name (ProviderName): The watch provider.
            region (str): ISO 3166-1 alpha-2 region code.
            *monetization_types (str): Availability types:
                flatrate, free, ads, rent, buy.
                If omitted, all monetization types are included.
        Returns:
            list[str]: Unique TMDB movie IDs available on
                the specified provider.
        Raises:
            ValueError: If a region or monetization type is invalid.
            RuntimeError: If the catalogue cannot be fully retrieved.
            TypeError: If the response from TMDB is not valid JSON.
            httpx.HTTPStatusError: If a TMDB API request fails.
        """

        if region is None:
            regions = await self.get_provider_regions(provider_name)
            movie_ids: set[str] = set()
            for i in range(0, len(regions), 5):
                results = await asyncio.gather(
                    *(self.get_ids_for_provider(provider_name, watch_region, *monetization_types) for watch_region in regions[i : i + 5])
                )
                for ids in results:
                    movie_ids.update(ids)
            return sorted(movie_ids, key=int)

        region = region.strip().upper()
        if not re.fullmatch(r"[A-Z]{2}", region):
            raise ValueError(f"Invalid region: {region}")
        valid_types = {"flatrate", "free", "ads", "rent", "buy"}
        monetization_types = tuple(dict.fromkeys(t.strip().lower() for t in monetization_types))
        invalid_types = set(monetization_types) - valid_types
        if invalid_types:
            raise ValueError(f"Invalid monetization types: {', '.join(sorted(invalid_types))}")

        data = await self._fetch(
            "https://api.themoviedb.org/3/watch/providers/movie",
            {"api_key": self.api_key, "watch_region": region},
        )
        if data is None or not isinstance(data.get("results"), list):
            raise RuntimeError(f"Failed to retrieve watch providers for {region}")
        provider_ids = {
            str(p["provider_id"])
            for p in data["results"]
            if p.get("provider_id") is not None
            and Provider.normalize_name((p.get("provider_name") or "").strip()).lower() == provider_name.value.lower()
        }
        if not provider_ids:
            return []

        discover_url = "https://api.themoviedb.org/3/discover/movie"
        params = {
            "api_key": self.api_key,
            "watch_region": region,
            "with_watch_providers": "|".join(sorted(provider_ids)),
        }
        if monetization_types:
            params["with_watch_monetization_types"] = "|".join(monetization_types)

        max_pages = 500
        max_results = 10_000
        sort_orders = ("original_title.asc", "primary_release_date.asc", "original_title.desc")

        def label(query: dict) -> str:
            return (
                f"{provider_name.value} ({region}), "
                f"votes={query.get('vote_count.gte', 0)}..{query.get('vote_count.lte', 'ANY')}, "
                f"genres={query.get('with_genres', '-')}, excluded={query.get('without_genres', '-')}, "
                f"{query['sort_by']}"
            )

        async def fetch_page(query: dict, page: int) -> dict:
            """Retry an individual failed page instead of restarting the region."""
            for attempt in range(3):
                delay = 2**attempt
                try:
                    response = await self._fetch(discover_url, {**query, "page": page})
                    if not isinstance(response, dict):
                        raise TypeError("missing or invalid JSON response")
                    if response.get("page") != page:
                        raise RuntimeError(f"response page was {response.get('page')!r}")
                    for field in ("total_pages", "total_results"):
                        if type(response.get(field)) is not int or response[field] < 0:
                            raise RuntimeError(f"invalid {field}: {response.get(field)!r}")
                    rows = response.get("results")
                    if not isinstance(rows, list) or any(
                        not isinstance(row, dict) or type(row.get("id")) is not int or row["id"] <= 0 for row in rows
                    ):
                        raise RuntimeError("invalid results or movie ID")
                    return response
                except HTTPStatusError as exc:
                    status = exc.response.status_code
                    if status != 429 and not 500 <= status < 600:
                        raise RuntimeError(f"{label(query)}: page {page} returned HTTP {status}") from exc
                    if attempt == 2:
                        raise RuntimeError(f"{label(query)}: page {page} returned HTTP {status}") from exc
                    retry_after = exc.response.headers.get("Retry-After", "")
                    if retry_after.isdigit():
                        delay = max(delay, int(retry_after))
                except (RequestError, RuntimeError) as exc:
                    if attempt == 2:
                        raise RuntimeError(f"{label(query)}: page {page} failed: {type(exc).__name__}: {exc}") from exc
                await asyncio.sleep(delay)
            raise AssertionError("unreachable")

        async def split_range(query: dict, first: dict) -> set[str]:
            # Keep undated movies eligible. Vote counts are nonnegative integers.
            low = query.get("vote_count.gte", 0)
            high = query.get("vote_count.lte")
            if any(
                "vote_count" in row and (row["vote_count"] < low or (high is not None and row["vote_count"] > high))
                for row in first["results"]
            ):
                raise RuntimeError(f"{label(query)}: TMDB returned votes outside the requested range")
            if high is None and low >= 10**10:
                raise RuntimeError(f"{label(query)}: unable to narrow open vote range")
            if high is None or low < high:
                # Grow open ranges by decades, bisect bounded ranges.
                midpoint = max(9, low * 10 - 1) if high is None else (low + high) // 2
                left = {**query, "vote_count.lte": midpoint}
                right = {**query, "vote_count.gte": midpoint + 1}
            else:
                # A single vote count (especially zero) can still exceed the cap.
                # Split on membership in ONE genre so multi-genre movies occur
                # only once and movies with no genres stay in the excluded side.
                included = query.get("with_genres", "").split(",") if "with_genres" in query else []
                excluded = query.get("without_genres", "").split(",") if "without_genres" in query else []
                counts: dict[str, int] = {}
                for row in first["results"]:
                    for genre in row.get("genre_ids") or []:
                        key = str(genre)
                        if key not in included and key not in excluded:
                            counts[key] = counts.get(key, 0) + 1
                if not counts:
                    raise RuntimeError(f"{label(query)}: no further genre split available")
                genre_id = min(counts, key=lambda key: abs(2 * counts[key] - len(first["results"])))
                left = {**query, "with_genres": ",".join([*included, genre_id])}
                right = {**query, "without_genres": ",".join([*excluded, genre_id])}

            movie_ids = await fetch_ids(left)
            other_ids = await fetch_ids(right)
            overlap = movie_ids & other_ids
            if overlap:
                raise RuntimeError(f"{label(query)}: {len(overlap)} IDs occur in disjoint partitions")
            movie_ids.update(other_ids)
            expected = first["total_results"]
            actual = len(movie_ids)
            # Preserve the existing possible lower-bound convention for oversized totals.
            if actual != expected and not (expected == 20_001 and actual > expected):
                print(
                    f"[yellow][TMDB] {label(query)}: parent reported {expected:,}, "
                    f"partitions returned {actual:,} unique IDs. Completeness unverified.[/]"
                )
            return movie_ids

        async def fetch_ids(base_query: dict) -> set[str]:
            failures: list[str] = []
            expected = 0
            max_count_discrepancy = 3
            shortfall_candidates: list[tuple[int, set[str]]] = []
            for sort_by in sort_orders:
                query = {**base_query, "sort_by": sort_by}
                first = await fetch_page(query, 1)
                pages, expected = first["total_pages"], first["total_results"]
                if pages > max_pages or expected > max_results:
                    return await split_range(query, first)

                if pages in (0, 1) and expected == 0 and not first["results"]:
                    return set()
                if pages == 0 or expected == 0:
                    failures.append(f"{label(query)}: inconsistent first-page metadata")
                    continue

                async with asyncio.TaskGroup() as group:
                    tasks = [group.create_task(fetch_page(query, p)) for p in range(2, pages + 1)]
                responses = [first, *(task.result() for task in tasks)]

                ids: set[str] = set()
                raw_count = 0
                duplicate_pages: list[int] = []
                empty_pages: list[int] = []
                changed_pages: list[int] = []
                for response in responses:
                    page_ids = [str(row["id"]) for row in response["results"]]
                    page_set = set(page_ids)
                    raw_count += len(page_ids)
                    if len(page_set) != len(page_ids) or ids & page_set:
                        duplicate_pages.append(response["page"])
                    if not page_ids and expected:
                        empty_pages.append(response["page"])
                    if (response["total_pages"], response["total_results"]) != (pages, expected):
                        changed_pages.append(response["page"])
                    ids.update(page_set)

                clean_snapshot = len(ids) == raw_count and not duplicate_pages and not empty_pages and not changed_pages

                if clean_snapshot:
                    if len(ids) == expected:
                        return ids

                    if 0 < expected - len(ids) <= max_count_discrepancy:
                        shortfall_candidates.append((expected, ids.copy()))

                failures.append(
                    f"{label(query)}: expected={expected}, raw={raw_count}, unique={len(ids)}, "
                    f"duplicates={raw_count - len(ids)}, duplicate_pages={duplicate_pages[:15]}, "
                    f"empty_pages={empty_pages[:15]}, changed_metadata_pages={changed_pages[:15]}"
                )
                # Discard this inconsistent snapshot. Never union different sorts to force a count match.

            # Accept a small count discrepancy only when every sorting
            # method independently returned the same clean set of IDs
            # and reported the same expected count.
            if len(shortfall_candidates) == len(sort_orders):
                candidate_expected, candidate_ids = shortfall_candidates[0]

                if all(count == candidate_expected and ids == candidate_ids for count, ids in shortfall_candidates):
                    print(
                        f"[yellow][TMDB] {label(query)}: all sorts returned {len(candidate_ids):,} "
                        f"of {candidate_expected:,} IDs. Completeness unverified.[/]"
                    )
                    return candidate_ids

            # Retry unstable pagination in smaller partitions, never by
            # scanning the full catalogue again after a split.
            if expected > 0 and pages > 0:
                try:
                    return await split_range(query, first)
                except RuntimeError as exc:
                    failures.append(str(exc))
            raise RuntimeError("Could not retrieve a consistent TMDB catalogue:\n" + "\n".join(failures))

        return sorted(await fetch_ids(params), key=int)

    # async def get_ids_for_provider(
    #     self,
    #     provider_name: ProviderName,
    #     region: str | None = None,
    #     *monetization_types: str,
    # ) -> list[str]:
    #     """
    #     Get TMDB movie IDs available on the given provider
    #     in the specified region.

    #     Args:
    #         provider_name (ProviderName): The watch provider.
    #         region (str): ISO 3166-1 alpha-2 region code.
    #         *monetization_types (str): Availability types:
    #             flatrate, free, ads, rent, buy.
    #             If omitted, all monetization types are included.
    #     Returns:
    #         list[str]: Unique TMDB movie IDs available on
    #             the specified provider.
    #     Raises:
    #         ValueError: If a region or monetization type is invalid.
    #         RuntimeError: If the catalogue cannot be fully retrieved.
    #         TypeError: If the response from TMDB is not valid JSON.
    #         httpx.HTTPStatusError: If a TMDB API request fails.
    #     """

    #     if region is None:
    #         regions = await self.get_provider_regions(provider_name)
    #         movie_ids: set[str] = set()
    #         for i in range(0, len(regions), 5):
    #             results = await asyncio.gather(
    #                 *(self.get_ids_for_provider(provider_name, watch_region, *monetization_types) for watch_region in regions[i : i + 5])
    #             )
    #             for ids in results:
    #                 movie_ids.update(ids)
    #         return sorted(movie_ids, key=int)

    #     region = region.strip().upper()
    #     if not re.fullmatch(r"[A-Z]{2}", region):
    #         raise ValueError(f"Invalid region: {region}")
    #     valid_types = {"flatrate", "free", "ads", "rent", "buy"}
    #     monetization_types = tuple(dict.fromkeys(t.strip().lower() for t in monetization_types))
    #     invalid_types = set(monetization_types) - valid_types
    #     if invalid_types:
    #         raise ValueError(f"Invalid monetization types: {', '.join(sorted(invalid_types))}")

    #     data = await self._fetch(
    #         "https://api.themoviedb.org/3/watch/providers/movie",
    #         {"api_key": self.api_key, "watch_region": region},
    #     )
    #     if data is None or not isinstance(data.get("results"), list):
    #         raise RuntimeError(f"Failed to retrieve watch providers for {region}")
    #     provider_ids = {
    #         str(p["provider_id"])
    #         for p in data["results"]
    #         if p.get("provider_id") is not None
    #         and Provider.normalize_name((p.get("provider_name") or "").strip()).lower() == provider_name.value.lower()
    #     }
    #     if not provider_ids:
    #         return []

    #     discover_url = "https://api.themoviedb.org/3/discover/movie"
    #     params = {
    #         "api_key": self.api_key,
    #         "watch_region": region,
    #         "with_watch_providers": "|".join(sorted(provider_ids)),
    #     }
    #     if monetization_types:
    #         params["with_watch_monetization_types"] = "|".join(monetization_types)

    #     max_pages = 500
    #     max_results = 10_000
    #     sort_orders = ("original_title.asc", "primary_release_date.asc", "original_title.desc")
    #     year_ranges = (
    #         (1800, 1849),
    #         (1850, 1899),
    #         (1900, 1949),
    #         (1950, 1999),
    #         (2000, 2009),
    #         (2010, 2019),
    #         (2020, 2029),
    #         (2030, 2099),
    #     )

    #     def label(query: dict) -> str:
    #         return (
    #             f"{provider_name.value} ({region}), "
    #             f"{query.get('primary_release_date.gte', 'ANY')}.."
    #             f"{query.get('primary_release_date.lte', 'ANY')}, {query['sort_by']}"
    #         )

    #     async def fetch_page(query: dict, page: int) -> dict:
    #         """Retry an individual failed page instead of restarting the region."""
    #         for attempt in range(3):
    #             delay = 2**attempt
    #             try:
    #                 response = await self._fetch(discover_url, {**query, "page": page})
    #                 if not isinstance(response, dict):
    #                     raise TypeError("missing or invalid JSON response")
    #                 if response.get("page") != page:
    #                     raise RuntimeError(f"response page was {response.get('page')!r}")
    #                 for field in ("total_pages", "total_results"):
    #                     if type(response.get(field)) is not int or response[field] < 0:
    #                         raise RuntimeError(f"invalid {field}: {response.get(field)!r}")
    #                 rows = response.get("results")
    #                 if not isinstance(rows, list) or any(
    #                     not isinstance(row, dict) or type(row.get("id")) is not int or row["id"] <= 0 for row in rows
    #                 ):
    #                     raise RuntimeError("invalid results or movie ID")
    #                 return response
    #             except HTTPStatusError as exc:
    #                 status = exc.response.status_code
    #                 if status != 429 and not 500 <= status < 600:
    #                     raise RuntimeError(f"{label(query)}: page {page} returned HTTP {status}") from exc
    #                 if attempt == 2:
    #                     raise RuntimeError(f"{label(query)}: page {page} returned HTTP {status}") from exc
    #                 retry_after = exc.response.headers.get("Retry-After", "")
    #                 if retry_after.isdigit():
    #                     delay = max(delay, int(retry_after))
    #             except (RequestError, RuntimeError) as exc:
    #                 if attempt == 2:
    #                     raise RuntimeError(f"{label(query)}: page {page} failed: {type(exc).__name__}: {exc}") from exc
    #             await asyncio.sleep(delay)
    #         raise AssertionError("unreachable")

    #     async def recover_missing_ids(
    #         movie_ids: set[str],
    #         expected: int,
    #     ) -> set[str]:
    #         """Recover movie IDs potentially excluded by date partitioning."""

    #         async def fetch_window(sort_by: str, limit: int) -> set[str]:
    #             query = {**params, "sort_by": sort_by}
    #             first = await fetch_page(query, 1)
    #             pages = min(first["total_pages"], max_pages, limit)

    #             async with asyncio.TaskGroup() as group:
    #                 tasks = [group.create_task(fetch_page(query, page)) for page in range(2, pages + 1)]

    #             responses = [first, *(task.result() for task in tasks)]

    #             return {str(row["id"]) for response in responses for row in response["results"]}

    #         recovered: set[str] = set()

    #         # First, cheaply check both ends of the unfiltered date
    #         # ordering for movies excluded by the date partitions.
    #         for sort_by in (
    #             "primary_release_date.asc",
    #             "primary_release_date.desc",
    #         ):
    #             recovered.update(await fetch_window(sort_by, 2))

    #             if len(movie_ids | recovered) >= expected:
    #                 return recovered - movie_ids

    #         # For catalogues within twice the pagination limit,
    #         # scan from both ends of the unfiltered title ordering.
    #         if expected <= max_results * 2:
    #             page_limit = min(max_pages, (expected + 39) // 40 + 2)

    #             for sort_by in (
    #                 "original_title.asc",
    #                 "original_title.desc",
    #             ):
    #                 recovered.update(await fetch_window(sort_by, page_limit))

    #                 if len(movie_ids | recovered) >= expected:
    #                     break

    #         return recovered - movie_ids

    #     async def split_range(start: date | None, end: date | None, expected: int) -> set[str]:
    #         if start is None:
    #             ranges = [(date(a, 1, 1), date(b, 12, 31)) for a, b in year_ranges]
    #         elif start < end:
    #             if start.year < end.year:
    #                 midpoint = date((start.year + end.year) // 2, 12, 31)
    #             else:
    #                 midpoint = start + (end - start) // 2
    #             ranges = [(start, midpoint), (midpoint + timedelta(days=1), end)]
    #         else:
    #             raise RuntimeError(f"Cannot subdivide {provider_name.value} ({region}) on {start}")

    #         movie_ids: set[str] = set()
    #         for a, b in ranges:
    #             child_ids = await fetch_ids(a, b)
    #             overlap = movie_ids & child_ids
    #             if overlap:
    #                 raise RuntimeError(f"{provider_name.value} ({region}): {len(overlap)} IDs occur in disjoint date ranges")
    #             movie_ids.update(child_ids)

    #         # Attempt to recover movies excluded by date filtering.
    #         # Only perform unfiltered recovery at the root level.
    #         if start is None and end is None and len(movie_ids) < expected:
    #             try:
    #                 recovered = await recover_missing_ids(movie_ids, expected)
    #                 if recovered:
    #                     movie_ids.update(recovered)
    #             except Exception as exc:
    #                 print(f"[yellow][TMDB] Recovery failed for {provider_name.value} ({region}): {exc!s}[/]")

    #         actual = len(movie_ids)

    #         # Treat 20,001 as a possible lower-bound sentinel.
    #         mismatch = actual < expected if expected == 20_001 else actual != expected

    #         if mismatch:
    #             print(
    #                 f"[yellow][TMDB] {provider_name.value} ({region}), "
    #                 f"{start}..{end}: expected {expected:,} movie IDs, "
    #                 f"retrieved {actual:,} unique IDs "
    #                 f"(difference: {actual - expected:+,}). "
    #                 f"Continuing with retrieved IDs.[/]"
    #             )

    #         return movie_ids

    #     async def fetch_ids(start: date | None = None, end: date | None = None) -> set[str]:
    #         base_query = params.copy()
    #         if start is not None and end is not None:
    #             base_query["primary_release_date.gte"] = start.isoformat()
    #             base_query["primary_release_date.lte"] = end.isoformat()

    #         failures: list[str] = []
    #         expected = 0
    #         max_count_discrepancy = 3
    #         shortfall_candidates: list[tuple[int, set[str]]] = []
    #         for sort_by in sort_orders:
    #             query = {**base_query, "sort_by": sort_by}
    #             first = await fetch_page(query, 1)
    #             pages, expected = first["total_pages"], first["total_results"]
    #             if pages > max_pages or expected > max_results:
    #                 return await split_range(start, end, expected)

    #             if pages in (0, 1) and expected == 0 and not first["results"]:
    #                 return set()
    #             if pages == 0 or expected == 0:
    #                 failures.append(f"{label(query)}: inconsistent first-page metadata")
    #                 continue

    #             async with asyncio.TaskGroup() as group:
    #                 tasks = [group.create_task(fetch_page(query, p)) for p in range(2, pages + 1)]
    #             responses = [first, *(task.result() for task in tasks)]

    #             ids: set[str] = set()
    #             raw_count = 0
    #             duplicate_pages: list[int] = []
    #             empty_pages: list[int] = []
    #             changed_pages: list[int] = []
    #             for response in responses:
    #                 page_ids = [str(row["id"]) for row in response["results"]]
    #                 page_set = set(page_ids)
    #                 raw_count += len(page_ids)
    #                 if len(page_set) != len(page_ids) or ids & page_set:
    #                     duplicate_pages.append(response["page"])
    #                 if not page_ids and expected:
    #                     empty_pages.append(response["page"])
    #                 if (response["total_pages"], response["total_results"]) != (pages, expected):
    #                     changed_pages.append(response["page"])
    #                 ids.update(page_set)

    #             clean_snapshot = len(ids) == raw_count and not duplicate_pages and not empty_pages and not changed_pages

    #             if clean_snapshot:
    #                 if len(ids) == expected:
    #                     return ids

    #                 if 0 < expected - len(ids) <= max_count_discrepancy:
    #                     shortfall_candidates.append((expected, ids.copy()))

    #             failures.append(
    #                 f"{label(query)}: expected={expected}, raw={raw_count}, unique={len(ids)}, "
    #                 f"duplicates={raw_count - len(ids)}, duplicate_pages={duplicate_pages[:15]}, "
    #                 f"empty_pages={empty_pages[:15]}, changed_metadata_pages={changed_pages[:15]}"
    #             )
    #             # Discard this inconsistent snapshot. Never union different sorts to force a count match.

    #         # Accept a small count discrepancy only when every sorting
    #         # method independently returned the same clean set of IDs
    #         # and reported the same expected count.
    #         if len(shortfall_candidates) == len(sort_orders):
    #             candidate_expected, candidate_ids = shortfall_candidates[0]

    #             if all(count == candidate_expected and ids == candidate_ids for count, ids in shortfall_candidates):
    #                 return candidate_ids

    #         # A smaller date range may avoid unstable pagination boundaries.
    #         # Avoid date filtering on an unbounded query that already fits the API limit:
    #         # it could exclude movies without a primary release date.
    #         if start is not None and start < end:
    #             try:
    #                 return await split_range(start, end, expected)
    #             except RuntimeError as exc:
    #                 failures.append(str(exc))
    #         raise RuntimeError("Could not retrieve a consistent TMDB catalogue:\n" + "\n".join(failures))

    #     return sorted(await fetch_ids(), key=int)

    async def get_provider_regions(self, provider_name: ProviderName) -> list[str]:
        data: dict = await self._fetch(
            "https://api.themoviedb.org/3/watch/providers/movie",
            {"api_key": self.api_key},
        )

        if data is None or "results" not in data:
            raise RuntimeError("Failed to retrieve TMDB watch provider regions")

        regions = set()
        for provider in data["results"]:
            provider: dict
            name = (provider.get("provider_name") or "").strip()
            canonical_name = Provider.normalize_name(name)

            if canonical_name.lower() == provider_name.value.lower():
                regions.update(provider["display_priorities"].keys())

        return sorted(regions)


async def _cleanup_clients() -> None:
    """Automatically close clients before their event loop shuts down."""
    loop = asyncio.get_running_loop()
    clients = [client for client in _active_clients.copy() if client._loop is loop]

    try:
        if not clients:
            return

        results = await asyncio.gather(
            *(client.close() for client in clients),
            return_exceptions=True,
        )

        success = True

        for result in results:
            if isinstance(result, BaseException):
                success = False
                print(f"[red][TMDB] Failed to close client: {result}[/red]")

        if success:
            print("[green][TMDB][/green] Closed all active TMDBClient sessions.")
    finally:
        _registered_loops.discard(loop)
