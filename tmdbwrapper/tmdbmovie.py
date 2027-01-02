import os
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import ClassVar

from tmdbwrapper.imdb import IMDBMovie


class ProviderName(Enum):
    """Canonical provider names."""

    ABC = "ABC"
    ABC_IVIEW = "ABC iview"
    ACONTRA_PLUS = "Acontra Plus"
    ACONTRA_PLUS_AMAZON_CHANNEL = "Acontra Plus Amazon Channel"
    ACORNTV = "AcornTV"
    ACORNTV_AMAZON_CHANNEL = "AcornTV Amazon Channel"
    ACORNTV_APPLE_TV = "Acorn TV Apple TV"
    ACTION_MAX_AMAZON_CHANNEL = "Action Max Amazon Channel"
    ACTION_ZONE_AMAZON_CHANNEL = "Action Zone Amazon Channel"
    ADRENALIN_AMAZON_CHANNEL = "Adrenalin Amazon channel"
    ADRENALINA_PURA_AMAZON_CHANNEL = "Adrenalina Pura Amazon channel"
    ADULT_SWIM = "Adult Swim"
    ALLBLK = "ALLBLK"
    ALLENTE = "Allente"
    ALLESKINO = "Alleskino"
    ALLESKINO_AMAZON_CHANNEL = "Alleskino Amazon Channel"
    AMASIA_PLUS_AMAZON_CHANNEL = "Amasia+ Amazon Channel"
    AMAZON_PRIME_VIDEO = "Amazon Prime Video"
    AMC = "AMC"
    AMC_CHANNELS_AMAZON_CHANNEL = "AMC Channels Amazon Channel"
    AMC_PLUS = "AMC+"
    AMC_PLUS_AMAZON_CHANNEL = "AMC+ Amazon Channel"
    AMC_PLUS_APPLE_TV_CHANNEL = "AMC Plus Apple TV Channel"
    AMC_PLUS_ROKU_PREMIUM_CHANNEL = "AMC+ Roku Premium Channel"
    ANNI_DUEMILA_AMAZON_CHANNEL = "Anni Duemila Amazon Channel"
    APPLE_TV = "Apple TV"
    APPLE_TV_AMAZON_CHANNEL = "Apple TV Amazon Channel"
    APPLE_TV_PLUS = "Apple TV+"
    AQUARIUS_AMAZON_CHANNEL = "Aquarius Amazon Channel"
    ARD_PLUS = "ARD Plus"
    ARD_PLUS_AMAZON_CHANNEL = "ARD Plus Amazon channel"
    ARD_PLUS_APPLE_TV_CHANNEL = "ARD Plus Apple TV channel"
    ARTE = "Arte"
    ARTE_AMAZON_CHANNEL = "Arte Amazon Channel"
    ARTE_BOUTIQUE = "ARTE Boutique"
    ARTHAUS_PLUS = "Arthaus+"
    ARTHAUS_AMAZON_CHANNEL = "Amazon Arthaus Channel"
    ARTHOUSE_CNMA = "ArthouseCNMA"
    ARTHOUSE_CNMA_AMAZON_CHANNEL = "Arthouse CNMA Amazon Channel"
    ASIANCRUSH = "AsianCrush"
    ATRES_PLAYER = "Atres Player"
    ATRES_PLAYER_AMAZON_CHANNEL = "Atresplayer Amazon Channel"
    AXN_BLACK_AMAZON_CHANNEL = "AXN Black Amazon Channel"
    AXN_WHITE_AMAZON_CHANNEL = "AXN White Amazon Channel"
    A_AND_E = "A&E"
    BATTLEZONE_AMAZON_CHANNEL = "BATTLEZONE Amazon Channel"
    BBC_AMERICA = "BBC America"
    BBC_IPLAYER = "BBC iPlayer"
    BBOX_VOD = "Bbox VOD"
    BEAMAFILM = "Beamafilm"
    BELAS_ARTES_A_LA_CARTE = "Belas Artes à La Carte"
    BE_TV_GO = "Be TV Go"
    BFI_PLAYER = "BFI Player"
    BFI_PLAYER_AMAZON_CHANNEL = "BFI Player Amazon Channel"
    BFI_PLAYER_APPLE_TV_CHANNEL = "BFI Player Apple TV Channel"
    BINGE = "BINGE"
    BINGE_AMAZON_CHANNEL = "Binge Amazon Channel"
    BLOCKBUSTER = "Blockbuster"
    BLOODY_MOVIES_AMAZON_CHANNEL = "Bloody Movies Amazon Channel"
    BLUE_SWAN_ENTERTAINMENT_PLUS_AMAZON_CHANNEL = "Blue Swan Entertainment+ Amazon Channel"
    BLUE_TV = "blue TV"
    BOOH_AMAZON_CHANNEL = "Booh Amazon Channel"
    BOX_BRAZIL_PLAY_AMAZON_CHANNEL = "Box Brazil Play Amazon Channel"
    BROADWAYHD = "BroadwayHD"
    BROADWAY_HD_AMAZON_CHANNEL = "Broadway HD Amazon Channel"
    BRITBOX = "BritBox"
    BRITBOX_AMAZON_CHANNEL = "BritBox Amazon Channel"
    BRITBOX_APPLE_TV_CHANNEL = "BritBox Apple TV Channel"
    BYUTV = "BYUtv"
    CANAL_PLUS = "Canal+"
    CANAL_VOD = "Canal VOD"
    CATCHPLAY = "Catchplay"
    CDA_PREMIUM = "CDA Premium"
    CG_COLLECTION_AMAZON_CHANNEL = "CG Collection Amazon channel"
    CG_TV_STREAMING = "CG TV STREAMING"
    CHAI_FLICKS = "Chai Flicks"
    CHANNEL_101_AMAZON_CHANNEL = "Channel 101 Amazon Channel"
    CHANNEL_4_PLUS = "Channel 4 Plus"
    CHANNEL_K_AMAZON_CHANNEL = "Channel K Amazon Channel"
    CHAUPAL_AMAZON_CHANNEL = "Chaupal Amazon Channel"
    CHILI = "CHILI"
    CINDIE_AMAZON_CHANNEL = "Cindie Amazon Channel"
    CINEART_PRESENTS_AMAZON_CHANNEL = "Cineart presents Amazon Channel"
    CINEASTERNA = "Cineasterna"
    CINEAUTORE_AMAZON_CHANNEL = "CineAutore Amazon Channel"
    CINEFIL_WOW_PLUS_AMAZON_CHANNEL = "Cinefil Wow Plus Amazon Channel"
    CINEMA_OF_HEARTS_AMAZON_CHANNEL = "Cinema of Hearts Amazon Channel"
    CINEMAS_A_LA_DEMANDE = "Cinemas a la Demande"
    CINEMAX_AMAZON_CHANNEL = "Cinemax Amazon Channel"
    CINEMAX_APPLE_TV_CHANNEL = "Cinemax Apple TV Channel"
    CINEMEMBER = "CineMember"
    CINEAVVENTURA_AMAZON_CHANNEL = "CineAvventura Amazon Channel"
    CINE_DARK_AMAZON_CHANNEL = "CINE Dark Amazon Channel"
    CINE_PLUS_OCS_AMAZON_CHANNEL = "Cine+ OCS Amazon Channel"
    CINOBO = "Cinobo"
    CINU = "Cinu"
    CLARO_TV_PLUS = "Claro tv+"
    CLARO_VIDEO = "Claro video"
    CLUB_ILLICO = "Club Illico"
    COSMOGO = "CosmoGo"
    CRAVE = "Crave"
    CRAVE_AMAZON_CHANNEL = "Crave Amazon Channel"
    CRITERION_CHANNEL = "Criterion Channel"
    CRUNCHYROLL = "Crunchyroll"
    CRUNCHYROLL_AMAZON_CHANNEL = "Crunchyroll Amazon Channel"
    CULTPIX = "Cultpix"
    CURIOSITY_STREAM = "Curiosity Stream"
    CURIOSITY_STREAM_AMAZON_CHANNEL = "Curiosity Stream Amazon Channel"
    CURIOSITY_STREAM_APPLE_TV_CHANNEL = "Curiosity Stream Apple TV Channel"
    CURTAON_AMAZON_CHANNEL = "CurtaOn Amazon Channel"
    CURZON_HOME_CINEMA = "Curzon Home Cinema"
    CURZON_AMAZON_CHANNEL = "Curzon Amazon Channel"
    DANIME_AMAZON_CHANNEL = "dAnime Amazon Channel"
    DEKKOO = "Dekkoo"
    DIAMOND_FILMS_AMAZON_CHANNEL = "Diamond Films Amazon Channel"
    DISASTER_X_AMAZON_CHANNEL = "Disaster X Amazon Channel"
    DISCOVERY_PLUS = "Discovery+"
    DISCOVERY_PLUS_AMAZON_CHANNEL = "Discovery+ Amazon Channel"
    DISNEYNOW = "DisneyNOW"
    DISNEY_PLUS = "Disney Plus"
    DISNEY_PLUS_AMAZON_CHANNEL = "Disney+ Amazon Channel"
    DOBRE_BO_POLSKIE_AMAZON_CHANNEL = "Dobre,bo polskie Amazon Channel"
    DOCPLAY = "DocPlay"
    DOCPLAY_AMAZON_CHANNEL = "DocPlay Amazon Channel"
    DOCSVILLE = "DOCSVILLE"
    DOCURAMAFILMS_AMAZON_CHANNEL = "DocuramaFilms Amazon Channel"
    DRAKEN_FILM = "Draken Film"
    DRTV = "DRTV"
    EAGLE_MAGIC_AMAZON_CHANNEL = "Eagle Magic Amazon Channel"
    EAGLE_NO_LIMITS_AMAZON_CHANNEL = "Eagle No Limits Amazon Channel"
    ELISA_VIIHDE = "Elisa Viihde"
    EROS_NOW_AMAZON_CHANNEL = "Eros Now Amazon Channel"
    ETERNAL_FAMILY = "Eternal Family"
    EUROPEAN_CHANNEL_AMAZON_CHANNEL = "European Channel Amazon Channel"
    EYE_FILM_PLAYER = "Eye Film Player"
    FANDANGO_AT_HOME = "Fandango At Home"
    FANDOR = "Fandor"
    FANDOR_AMAZON_CHANNEL = "Fandor Amazon Channel"
    FAR_EAST_AMAZON_CHANNEL = "Far East Amazon Channel"
    FAWESOME = "Fawesome"
    FEAR_AMAZON_CHANNEL = "FEAR Amazon Channel"
    FETCH_TV = "Fetch TV"
    FIFTY_CENT_ACTION_AMAZON_CHANNEL = "Fifty cent Action Amazon Channel"
    FILM_TOTAL_AMAZON_CHANNEL = "Film Total Amazon Channel"
    FILMBOX_PLUS = "FilmBox+"
    FILMBOX_PLUS_NOW_AMAZON_CHANNEL = "FILMBOX+ Now Amazon Channel"
    FILMELIER_PLUS_AMAZON_CHANNEL = "Filmelier Plus Amazon Channel"
    FILMIN = "Filmin"
    FILMINGO = "Filmingo"
    FILMLEGENDEN_AMAZON_CHANNEL = "Filmlegenden Amazon Channel"
    FILMO = "FILMO"
    FILMOTEKET = "Filmoteket"
    FILMPALAST_AMAZON_CHANNEL = "Filmpalast Amazon Channel"
    FILMSTRIBEN = "Filmstriben"
    FILMTASTIC = "Filmtastic"
    FILMTASTIC_AMAZON_CHANNEL = "Filmtastic Amazon Channel"
    FILMZIE = "Filmzie"
    FLIXFLING = "FlixFling"
    FLIXHOUSE = "FlixHouse"
    FLIXOLE = "FlixOlé"
    FLIXOLE_AMAZON_CHANNEL = "FlixOlé Amazon Channel"
    FLIXOLE_APPLE_TV_CHANNEL = "FlixOlé Apple TV Channel"
    FOD = "FOD"
    FOD_CHANNEL_AMAZON_CHANNEL = "FOD Channel Amazon Channel"
    FOUND_TV = "FOUND TV"
    FOXTEL_NOW = "Foxtel Now"
    FRANATIC_AMAZON_CHANNEL = "Franatic Amazon Channel"
    FRANCE_CHANNEL_AMAZON_CHANNEL = "France Channel Amazon Channel"
    FRANCE_TV_AMAZON_CHANNEL = "France TV Amazon Channel"
    FREAKS_ON_AMAZON_CHANNEL = "Freaks On Amazon Channel"
    FREEFORM = "Freeform"
    FREE_MOVIES_PLUS = "Free Movies Plus"
    FREENET_MEINVOD = "Freenet meinVOD"
    FUBOTV = "fuboTV"
    FULL_ACTION_AMAZON_CHANNEL = "Full Action Amazon Channel"
    FXNOW = "FXNow"
    GALACTIC_STREAM_AMAZON_CHANNEL = "Galactic Stream Amazon Channel"
    GLOBOPLAY = "Globoplay"
    GO3 = "Go3"
    GOLDMINES_PLAY_AMAZON_CHANNEL = "Goldmines Play Amazon Channel"
    GOOGLE_PLAY_MOVIES = "Google Play Movies"
    GUIDEDOC = "GuideDoc"
    HALLMARK_PLUS_AMAZON_CHANNEL = "Hallmark+ Amazon Channel"
    HBO_MAX = "HBO Max"
    HBO_MAX_AMAZON_CHANNEL = "HBO Max Amazon Channel"
    HBO_MAX_ON_U_NEXT = "HBO Max on U-Next"
    HERE_TV = "Here TV"
    HIDIVE = "HiDive"
    HIDIVE_AMAZON_CHANNEL = "HiDive Amazon Channel"
    HISTORAMA = "Historama"
    HISTORAMA_AMAZON_CHANNEL = "Historama Amazon Channel"
    HISTORAMA_APPLE_TV_CHANNEL = "Historama Apple TV Channel"
    HISTORY_VAULT = "History Vault"
    HI_YAH = "Hi-YAH"
    HOICHOI = "Hoichoi"
    HOICHOI_AMAZON_CHANNEL = "Hoichoi Amazon Channel"
    HOICHOI_APPLE_TV_CHANNEL = "Hoichoi Apple TV Channel"
    HOLLYWOOD_SUITE = "Hollywood Suite"
    HOLLYWOOD_SUITE_AMAZON_CHANNEL = "Hollywood Suite Amazon Channel"
    HOME_OF_HORROR = "Home of Horror"
    HOME_OF_HORROR_AMAZON_CHANNEL = "Home of Horror Amazon Channel"
    HOOPLA = "Hoopla"
    HOTSTAR = "Hotstar"
    HULU = "Hulu"
    HUNGAMA_PLAY = "Hungama Play"
    ICITOUTV = "iciTouTV"
    ICON_FILM_AMAZON_CHANNEL = "Icon Film Amazon Channel"
    IFLIX = "iflix"
    ILLICO_PLUS_AMAZON_CHANNEL = "Illico+ Amazon Channel"
    INDIEFLIX = "IndieFlix"
    INFINITY_PLUS_PLAN_FAMILIAR_AMAZON_CHANNEL = "Infinity+ plan familiar Amazon Channel"
    INFINITY_SELECTION_AMAZON_CHANNEL = "Infinity Selection Amazon Channel"
    INSOMNIA_AMAZON_CHANNEL = "Insomnia Amazon Channel"
    IQIYI = "iQIYI"
    ITUNES = "iTunes"
    ITVX_PREMIUM = "ITVX Premium"
    ITV_AMAZON_CHANNEL = "ITV Amazon Channel"
    IWONDER_FULL_AMAZON_CHANNEL = "iWonder Full Amazon Channel"
    JAIHO_AMAZON_CHANNEL = "JAIHO Amazon Channel"
    JIOHOTSTAR = "JioHotstar"
    JOYN = "Joyn"
    JOYN_PLUS = "Joyn Plus"
    JUPITER_PLUS = "Jupiter+"
    JUSTWATCHTV = "JustWatchTV"
    JUSTWATCH_TV_PLUS = "JustWatch TV Plus"
    KANOPY = "Kanopy"
    KINO_FILM_COLLECTION_AMAZON_CHANNEL = "Kino Film Collection Amazon Channel"
    KINO_FILMS_PLUS_AMAZON_CHANNEL = "kino films+ Amazon Channel"
    KINO_ON_DEMAND = "Kino on Demand"
    KINO_ORIENT_AMAZON_CHANNEL = "Kino Orient Amazon Channel"
    KINOPOISK = "Kinopoisk"
    KIRJASTOKINO = "Kirjastokino"
    KLASSIKI = "Klassiki"
    KLIKFILM = "KlikFilm"
    KOCOWA = "Kocowa"
    KPN = "KPN"
    LACINETEK = "LaCinetek"
    LACINETEK_AMAZON_CHANNEL = "LaCinetek Amazon Channel"
    LEONE_FILM_MAX_AMAZON_CHANNEL = "Leone Film MAX Amazon Channel"
    LEPSI_TV = "Lepsi TV"
    LE_VITE_DEGLI_ALRTI_AMAZON_CHANNEL = "Le vite degli altri Amazon Channel"
    LIFETIME = "Lifetime"
    LIFETIME_MOVIE_CLUB = "Lifetime Movie Club"
    LINE_TV = "LINE TV"
    LIONSGATE_PLAY = "Lionsgate Play"
    LIONSGATE_PLAY_AMAZON_CHANNEL = "Lionsgate Play Amazon Channel"
    LIONSGATE_PLAY_APPLE_TV_CHANNEL = "Lionsgate Play Apple TV Channel"
    LIONSGATE_PLUS_AMAZON_CHANNELS = "Lionsgate+ Amazon Channels"
    LOOKE = "Looke"
    LOOKE_AMAZON_CHANNEL = "Looke Amazon Channel"
    LOVE_AND_PASSION_AMAZON_CHANNEL = "Love and Passion Amazon Channel"
    LOVE_NATURE_AMAZON_CHANNEL = "Love Nature Amazon Channel"
    LRT_EPIKA = "LRT Epika"
    LTV_ONE = "LTV1"
    MADE_IN_EUROPE_AMAZON_CHANNEL = "Made in Europe Amazon Channel"
    MAGELLAN_TV = "Magellan TV"
    MAGENTA_TV = "MagentaTV"
    MAGENTA_TV_PLUS = "Magenta TV+"
    MANORAMAMAX_AMAZON_CHANNEL = "ManoramaMAX Amazon Channel"
    MAXDOME_STORE = "maxdome Store"
    MEDIAKLIKK = "MediaKlikk"
    MEDIASET_INFINITY = "Mediaset Infinity"
    MEJANE = "meJane"
    MERCADO_PLAY = "Mercado Play"
    MEWATCH = "Mewatch"
    MGM_AMAZON_CHANNEL = "MGM Amazon Channel"
    MGM_PLUS = "MGM Plus"
    MGM_PLUS_AMAZON_CHANNEL = "MGM+ Amazon Channel"
    MGM_PLUS_ROKU_PREMIUM_CHANNEL = "MGM Plus Roku Premium Channel"
    MHZ_CHOICE = "Mhz Choice"
    MHZ_CHOICE_AMAZON_CHANNEL = "Mhz Choice Amazon Channel"
    MIDNIGHT_FACTORY_AMAZON_CHANNEL = "MIDNIGHT FACTORY Amazon Channel"
    MIDNIGHT_PULP = "Midnight Pulp"
    MIDNIGHT_PULP_AMAZON_CHANNEL = "Midnight Pulp Amazon Channel"
    MOLOTOV_TV = "Molotov TV"
    MONOMAX = "Monomax"
    MONSTERS_AND_NIGHTMARES_AMAZON_CHANNEL = "Monsters and Nightmares Amazon Channel"
    MORE_TV = "More TV"
    MOVIEDOME_PLUS_AMAZON_CHANNEL = "Moviedome Plus Amazon Channel"
    MOVIESPHERE_PLUS_AMAZON_CHANNEL = "MovieSphere+ Amazon Channel"
    MOVISTARTV = "MovistarTV"
    MOVISTAR_PLUS = "Movistar Plus+"
    MTV_KATSOMO = "MTV Katsomo"
    MUBI = "MUBI"
    MUBI_AMAZON_CHANNEL = "MUBI Amazon Channel"
    MYMOVIES_ONE = "MYmovies One"
    MY_THEATER_PLUS_AMAZON_CHANNEL = "My Theater Plus Amazon Channel"
    NBC = "NBC"
    NEON_TV = "Neon TV"
    NETFLIX = "Netflix"
    NETMOVIES = "NetMovies"
    NETZKINO = "Netzkino"
    NETZKINO_SELECT_AMAZON_CHANNEL = "Netzkino Select Amazon Channel"
    NEXO_PLUS_AMAZON_CHANNEL = "Nexo+ Amazon Channel"
    NIGHT_FLIGHT_PLUS = "Night Flight Plus"
    NIKKATSU_PLUS_AMAZON_CHANNEL = "Nikkatsu Plus Amazon Channel"
    NORDISK_FILM_PLUS = "Nordisk Film+"
    NOVECENTO_AMAZON_CHANNEL = "Novecento Amazon Channel"
    NOW_TV = "Now TV"
    NOW_TV_CINEMA = "Now TV Cinema"
    NPO_START = "NPO Start"
    NRK_TV = "NRK TV"
    ORF_ON = "ORF ON"
    OKKO = "Okko"
    OLDFLIX = "Oldflix"
    ONEPLAY = "Oneplay"
    ORANGE_VOD = "Orange VOD"
    OSN_PLUS = "OSN+"
    OUTBUSTER_AMAZON_CHANNEL = "Outbuster Amazon Channel"
    OVID = "OVID"
    OZFLIX = "OzFlix"
    PARAMOUNT_PLUS = "Paramount Plus"
    PARAMOUNT_PLUS_AMAZON_CHANNEL = "Paramount+ Amazon Channel"
    PARAMOUNT_PLUS_APPLE_TV_CHANNEL = "Paramount Plus Apple TV Channel"
    PARAMOUNT_PLUS_ROKU_PREMIUM_CHANNEL = "Paramount+ Roku Premium Channel"
    PATHE_HOME = "Pathé Home"
    PATHE_THUIS = "Pathé Thuis"
    PBS = "PBS"
    PEACOCK = "Peacock"
    PEACOCK_AMAZON_CHANNEL = "Peacock Amazon Channel"
    PHILO = "Philo"
    PILOT_WP = "Pilot WP"
    PINOY_BOX_OFFICE_AMAZON_CHANNEL = "Pinoy Box Office Amazon Channel"
    PLANET_HORROR_AMAZON_CHANNEL = "Planet Horror Amazon Channel"
    PLAY_SUISSE = "Play Suisse"
    PLAYER = "Player"
    PLEX = "Plex"
    PLEX_CHANNEL = "Plex Channel"
    PLUS_GAGA_AMAZON_CHANNEL = "Plus GAGA Amazon Channel"
    PLUS_SHOCHIKU_AMAZON_CHANNEL = "Plus Shochiku Amazon Channel"
    POLSAT_BOX_GO = "Polsat Box Go"
    PREMIER = "Premier"
    PREMIERE_MAX = "Premiere Max"
    PREMIERY_CANAL_PLUS = "Premiery Canal+"
    PRIMA_PLUS = "Prima Plus"
    PROSIEBEN_FUN_AMAZON_CHANNEL = "ProSieben Fun Amazon Channel"
    PURE_FLIX = "Pure Flix"
    QUEENS_CLUB = "Queens Club"
    QUEENS_CLUB_AMAZON_CHANNEL = "Queens Club Amazon Channel"
    RAI_PLAY = "Rai Play"
    RAKUTEN_TV = "Rakuten TV"
    RARO_VIDEO_AMAZON_CHANNEL = "Raro Video Amazon Channel"
    RESERVA_IMOVISION_AMAZON_CHANNEL = "Reserva Imovision Amazon Channel"
    RETROCRUSH = "Retrocrush"
    RETROCRUSH_AMAZON_CHANNEL = "RetroCrush Amazon Channel"
    REVEEL = "Reveel"
    REVRY = "Revry"
    ROKU_CHANNEL = "Roku Channel"
    RTBF_AUVIO = "RTBF Auvio"
    RTL_PLUS = "RTL+"
    RTL_PLUS_MAX_AMAZON_CHANNEL = "RTL+ Max Amazon Channel"
    RTP_PLAY = "RTP Play"
    RTVE_PLAY = "RTVE Play"
    RUNTIME = "Runtime"
    RUUTU = "Ruutu"
    RUV = "RUV"
    SBS_ON_DEMAND = "SBS On Demand"
    SCREAMBOX_AMAZON_CHANNEL = "Screambox Amazon Channel"
    SCREAM_HUB_AMAZON_CHANNEL = "Scream Hub Amazon Channel"
    SERIAL_THRILLER_AMAZON_CHANNEL = "Serial Thriller Amazon Channel"
    SEVEN_ENTERTAINMENT_AMAZON_CHANNEL = "Seven Entertainment Amazon Channel"
    SF_ANYTIME = "SF Anytime"
    SFR_PLAY = "SFR Play"
    SHADOWZ = "Shadowz"
    SHADOWZ_AMAZON_CHANNEL = "Shadowz Amazon Channel"
    SHAHID_VIP = "Shahid VIP"
    SHIGEKI_STRONG_SP_AMAZON_CHANNEL = "Shigeki Strong SP Amazon Channel"
    SHOUT_FACTORY_TV = "Shout! Factory TV"
    SHOWMAX = "ShowMax"
    SHUDDER = "Shudder"
    SHUDDER_AMAZON_CHANNEL = "Shudder Amazon Channel"
    SHUDDER_APPLE_TV_CHANNEL = "Shudder Apple TV Channel"
    SKY = "Sky"
    SKYSHOWTIME = "SkyShowtime"
    SKYSHOWTIME_AMAZON_CHANNEL = "Sky Showtime Amazon Channel"
    SKY_GO = "Sky Go"
    SKY_STORE = "Sky Store"
    SKY_X = "Sky X"
    SLING_TV_ORANGE_AND_BLUE = "Sling TV Orange and Blue"
    SONY_LIV = "Sony Liv"
    SONY_LIV_AMAZON_CHANNEL = "Sonyliv Amazon Channel"
    SONY_ONE_AMAZON_CHANNEL = "Sony One Amazon Channel"
    SONY_PICTURES_AMAZON_CHANNEL = "Sony Pictures Amazon Channel"
    SONY_PICTURES_CORE_AMAZON_CHANNEL = "Sony Pictures Core Amazon Channel"
    SOONER = "Sooner"
    SOONER_AMAZON_CHANNEL = "Sooner Amazon Channel"
    SPECTRUM_ON_DEMAND = "Spectrum On Demand"
    STACKTV_AMAZON_CHANNEL = "StackTV Amazon Channel"
    STAN = "Stan"
    STARZ = "Starz"
    STARZPLAY = "STARZPLAY"
    STARZ_AMAZON_CHANNEL = "Starz Amazon Channel"
    STARZ_APPLE_TV_CHANNEL = "Starz Apple TV Channel"
    STARZ_ROKU_PREMIUM_CHANNEL = "Starz Roku Premium Channel"
    STINGRAY_AMAZON_CHANNEL = "Stingray Amazon Channel"
    STRIM = "Strim"
    STUDIOCANAL_PRESENTS_AMAZON_CHANNEL = "Studiocanal Presents Amazon Channel"
    STUDIOCANAL_PRESENTS_ALLSTARS_AMAZON_CHANNEL = "Studiocanal Presents ALLSTARS Amazon Channel"
    STUDIOCANAL_PRESENTS_APPLE_TV_CHANNEL = "STUDIOCANAL PRESENTS Apple TV Channel"
    STUDIOCANAL_PRESENTS_MOVIECULT_AMAZON_CHANNEL = "Studiocanal Presents MOVIECULT Amazon Channel"
    SUNDANCE_NOW = "Sundance Now"
    SUNDANCE_NOW_AMAZON_CHANNEL = "Sundance Now Amazon Channel"
    SUNDANCE_NOW_APPLE_TV_CHANNEL = "Sundance Now Apple TV Channel"
    SUN_NXT = "Sun Nxt"
    SUPER_CHANNEL_AMAZON_CHANNEL = "Super Channel Amazon Channel"
    SUPERFRESH_AMAZON_CHANNEL = "Superfresh Amazon Channel"
    SVT = "SVT"
    SWEET_TV = "Sweet.tv"
    TABII = "tabii"
    TBS = "TBS"
    TCM = "TCM"
    TELE_QUEBEC = "Tele Quebec"
    TELE2_PLAY = "Tele2 Play"
    TELECINE = "Telecine"
    TELECINE_AMAZON_CHANNEL = "Telecine Amazon Channel"
    TELENET = "Telenet"
    TELETOON_PLUS_AMAZON_CHANNEL = "TELETOON+ Amazon Channel"
    TELIA_PLAY = "Telia Play"
    TF1_PLUS = "TF1+"
    THE_CW = "The CW"
    THE_ROKU_CHANNEL = "The Roku Channel"
    THREECAT = "3Cat"
    THREENOW = "ThreeNow"
    THRILLBOX_AMAZON_CHANNEL = "Thrillbox Amazon Channel"
    TIMVISION = "Timvision"
    TIVIFY = "Tivify"
    TNT = "TNT"
    TOD = "TOD"
    TOD_TV = "TOD TV"
    TOEI_ON_DEMAND_AMAZON_CHANNEL = "Toei On Demand Amazon Channel"
    TRIART_PLAY = "TriArt Play"
    TUBI_TV = "Tubi TV"
    TURK_ON_VIDEO_AMAZON_CHANNEL = "Turk On Video Amazon Channel"
    TV_2 = "TV 2"
    TV_2_PLAY = "TV 2 Play"
    TV_PLUS = "TV+"
    TV2_SKYSHOWTIME = "TV2 Skyshowtime"
    TV4_PLAY = "TV4 Play"
    TV5_UNIS = "TV5 Unis"
    TVIGLE = "TvIgle"
    TVING = "TVING"
    TVNZ_PLUS = "TVNZ+"
    TVP = "TVP"
    U_NEXT = "U-NEXT"
    UNIVERSAL_PLUS_AMAZON_CHANNEL = "Universal+ Amazon Channel"
    UNIVERSCINE = "Universcine"
    UPC_TV = "UPC TV"
    USA_NETWORK = "USA Network"
    VEMOX_CINE_AMAZON_CHANNEL = "Vemox Cine Amazon Channel"
    VERLEIHSHOP = "Verleihshop"
    VI_MOVIES_AND_TV = "VI movies and tv"
    VIAPLAY = "Viaplay"
    VIAPLAY_AMAZON_CHANNEL = "Viaplay Amazon Channel"
    VIDDLA = "Viddla"
    VIDEOBUSTER = "Videobuster"
    VIDEOLAND = "Videoland"
    VIDEOLOAD = "Videoload"
    VIDIO = "Vidio"
    VIMEO = "Vimeo"
    VIVA_BY_VIDEOFUTUR = "VIVA by videofutur"
    VIX = "VIX"
    VIX_GRATIS_AMAZON_CHANNEL = "Vix Gratis Amazon Channel"
    VIU = "Viu"
    WARRIORS_AND_GANGSTERS_AMAZON_CHANNEL = "Warriors and Gangsters Amazon Channel"
    WATCHA = "Watcha"
    WAVVE = "wavve"
    WILD_WEST_AMAZON_CHANNEL = "Wild West Amazon Channel"
    WONDER_PROJECT_AMAZON_CHANNEL = "Wonder Project Amazon Channel"
    WOW = "WOW"
    WOW_FICTION_AMAZON_CHANNEL = "Wow Fiction Amazon Channel"
    WWE_NETWORK = "WWE Network"
    XIVE_TV_DOCUMENTARIES_AMAZON_CHANNEL = "Xive TV Documentaries Amazon Channel"
    XUMO_PLAY = "Xumo Play"
    YLE_AREENA = "Yle Areena"
    YOUTUBE = "YouTube"
    YOUTUBE_FREE = "YouTube Free"
    YOUTUBE_PREMIUM = "YouTube Premium"
    YOUTUBE_TV = "YouTube TV"
    YOW_TV = "YOW.tv"
    VOYO = "Voyo"
    ZDF = "ZDF"
    ZEE5 = "Zee5"


