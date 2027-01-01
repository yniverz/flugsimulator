# Multiplayer server

Needs [Node.js](https://nodejs.org) 18 or later and no packages. Everybody who knows the address flies in the same world.

```bash
node server.js
```

It listens on port 8747. In the game: menu, *Online*, enter name, address and, if the server has one, the password, *Verbinden*. Opened in a browser, the same address shows the [flight radar](#flight-radar).

| Option | Meaning |
|---|---|
| `--port 8747`, `--host 0.0.0.0` | where it listens (also `PORT` and `HOST` as environment variables) |
| `--max 64` | highest number of players |
| `--wx 1 --hour 10 --wind 6 --wdir 100 --turb 0.15 --ai 2` | world at the start: weather 0 to 6 as in the menu, time, wind in knots and direction, turbulence 0 to 1, traffic 0 to 3 |
| `--password ...` | players have to enter this password; better as the environment variable `PASSWORD`, because everybody on the machine can see the options of a running program |
| `--fixed` | players cannot change weather, time and traffic |
| `--map <file>.karte` | fly over the real world instead of the invented one, see [The real world](#the-real-world) (also `MAP`) |
| `--photon https://...` | search for places in the menu through this [Photon](https://github.com/komoot/photon) server, only with `--map` (also `PHOTON`) |
| `--live` | the real weather and the real time instead of `--wx`, `--hour`, `--wind`, `--wdir` and `--turb`, see [Real weather](#real-weather) (also `LIVE=1`); off at first |
| `--live-weather` | only the real weather; the time starts at `--hour` and players can change it (also `LIVE_WEATHER=1`) |
| `--live-time` | only the real time; weather and wind start as set and players can change them (also `LIVE_TIME=1`) |
| `--no-radar` | no flight radar, a browser only gets the number of players |
| `--no-game` | the server does not hand out the game for the browser |
| `--web-join` | the game in the browser connects by itself and needs no password, see [Playing in the browser](#playing-in-the-browser) (also `WEB_JOIN=1`); off at first |
| `--app-join` | the programs for Mac, Windows and Linux need no password (also `APP_JOIN=1`); off at first. With `WEB_JOIN=1` as well nobody is asked for it |

## Which address to type in

- `flug.example.de` connects encrypted (`wss://`, port 443), so a web server with a certificate has to stand in front, see below.
- `192.168.1.20`, `localhost` or `name.local` connect without encryption on port 8747, for the home network.
- `ws://...` or `wss://...` with port and path forces one of them.

## Real weather

```bash
node server.js --live
```

The clouds, rain, thunderstorms, wind and visibility of this moment, at the places where they really are, and the real time with the sun where it stands today. The data come from the German weather service (DWD); no key is needed.

Weather and time can also be real each on their own:

| | Weather | Time |
|---|---|---|
| `--live` | real | real |
| `--live-weather` | real | `--hour`, then what players choose in the menu or with T |
| `--live-time` | `--wx`, `--wind`, `--wdir`, `--turb`, then what players choose | real |

With `--fixed` as well, players cannot change the rest either. The time is the same for everybody on the server. With `--live-weather` the weather stays that of this moment, whatever the time is set to, and the sun stands as it does today at that hour.

- **With a map of the real world** the weather is that of the place where a player flies: rain in Hamburg and sun in Munich at the same time. The invented world lies over Munich airport; `--live-place 53.63,9.99` (latitude and longitude, also `LIVE_PLACE`) puts it somewhere else. The place has to be in the area of the model: Germany, Switzerland, Austria, the Benelux countries and parts of their neighbours.
- The clock is that of Germany; `--live-zone Europe/London` (also `LIVE_ZONE`) sets another one.
- What is real cannot be changed by players. The traffic always can, unless `--fixed` is set.
- **What is measured and what is calculated:** where it rains and how much is measured by radar (1 km, every 5 minutes, about 5 minutes old). Clouds in two layers with base and top, cirrus, wind at six heights, gusts, visibility and the risk of lightning come from the model ICON-D2-RUC (2 km, a new run every hour). The game takes from this what the weather is like in a region and makes clouds of that kind there. So a front or a field of clouds is where it is in reality, but a single cloud, a gap or an edge is not.
- Not modelled: snowfall (it only takes away the view), icing, air pressure and temperature (always the standard atmosphere, QNH 1013), the real moon. Patches of fog are often missing, because the model does not see them. Rain can only be seen where one is, not from far away.
- Planes of the computer over the real world choose their runway by the wind at each airfield.
- Games older than the real weather get the closest of the seven kinds of weather in the menu. Games that know the real weather but not `--live-weather` show it correctly, but cannot change the time. With `--live-time` alone, older games show the real time with the sun of a summer day.
- The server loads about 1 GB a day from `opendata.dwd.de` while somebody is connected, without players about 0.2 GB. It needs about 200 MB of memory more. When the weather service cannot be reached, the last weather stays for up to four hours, after that the one from the options.
- Data: Deutscher Wetterdienst, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), processed. The game and the radar page show this. **Not for real flight planning.**

`node tools/test_live.js` tests it without the internet, `node tools/test_live.js --net` compares the map with the stations of the weather service.

## Playing in the browser

The button **Mitfliegen** on the flight radar opens the game in the browser, handed out by this server at `/spiel`. The address of the server is already filled in; players enter a name and, if there is one, the password and press *Verbinden*.

- It works at whatever address the radar has, also behind a web server and in a subfolder. Over `https://` the game connects with encryption by itself.
- The page can be opened by everybody who knows the address, also when the server has a password. The password is asked for when connecting, unless `WEB_JOIN=1` is set.
- **`WEB_JOIN=1` (or `--web-join`) lets players in the browser join at once:** the game connects by itself as soon as it is loaded, without asking for the password. The programs for Mac, Windows and Linux still need it, unless `APP_JOIN=1` is set too. Whoever has not chosen a name yet is called *Pilot* and a number; to change it: *Trennen*, enter a name, *Verbinden*.
- With it the password no longer protects the server: everybody who knows the address can join in the browser, and a changed program can claim to be one.
- The button is not shown on phones and in narrow windows: the game needs a keyboard and a mouse.
- The game is the file `game.html` next to `server.js`, 2.8 MB, sent compressed as 1.1 MB. The package from the release page contains it. A clone of the repository gets it with the button *Server* → update, or by building it: `make web` in `nativ/`. Without it the button is not there.

## Flight radar

`http://192.168.1.20:8747` or `https://flug.example.de` in any browser: a live map of the world with everybody who is flying, on the computer and on the phone.

- Every plane with height, speed, climb, course and position, updated every second; click one for the way it has flown, its height and speed over time, engine, flaps, gear and lights, and to follow it
- Planes of the computer also with what they are doing, where they come from and are going, the way ahead, the expected arrival, landing clearance and stand
- The airfield a selected plane is going to always has its runway and name on the map, also when it is too small to be shown at that scale
- Airports with arrivals and departures and their times (click the name), search, weather, wind and time in the game

Good to know:

- **It is open to everybody who knows the address, also when the server has a password:** the names and positions of the players can be seen without it. `--no-radar` switches it off.
- The planes of the computer fly on the server all the time, so there is something to see without players too. None of them stays for ever: airliners land and leave the map again, light planes fly a few times and then vanish into the hangar or leave too, flying schools fly circuits and take a break. The next one has another callsign (only flying schools keep theirs).
- Players who planned a route in the game show it: origin, destination, the points with height and time, the way ahead and the arrival, also in the list of the airport, already while they are still on the ground. It follows every change on the way. The game sends the plan by itself and other players get it too; games older than this have none. Without a plan a player has a destination only after asking the tower for a landing time.
- Distances and times are estimates, usually right to within a minute. With games older than the tower the way ahead is estimated too, and planes that have to wait for the runway arrive later than shown.
- With `--map` it shows the real world, drawn in the browser from the same tiles as in the game.
- It needs `radar.js` and the folder `radar/` next to `server.js`. Without them the server works as before, only without the map. Without `traffic.js`, `traffic.wasm` and `heights.bin` there are no planes of the computer.
- About 7 KB/s for each open page with full traffic, at most 200 pages at once.

`node tools/test_radar.js` tests it without the game. `tools/make_map.js` draws the map again from the game's world, only needed when the world changes.

## The real world

The map is built once, on any computer, and is then a single file:

```bash
pip install numpy scipy rasterio pyarrow "shapely>=2.1"
```

```bash
python3 map/build_map.py muenchen
```

```bash
node server.js --map muenchen.karte
```

| Region | |
|---|---|
| `muenchen` | Munich to the Alps: 79 MB, about 4 minutes with 4 processor cores, for trying out |
| `deutschland` | all of Germany: 1.3 GB, about 65 minutes with 4 processor cores, before that about 20 minutes for 17 GB of downloads |
| `--box 6.8 50.6 7.6 51.4 --name rheinland` | any part of Germany: west, south, east, north |

- `--cache` is the folder for the downloads (reused next time), `--out` the one for the map, `--jobs` the number of processes. Each process needs up to 2 GB of memory.
- **Maps built before January 2027** still work, with the new roads, grass and guessed kinds of buildings, but without bridges, tunnels, one-way roads and the true kinds: that is in additional tiles (`x_...`, about 4 % more). Build the map again to get them; a cache of before is used again, only the roads are fetched once more. Older games can use new maps, they do not ask for these tiles.
- How high a bridge is, no map says. `map/structures.py` works it out: it has to clear what it crosses (6 m for roads, 7.2 m for railways), and the roads to it rise no steeper than 3.5 to 6 %. In reality some are higher or lower.
- The server reads tiles from the file when they are asked for, so a large map needs little memory: about 170 MB in all with Germany and full traffic.
- A player loads about 15 to 25 MB at the start and some more along the way, 20 MB for 100 km in an A320. Only the player decides whether the game keeps tiles on the disk; that is off at first.
- **Tiles and the radar page can be loaded without the password.** They hold nothing but public data; positions of players are on the radar page as before.
- The game in the browser shows the real world too, but never keeps tiles on the disk, so it loads them again each time it connects. It may come from another server or be opened as a file: the tiles say that every page may read them (`access-control-allow-origin: *`). Games older than this are told to update. The planes of the computer fly between the real airfields; slots from the tower exist only in the invented world.
- Radio beacons (VOR, DME, NDB, TACAN) come from `navaids.txt`, about 390 in and around Germany, and are sent to the games when they connect; a map does not have to be built again for them. `python3 map/navaids.py` fetches a newer list. They are from OurAirports: some beacons that have been switched off in reality are still in it. **Not for real navigation.**
- With `--photon` players can search for towns, mountains and streets and start there. What they type goes from this server to the Photon server, the games themselves never contact it.
- Data: heights © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; ESA WorldCover 2021 (CC BY 4.0); Overture Maps Foundation and © OpenStreetMap contributors (ODbL); OurAirports. The game and the radar page show this. Whoever passes on a map file has to keep these notes, and the parts from OpenStreetMap stay under the ODbL.

Airports are as busy as in reality, compared with each other: `busy.js` has the movements in a year for each ICAO code, Frankfurt the most. Change a number there and restart the server; the map does not have to be built again. Airfields around players get more.

`node tools/test_flights.js <file>.karte` tries out the planes of the computer in fast motion.

### The tower

Every airfield of the map has one (Enter in the game, Shift + Enter asks for a slot). It works for players and planes of the computer alike, nothing has to be switched on.

- **Runway** by the wind at that airfield, the same direction for everybody; in weak wind it stays as it is, and when the wind turns, those who are still far away get another one. A runway from the flight plan is given if the wind allows it. Parallel runways are used together.
- **Order and distances:** one runway for two that cross; behind a heavier plane the distances of the ICAO for wake turbulence (2 minutes for medium behind heavy, 3 for light behind both when landing). They also count between parallel runways closer than 760 m.
- **Clearances:** taxi to the holding point, line up and wait, cleared for take-off, continue approach, cleared to land with the wind, go around when the runway is not free. A take-off clearance is taken back when somebody is about to land.
- **The slot is an estimate, not an appointment:** who is ready earlier goes earlier when there is a gap; who is late gets a new time, three times, then it lapses. Waiting at the runway for others costs nothing; not going for a minute after the clearance does.
- **Small airfields have no controller,** only *Info*: it gives runway, wind and order, the pilot decides.
- Players need not ask. Planes of the computer still keep away from them and go around when somebody is on the runway.
- Not there: ground control with taxi routes, approach control with headings and heights, departure routes, closed airfields at night, spoken radio. Games older than this fly on the same server without a tower.

`node tools/test_tower.js [hours] [<file>.karte]` tests it with made-up players, without a map file on airfields of its own.

## Behind a web server

Caddy (fetches the certificate itself):

```
flug.example.de {
    reverse_proxy 127.0.0.1:8747
}
```

nginx:

```nginx
location / {
    proxy_pass http://127.0.0.1:8747;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 120s;
}
```

Start it with `--host 127.0.0.1` then, so that it can only be reached through the web server.

## Update

The button **Server** on the radar page looks for a new version, installs it and starts the server again. Games that are connected lose the connection for some seconds and connect again by themselves; weather and time go on, the planes of the computer begin anew.

- It asks for the **admin password**, because everybody who knows the address can see the page. Set it with `ADMIN_PASSWORD`; without that the server writes one into `admin.txt` in its folder at the first start and says so in its log. It is not the password for players. It is sent as it is, so use it over the internet only with encryption (`https://`).
- The files come from the release page of this repository and are checked against their SHA-256 before anything is replaced. If the new version does not run, the old one comes back by itself.
- The user of the server must be allowed to write into the folder `server/`. In a clone of the repository the button runs `git pull --ff-only` instead and loads only the game for the browser from the release page.
- `server.js` starts a second process that is the server itself, `supervisor.js` watches it.

## Keep it running (systemd)

Unpack `Flugsimulator-Server.zip` from the [release page](https://github.com/yniverz/flugsimulator/releases/latest) and put the folder `server` at `/opt/flugsimulator`. The server needs a user of its own that may write there, otherwise it cannot update itself:

```bash
sudo useradd --system --no-create-home flugsimulator; sudo chown -R flugsimulator /opt/flugsimulator
```

`/etc/systemd/system/flugsimulator.service`:

```ini
[Service]
ExecStart=/usr/bin/node /opt/flugsimulator/server.js --host 127.0.0.1
Environment="PASSWORD=choose-a-long-one"
Environment="ADMIN_PASSWORD=choose-another-long-one"
Restart=always
User=flugsimulator

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now flugsimulator
```

## Good to know

- Without a password, or with `WEB_JOIN=1` or `APP_JOIN=1`, whoever knows the address can join. Everybody who is in can change the weather unless `--fixed` is set; what is real because of `--live`, `--live-weather` or `--live-time` stays as it is.
- The password is never sent, only a hash of it with a random number of the server. Without encryption (`ws://`) a listener could still try out guesses, so choose a long one. The game stores it readable in its settings file.
- **The server flies the planes of the computer itself**, also when nobody is connected; what it says is true for everybody, including the times of the tower. It is the same code as in the game (`nativ/core/airtraffic.cpp`), compiled to `traffic.wasm`; `make server` in `nativ/` builds it again. About 1 % of one processor core and 90 MB of memory. After a restart they begin anew.
- Players fly their own planes, and the server trusts what their games say about them.
- Weather, time and shared plane files are kept in memory and are gone after a restart. Games reconnect by themselves.
- Traffic: about 1 KB/s from each player, and to each player about 1 KB/s for every other one plus up to 10 KB/s for the air traffic.
