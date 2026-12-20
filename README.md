# TV Remote

Control the TV laptop (Linux Mint + Firefox over HDMI) from your phone.

- **Laptop** (`server/tvremote.py`): small Python server that uses only the standard library. When you pick a channel it closes all Firefox windows, reopens Firefox in **kiosk** mode on that channel's page, and puts the **video player itself in full screen**, so the TV shows only the video. It also controls the volume, stops playback and shuts the laptop down.
- **Phone** (`web/`, packaged as an Android app in `app/`): it shows a grid of channels plus volume, stop and power buttons, and has an edit mode for the channel list. It reaches the laptop **through the internet**, so it works even when the Wi-Fi isolates devices from each other, as the home 4G router does. See [How the phone reaches the laptop](#how-the-phone-reaches-the-laptop).

<p align="center">
  <img src="docs/demo.gif" alt="The phone app: picking a channel, changing the volume, swiping between the Português, English and Deutsch tabs, and opening edit mode" width="300">
</p>

## Install (on the laptop)

```bash
git clone <this repo> ~/tv-pc-home-remote
cd ~/tv-pc-home-remote
./install.sh
```

Run it as your normal user, not with `sudo`. It asks for your password once. The installer:
- installs `qrencode`, which draws the QR code for the phone, `wmctrl`, which helps move Firefox to the TV screen, and `xdotool`, which puts shared YouTube videos in full screen
- adds an autostart entry, so the server starts every time you log in to the desktop
- creates `~/.config/tv-remote/` (`config.json` holds the token and settings, `channels.txt` holds the channels)
- opens the server port in the firewall, if the firewall (`ufw`) is on
- shows the **QR code** for your phone (see below)

## How to use

### 1. Connect your phone (once)

The phone needs the **TV** Android app (Android 8 or newer). It isn't in the Play Store: it is installed from this repository's GitHub page. The phone can be on any network: the home Wi-Fi, or mobile data. iPhones can't control the TV through the internet any more (see [Why an Android app](#why-an-android-app)).

1. On the laptop, run `./install.sh`, or `./show-qr.sh` if it is already installed. A QR code appears in the terminal, on the TV:

   ```
     Scan this with the phone's camera (works on any network, through the internet):

     █▀▀▀▀▀█ ▄▀▄█▀ █▀▀▀▀▀█
     █ ███ █ ▀█▄▀▄ █ ███ █
     ...

     Link: https://carlosefrias.github.io/tv-pc-remote-control/#k=AbC123xyz...
   ```

2. **Scan the QR code with the phone's camera** and tap the link that appears. If the camera app doesn't recognise QR codes, use Google Lens. The page opens in the browser, with a blue bar at the top: **Instalar app** and **Abrir na app**.
3. **Install the app (once):** tap **Instalar app**. The browser downloads `tv-remote.apk`. Open it from the notification or the Downloads folder and tap **Instalar**. The first time, Android asks you to allow the browser to install apps: **Definições** → turn on **Permitir desta fonte**, then go back and tap **Instalar**. If Google Play Protect warns about an unknown app, tap **Mais detalhes** → **Instalar mesmo assim**.
4. **Connect the app to the laptop:** go back to the page and tap **Abrir na app**. The app opens and shows "Ligado à TV". Next to **TV** it shows **● ligado**.

From now on, just tap the **TV** icon on the phone's home screen. To add another phone, for example for someone else in the house, run `./show-qr.sh` on the laptop and do the same on that phone.

If you had the old web app on the home screen (installed with the earlier **Instalar** button), remove it (long press → Desinstalar): it can no longer send commands.

**Updating the app:** each change to the app is published at the same link. To update, open the page again (scan the QR code), tap **Instalar app**, and install it over the old one. Nothing needs to be connected again.

### Send a YouTube video to the TV

<p align="center">
  <img src="docs/share-youtube.gif" alt="Sending a YouTube video to the TV: in the YouTube app tap Partilhar, choose TV in the share menu, the TV app shows 'A enviar para a TV…', and the video plays full screen on the TV" width="640">
</p>

In the YouTube app (or YouTube in the browser), tap **Partilhar** (Share) under the video and choose **TV**. The TV app opens, shows "A enviar para a TV…", and the laptop plays the video full screen on the TV. When the video ends, YouTube's autoplay goes on to the next one, as on a computer. Use the app's ⏹ button, or pick a channel, to stop.

YouTube videos open in a **normal Firefox, without remote control**, unlike the channels. In a remote-controlled Firefox, YouTube stops the video after about a minute with "Algo correu mal. Atualize o ecrã ou tente mais tarde". So the server opens the video in kiosk mode on the TV and, about 10 s later, types YouTube's own **f** key (full screen) with `xdotool`, logged as `YouTube: pressed 'f' (full screen)`. Ads play as on a computer: they are not skipped automatically. If the video isn't full screen (for example, the page took longer than 10 s to load), share it again. To use the remote-controlled helper for YouTube too, set `youtube_plain_browser` to `false`.

- This needs the Android app. If **TV** appears twice in the Share menu, one of them is the old web app: remove it from the home screen.
- If the TV shows **"Inicie sessão para confirmar que não é um bot"** (Sign in to confirm you're not a bot), YouTube doesn't trust the laptop's internet connection, which happens often on 4G/mobile internet. Sign in once in the TV's Firefox: on the laptop run `./youtube-login.sh`, sign in to your Google account in the window that opens, and close it. The TV profile keeps the sign-in, so this is needed only once (until Google logs you out).
- Only YouTube videos are accepted (`youtu.be/…`, `youtube.com/watch?v=…`, Shorts, live). The laptop opens them as `www.youtube.com/watch?v=…`, keeping the playlist and start time. Other links get "Só links do YouTube podem ser enviados para a TV".

The QR code contains a secret key (after `#k=`), which **Abrir na app** hands to the app, and the app remembers. **Keep the code private: whoever scans it can control the TV.** To revoke all phones, delete `relay_secret` from `~/.config/tv-remote/config.json`, restart the server (`./install.sh`), and scan the new code with each phone.

### 2. Watch TV

| On the phone | What happens on the TV |
|---|---|
| Swipe left / right (or tap a tab) | Switches between the language tabs: **Português · English · Deutsch**. The app remembers the last one. |
| Tap a channel | Firefox closes and reopens on that channel, with the video player full screen and sound on. The tile is marked **● AO VIVO**. |
| 🔉 / 🔊 | Volume down / up |
| 🔇 | Mute / unmute |
| ⏹ | Stops: closes Firefox |
| ⏻ | Shuts down the laptop (asks for confirmation first) |
| **Editar** | Add, rename, reorder (↑ ↓), change the category of, or delete the channels **of the open language tab**, then **Guardar** |

### If it doesn't work

| Problem | Fix |
|---|---|
| "O portátil não respondeu" / **● sem resposta** | The laptop is off, has no internet, or the server isn't running. `./show-qr.sh` warns you if the server isn't running. Check `tail ~/.config/tv-remote/server.log`: it should say `relay: connected to https://ntfy.sh`. |
| "O ntfy.sh já não aceita comandos de páginas web" | You are using the web page in the browser, or the old web app on the home screen. Use the Android app (see [Connect your phone](#1-connect-your-phone-once)). |
| The app shows "leia com a câmara o QR code…" | The app isn't connected yet: scan the QR code, and on the page tap **Abrir na app**. |
| **Abrir na app** downloads the APK again | The app isn't installed: install the downloaded file, then tap **Abrir na app** again. |
| "A hora do telemóvel está errada" | Set the phone's clock to automatic. Commands are only accepted if the phone and laptop clocks are within 5 minutes of each other. |
| "Limite diário de mensagens" | ntfy.sh allows 250 messages a day for all your devices together (see below). It resets the next day. |
| The page itself doesn't open, or **Instalar app** fails | The phone has no internet, or the page or the APK isn't published yet (see [Publishing the phone app](#publishing-the-phone-app)). |
| Using the old home-network link | `./show-qr.sh --local` shows it. It only works if the router lets Wi-Fi devices see each other, and the firewall must allow the port (`sudo ufw allow 8080/tcp`). |
| No QR code, only a link | Run `sudo apt install qrencode`, then `./show-qr.sh`. |
| A channel shows the whole page, not just the video | Pick it again. If it keeps happening, check the `fullscreen:` lines in the log. |
| The channel opens on the laptop's screen, not the TV | Check the `display:` lines in the log. If the TV wasn't detected, set `tv_display` to its output name (see `xrandr --listmonitors`). Check `wmctrl` is installed. |

## Channels

You can edit the channels from the phone (**Editar** button), or by hand in `~/.config/tv-remote/channels.txt`:

```
[PT]
RTP 1 | https://www.rtp.pt/play/direto/rtp1 | Generalistas
CNN Portugal | https://cnnportugal.iol.pt/direto | Notícias

[EN]
Sky News | https://news.sky.com/watch-live | News

[DE]
tagesschau24 | https://www.tagesschau.de/multimedia/livestreams/livestream1 | Nachrichten
```

Channels are grouped by language. A line `[PT]`, `[EN]` or `[DE]` starts a group, and each group is a tab on the phone (**Português · English · Deutsch**). Other group names also work and get their own tab. Each channel line is `Name | URL | Category`. The category is optional. Inside each tab, the phone shows the channels in sections, one per category (for example *Notícias*, *Movies*, *Doku & Bildung*), in the order the categories first appear in the file. Channels without a category go last, under *Outros*. Within a section, the order in the file is the order on the phone. In **Editar**, each channel has a category box: pick an existing category or type a new one. Changes are picked up right away, with no restart needed.

When new channels are added to the default list ([`server/channels.default.txt`](server/channels.default.txt)), `./install.sh` adds them to your list automatically, so after a `git pull`, just run `./install.sh`. It only adds new channels, at the end of their category (or of their language group, for a new category). Your own channels, names and order stay as they are. Lists from older versions, without groups, are organised by language automatically: channels from the default list go to their language, and your own channels go to `[PT]`. Lists without categories get them the same way: channels from the default list take their default category and are sorted into sections, keeping your order inside each section, and your own channels go to *Outros*, which you can change in **Editar**.

A default channel you deleted is **not** added back. The defaults already offered are remembered in `~/.config/tv-remote/channels.seen`. To get every default channel offered again, delete that file and run `./install.sh`. The same update also runs on its own with `./update-channels.sh`.

### Channels in the default list

The TV is in **Germany**, so what matters is what the broadcasters allow **outside Portugal**. The home internet is a 4G router with a **UK SIM card** (roaming), so websites see the connection as being in the **UK**, not Germany. German services such as Joyn treat it as "abroad" too. All of these are official, free live streams that work from abroad. Each was tested from the TV's home network, in Firefox with the full-screen helper:

**Português**

| Channel | Page |
|---|---|
| RTP 1, RTP 2, RTP Notícias, RTP Memória, RTP Mundo, RTP África, RTP Madeira, RTP Açores, RTP Desporto 1 | `rtp.pt/play/direto/…` |
| CNN Portugal | `cnnportugal.iol.pt/direto` |
| ARTV Parlamento | `canal.parlamento.pt` |
| Euronews (Portuguese) | `pt.euronews.com/live` |
| Band (Brazil: news, entertainment, some novelas) | Band's own live player (`beyond.spalla.io/player/?live=…`), the one embedded in `band.com.br/ao-vivo` |
| TV Cultura (Brazil: public TV, culture, children's programmes) | `cultura.uol.com.br/aovivo` |
| Novo Tempo (Brazil: Adventist channel, family and religious programmes) | `ntplay.com/pt/aovivo` |
| Canal Rural (Brazil: farming news and cattle auctions) | `canalrural.com.br/ao-vivo` |
| Canal Gov (Brazil: federal government channel) | `canalgov.ebc.com.br/ao-vivo` |

**English**: all free, with no login, and all playing full screen in tests within 8–18 s:

| Channel | Page |
|---|---|
| Sky News, Al Jazeera English, CNA, NHK World, ABC News Live, CBS News 24/7, NBC News NOW, GB News, TRT World, Euronews | each broadcaster's own live page |
| RTÉ News (Ireland), Global News (Canada), CGTN, CBS News New York, NBC 4 New York (local New York news) | each broadcaster's own live page |
| CNN Headlines, Bloomberg TV+, Pluto TV Kids, Pokémon, Teletubbies, Retro Toons, Arthur, The Smurfs, Totally Turtles, The Raccoons | [Pluto TV](https://pluto.tv) (free, ad-supported, UK/Ireland line-up) |
| **Movies:** Pluto TV Movies, Action, Thrillers, Sci-Fi, Comedy Movies, Westerns, Family Movie Club, British Screen Classics, Curzon (arthouse), Pluto TV Christmas | Pluto TV |
| **Series:** Pluto TV Drama, Crime Drama, CSI, Sherlock, Classic TV, Sci-fi Series, Sitcoms, Crime (true crime), Xena: Warrior Princess | Pluto TV |
| **Documentaries:** Pluto TV History, Science, Space, Animals, 5 Exploring Britain, Britain at War, True Crime UK, Most Haunted, Mayday: Air Disaster, Bondi Rescue, Ice Road Truckers | Pluto TV |
| **Sport:** FIFA+, UFC, Rugby Pass TV, NFL Channel, Tennis Channel, PGA TOUR, Snooker 900, MODUS Super Series Darts, Rally TV, World Poker Tour | Pluto TV |
| **Reality & Entertainment:** Pluto TV Reality, The Real Housewives, Hell's Kitchen, The Graham Norton Show, Whose Line Is It Anyway?, Mythbusters, Judge Judy | Pluto TV |
| **Comedy:** South Park, Funny AF, Pluto TV Animation | Pluto TV |
| **Lifestyle:** Homes Under the Hammer, Pluto TV Food, Antiques Road Trip | Pluto TV |

**Deutsch**: all free, with no login:

| Channel | Page |
|---|---|
| Das Erste, tagesschau24, BR Fernsehen, NDR Fernsehen, hr-fernsehen, WDR Fernsehen, ARD alpha (documentaries, education) | ARD Mediathek (`ardmediathek.de/live/…`) |
| Euronews (German) | `de.euronews.com/live` |
| Bundestag (parliament channel: debates live when parliament sits, otherwise information) | `bundestag.de/mediathek/live` |
| **Regional (private local TV):** münchen.tv, rfo (Upper Bavaria), Niederbayern TV, TVA (Eastern Bavaria), Allgäu TV, Franken Fernsehen, TV Oberfranken, TV Mainfranken, L-TV (Baden-Württemberg), Regio TV, Baden TV, TV Mittelrhein | each station's own live page |
| **Österreich:** W24 (Vienna) | `w24smart.w24.at/livetv` |
| **Schweiz:** TeleZüri, TeleBärn, Tele M1 (Aargau/Solothurn), TVO (Eastern Switzerland), Tele 1 (Central Switzerland) | each station's `/live` page |

The regional stations show local news, magazines and talk shows, repeated in a loop, with adverts. Some of them open their programme page, not a page called "live", because that is where the live player is.

Band opens its player page directly, not `band.com.br/ao-vivo`, because that site sometimes shows a Cloudflare "Verify you are human" check to the TV's automated Firefox. The player sometimes shows an ad of about 30 s first. If Band changes its player and the channel stops working, the current link is in the page source of `band.com.br/ao-vivo`.

The Pluto TV channels play full screen within about 10–20 s, and show ad breaks like normal TV. The Pluto TV sport channels show recorded matches, highlights and magazines, not live events. Pluto TV's movies, series and documentaries are all in English; there is no free Portuguese movie or series channel that works from abroad (RTP Memória, already in the list, shows older Portuguese series and films).

On ARD alpha, like on RTP, some programmes are not shown in the live stream for rights reasons, and a notice is shown instead while they are on.

The Pluto TV channels are the UK/Ireland line-up, because the connection appears to be in the UK. With a German SIM card, Pluto TV would switch to its German line-up and these links might stop working.

**Cookie notices:** many sites (Euronews, Sky News…) only load the video after their cookie notice is answered. The TV answers them automatically with the option that **refuses** cookies, such as "Continuar sem aceitar", "Reject all" or "Ablehnen". It never clicks an "accept" button. See [How the player goes full screen](#how-the-player-goes-full-screen).

RTP Desporto 1 only has pictures while an event is on. On the RTP channels, some programmes (for example football matches and some films) are not shown outside Portugal for rights reasons. RTP shows a notice instead while they are on.

Not included for now (checked in November 2026):

| Channel | Why |
|---|---|
| SIC, TVI (and V+, TVI Ficção, TVI Reality, TVI Internacional) | Outside Portugal they are only on paid international subscriptions: OPTO for SIC, TVI Player Internacional for TVI. TVI Player shows "Subscreva já o TVI Player Internacional". |
| SIC Notícias | Most likely geo-blocked outside Portugal: the stream's playlist loads, but no video ever arrives. Abroad, SIC channels are offered through OPTO. |
| CMTV, NOW | No live stream on their websites (`cmjornal.pt/cmtv`, `nowcanal.pt` only have articles and clips). The live channels are only on the TV operators (MEO, NOS…). |
| Porto Canal | The site blocks automated browsers (Cloudflare). |
| SBT | Its live stream (a YouTube embed) says "The uploader has not made this video available in your country". |
| RedeTV! | Its live player (Dailymotion) says "This content is no longer available". |
| Brazilian novela channels (Globoplay Novelas, Viva, Pluto TV Novelas…) | Paid, or only in Brazil. Pluto TV's Brazilian line-up isn't offered from the UK. |
| ABC7 New York, FOX 5 New York, LiveNOW from FOX, Scripps News, i24NEWS, Arirang, Bloomberg (own site), FOX Weather | The player doesn't start in the automated Firefox (or shows only its logo). |
| C-SPAN | "Let's confirm you are human" check. |
| BBC iPlayer, ITVX, Channel 4, My5, UKTV Play | Need an account (and a TV licence for BBC iPlayer). |
| ABC iview (Australia), Māori+ (New Zealand), PBS Kids (US), Plex | Only for their own country, or need an account. |
| Africanews, CNN Brasil, TV Aparecida, TCV (Cabo Verde), Hamburg 1, Rede Vida | Live only through a YouTube or Dailymotion embed, which doesn't start reliably in the automated Firefox. |
| RTP Desporto 2–5 | "Apenas disponível no território português". |
| RTP Zig Zag | Only broadcasts during the day (on RTP 2); not checked while on. |
| TV Câmara (Brazil), TDM Canal Macau | The video plays in a small box in the corner, not full screen. |
| SBT News, Record News, Canal 11, Canção Nova, Canal 180 | No free live stream that starts (login, or no player). |
| France 24 (EN) | Its site only shows the live stream (a YouTube embed) to visitors who **accept** cookies. On France 24's YouTube channel, the ads before the live stream took over a minute, and the video then paused, so it isn't reliable. |
| ZDF | After the cookie notice is refused, the player still never starts in the automated Firefox. |
| WELT | The cookie notice is "accept tracking or pay" (WELT Pur). There is no free option that refuses tracking. |
| arte, MDR, KiKA, ONE, 3sat, SWR, SR, rbb, Radio Bremen | "Nicht verfügbar" / "Wiedergabefehler" ("in Ihrer Region nicht verfügbar"): only for Germany. They would probably work with a German SIM card. ONE and 3sat would add films and series. |
| DW English, phoenix, ntv | The player goes full screen, but the stream never starts in the automated Firefox. |
| ORF 1, ORF 2, ORF III, ORF Kids (Austria) | "Dieses Video darf aus rechtlichen Gründen nur in Österreich … wiedergegeben werden": only for Austria. |
| SRF 1, SRF zwei, SRF info (Switzerland) | "Dieser Inhalt ist ausserhalb der Schweiz nicht verfügbar": only for Switzerland. |
| ServusTV, PULS 24, ATV (Austria) | No player on ServusTV's site from the UK; PULS 24 and ATV are on Joyn Austria, only for Austria. |
| oe24.TV | Live only on YouTube. |
| Hamburg 1 | Its live stream is a YouTube embed, which doesn't start in the automated Firefox. |
| Sachsen Fernsehen, Leipzig Fernsehen | No free live stream on the website (the "Livestream" page is an advert). |
| a.tv (Augsburg) | `a.tv/livestream` redirects to an unrelated ad site. |
| Bibel TV, K-TV, DELUXE MUSIC, TeleTop, Oberpfalz TV, Kanal9 | The player stays black or keeps loading in the automated Firefox. |
| Eurosport | No free stream from the UK (TNT Sports, paid). In Germany, Eurosport 1 is free on Joyn, but that needs a German connection. |

Sites such as cxtv re-stream channels without the broadcasters' permission, so they are not used here.

## How the phone reaches the laptop

Many routers isolate Wi-Fi devices from each other ("AP isolation"), and 4G connections don't accept connections coming in from the internet. So the phone and the laptop talk through **[ntfy.sh](https://ntfy.sh)**, a free public message service that needs no account:

```
phone ──HTTPS──▶ ntfy.sh topic "cmd" ──stream──▶ laptop   (commands)
phone ◀──SSE──── ntfy.sh topic "state" ◀─HTTPS── laptop   (replies)
```

- **Only outgoing connections:** the laptop keeps one HTTPS connection open to ntfy.sh, so no ports or router settings are needed. In tests, a command took about 1 s from tap to confirmation.
- **One secret, created on the laptop:** `relay_secret` in `config.json`. The two topic names and the signing key are derived from it. It reaches the phone only inside the QR code, after the `#`, and browsers never send that part to any server.
- **Signed commands:** every message is signed with HMAC-SHA256. The laptop ignores messages with a wrong signature, messages older than 5 minutes, and repeated messages. Replies are signed too, and are not stored on ntfy.sh (`Cache: no`).
- **Not encrypted:** ntfy.sh can see the content of the messages, such as channel names and "play channel 3". There are no passwords or personal data in them.
- **Daily limit:** ntfy.sh allows **250 messages a day**, and the phone and laptop count together because they share the router's internet address. Opening the app or changing channel uses 2 messages, and a volume press uses 1. That's plenty for normal use.

The protocol is implemented in [`server/relay.py`](server/relay.py) on the laptop and in `RelayTransport` in [`web/app.js`](web/app.js) on the phone. To turn it off, set `"relay": false`. The phone then needs the home-network link (`./show-qr.sh --local`).

### Why an Android app

As of December 2026, ntfy.sh refuses messages sent by web pages of other websites, to stop abuse ([ntfy FAQ](https://docs.ntfy.sh/faq/)). Every command from the GitHub Pages page gets `403 blocked`, which the browser reports as a network error ("Sem ligação à internet"). Receiving the laptop's replies still works, and so do messages sent by programs, such as the laptop's.

So the phone app is also packaged as an Android app, in [`app/`](app/), with [Capacitor](https://capacitorjs.com). The app shows the same page (`web/`), but sends the commands itself (CapacitorHttp), like a program, not like a web page. Everything else, including the protocol and the laptop, stays the same.

- **Connecting:** the QR code still opens the GitHub Pages page. In an Android browser, its **Abrir na app** button opens `tvremote://setup?k=SECRET` (an Android `intent:` link), which hands the key to the app. If the app isn't installed, the link downloads it instead.
- **Partilhar → TV:** the app is in Android's Share menu for text and links. [`MainActivity.java`](app/android/app/src/main/java/io/github/carlosefrias/tvremote/MainActivity.java) turns the shared link into `tvremote://share?text=LINK`, and the page sends it to the laptop as before.
- **Android 8 or newer** (Capacitor 9's minimum), for example a Samsung A50 (Android 9–11) or any recent phone.
- iPhones can only run the page in a browser, so they can't send commands through ntfy.sh any more.

### Publishing the phone app

The phone app (the `web/` folder) is hosted on GitHub Pages at `https://carlosefrias.github.io/tv-pc-remote-control/` (setting `app_url` in `config.json`). The workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) publishes it automatically on every push to `master`, so changes to `web/` go live a minute or two after `git push`.

One-time setup: in the repository's **Settings → Pages**, set **Source** to **GitHub Actions**.

The Android app is built by [`.github/workflows/android.yml`](.github/workflows/android.yml) on every push that changes `web/` or `app/`. On `master` it publishes the APK as `tv-remote.apk` on the release **app**, at `https://github.com/carlosefrias/tv-pc-remote-control/releases/download/app/tv-remote.apk`, the address of the **Instalar app** button. On other branches the APK is only kept as the run's artifact. The version number is the run number, so each build installs over the previous one.

The APK must always be signed with the same key, or Android refuses to install it as an update. The key is a PKCS#12 file with the alias `tvremote`, kept outside the repository. One-time setup, in **Settings → Secrets and variables → Actions**:
- `ANDROID_KEYSTORE_BASE64`: the key file, base64-encoded (`base64 -w0 tvremote.p12`)
- `ANDROID_KEYSTORE_PASSWORD`: its password

Keep a copy of the key file and its password. If they are lost, a new key means uninstalling the app on each phone once.

To build the app on your own computer, you need Node.js 24 and Android Studio (JDK 21):

```bash
cd app
npm install
npx cap sync android        # copies web/ into the Android project
cd android && ./gradlew assembleDebug
```

The repository is public, but there are no secrets in it. The token, the relay key and `config.json` are created on the laptop, in `~/.config/tv-remote/`, and never committed.

## Which screen shows the channel

When the laptop and the TV form one extended desktop, Firefox would open on the laptop's own screen. So on every channel change, the server finds the TV and moves Firefox there before opening the channel:

1. **Finding the TV:** `xrandr --listmonitors` lists the screens. The TV is the external output (`HDMI-…`, `DP-…`) rather than the built-in panel (`eDP-…`, `LVDS…`). If there are several external screens, it picks the physically biggest. With a single screen, or mirrored screens, nothing needs to move.
2. **Moving Firefox:** through Marionette, the server moves the window to the TV's position and makes it full screen there. If the window manager refuses, plan B uses `wmctrl` (installed by `install.sh`).

The log shows the decision, for example `display: screens: eDP-1 1920x1080+0+0, HDMI-1 1920x1080+1920+0 -> TV is HDMI-1`, followed by `moved Firefox to the TV (HDMI-1)`.

To choose the screen yourself, set `tv_display` in `config.json` to the output name (see `xrandr --listmonitors`). Set it to `"none"` to turn this off. Moving windows needs the normal **X11** Cinnamon session; it may not work in the experimental Wayland session.

## How the player goes full screen

Firefox only lets a page go full screen after a real click, so the server controls Firefox through **Marionette**, Firefox's built-in remote-control protocol. It is enabled with `--marionette` and only listens on `localhost`. When you pick a channel:

1. Firefox starts on a blank page with the TV profile, and the server connects to it.
2. The server opens the channel page, then runs [`server/player_assist.js`](server/player_assist.js) in it about once a second. That script:
   - finds the biggest video on the page and puts its player into real full screen, which also hides the site's pop-ups;
   - unmutes the video, because many sites start muted;
   - starts the video if it is waiting for a click. It tries `play()` first, then one real click on the player. It never clicks while an ad is playing.
   - answers cookie notices with their **refusing** option, during the first 45 s. [`server/consent_reject.js`](server/consent_reject.js) looks for labels such as "Reject all", "Ablehnen", "Continuar sem aceitar" or "Nur notwendige", in the page, in consent frames (Sourcepoint…) and in shadow DOM (Usercentrics…). Anything that accepts, or that opens settings, is never clicked. Some notices (Didomi, used by RTP) show only "accept" and "learn more" at first; these are refused through the notice's own API instead. Every refusal is logged as `cookie notice: clicked '…' (refuse)`. To turn this off, set `auto_reject_cookies` to `false`.
   - closes "register / sign in" popups with their "later" option, for example RTP Play's "Registe-se na RTP", which comes back about once a week. It is logged as `popup: clicked 'Quero registar-me mais tarde'`.
   - handles players inside a frame (an embedded Dailymotion, YouTube or similar player, as Euronews uses). The frame goes full screen from the page, and the server enters the frame through Marionette (which works even across sites) and runs the same script there: play, unmute, click if needed. Nested frames work up to 3 levels deep.
3. The server keeps checking (every 5 s after the first minute), so if anything takes the player out of full screen, it goes back.

RTP 1 is protected content (DRM), unlike the other RTP channels. Firefox plays it with Google's **Widevine** module, which it downloads by itself into the TV profile the first time it is needed (10–40 s). The TV profile switches DRM on, because some Linux Firefox builds ship with it off and ask on a bar that kiosk mode hides. Until Widevine is there, RTP 1 shows "Ocorreu um erro ao tentar reproduzir este conteúdo… conteúdo protegido". The server asks Firefox for Widevine on whatever channel is open, and opens the page again as soon as the download finishes (logged as `DRM: Widevine installed - opening the page again`). Changing channel while Firefox is downloading interrupts the download, so the first time, leave RTP 1 (or any channel) on for about a minute.

This works with any site that uses a standard web video player, not just RTP and CNN. If Firefox can't be controlled within 15 s, the server falls back to opening the page normally in kiosk mode. To turn the feature off, set `fullscreen_player` to `false`.

It was tested in Firefox 149: RTP 1, RTP 2 and RTP Notícias go full screen and play within about 5–15 s, CNN Portugal within about 25 s. CNN builds its player slowly, and sometimes plays a pre-roll ad first.

## Settings (`~/.config/tv-remote/config.json`)

| key | default | meaning |
|---|---|---|
| `port` | `8080` | HTTP port |
| `token` | random | secret the phone must send; delete it to generate a new one |
| `firefox_cmd` | `firefox` | browser command |
| `kiosk` | `true` | full screen with no tabs or address bar (`false` opens a normal window) |
| `dedicated_profile` | `true` | uses a separate Firefox profile with autoplay allowed and no "restore session" prompt |
| `fullscreen_player` | `true` | puts only the video player in full screen (needs `dedicated_profile`) |
| `youtube_plain_browser` | `true` | opens shared YouTube videos without remote control and presses YouTube's `f` key for full screen (needs `xdotool`) |
| `marionette_port` | `2828` | local port used to control Firefox |
| `tv_display` | `auto` | screen that shows the channel: `auto` (the external TV), an output name such as `HDMI-1`, or `none` |
| `auto_reject_cookies` | `true` | answer cookie notices on channel pages with the option that refuses cookies (never accept) |
| `relay` | `true` | control through the internet via ntfy (see above) |
| `relay_server` | `https://ntfy.sh` | ntfy server to use (could be self-hosted) |
| `relay_secret` | random | key shared with the phone through the QR code; delete it to revoke all phones |
| `app_url` | `https://carlosefrias.github.io/tv-pc-remote-control/` | where the phone app is published |
| `shutdown_cmd` | `["systemctl","poweroff"]` | command used by the power button |
| `volume_step` | `5%` | volume step (uses `pactl`, falls back to `amixer`) |

Restart the server after changing settings. The simplest way is to run `./install.sh` again.

## Run manually / debug

```bash
./show-qr.sh                        # QR code + link for the phone (internet)
./show-qr.sh --local                # home-network link instead
python3 server/tvremote.py          # run the server in the foreground
tail -f ~/.config/tv-remote/server.log
```

Each time the player's state changes, the log gets a line starting with `fullscreen:` showing whether it is full screen, playing, muted, or in an ad.

To leave kiosk mode on the laptop, press **Alt+F4**, or use ⏹ on the phone.

## API

Every call needs the `X-Token: <token>` header.

| method | path | body |
|---|---|---|
| GET | `/api/channels` | – |
| PUT | `/api/channels` | `{"channels":[{"name":"…","url":"…"}]}` |
| POST | `/api/play` | `{"id": 0}` |
| POST | `/api/stop` | – |
| POST | `/api/volume` | `{"action":"up"\|"down"\|"mute"}` |
| POST | `/api/shutdown` | – |