@dataclass
class Provider:
    canonical_name: str
    names: set[str] = field(default_factory=set)  # observed aliases
    regions: list[dict[str, str]] = field(default_factory=list)  # region code, type (flatrate, rent, buy, ads)

    ALIASES: ClassVar[dict[str, set[str]]] = {
        ProviderName.ABC.value: {"abc"},
        ProviderName.ABC_IVIEW.value: {"abc iview"},
        ProviderName.ACONTRA_PLUS.value: {"acontra plus", "acontra+"},
        ProviderName.ACONTRA_PLUS_AMAZON_CHANNEL.value: {
            "acontra plus amazon channel",
            "acontra plus amazon channels",
            "acontra+ amazon channel",
            "acontra+ amazon channels",
        },
        ProviderName.ACORNTV.value: {"acorntv", "acorn tv"},
        ProviderName.ACORNTV_AMAZON_CHANNEL.value: {
            "acorntv amazon channel",
            "acorntv amazon channels",
            "acorn tv amazon channel",
            "acorn tv amazon channels",
        },
        ProviderName.ACORNTV_APPLE_TV.value: {"acorn tv apple tv", "acorntv apple tv"},
        ProviderName.ACTION_MAX_AMAZON_CHANNEL.value: {
            "action max amazon channel",
            "action max amazon channels",
        },
        ProviderName.ACTION_ZONE_AMAZON_CHANNEL.value: {
            "action zone amazon channel",
            "action zone amazon channels",
        },
        ProviderName.ADRENALIN_AMAZON_CHANNEL.value: {
            "adrenalin amazon channel",
            "adrenalin amazon channels",
        },
        ProviderName.ADRENALINA_PURA_AMAZON_CHANNEL.value: {
            "adrenalina pura amazon channel",
            "adrenalina pura amazon channels",
        },
        ProviderName.ADULT_SWIM.value: {"adult swim"},
        ProviderName.ALLBLK.value: {"allblk"},
        ProviderName.ALLENTE.value: {"allente"},
        ProviderName.ALLESKINO.value: {"alleskino"},
        ProviderName.ALLESKINO_AMAZON_CHANNEL.value: {
            "alleskino amazon channel",
            "alleskino amazon channels",
        },
        ProviderName.AMASIA_PLUS_AMAZON_CHANNEL.value: {
            "amasia+ amazon channel",
            "amasia+ amazon channels",
            "amasia plus amazon channel",
            "amasia plus amazon channels",
        },
        ProviderName.AMAZON_PRIME_VIDEO.value: {
            "amazon video",
            "amazon prime video",
            "amazon prime video with ads",
            "amazon prime video free with ads",
        },
        ProviderName.AMC.value: {"amc"},
        ProviderName.AMC_CHANNELS_AMAZON_CHANNEL.value: {
            "amc channels amazon channel",
            "amc channels amazon channels",
        },
        ProviderName.AMC_PLUS.value: {"amc+"},
        ProviderName.AMC_PLUS_AMAZON_CHANNEL.value: {
            "amc+ amazon channel",
            "amc+ amazon channels",
            "amc plus amazon channel",
            "amc plus amazon channels",
        },
        ProviderName.AMC_PLUS_APPLE_TV_CHANNEL.value: {
            "amc plus apple tv channel",
            "amc plus apple tv channels",
            "amc+ apple tv channel",
            "amc+ apple tv channels",
        },
        ProviderName.AMC_PLUS_ROKU_PREMIUM_CHANNEL.value: {
            "amc+ roku premium channel",
            "amc+ roku premium channels",
            "amc plus roku premium channel",
            "amc plus roku premium channels",
        },
        ProviderName.ANNI_DUEMILA_AMAZON_CHANNEL.value: {
            "anni duemila amazon channel",
            "anni duemila amazon channels",
            "anni due mila amazon channel",
            "anni due mila amazon channels",
        },
        ProviderName.APPLE_TV.value: {"apple tv", "apple tv store", "appletv", "appletv store", "apple tvstore"},
        ProviderName.APPLE_TV_AMAZON_CHANNEL.value: {
            "apple tv amazon channel",
            "apple tv amazon channels",
            "apple tv plus amazon channel",
            "apple tv plus amazon channels",
            "apple tv store amazon channel",
            "apple tv store amazon channels",
        },
        ProviderName.APPLE_TV_PLUS.value: {"apple tv+", "apple tv plus"},
        ProviderName.ARD_PLUS.value: {"ard plus", "ard+"},
        ProviderName.ARD_PLUS_AMAZON_CHANNEL.value: {
            "ard plus amazon channel",
            "ard plus amazon channels",
            "ard+ amazon channel",
            "ard+ amazon channels",
        },
        ProviderName.ARD_PLUS_APPLE_TV_CHANNEL.value: {
            "ard plus apple tv channel",
            "ard plus apple tv channels",
            "ard+ apple tv channel",
            "ard+ apple tv channels",
        },
        ProviderName.AQUARIUS_AMAZON_CHANNEL.value: {
            "aquarius amazon channel",
            "aquarius amazon channels",
        },
        ProviderName.ARTE.value: {"arte"},
        ProviderName.ARTE_AMAZON_CHANNEL.value: {
            "arte amazon channel",
            "arte+ amazon channel",
            "arte amazon channels",
        },
        ProviderName.ARTE_BOUTIQUE.value: {"arte boutique", "arteboutique", "arte vod", "artevod"},
        ProviderName.ARTHAUS_PLUS.value: {"arthaus+", "arthaus plus"},
        ProviderName.ARTHAUS_AMAZON_CHANNEL.value: {
            "arthaus amazon channel",
            "arthaus amazon channels",
            "amazon arthaus channel",
            "amazon arthaus channels",
            "arthaus+ amazon channel",
            "arthaus+ amazon channels",
            "amazon arthaus+ channel",
            "amazon arthaus+ channels",
        },
        ProviderName.ARTHOUSE_CNMA.value: {"arthouse cnma", "arthousecnma"},
        ProviderName.ARTHOUSE_CNMA_AMAZON_CHANNEL.value: {
            "arthouse cnma amazon channel",
            "arthouse cnma amazon channels",
            "arthousecnma amazon channel",
            "arthousecnma amazon channels",
        },
        ProviderName.ASIANCRUSH.value: {"asiancrush", "asian crush"},
        ProviderName.ATRES_PLAYER.value: {"atres player", "atresplayer"},
        ProviderName.ATRES_PLAYER_AMAZON_CHANNEL.value: {
            "atres player amazon channel",
            "atres player amazon channels",
            "atresplayer amazon channel",
            "atresplayer amazon channels",
        },
        ProviderName.AXN_BLACK_AMAZON_CHANNEL.value: {"axn black amazon channel", "axn black amazon channels"},
        ProviderName.AXN_WHITE_AMAZON_CHANNEL.value: {"axn white amazon channel", "axn white amazon channels"},
        ProviderName.A_AND_E.value: {"a&e", "a and e"},
        ProviderName.BATTLEZONE_AMAZON_CHANNEL.value: {
            "battlezone amazon channel",
            "battlezone amazon channels",
            "battle zone amazon channel",
            "battle zone amazon channels",
        },
        ProviderName.BBC_AMERICA.value: {"bbc america"},
        ProviderName.BBC_IPLAYER.value: {"bbc iplayer"},
        ProviderName.BBOX_VOD.value: {"bbox vod", "bbox"},
        ProviderName.BEAMAFILM.value: {"beamafilm"},
        ProviderName.BELAS_ARTES_A_LA_CARTE.value: {"belas artes à la carte", "belas artes a la carte"},
        ProviderName.BE_TV_GO.value: {"be tv go", "betv go"},
        ProviderName.BFI_PLAYER.value: {"bfi player"},
        ProviderName.BFI_PLAYER_AMAZON_CHANNEL.value: {
            "bfi player amazon channel",
            "bfi player amazon channels",
        },
        ProviderName.BFI_PLAYER_APPLE_TV_CHANNEL.value: {
            "bfi player apple tv channel",
            "bfi player apple tv channels",
        },
        ProviderName.BINGE.value: {"binge"},
        ProviderName.BINGE_AMAZON_CHANNEL.value: {
            "binge amazon channel",
            "binge amazon channels",
        },
        ProviderName.BLOCKBUSTER.value: {"blockbuster"},
        ProviderName.BLOODY_MOVIES_AMAZON_CHANNEL.value: {
            "bloody movies amazon channel",
            "bloody movies amazon channels",
        },
        ProviderName.BLUE_SWAN_ENTERTAINMENT_PLUS_AMAZON_CHANNEL.value: {
            "blue swan entertainment+ amazon channel",
            "blue swan entertainment+ amazon channels",
            "blue swan entertainment + amazon channel",
            "blue swan entertainment + amazon channels",
            "blue swan entertainment plus amazon channel",
            "blue swan entertainment plus amazon channels",
        },
        ProviderName.BLUE_TV.value: {"blue tv", "bluetv"},
        ProviderName.BOOH_AMAZON_CHANNEL.value: {"booh amazon channel", "booh amazon channels"},
        ProviderName.BOX_BRAZIL_PLAY_AMAZON_CHANNEL.value: {
            "box brazil play amazon channel",
            "box brazil play amazon channels",
        },
        ProviderName.BROADWAYHD.value: {"broadwayhd", "broadway hd"},
        ProviderName.BROADWAY_HD_AMAZON_CHANNEL.value: {
            "broadway hd amazon channel",
            "broadway hd amazon channels",
            "broadwayhd amazon channel",
            "broadwayhd amazon channels",
        },
        ProviderName.BRITBOX.value: {"britbox", "brit box"},
        ProviderName.BRITBOX_AMAZON_CHANNEL.value: {
            "britbox amazon channel",
            "britbox amazon channels",
            "brit box amazon channel",
            "brit box amazon channels",
        },
        ProviderName.BRITBOX_APPLE_TV_CHANNEL.value: {
            "britbox apple tv channel",
            "britbox apple tv channels",
            "brit box apple tv channel",
            "brit box apple tv channels",
        },
        ProviderName.BYUTV.value: {"byutv", "byu tv"},
        ProviderName.CANAL_PLUS.value: {"canal+", "canal plus"},
        ProviderName.CANAL_VOD.value: {"canal vod", "canalvod"},
        ProviderName.CATCHPLAY.value: {"catchplay"},
        ProviderName.CDA_PREMIUM.value: {"cda premium"},
        ProviderName.CG_COLLECTION_AMAZON_CHANNEL.value: {
            "cg collection amazon channel",
            "cg collection amazon channels",
            "cgcollection amazon channel",
            "cgcollection amazon channels",
        },
        ProviderName.CG_TV_STREAMING.value: {"cg tv streaming", "cgtv streaming"},
        ProviderName.CHAI_FLICKS.value: {"chai flicks"},
        ProviderName.CHANNEL_101_AMAZON_CHANNEL.value: {
            "channel 101 amazon channel",
            "channel 101 amazon channels",
        },
        ProviderName.CHANNEL_4_PLUS.value: {"channel 4 plus", "channel 4+"},
        ProviderName.CHANNEL_K_AMAZON_CHANNEL.value: {
            "channel k amazon channel",
            "channel k amazon channels",
        },
        ProviderName.CHAUPAL_AMAZON_CHANNEL.value: {
            "chaupal amazon channel",
            "chaupal amazon channels",
        },
        ProviderName.CHILI.value: {"chili"},
        ProviderName.CINDIE_AMAZON_CHANNEL.value: {
            "cindie amazon channel",
            "cindie amazon channels",
        },
        ProviderName.CINEART_PRESENTS_AMAZON_CHANNEL.value: {
            "cineart presents amazon channel",
            "cineart presents amazon channels",
        },
        ProviderName.CINEASTERNA.value: {"cineasterna"},
        ProviderName.CINEAUTORE_AMAZON_CHANNEL.value: {
            "cineautore amazon channel",
            "cineautore amazon channels",
            "cine autore amazon channel",
            "cine autore amazon channels",
        },
        ProviderName.CINEFIL_WOW_PLUS_AMAZON_CHANNEL.value: {
            "cinefil wow plus amazon channel",
            "cinefil wow plus amazon channels",
            "cinefil wow + amazon channel",
            "cinefil wow + amazon channels",
            "cinefil wow+ amazon channel",
            "cinefil wow+ amazon channels",
        },
        ProviderName.CINEMA_OF_HEARTS_AMAZON_CHANNEL.value: {
            "cinema of hearts amazon channel",
            "cinema of hearts amazon channels",
        },
        ProviderName.CINEMAS_A_LA_DEMANDE.value: {"cinemas a la demande", "cinemas à la demande"},
        ProviderName.CINEMAX_AMAZON_CHANNEL.value: {
            "cinemax amazon channel",
            "cinemax amazon channels",
        },
        ProviderName.CINEMAX_APPLE_TV_CHANNEL.value: {
            "cinemax apple tv channel",
            "cinemax apple tv channels",
        },
        ProviderName.CINEMEMBER.value: {"cinemember"},
        ProviderName.CINEAVVENTURA_AMAZON_CHANNEL.value: {
            "cineavventura amazon channel",
            "cineavventura amazon channels",
            "cine avventura amazon channel",
            "cine avventura amazon channels",
        },
        ProviderName.CINE_DARK_AMAZON_CHANNEL.value: {
            "cine dark amazon channel",
            "cine dark amazon channels",
        },
        ProviderName.CINE_PLUS_OCS_AMAZON_CHANNEL.value: {
            "cine+ ocs amazon channel",
            "cine+ ocs amazon channels",
            "cine plus ocs amazon channel",
            "cine plus ocs amazon channels",
        },
        ProviderName.CINOBO.value: {"cinobo"},
        ProviderName.CINU.value: {"cinu"},
        ProviderName.CLARO_TV_PLUS.value: {"claro tv+", "claro tv plus"},
        ProviderName.CLARO_VIDEO.value: {"claro video"},
        ProviderName.CLUB_ILLICO.value: {"club illico", "illico+", "illico plus"},
        ProviderName.COSMOGO.value: {"cosmogo", "cosmo go"},
        ProviderName.CRAVE.value: {"crave"},
        ProviderName.CRAVE_AMAZON_CHANNEL.value: {
            "crave amazon channel",
            "crave amazon channels",
        },
        ProviderName.CRITERION_CHANNEL.value: {"criterion channel"},
        ProviderName.CRUNCHYROLL.value: {"crunchyroll"},
        ProviderName.CRUNCHYROLL_AMAZON_CHANNEL.value: {
            "crunchyroll amazon channel",
            "crunchyroll amazon channels",
        },
        ProviderName.CULTPIX.value: {"cultpix"},
        ProviderName.CURIOSITY_STREAM.value: {"curiosity stream", "curiositystream"},
        ProviderName.CURIOSITY_STREAM_AMAZON_CHANNEL.value: {
            "curiosity stream amazon channel",
            "curiositystream amazon channel",
            "curiosity stream amazon channels",
            "curiositystream amazon channels",
        },
        ProviderName.CURIOSITY_STREAM_APPLE_TV_CHANNEL.value: {
            "curiosity stream apple tv channel",
            "curiositystream apple tv channel",
            "curiosity stream apple tv channels",
            "curiositystream apple tv channels",
        },
        ProviderName.CURTAON_AMAZON_CHANNEL.value: {
            "curtaon amazon channel",
            "curtaon amazon channels",
        },
        ProviderName.CURZON_HOME_CINEMA.value: {"curzon home cinema"},
        ProviderName.CURZON_AMAZON_CHANNEL.value: {
            "curzon amazon channel",
            "curzon amazon channels",
        },
        ProviderName.DANIME_AMAZON_CHANNEL.value: {
            "danime amazon channel",
            "danime amazon channels",
        },
        ProviderName.DEKKOO.value: {"dekkoo"},
        ProviderName.DIAMOND_FILMS_AMAZON_CHANNEL.value: {
            "diamond films amazon channel",
            "diamond films amazon channels",
            "diamond films plus amazon channel",
            "diamond films plus amazon channels",
            "diamond films + amazon channel",
            "diamond films + amazon channels",
            "diamond films+ amazon channel",
            "diamond films+ amazon channels",
        },
        ProviderName.DISASTER_X_AMAZON_CHANNEL.value: {
            "disaster x amazon channel",
            "disaster x amazon channels",
            "disasterx amazon channel",
            "disasterx amazon channels",
        },
        ProviderName.DISCOVERY_PLUS.value: {"discovery +", "discovery+", "discovery plus"},
        ProviderName.DISCOVERY_PLUS_AMAZON_CHANNEL.value: {
            "discovery+ amazon channel",
            "discovery+ amazon channels",
            "discovery plus amazon channel",
            "discovery plus amazon channels",
        },
        ProviderName.DISNEYNOW.value: {"disneynow", "disney now"},
        ProviderName.DISNEY_PLUS.value: {"disney plus", "disney+"},
        ProviderName.DISNEY_PLUS_AMAZON_CHANNEL.value: {
            "disney+ amazon channel",
            "disney+ amazon channels",
        },
        ProviderName.DOBRE_BO_POLSKIE_AMAZON_CHANNEL.value: {
            "dobre,bo polskie amazon channel",
            "dobre,bo polskie amazon channels",
            "dobre, bo polskie amazon channel",
            "dobre, bo polskie amazon channels",
        },
        ProviderName.DOCPLAY.value: {"docplay"},
        ProviderName.DOCPLAY_AMAZON_CHANNEL.value: {
            "docplay amazon channel",
            "docplay amazon channels",
            "doc play amazon channel",
            "doc play amazon channels",
        },
        ProviderName.DOCSVILLE.value: {"docsville"},
        ProviderName.DOCURAMAFILMS_AMAZON_CHANNEL.value: {
            "docuramafilms amazon channel",
            "docuramafilms amazon channels",
            "docurama films amazon channel",
            "docurama films amazon channels",
        },
        ProviderName.DRAKEN_FILM.value: {"draken films", "draken film", "drakenfilm", "drakenfilms"},
        ProviderName.DRTV.value: {"drtv", "dr tv"},
        ProviderName.EAGLE_MAGIC_AMAZON_CHANNEL.value: {
            "eagle magic amazon channel",
            "eagle magic amazon channels",
        },
        ProviderName.EAGLE_NO_LIMITS_AMAZON_CHANNEL.value: {
            "eagle no limits amazon channel",
            "eagle no limits amazon channels",
        },
        ProviderName.ELISA_VIIHDE.value: {"elisa viihde"},
        ProviderName.EROS_NOW_AMAZON_CHANNEL.value: {
            "eros now amazon channel",
            "eros now amazon channels",
            "erosnow amazon channel",
            "erosnow amazon channels",
        },
        ProviderName.ETERNAL_FAMILY.value: {"eternal family"},
        ProviderName.EUROPEAN_CHANNEL_AMAZON_CHANNEL.value: {
            "european channel amazon channel",
            "european channel amazon channels",
        },
        ProviderName.EYE_FILM_PLAYER.value: {"eye film player", "eyefilm player", "eyefilmplayer"},
        ProviderName.FANDANGO_AT_HOME.value: {"fandango at home", "fandango at home free"},
        ProviderName.FANDOR.value: {"fandor"},
        ProviderName.FANDOR_AMAZON_CHANNEL.value: {
            "fandor amazon channel",
            "fandor amazon channels",
        },
        ProviderName.FAR_EAST_AMAZON_CHANNEL.value: {
            "far east amazon channel",
            "far east amazon channels",
        },
        ProviderName.FAWESOME.value: {"fawesome", "fawesome tv"},
        ProviderName.FEAR_AMAZON_CHANNEL.value: {
            "fear amazon channel",
            "fear amazon channels",
        },
        ProviderName.FETCH_TV.value: {"fetch tv", "fetchtv"},
        ProviderName.FIFTY_CENT_ACTION_AMAZON_CHANNEL.value: {
            "fifty cent action amazon channel",
            "fifty cent action amazon channels",
        },
        ProviderName.FILM_TOTAL_AMAZON_CHANNEL.value: {
            "film total amazon channel",
            "film total amazon channels",
            "filmtotal amazon channel",
            "filmtotal amazon channels",
        },
        ProviderName.FILMBOX_PLUS.value: {
            "filmbox+",
            "film box+",
            "filmbox plus",
            "filmboxplus",
            "film box plus",
            "filmbox+ stream",
            "filmbox plus stream",
        },
        ProviderName.FILMBOX_PLUS_NOW_AMAZON_CHANNEL.value: {
            "filmbox+ now amazon channel",
            "filmbox+ now amazon channels",
            "filmbox + now amazon channel",
            "filmbox + now amazon channels",
            "filmbox plus now amazon channel",
            "filmbox plus now amazon channels",
        },
        ProviderName.FILMELIER_PLUS_AMAZON_CHANNEL.value: {
            "filmelier plus amazon channel",
            "filmelier plus amazon channels",
            "filmelier+ amazon channel",
            "filmelier+ amazon channels",
        },
        ProviderName.FILMIN.value: {"filmin", "filmin plus", "filmin premier", "filmin+"},
        ProviderName.FILMINGO.value: {"filmingo"},
        ProviderName.FILMLEGENDEN_AMAZON_CHANNEL.value: {
            "filmlegenden amazon channel",
            "filmlegenden amazon channels",
        },
        ProviderName.FILMO.value: {"filmo"},
        ProviderName.FILMOTEKET.value: {"filmoteket"},
        ProviderName.FILMPALAST_AMAZON_CHANNEL.value: {
            "filmpalast amazon channel",
            "filmpalast amazon channels",
        },
        ProviderName.FILMSTRIBEN.value: {"filmstriben"},
        ProviderName.FILMTASTIC.value: {"filmtastic"},
        ProviderName.FILMTASTIC_AMAZON_CHANNEL.value: {
            "filmtastic amazon channel",
            "filmtastic amazon channels",
        },
        ProviderName.FILMZIE.value: {"filmzie"},
        ProviderName.FLIXFLING.value: {"flixfling"},
        ProviderName.FLIXHOUSE.value: {"flixhouse"},
        ProviderName.FLIXOLE.value: {"flixolé", "flixole"},
        ProviderName.FLIXOLE_AMAZON_CHANNEL.value: {
            "flixolé amazon channel",
            "flixole amazon channel",
            "flixolé amazon channels",
            "flixole amazon channels",
        },
        ProviderName.FLIXOLE_APPLE_TV_CHANNEL.value: {
            "flixolé apple tv channel",
            "flixole apple tv channel",
            "flixolé apple tv channels",
            "flixole apple tv channels",
        },
        ProviderName.FOD.value: {"fod"},
        ProviderName.FOD_CHANNEL_AMAZON_CHANNEL.value: {
            "fod channel amazon channel",
            "fod channel amazon channels",
        },
        ProviderName.FOUND_TV.value: {"found tv", "foundtv"},
        ProviderName.FOXTEL_NOW.value: {"foxtel now", "foxtelnow"},
        ProviderName.FRANATIC_AMAZON_CHANNEL.value: {
            "franatic amazon channel",
            "franatic amazon channels",
        },
        ProviderName.FRANCE_CHANNEL_AMAZON_CHANNEL.value: {
            "france channel amazon channel",
            "france channel amazon channels",
        },
        ProviderName.FRANCE_TV_AMAZON_CHANNEL.value: {
            "france tv amazon channel",
            "france tv amazon channels",
            "francetv amazon channel",
            "francetv amazon channels",
        },
        ProviderName.FREAKS_ON_AMAZON_CHANNEL.value: {
            "freaks on amazon channel",
            "freaks on amazon channels",
        },
        ProviderName.FREEFORM.value: {"freeform", "free form"},
        ProviderName.FREE_MOVIES_PLUS.value: {"free movies plus", "free movies+"},
        ProviderName.FREENET_MEINVOD.value: {"freenet meinvod"},
        ProviderName.FUBOTV.value: {"fubotv", "fubo tv"},
        ProviderName.FULL_ACTION_AMAZON_CHANNEL.value: {
            "full action amazon channel",
            "full action amazon channels",
        },
        ProviderName.FXNOW.value: {"fxnow", "fx now"},
        ProviderName.GALACTIC_STREAM_AMAZON_CHANNEL.value: {
            "galactic stream amazon channel",
            "galactic stream amazon channels",
        },
        ProviderName.GLOBOPLAY.value: {"globoplay", "globo play"},
        ProviderName.GO3.value: {"go3", "go 3"},
        ProviderName.GOLDMINES_PLAY_AMAZON_CHANNEL.value: {
            "goldmines play amazon channel",
            "goldmines play amazon channels",
        },
        ProviderName.GOOGLE_PLAY_MOVIES.value: {"google play movies"},
        ProviderName.GUIDEDOC.value: {"guidedoc", "guide doc"},
        ProviderName.HALLMARK_PLUS_AMAZON_CHANNEL.value: {
            "hallmark+ amazon channel",
            "hallmark+ amazon channels",
            "hallmark plus amazon channel",
            "hallmark plus amazon channels",
            "hallmark tv amazon channel",
            "hallmark tv amazon channels",
            "hallmarktv amazon channel",
            "hallmarktv amazon channels",
        },
        ProviderName.HBO_MAX.value: {"hbo max", "hbomax"},
        ProviderName.HBO_MAX_AMAZON_CHANNEL.value: {
            "hbo max amazon channel",
            "hbo max amazon channels",
            "hbomax amazon channel",
            "hbomax amazon channels",
        },
        ProviderName.HBO_MAX_ON_U_NEXT.value: {
            "hbo max on u-next",
            "hbo max on u next",
            "hbo max on unext",
            "hbomax on u-next",
            "hbomax on u next",
            "hbomax on unext",
        },
        ProviderName.HERE_TV.value: {"here tv", "heretv"},
        ProviderName.HIDIVE.value: {"hidive"},
        ProviderName.HIDIVE_AMAZON_CHANNEL.value: {
            "hidive amazon channel",
            "hidive amazon channels",
        },
        ProviderName.HISTORAMA.value: {"historama"},
        ProviderName.HISTORAMA_AMAZON_CHANNEL.value: {
            "historama amazon channel",
            "historama amazon channels",
        },
        ProviderName.HISTORAMA_APPLE_TV_CHANNEL.value: {
            "historama apple tv channel",
            "historama apple tv channels",
            "historama appletv channel",
            "historama appletv channels",
        },
        ProviderName.HISTORY_VAULT.value: {"history vault"},
        ProviderName.HI_YAH.value: {"hi-yah", "hi yah", "hiyah"},
        ProviderName.HOICHOI.value: {"hoichoi"},
        ProviderName.HOICHOI_AMAZON_CHANNEL.value: {
            "hoichoi amazon channel",
            "hoichoi amazon channels",
        },
        ProviderName.HOICHOI_APPLE_TV_CHANNEL.value: {
            "hoichoi apple tv channel",
            "hoichoi apple tv channels",
            "hoichoi appletv channel",
            "hoichoi appletv channels",
        },
        ProviderName.HOLLYWOOD_SUITE.value: {"hollywood suite"},
        ProviderName.HOLLYWOOD_SUITE_AMAZON_CHANNEL.value: {
            "hollywood suite amazon channel",
            "hollywood suite amazon channels",
        },
        ProviderName.HOME_OF_HORROR.value: {"home of horror"},
        ProviderName.HOME_OF_HORROR_AMAZON_CHANNEL.value: {
            "home of horror amazon channel",
            "home of horror amazon channels",
        },
        ProviderName.HOOPLA.value: {"hoopla"},
        ProviderName.HOTSTAR.value: {"hotstar"},
        ProviderName.HULU.value: {"hulu"},
        ProviderName.HUNGAMA_PLAY.value: {"hungama play", "hungama ott"},
        ProviderName.ICITOUTV.value: {"icitoutv"},
        ProviderName.ICON_FILM_AMAZON_CHANNEL.value: {
            "icon film amazon channel",
            "icon film amazon channels",
        },
        ProviderName.IFLIX.value: {"iflix"},
        ProviderName.ILLICO_PLUS_AMAZON_CHANNEL.value: {
            "illico+ amazon channel",
            "illico+ amazon channels",
            "illico + amazon channel",
            "illico + amazon channels",
            "illico plus amazon channel",
            "illico plus amazon channels",
        },
        ProviderName.INDIEFLIX.value: {"indieflix"},
        ProviderName.INFINITY_PLUS_PLAN_FAMILIAR_AMAZON_CHANNEL.value: {
            "infinity+ plan familiar amazon channel",
            "infinity+ plan familiar amazon channels",
            "infinity plus plan familiar amazon channel",
            "infinity plus plan familiar amazon channels",
        },
        ProviderName.INFINITY_SELECTION_AMAZON_CHANNEL.value: {
            "infinity selection amazon channel",
            "infinity selection amazon channels",
        },
        ProviderName.INSOMNIA_AMAZON_CHANNEL.value: {
            "insomnia amazon channel",
            "insomnia amazon channels",
        },
        ProviderName.IQIYI.value: {"iqiyi"},
        ProviderName.ITVX_PREMIUM.value: {"itvx premium", "itvx"},
        ProviderName.ITV_AMAZON_CHANNEL.value: {
            "itv amazon channel",
            "itv amazon channels",
            "itvx amazon channel",
            "itvx amazon channels",
        },
        ProviderName.IWONDER_FULL_AMAZON_CHANNEL.value: {
            "iwonder full amazon channel",
            "iwonder full amazon channels",
            "iwonderfull amazon channel",
            "iwonderfull amazon channels",
        },
        ProviderName.JAIHO_AMAZON_CHANNEL.value: {
            "jaiho amazon channel",
            "jaiho amazon channels",
        },
        ProviderName.JIOHOTSTAR.value: {"jiohotstar", "jio hotstar"},
        ProviderName.JOYN.value: {"joyn"},
        ProviderName.JOYN_PLUS.value: {"joyn plus", "joynplus", "joyn+"},
        ProviderName.JUPITER_PLUS.value: {"jupiter+", "jupiter plus", "jupiterplus"},
        ProviderName.JUSTWATCHTV.value: {
            "justwatchtv",
            "justwatch tv",
            "just watch tv",
            "justwatchtv free",
            "justwatch tv free",
            "just watch tv free",
            "justwatchtv store",
            "justwatch tv store",
            "just watch tv store",
            "justwatchtv beta",
            "justwatch tv beta",
            "just watch tv beta",
        },
        ProviderName.JUSTWATCH_TV_PLUS.value: {
            "justwatch tv plus",
            "justwatch tvplus",
            "just watch tv plus",
            "just watch tvplus",
            "justwatchtvplus",
            "justwatch tv+",
            "just watch tv+",
        },
        ProviderName.KANOPY.value: {"kanopy"},
        ProviderName.KINO_FILM_COLLECTION_AMAZON_CHANNEL.value: {
            "kino film collection amazon channel",
            "kino film collection amazon channels",
        },
        ProviderName.KINO_FILMS_PLUS_AMAZON_CHANNEL.value: {
            "kino films+ amazon channel",
            "kino films+ amazon channels",
            "kino films + amazon channel",
            "kino films + amazon channels",
            "kino films plus amazon channel",
            "kino films plus amazon channels",
        },
        ProviderName.KINO_ON_DEMAND.value: {"kino on demand"},
        ProviderName.KINO_ORIENT_AMAZON_CHANNEL.value: {
            "kino orient amazon channel",
            "kino orient amazon channels",
        },
        ProviderName.KINOPOISK.value: {"kinopoisk"},
        ProviderName.KIRJASTOKINO.value: {"kirjastokino"},
        ProviderName.KLASSIKI.value: {"klassiki"},
        ProviderName.KLIKFILM.value: {"klikfilm", "klik film"},
        ProviderName.KOCOWA.value: {"kocowa"},
        ProviderName.KPN.value: {"kpn"},
        ProviderName.LACINETEK.value: {"lacinetek"},
        ProviderName.LACINETEK_AMAZON_CHANNEL.value: {
            "lacinetek amazon channel",
            "lacinetek amazon channels",
        },
        ProviderName.LEONE_FILM_MAX_AMAZON_CHANNEL.value: {
            "leone film max amazon channel",
            "leone film max amazon channels",
        },
        ProviderName.LEPSI_TV.value: {"lepsi tv", "lepsitv", "lepšítv", "lepší tv"},
        ProviderName.LE_VITE_DEGLI_ALRTI_AMAZON_CHANNEL.value: {
            "le vite degli altri amazon channel",
            "le vite degli altri amazon channels",
        },
        ProviderName.LIFETIME.value: {"lifetime", "life time"},
        ProviderName.LIFETIME_MOVIE_CLUB.value: {"lifetime movie club", "life time movie club"},
        ProviderName.LINE_TV.value: {"line tv", "linetv"},
        ProviderName.LIONSGATE_PLAY.value: {"lionsgate play", "lions gate play"},
        ProviderName.LIONSGATE_PLAY_AMAZON_CHANNEL.value: {
            "lionsgate play amazon channel",
            "lionsgate play amazon channels",
            "lions gate play amazon channel",
            "lions gate play amazon channels",
        },
        ProviderName.LIONSGATE_PLAY_APPLE_TV_CHANNEL.value: {
            "lionsgate play apple tv channel",
            "lionsgate play apple tv channels",
            "lionsgate play appletv channel",
            "lionsgate play appletv channels",
            "lions gate play apple tv channel",
            "lions gate play apple tv channels",
            "lions gate play appletv channel",
            "lions gate play appletv channels",
        },
        ProviderName.LIONSGATE_PLUS_AMAZON_CHANNELS.value: {
            "lionsgate+ amazon channels",
            "lionsgate+ amazon channel",
            "lionsgate plus amazon channels",
            "lionsgate plus amazon channel",
        },
        ProviderName.LOOKE.value: {"looke", "look"},
        ProviderName.LOOKE_AMAZON_CHANNEL.value: {
            "looke amazon channel",
            "looke amazon channels",
        },
        ProviderName.LOVE_AND_PASSION_AMAZON_CHANNEL.value: {
            "love and passion amazon channel",
            "love and passion amazon channels",
            "love & passion amazon channel",
            "love & passion amazon channels",
        },
        ProviderName.LOVE_NATURE_AMAZON_CHANNEL.value: {
            "love nature amazon channel",
            "love nature amazon channels",
        },
        ProviderName.LRT_EPIKA.value: {"lrt epika", "lrtepika"},
        ProviderName.LTV_ONE.value: {"ltv1", "ltv 1", "ltv one", "ltvone"},
        ProviderName.MADE_IN_EUROPE_AMAZON_CHANNEL.value: {
            "made in europe amazon channel",
            "made in europe amazon channels",
        },
        ProviderName.MAGELLAN_TV.value: {"magellan tv", "magellantv"},
        ProviderName.MAGENTA_TV.value: {"magenta tv", "magentatv"},
        ProviderName.MAGENTA_TV_PLUS.value: {
            "magenta tv+",
            "magenta tv plus",
            "magentatv+",
            "magentatv plus",
        },
        ProviderName.MANORAMAMAX_AMAZON_CHANNEL.value: {
            "manoramax amazon channel",
            "manoramax amazon channels",
            "manora max amazon channel",
            "manora max amazon channels",
        },
        ProviderName.MAXDOME_STORE.value: {"maxdome store"},
        ProviderName.MEDIAKLIKK.value: {"mediaklikk", "media klikk", "mediaklik", "media klik"},
        ProviderName.MEDIASET_INFINITY.value: {"mediaset infinity", "mediasetinfinity"},
        ProviderName.MEJANE.value: {"mejane", "me jane"},
        ProviderName.MERCADO_PLAY.value: {"mercado play"},
        ProviderName.MEWATCH.value: {"mewatch", "me watch"},
        ProviderName.MGM_AMAZON_CHANNEL.value: {
            "mgm amazon channel",
            "mgm amazon channels",
        },
        ProviderName.MGM_PLUS.value: {"mgm plus", "mgmplus", "mgm+"},
        ProviderName.MGM_PLUS_AMAZON_CHANNEL.value: {
            "mgm+ amazon channel",
            "mgm plus amazon channel",
            "mgm+ amazon channels",
            "mgm plus amazon channels",
        },
        ProviderName.MGM_PLUS_ROKU_PREMIUM_CHANNEL.value: {
            "mgm plus roku premium channel",
            "mgm plus roku premium channels",
            "mgm+ roku premium channel",
            "mgm+ roku premium channels",
        },
        ProviderName.MHZ_CHOICE.value: {"mhz choice"},
        ProviderName.MHZ_CHOICE_AMAZON_CHANNEL.value: {
            "mhz choice amazon channel",
            "mhz choice amazon channels",
        },
        ProviderName.MIDNIGHT_FACTORY_AMAZON_CHANNEL.value: {
            "midnight factory amazon channel",
            "midnight factory amazon channels",
        },
        ProviderName.MIDNIGHT_PULP.value: {"midnight pulp"},
        ProviderName.MIDNIGHT_PULP_AMAZON_CHANNEL.value: {
            "midnight pulp amazon channel",
            "midnight pulp amazon channels",
        },
        ProviderName.MOLOTOV_TV.value: {"molotov tv", "molotovtv", "molotov.tv"},
        ProviderName.MONOMAX.value: {"monomax", "mono max"},
        ProviderName.MONSTERS_AND_NIGHTMARES_AMAZON_CHANNEL.value: {
            "monsters and nightmares amazon channel",
            "monsters and nightmares amazon channels",
            "monsters & nightmares amazon channel",
            "monsters & nightmares amazon channels",
        },
        ProviderName.MORE_TV.value: {"more tv", "moretv"},
        ProviderName.MOVIEDOME_PLUS_AMAZON_CHANNEL.value: {
            "moviedome plus amazon channel",
            "moviedome plus amazon channels",
            "moviedome+ amazon channel",
            "moviedome+ amazon channels",
        },
        ProviderName.MOVIESPHERE_PLUS_AMAZON_CHANNEL.value: {
            "moviesphere+",
            "movie sphere+",
            "moviesphere plus",
            "movie sphere plus",
            "moviesphere+ amazon channel",
            "moviesphere+ amazon channels",
            "movie sphere+ amazon channel",
            "movie sphere+ amazon channels",
            "moviesphere plus amazon channel",
            "moviesphere plus amazon channels",
            "movie sphere plus amazon channel",
            "movie sphere plus amazon channels",
        },
        ProviderName.MOVISTARTV.value: {"movistartv", "movistar tv"},
        ProviderName.MOVISTAR_PLUS.value: {
            "movistar plus+",
            "movistar plus+ ",
            "movistar plus",
            "movistar plus ",
            "movistar+",
            "movistar+ ",
            "movistar plus+ ficción total",
            "movistar plus+ ficción total ",
            "movistar plus+ ficcion total",
            "movistar plus+ ficcion total ",
            "movistar plus ficción total",
            "movistar plus ficción total ",
            "movistar plus ficcion total",
            "movistar plus ficcion total ",
            "movistar+ ficción total",
            "movistar+ ficción total ",
            "movistar+ ficcion total",
            "movistar+ ficcion total ",
        },
        ProviderName.MTV_KATSOMO.value: {"mtv katsomo"},
        ProviderName.MUBI.value: {"mubi"},
        ProviderName.MUBI_AMAZON_CHANNEL.value: {"mubi amazon channel"},
        ProviderName.MYMOVIES_ONE.value: {"mymovies one", "my movies one"},
        ProviderName.MY_THEATER_PLUS_AMAZON_CHANNEL.value: {
            "my theater plus amazon channel",
            "my theater plus amazon channels",
            "my theater + amazon channel",
            "my theater + amazon channels",
            "my theater+ amazon channel",
            "my theater+ amazon channels",
        },
        ProviderName.NBC.value: {"nbc"},
        ProviderName.NEON_TV.value: {"neon tv"},
        ProviderName.NETFLIX.value: {"netflix", "netflix standard with ads", "netflix kids"},
        ProviderName.NETMOVIES.value: {"netmovies", "net movies"},
        ProviderName.NETZKINO.value: {"netzkino"},
        ProviderName.NETZKINO_SELECT_AMAZON_CHANNEL.value: {
            "netzkino select amazon channel",
            "netzkino select amazon channels",
        },
        ProviderName.NEXO_PLUS_AMAZON_CHANNEL.value: {
            "nexo+ amazon channel",
            "nexo+ amazon channels",
            "nexo + amazon channel",
            "nexo + amazon channels",
            "nexo plus amazon channel",
            "nexo plus amazon channels",
        },
        ProviderName.NIGHT_FLIGHT_PLUS.value: {"night flight plus", "night flight+"},
        ProviderName.NIKKATSU_PLUS_AMAZON_CHANNEL.value: {
            "nikkatsu plus amazon channel",
            "nikkatsu plus amazon channels",
            "nikkatsu + amazon channel",
            "nikkatsu + amazon channels",
            "nikkatsu+ amazon channel",
            "nikkatsu+ amazon channels",
        },
        ProviderName.NORDISK_FILM_PLUS.value: {"nordisk film+", "nordisk film plus"},
        ProviderName.NOVECENTO_AMAZON_CHANNEL.value: {
            "novecento amazon channel",
            "novecento amazon channels",
        },
        ProviderName.NOW_TV.value: {"now tv"},
        ProviderName.NOW_TV_CINEMA.value: {"now tv cinema"},
        ProviderName.NPO_START.value: {"npo start"},
        ProviderName.NRK_TV.value: {"nrk tv", "nrktv"},
        ProviderName.ORF_ON.value: {"orf on", "orfon"},
        ProviderName.OKKO.value: {"okko"},
        ProviderName.OLDFLIX.value: {"oldflix"},
        ProviderName.ONEPLAY.value: {"oneplay"},
        ProviderName.ORANGE_VOD.value: {"orange vod"},
        ProviderName.OSN_PLUS.value: {"osn+", "osn plus"},
        ProviderName.OUTBUSTER_AMAZON_CHANNEL.value: {
            "outbuster amazon channel",
            "outbuster amazon channels",
        },
        ProviderName.OVID.value: {"ovid"},
        ProviderName.OZFLIX.value: {"ozflix"},
        ProviderName.PARAMOUNT_PLUS.value: {
            "paramount plus",
            "paramount plus premium",
            "paramount plus essential",
            "paramount plus basic with ads",
        },
        ProviderName.PARAMOUNT_PLUS_AMAZON_CHANNEL.value: {
            "paramount+ amazon channel",
            "paramount+ amazon channels",
            "paramount plus amazon channel",
            "paramount plus amazon channels",
        },
        ProviderName.PARAMOUNT_PLUS_APPLE_TV_CHANNEL.value: {
            "paramount plus apple tv channels",
            "paramount plus apple tv channel",
            "paramount+ apple tv channel",
            "paramount+ apple tv channels",
        },
        ProviderName.PARAMOUNT_PLUS_ROKU_PREMIUM_CHANNEL.value: {
            "paramount+ roku premium channel",
            "paramount plus roku premium channel",
            "paramount+ roku premium channels",
            "paramount plus roku premium channels",
        },
        ProviderName.PATHE_HOME.value: {"pathé home", "pathe home"},
        ProviderName.PATHE_THUIS.value: {"pathé thuis", "pathe thuis"},
        ProviderName.PBS.value: {"pbs"},
        ProviderName.PEACOCK.value: {"peacock", "peacock premium", "peacock premium plus"},
        ProviderName.PEACOCK_AMAZON_CHANNEL.value: {
            "peacock amazon channel",
            "peacock amazon channels",
            "peacock premium plus amazon channel",
            "peacock premium plus amazon channels",
        },
        ProviderName.PHILO.value: {"philo"},
        ProviderName.PILOT_WP.value: {"pilot wp"},
        ProviderName.PINOY_BOX_OFFICE_AMAZON_CHANNEL.value: {
            "pinoy box office amazon channel",
            "pinoy box office amazon channels",
            "pinoy boxoffice amazon channel",
            "pinoy boxoffice amazon channels",
        },
        ProviderName.PLANET_HORROR_AMAZON_CHANNEL.value: {
            "planet horror amazon channel",
            "planet horror amazon channels",
        },
        ProviderName.PLAY_SUISSE.value: {"play suisse", "playsuisse"},
        ProviderName.PLAYER.value: {"player"},
        ProviderName.PLEX.value: {"plex"},
        ProviderName.PLEX_CHANNEL.value: {"plex channel"},
        ProviderName.PLUS_GAGA_AMAZON_CHANNEL.value: {
            "plus gaga amazon channel",
            "plus gaga amazon channels",
            "gaga plus amazon channel",
            "gaga plus amazon channels",
            "+ gaga amazon channel",
            "+ gaga amazon channels",
        },
        ProviderName.PLUS_SHOCHIKU_AMAZON_CHANNEL.value: {
            "plus shochiku amazon channel",
            "plus shochiku amazon channels",
            "shochiku plus amazon channel",
            "shochiku plus amazon channels",
        },
        ProviderName.POLSAT_BOX_GO.value: {"polsat box go"},
        ProviderName.PREMIER.value: {"premier"},
        ProviderName.PREMIERE_MAX.value: {"premiere max"},
        ProviderName.PREMIERY_CANAL_PLUS.value: {"premiery canal+", "premiery canal plus"},
        ProviderName.PRIMA_PLUS.value: {"prima plus", "prima+"},
        ProviderName.PROSIEBEN_FUN_AMAZON_CHANNEL.value: {
            "prosieben fun amazon channel",
            "prosieben fun amazon channels",
        },
        ProviderName.PURE_FLIX.value: {"pureflix", "pure flix"},
        ProviderName.QUEENS_CLUB.value: {"queens club"},
        ProviderName.QUEENS_CLUB_AMAZON_CHANNEL.value: {
            "queens club amazon channel",
            "queens club amazon channels",
        },
        ProviderName.RAI_PLAY.value: {"rai play", "raiplay"},
        ProviderName.RAKUTEN_TV.value: {"rakuten tv"},
        ProviderName.RARO_VIDEO_AMAZON_CHANNEL.value: {
            "raro video amazon channel",
            "raro video amazon channels",
        },
        ProviderName.RESERVA_IMOVISION_AMAZON_CHANNEL.value: {
            "reserva imovision amazon channel",
            "reserva imovision amazon channels",
        },
        ProviderName.RETROCRUSH.value: {"retrocrush"},
        ProviderName.RETROCRUSH_AMAZON_CHANNEL.value: {"retrocrush amazon channel", "retrocrush amazon channels"},
        ProviderName.REVEEL.value: {"reveel"},
        ProviderName.REVRY.value: {"revry"},
        ProviderName.ROKU_CHANNEL.value: {"roku channel", "the roku channel"},
        ProviderName.RTBF_AUVIO.value: {"rtbf auvio"},
        ProviderName.RTL_PLUS.value: {"rtl+", "rtl plus"},
        ProviderName.RTL_PLUS_MAX_AMAZON_CHANNEL.value: {
            "rtl+ max amazon channel",
            "rtl plus max amazon channel",
            "rtl+ max amazon channels",
            "rtl plus max amazon channels",
        },
        ProviderName.RTP_PLAY.value: {"rtp play", "rtpplay"},
        ProviderName.RTVE_PLAY.value: {"rtve", "rtve play"},
        ProviderName.RUNTIME.value: {"runtime"},
        ProviderName.RUUTU.value: {"ruutu"},
        ProviderName.RUV.value: {"ruv"},
        ProviderName.SBS_ON_DEMAND.value: {"sbs on demand"},
        ProviderName.SCREAMBOX_AMAZON_CHANNEL.value: {
            "screambox amazon channel",
            "screambox amazon channels",
            "scream box amazon channel",
            "scream box amazon channels",
        },
        ProviderName.SCREAM_HUB_AMAZON_CHANNEL.value: {
            "scream hub amazon channel",
            "scream hub amazon channels",
            "screamhub amazon channel",
            "screamhub amazon channels",
        },
        ProviderName.SERIAL_THRILLER_AMAZON_CHANNEL.value: {
            "serial thriller amazon channel",
            "serial thriller amazon channels",
        },
        ProviderName.SEVEN_ENTERTAINMENT_AMAZON_CHANNEL.value: {
            "seven entertainment amazon channel",
            "seven entertainment amazon channels",
        },
        ProviderName.SF_ANYTIME.value: {"sf anytime"},
        ProviderName.SFR_PLAY.value: {"sfr play"},
        ProviderName.SHADOWZ.value: {"shadowz"},
        ProviderName.SHADOWZ_AMAZON_CHANNEL.value: {"shadowz amazon channel", "shadowz amazon channels"},
        ProviderName.SHAHID_VIP.value: {"shahid vip"},
        ProviderName.SHIGEKI_STRONG_SP_AMAZON_CHANNEL.value: {
            "shigeki strong sp amazon channel",
            "shigeki strong sp amazon channels",
        },
        ProviderName.SHOUT_FACTORY_TV.value: {"shout factory tv", "shout! factory tv"},
        ProviderName.SHOWMAX.value: {"showmax"},
        ProviderName.SHUDDER.value: {"shudder"},
        ProviderName.SHUDDER_AMAZON_CHANNEL.value: {"shudder amazon channel", "shudder amazon channels"},
        ProviderName.SHUDDER_APPLE_TV_CHANNEL.value: {"shudder apple tv channel", "shudder apple tv channels"},
        ProviderName.SKY.value: {"sky"},
        ProviderName.SKYSHOWTIME.value: {"skyshowtime"},
        ProviderName.SKYSHOWTIME_AMAZON_CHANNEL.value: {
            "skyshowtime amazon channel",
            "skyshowtime amazon channels",
            "sky showtime amazon channel",
            "sky showtime amazon channels",
        },
        ProviderName.SKY_GO.value: {"sky go"},
        ProviderName.SKY_STORE.value: {"sky store"},
        ProviderName.SKY_X.value: {"sky x"},
        ProviderName.SLING_TV_ORANGE_AND_BLUE.value: {"sling tv orange and blue"},
        ProviderName.SONY_LIV.value: {"sony liv", "sonyliv", "sony liv "},
        ProviderName.SONY_LIV_AMAZON_CHANNEL.value: {
            "sonyliv amazon channel",
            "sonyliv amazon channels",
            "sony liv amazon channel",
            "sony liv amazon channels",
        },
        ProviderName.SONY_ONE_AMAZON_CHANNEL.value: {"sony one amazon channel", "sony one amazon channels"},
        ProviderName.SONY_PICTURES_AMAZON_CHANNEL.value: {
            "sony pictures amazon channel",
            "sony pictures amazon channels",
            "sonypictures amazon channel",
            "sonypictures amazon channels",
        },
        ProviderName.SONY_PICTURES_CORE_AMAZON_CHANNEL.value: {
            "sony pictures core amazon channel",
            "sony pictures core amazon channels",
            "sonypictures core amazon channel",
            "sonypictures core amazon channels",
        },
        ProviderName.SOONER.value: {"sooner"},
        ProviderName.SOONER_AMAZON_CHANNEL.value: {
            "sooner amazon channel",
            "sooner amazon channels",
        },
        ProviderName.SPECTRUM_ON_DEMAND.value: {"spectrum on demand"},
        ProviderName.STACKTV_AMAZON_CHANNEL.value: {
            "stacktv amazon channel",
            "stacktv amazon channels",
            "stack tv amazon channel",
            "stack tv amazon channels",
        },
        ProviderName.STAN.value: {"stan"},
        ProviderName.STARZ.value: {"starz"},
        ProviderName.STARZPLAY.value: {"starzplay"},
        ProviderName.STARZ_AMAZON_CHANNEL.value: {
            "starz amazon channel",
            "starz amazon channels",
        },
        ProviderName.STARZ_APPLE_TV_CHANNEL.value: {
            "starz apple tv channel",
            "starz apple tv channels",
        },
        ProviderName.STARZ_ROKU_PREMIUM_CHANNEL.value: {
            "starz roku premium channel",
            "starz roku premium channels",
        },
        ProviderName.STINGRAY_AMAZON_CHANNEL.value: {
            "stingray amazon channel",
            "stingray amazon channels",
        },
        ProviderName.STRIM.value: {"strim"},
        ProviderName.STUDIOCANAL_PRESENTS_AMAZON_CHANNEL.value: {
            "studiocanal presents amazon channel",
            "studiocanal presents amazon channels",
            "studio canal presents amazon channel",
            "studio canal presents amazon channels",
        },
        ProviderName.STUDIOCANAL_PRESENTS_ALLSTARS_AMAZON_CHANNEL.value: {
            "studiocanal presents allstars amazon channel",
            "studiocanal presents allstars amazon channels",
            "studio canal presents allstars amazon channel",
            "studio canal presents allstars amazon channels",
        },
        ProviderName.STUDIOCANAL_PRESENTS_APPLE_TV_CHANNEL.value: {
            "studiocanal presents apple tv channel",
            "studiocanal presents apple tv channels",
            "studio canal presents apple tv channel",
            "studio canal presents apple tv channels",
        },
        ProviderName.STUDIOCANAL_PRESENTS_MOVIECULT_AMAZON_CHANNEL.value: {
            "studiocanal presents moviecult amazon channel",
            "studiocanal presents moviecult amazon channels",
            "studio canal presents moviecult amazon channel",
            "studio canal presents moviecult amazon channels",
        },
        ProviderName.SUNDANCE_NOW.value: {"sundance now"},
        ProviderName.SUNDANCE_NOW_AMAZON_CHANNEL.value: {
            "sundance now amazon channel",
            "sundance now amazon channels",
        },
        ProviderName.SUNDANCE_NOW_APPLE_TV_CHANNEL.value: {
            "sundance now apple tv channel",
            "sundance now apple tv channels",
        },
        ProviderName.SUN_NXT.value: {"sun nxt", "sunnxt"},
        ProviderName.SUPER_CHANNEL_AMAZON_CHANNEL.value: {
            "super channel amazon channel",
            "super channel amazon channels",
        },
        ProviderName.SUPERFRESH_AMAZON_CHANNEL.value: {
            "superfresh amazon channel",
            "superfresh amazon channels",
        },
        ProviderName.SVT.value: {"svt", "svt play", "svtplay", "svt play "},
        ProviderName.SWEET_TV.value: {"sweet.tv", "sweet tv", "sweettv"},
        ProviderName.TABII.value: {"tabii"},
        ProviderName.TBS.value: {"tbs"},
        ProviderName.TCM.value: {"tcm"},
        ProviderName.TELE_QUEBEC.value: {"tele quebec"},
        ProviderName.TELE2_PLAY.value: {"tele2 play"},
        ProviderName.TELECINE.value: {"telecine"},
        ProviderName.TELECINE_AMAZON_CHANNEL.value: {
            "telecine amazon channel",
            "telecine amazon channels",
        },
        ProviderName.TELENET.value: {"telenet"},
        ProviderName.TELETOON_PLUS_AMAZON_CHANNEL.value: {
            "teletoon+ amazon channel",
            "teletoon plus amazon channel",
            "teletoon+ amazon channels",
            "teletoon plus amazon channels",
        },
        ProviderName.TELIA_PLAY.value: {"telia play"},
        ProviderName.TF1_PLUS.value: {"tf1+", "tf1 plus"},
        ProviderName.THE_CW.value: {"the cw"},
        ProviderName.THE_ROKU_CHANNEL.value: {"the roku channel"},
        ProviderName.THREECAT.value: {"3cat", "threecat", "three cat", "3 cat"},
        ProviderName.THREENOW.value: {"threenow", "3now", "three now"},
        ProviderName.THRILLBOX_AMAZON_CHANNEL.value: {
            "thrillbox amazon channel",
            "thrillbox amazon channels",
            "thrill box amazon channel",
            "thrill box amazon channels",
        },
        ProviderName.TIMVISION.value: {"timvision"},
        ProviderName.TIVIFY.value: {"tivify"},
        ProviderName.TNT.value: {"tnt"},
        ProviderName.TOD.value: {"tod"},
        ProviderName.TOD_TV.value: {"tod tv"},
        ProviderName.TOEI_ON_DEMAND_AMAZON_CHANNEL.value: {
            "toei on demand amazon channel",
            "toei on demand amazon channels",
        },
        ProviderName.TRIART_PLAY.value: {"triart play"},
        ProviderName.TUBI_TV.value: {"tubi tv", "tubitv", "tubi"},
        ProviderName.TURK_ON_VIDEO_AMAZON_CHANNEL.value: {
            "turk on video amazon channel",
            "turk on video amazon channels",
        },
        ProviderName.TV_2.value: {"tv 2"},
        ProviderName.TV_2_PLAY.value: {"tv 2 play", "tv2 play"},
        ProviderName.TV_PLUS.value: {"tv+", "tvplus"},
        ProviderName.TV2_SKYSHOWTIME.value: {"tv2 skyshowtime"},
        ProviderName.TV4_PLAY.value: {"tv4 play", "tv4play"},
        ProviderName.TV5_UNIS.value: {"tv5 unis", "tv5+", "tv5 plus"},
        ProviderName.TVIGLE.value: {"tvigle"},
        ProviderName.TVING.value: {"tving"},
        ProviderName.TVNZ_PLUS.value: {"tvnz+", "tvnz plus"},
        ProviderName.TVP.value: {"tvp"},
        ProviderName.U_NEXT.value: {"u-next"},
        ProviderName.UNIVERSAL_PLUS_AMAZON_CHANNEL.value: {
            "universal+ amazon channel",
            "universal plus amazon channel",
            "universal+ amazon channels",
            "universal plus amazon channels",
        },
        ProviderName.UNIVERSCINE.value: {"universcine"},
        ProviderName.UPC_TV.value: {"upc tv"},
        ProviderName.USA_NETWORK.value: {"usa network"},
        ProviderName.VEMOX_CINE_AMAZON_CHANNEL.value: {
            "vemox cine amazon channel",
            "vemox cine amazon channels",
            "vemoxcine amazon channel",
            "vemoxcine amazon channels",
        },
        ProviderName.VERLEIHSHOP.value: {"verleihshop"},
        ProviderName.VI_MOVIES_AND_TV.value: {"vi movies and tv"},
        ProviderName.VIAPLAY.value: {"viaplay"},
        ProviderName.VIAPLAY_AMAZON_CHANNEL.value: {
            "viaplay amazon channel",
            "viaplay amazon channels",
            "via play amazon channel",
            "via play amazon channels",
        },
        ProviderName.VIDDLA.value: {"viddla"},
        ProviderName.VIDEOBUSTER.value: {"videobuster"},
        ProviderName.VIDEOLAND.value: {"videoland"},
        ProviderName.VIDEOLOAD.value: {"videoload"},
        ProviderName.VIDIO.value: {"vidio"},
        ProviderName.VIMEO.value: {"vimeo"},
        ProviderName.VIVA_BY_VIDEOFUTUR.value: {"viva by videofutur"},
        ProviderName.VIX.value: {"vix", "vix "},
        ProviderName.VIX_GRATIS_AMAZON_CHANNEL.value: {
            "vix gratis amazon channel",
            "vix gratis amazon channels",
        },
        ProviderName.VIU.value: {"viu"},
        ProviderName.WARRIORS_AND_GANGSTERS_AMAZON_CHANNEL.value: {
            "warriors and gangsters amazon channel",
            "warriors and gangsters amazon channels",
            "warriors & gangsters amazon channel",
            "warriors & gangsters amazon channels",
        },
        ProviderName.WATCHA.value: {"watcha"},
        ProviderName.WAVVE.value: {"wavve"},
        ProviderName.WILD_WEST_AMAZON_CHANNEL.value: {
            "wild west amazon channel",
            "wild west amazon channels",
            "wild west amzon channel",
            "wild west amzon channels",
        },
        ProviderName.WONDER_PROJECT_AMAZON_CHANNEL.value: {
            "wonder project amazon channel",
            "wonderproject amazon channel",
            "wonder project amazon channels",
            "wonderproject amazon channels",
        },
        ProviderName.WOW.value: {"wow"},
        ProviderName.WOW_FICTION_AMAZON_CHANNEL.value: {
            "wow fiction amazon channel",
            "wow fiction amazon channels",
        },
        ProviderName.WWE_NETWORK.value: {"wwe network"},
        ProviderName.XIVE_TV_DOCUMENTARIES_AMAZON_CHANNEL.value: {
            "xive tv documentaries amazon channel",
            "xive tv documentaries amazon channels",
        },
        ProviderName.XUMO_PLAY.value: {"xumo play"},
        ProviderName.YLE_AREENA.value: {"yle areena", "yleareena"},
        ProviderName.YOUTUBE.value: {"youtube"},
        ProviderName.YOUTUBE_FREE.value: {"youtube free"},
        ProviderName.YOUTUBE_PREMIUM.value: {"youtube premium"},
        ProviderName.YOUTUBE_TV.value: {"youtube tv", "youtubetv"},
        ProviderName.YOW_TV.value: {"yow.tv", "yowtv", "yow tv"},
        ProviderName.VOYO.value: {"voyo"},
        ProviderName.ZDF.value: {"zdf"},
        ProviderName.ZEE5.value: {"zee5", "zee 5"},
    }
    # build reverse lookup: maps lowercased alias or canonical -> ProviderName
    REVERSE_LOOKUP: ClassVar[dict[str, ProviderName]] = {}
    for canonical, aliases in ALIASES.items():
        try:
            enum_member = ProviderName(canonical)
        except ValueError:
            # should not happen if ALIASES keys match ProviderName values
            continue
        REVERSE_LOOKUP[canonical.lower()] = enum_member
        for alias in aliases:
            REVERSE_LOOKUP[alias.lower()] = enum_member

    def __post_init__(self):
        """Convert canonical_name to string if it's provided as a ProviderName enum."""
        if isinstance(self.canonical_name, ProviderName):
            self.canonical_name = self.canonical_name.value

    def __repr__(self):
        return f"Provider({self.canonical_name}, regions={self.regions})"

    @staticmethod
    def get_provider_name(name: str) -> ProviderName:
        if not name:
            raise ValueError("name must be provided")
        provider_name = Provider.REVERSE_LOOKUP.get(name.strip().lower())
        if provider_name is None:
            raise ValueError(f"Unknown provider name: {name}")
        return provider_name

    @staticmethod
    def normalize_name(name: str) -> str:
        """
        Return the canonical provider name based on aliases (case-insensitive).
        If not found, return the original name.
        """
        if not name:
            return ""
        n = name.lower()
        for canonical, aliases in Provider.ALIASES.items():
            if n in aliases:
                return canonical
        return name  # keep as-is if no alias match


