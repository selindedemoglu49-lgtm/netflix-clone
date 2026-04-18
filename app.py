from flask import Flask, render_template_string, request
import requests

app = Flask(__name__)

API_KEY = "e0784e3941f3471987ed8dea81d8a70d"

# ---------------- API ----------------

def get_movies():
    return requests.get(
        f"https://api.themoviedb.org/3/movie/popular?api_key={API_KEY}"
    ).json().get("results", [])


def get_series():
    return requests.get(
        f"https://api.themoviedb.org/3/tv/popular?api_key={API_KEY}"
    ).json().get("results", [])


def search_movies(q):
    return requests.get(
        f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={q}"
    ).json().get("results", [])


def search_series(q):
    return requests.get(
        f"https://api.themoviedb.org/3/search/tv?api_key={API_KEY}&query={q}"
    ).json().get("results", [])


def get_trailer(id):
    url = f"https://api.themoviedb.org/3/movie/{id}/videos?api_key={API_KEY}"
    data = requests.get(url).json()
    for v in data.get("results", []):
        if v["site"] == "YouTube" and v["type"] == "Trailer":
            return v["key"]
    return None


# ---------------- HOME ----------------

@app.route("/")
def home():

    query = request.args.get("query","")
    genre = request.args.get("genre","")

    if query:
        movies = search_movies(query)
        series = search_series(query)

    elif genre:
        movies = requests.get(
            f"https://api.themoviedb.org/3/discover/movie?api_key={API_KEY}&with_genres={genre}"
        ).json().get("results", [])
        series = get_series()

    else:
        movies = get_movies()
        series = get_series()

    hero = movies[0] if movies else None

    return render_template_string(HTML,
        movies=movies,
        series=series,
        hero=hero
    )


@app.route("/trailer/<id>")
def trailer(id):
    return get_trailer(id) or "no trailer"


# ---------------- HTML ----------------

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Netflix Clone</title>

<style>

body{
margin:0;
font-family:Arial;
background:#0f0f0f;
color:white;
}

.container{width:92%;margin:auto}

.grid{
display:flex;
overflow-x:auto;
gap:10px;
padding-bottom:10px;
}

.card{
min-width:180px;
background:#1c1c1c;
padding:10px;
border-radius:10px;
transition:0.3s;
cursor:pointer;
}

.card:hover{
transform:scale(1.08);
box-shadow:0 10px 30px rgba(0,0,0,0.7);
z-index:10;
}

img{width:100%;border-radius:10px}

.desc{
font-size:11px;
color:#aaa;
height:40px;
overflow:hidden;
}

button{
background:#e50914;
color:white;
border:none;
padding:5px;
margin:2px;
cursor:pointer;
}

.hero{
height:420px;
position:relative;
margin-bottom:20px;
}

.hero img{
width:100%;
height:100%;
object-fit:cover;
}

.hero div{
position:absolute;
bottom:20px;
left:20px;
}

a{
color:#fff;
text-decoration:none;
margin-right:8px;
}

select{
margin-top:5px;
}

</style>

</head>

<body>

<div class="container">

<!-- SEARCH -->
<form action="/">
    <input name="query" placeholder="Search..." style="padding:8px;width:200px;">
    <button>Search</button>
</form>

<!-- CATEGORIES -->
<div style="margin:10px 0;">
<a href="/?genre=27">Horror</a>
<a href="/?genre=28">Action</a>
<a href="/?genre=12">Adventure</a>
<a href="/?genre=35">Comedy</a>
<a href="/?genre=878">Sci-Fi</a>
<a href="/?genre=18">Drama</a>
</div>

<!-- HERO -->
{% if hero %}
<div class="hero">
  <img src="https://image.tmdb.org/t/p/original{{hero['backdrop_path']}}">
  <div>
    <h1>{{hero['title']}}</h1>
    <p>{{hero.get('overview','')[:150]}}</p>
    <button onclick="play('{{hero['id']}}')">▶ Play</button>
  </div>
</div>
{% endif %}

<!-- RECOMMENDED -->
<h2>🔥 Recommended</h2>

<div class="grid">

{% for m in movies[:3] %}
<div class="card">
<img src="https://image.tmdb.org/t/p/w500{{m['poster_path']}}">
<p>{{m.get('title')}}</p>
<p>⭐ {{m.get('vote_average','0')}}</p>
<p class="desc">{{m.get('overview','')[:100]}}</p>
<button onclick="play('{{m['id']}}')">▶ Play</button>
</div>
{% endfor %}

{% for s in series[:3] %}
<div class="card">
<img src="https://image.tmdb.org/t/p/w500{{s['poster_path']}}">
<p>{{s.get('name')}}</p>
<p>⭐ {{s.get('vote_average','0')}}</p>
<p class="desc">{{s.get('overview','')[:100]}}</p>
<button onclick="play('{{s['id']}}')">▶ Play</button>
</div>
{% endfor %}

</div>

<!-- MOVIES -->
<h2>🎬 Movies</h2>

<div class="grid">

{% for m in movies %}
<div class="card">

<img src="https://image.tmdb.org/t/p/w500{{m['poster_path']}}">

<p>{{m.get('title')}}</p>

<p>⭐ {{m.get('vote_average','0')}}</p>

<p class="desc">{{m.get('overview','')[:120]}}</p>

<select onchange="rate('{{m['id']}}', this.value)">
<option>Rate</option>
<option>1</option>
<option>2</option>
<option>3</option>
<option>4</option>
<option>5</option>
</select>

<button onclick="fav('{{m['id']}}')">❤️ Fav</button>
<button onclick="play('{{m['id']}}')">▶ Play</button>

</div>
{% endfor %}

</div>

<!-- SERIES -->
<h2>📺 TV Series</h2>

<div class="grid">

{% for s in series %}
<div class="card">

<img src="https://image.tmdb.org/t/p/w500{{s['poster_path']}}">

<p>{{s.get('name')}}</p>

<p>⭐ {{s.get('vote_average','0')}}</p>

<p class="desc">{{s.get('overview','')[:120]}}</p>

<select onchange="rate('{{s['id']}}', this.value)">
<option>Rate</option>
<option>1</option>
<option>2</option>
<option>3</option>
<option>4</option>
<option>5</option>
</select>

<button onclick="fav('{{s['id']}}')">❤️ Fav</button>
<button onclick="play('{{s['id']}}')">▶ Play</button>

</div>
{% endfor %}

</div>

</div>

<script>

// FAVORITE
function fav(id){
let f=JSON.parse(localStorage.getItem("fav")||"[]");
if(!f.includes(id)) f.push(id);
localStorage.setItem("fav",JSON.stringify(f));
alert("Added to favorites ❤️");
}

// PLAY
function play(id){
fetch("/trailer/"+id)
.then(r=>r.text())
.then(k=>{
if(k && k!="no trailer"){
window.open("https://youtube.com/watch?v="+k)
}else{
alert("No trailer 😢")
}
});
}

// RATE
function rate(id,val){
let r=JSON.parse(localStorage.getItem("ratings")||"{}");
r[id]=val;
localStorage.setItem("ratings",JSON.stringify(r));
alert("Rated: "+val);
}

</script>

</body>
</html>
"""

if __name__ == "__main__":
    app.run(debug=True)