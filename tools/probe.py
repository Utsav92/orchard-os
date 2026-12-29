import json, urllib.request, concurrent.futures as cf
U = {
 "weather":"https://api.open-meteo.com/v1/forecast?latitude=51.5&longitude=-0.12&current=temperature_2m,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min&timezone=auto",
 "geo":"https://geocoding-api.open-meteo.com/v1/search?name=London&count=1",
 "fx":"https://api.frankfurter.app/latest?from=USD",
 "crypto":"https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=usd",
 "books":"https://openlibrary.org/search.json?q=dune&limit=5&fields=title,author_name,first_publish_year",
 "gutendex":"https://gutendex.com/books?search=dickens",
 "dict":"https://api.dictionaryapi.dev/api/v2/entries/en/orchard",
 "datamuse":"https://api.datamuse.com/words?ml=happy&max=10",
 "dog":"https://dog.ceo/api/breeds/list/all",
 "catfact":"https://catfact.ninja/fact",
 "joke":"https://v2.jokeapi.dev/joke/Any?safe-mode",
 "advice":"https://api.adviceslip.com/advice",
 "pokemon":"https://pokeapi.co/api/v2/pokemon/pikachu",
 "news":"https://api.spaceflightnewsapi.net/v4/articles/?limit=8",
 "hn":"https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage=10",
 "quake":"https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/significant_week.geojson",
 "holiday":"https://date.nager.at/api/v3/NextPublicHolidays/US",
 "zip":"https://api.zippopotam.us/us/90210",
 "ip":"https://ipapi.co/json/",
 "meal":"https://www.themealdb.com/api/json/v1/1/search.php?s=pasta",
 "drink":"https://www.thecocktaildb.com/api/json/v1/1/search.php?s=lemon",
 "trivia":"https://opentdb.com/api.php?amount=5&type=multiple",
 "art":"https://api.artic.edu/api/v1/artworks/search?q=monet&limit=6&fields=title,artist_title,date_display",
 "met":"https://collectionapi.metmuseum.org/public/collection/v1/departments",
 "anime":"https://api.jikan.moe/v4/top/anime?limit=8",
 "rick":"https://rickandmortyapi.com/api/character/?name=rick",
 "swapi":"https://swapi.dev/api/people/?search=sky",
 "age":"https://api.agify.io/?name=alex",
 "nation":"https://api.nationalize.io/?name=alex",
 "user":"https://randomuser.me/api/?results=5",
 "sun":"https://api.sunrise-sunset.org/json?lat=51.5&lng=-0.12&formatted=0",
 "food":"https://world.openfoodfacts.org/api/v2/product/3017620422003.json?fields=product_name,brands,nutriscore_grade",
 "worldbank":"https://api.worldbank.org/v2/country/in?format=json",
 "brewery":"https://api.openbrewerydb.org/v1/breweries?per_page=8",
 "quote":"https://zenquotes.io/api/random",
 "color":"https://www.thecolorapi.com/id?hex=34C759",
 "number":"https://www.fruityvice.com/api/fruit/all",
 "bored":"https://bored-api.appbrewery.com/random",
 "genre":"https://itunes.apple.com/search?term=jazz&limit=8",
 "github":"https://api.github.com/search/repositories?q=language:swift&sort=stars&per_page=8",
}
def p(kv):
    k,u=kv
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"OrchardOS/1.0"}),timeout=15)
        b=r.read(); json.loads(b); return f"OK   {k} {len(b)} {b[:150]!r}"
    except Exception as e: return f"FAIL {k} {e}"
with cf.ThreadPoolExecutor(10) as ex: print("\n".join(ex.map(p,U.items())))