class TMDBMovie:
    """
    Initializes a TMDBMovie object with the given attributes.

    Args:
        id (str): The ID of the movie.
        imdb_id (str | None): The IMDb ID of the movie. None if not available.
        title (str): The title of the movie.
        year (int | str | None): The release year of the movie. Casted to int if provided as str. None if not available.
        original_title (str | None): The original title of the movie. None if not available.
        alternative_titles (dict[str, str]): Alternative titles of the movie. Empty dict if not available.
        duration (int | None): Duration of the movie in minutes. None if not available.
        original_language (str | None): Original language of the movie. None if not available.
        spoken_languages (list[str | None]): Spoken languages in the movie. Empty list if not available.
        origin_countries (list[str]): Origin countries of the movie. Empty list if not available.
        genres (list[str | None] | None): Genres of the movie. Empty list if not available.
        overview (str | None): Overview of the movie. None if not available.
        vote_average (float | None): Average vote of the movie. None if not available.
        providers (list[Provider]): List of providers for the movie. Empty list if not available.
        credits (list[dict]): List of credits for the movie. Empty list if not available.
        imdb_movie (IMDBMovie | None): The corresponding IMDb movie object. None if not available.
    """

    def __init__(
        self,
        id: str,
        imdb_id: str | None,
        title: str,
        year: int | str | None = None,
        original_title: str | None = None,
        alternative_titles: dict[str, str] = None,
        duration: int | None = None,
        original_language: str | None = None,
        spoken_languages: list[str] = None,
        origin_countries: list[str] = None,
        genres: list[str] = None,
        overview: str | None = None,
        vote_average: float | None = None,
        providers: list[Provider] = None,
        credits: list[dict] = None,
        imdb_movie: IMDBMovie | None = None,
    ) -> None:
        self.id = id
        self.imdb_id: str | None = imdb_id
        self.title: str = title
        self.year: int | None = year
        if self.year and isinstance(self.year, str) and self.year.isdigit():
            self.year = int(self.year)
        self.original_title = original_title
        self.alternative_titles = alternative_titles or {}
        self.duration = duration
        self.original_language = original_language
        self.spoken_languages = spoken_languages or []
        self.origin_countries = origin_countries or []
        self.genres = genres or []
        self.overview = overview
        self.vote_average = vote_average
        self.providers = providers or []
        self.credits = credits or []
        self.imdb_movie = imdb_movie

    def __repr__(self) -> str:
        return f"TMDBMovie(id={self.id}, title={self.title}, original_title={self.original_title}, year={self.year})"

    def get_provider(self, provider_name: ProviderName) -> Provider | None:
        """
        Get the ``Provider`` object for the given `provider_name`.

        Args:
            provider_name (ProviderName): The provider name to look for.
        Returns:
            Provider | None: The matching ``Provider`` object if found, otherwise None.
        """
        if not provider_name:
            return None
        target = provider_name.value.strip().lower()
        for p in self.providers or []:
            if p.canonical_name.lower() == target:
                return p
        return None

    def get_directors(self) -> list[str]:
        """
        Get a list of directors names from the credits.

        Returns:
            list[str]: A list of director names, or an empty list if no directors are found/credits are empty.
        """
        if not self.credits:
            return []
        return [
            cast_member["name"].strip()
            for cast_member in self.credits
            if cast_member["role"] in ("Director", "Co-Director", "Stage Director") and cast_member.get("name")
        ]

    def get_actors(self) -> list[str]:
        """
        Get a list of actor names from the credits.

        Returns:
            list[str]: A list of actor names, or an empty list if no actors are found/credits are empty.
        """
        if not self.credits:
            return []
        return [cast_member["name"].strip() for cast_member in self.credits if cast_member["role"] == "Acting" and cast_member.get("name")]

    @staticmethod
    def sanitize(text: str, folder: bool = False) -> str:
        """
        Sanitizes a string to be safe for use as a file or folder name on Windows/macOS/Linux.

        Args:
            text (str): The string to sanitize.
            folder (bool): Whether the string is intended to be a folder name or filename. Defaults to False.
        Returns:
            str: The sanitized string, or an empty string if the input was Falsey.
        """
        if not text:
            return ""

        def clean_parens(text: str) -> str:
            def repl(m: re.Match) -> str:
                s = m.string
                start, end = m.start(), m.end()  # end is index after the ')'

                # left '(' checks
                left_before = start == 0 or s[start - 1] == " "
                left_after = start + 1 < len(s) and s[start + 1] == " "
                left_ok = left_before or left_after

                # right ')' checks
                right_after = end == len(s) or s[end] == " "
                right_before = end - 2 >= 0 and s[end - 2] == " "
                right_ok = right_after or right_before

                if left_ok and right_ok:
                    return m.group(0)[1:-1]  # strip the parens
                return m.group(0)  # leave unchanged

            return re.sub(r"\([^()]*\)", repl, text)

        s = re.sub(r'[\x00-\x1f<>:："/\\|?*\x7f\xa0]+', " ", text).strip()  # strip invalid chars for Windows/macOS/Linux
        s = re.sub(r"[“”]", "", s)  # strip bad double quotes
        s = re.sub(r"[‘’]", "'", s)  # fix bad apostrophe
        if folder:
            s = re.sub(r"\s+", " ", s)
            s = re.sub(r"[‐–—⁃]", "-", s)  # replace bad hyphens
        else:
            s = s.replace("…", ".")
            s = re.sub(r"!+", "!", s)
            s = s.replace(" ! ", " ")
            s = s.replace("! ", " ")
            s = s.replace(" !", " ")
            s = s.removesuffix("!")
            s = s.removeprefix("!")
            s = re.sub(r"¡+", "¡", s)
            s = s.replace("¡", " ")
            s = re.sub(r"¿+", "¿", s)
            s = s.replace("¿", " ")
            s = re.sub(r",+", ",", s)
            s = s.replace(",", " ")
            s = clean_parens(s)
            s = s.replace("-)", " ")
            s = s.replace("(-", " ")
            s = re.sub(r"~+", "~", s)  # weebs
            s = s.replace("~", " ")
            s = re.sub(r"\s+", ".", s).strip()
            s = re.sub(r"\.+", ".", s)
            s = re.sub(r"\.(?:-|‐|–|—|⁃)\.", ".", s)  # fix bad hyphen types
            s = s.removesuffix("-")
            s = s.removeprefix("-")
            s = s.replace(".-", ".")
            s = s.replace("-.", ".")
            s = s.removesuffix(",")
            s = s.replace(";.", ".")
            s = s.removesuffix(";")
            s = s.strip(".")
        if os.name == "nt":
            s = TMDBMovie.make_windows_safe(s)
        return s.strip() or ""

    @staticmethod
    def make_windows_safe(text: str) -> str:
        """
        Sanitize Windows reserved device names from a string.
        Appends '_' to any reserved Windows device names (CON, PRN, AUX, NUL, COM1-COM9, LPT1-LPT9)
        if they would cause an OSError to be thrown by the filesystem.
        The given string is returned unchanged if the OS is not Windows.

        Args:
            text (str): The input string to sanitize.
        Returns:
            str: The sanitized string with reserved names modified to be safe for Windows file names.
        """
        # fmt: off
        reserved_names = {
            "AUX", "CON", "NUL", "PRN",
            "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
            "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
        }
        # fmt: on
        # split by dot to check each component
        parts = text.split(".", 1)
        if parts and parts[0].rstrip(" .").upper() in reserved_names:
            parts[0] += "_"
        return ".".join(parts)
