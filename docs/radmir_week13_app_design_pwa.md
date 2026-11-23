# Week 13 · Radmir · New app design (Invictus GO style) and mobile PWA (FR-20)

Reference: the Invictus GO app. We took the structure, not the look: our design code stays (dark base, red accent, Oswald poster headlines, barcode pass).

## Member tabs (bottom bar on the phone, top menu on the computer)
| Tab | What is there | Data from |
|---|---|---|
| Home `/home/` | membership status, flames counter, offer card if no membership, season banner "QUAT Burn", quick actions, workouts Push / Pull / Legs, next class | Membership, gamification, Booking |
| Classes `/` | "All classes / My bookings" switch, booking, waiting list | ClassSession, Booking, WaitlistEntry |
| Pass `/pass/` (center button) | full screen barcode for the front desk, like the Invictus QR screen, validity, visits left, streak | MemberProfile.code, Membership, GymVisit |
| Flames `/flames/` | season, my flames, place, streak, rules, weekly goal (3 dots), rating women / men | FlameEvent (Bakhyt) |
| Profile `/profile/` | "My profile": avatar with streak, 3 rings, activity calendar, month tiles, weekly chart, weight chart. "My membership": card, refund, level, history. Settings: personal data, password, log out, delete | stats.py (Nizhat), gamification.py |

Staff pages (front desk, attendance, reports, staff) use the same styles.

## Liquid Glass
The bottom bar floats above the page: semi-transparent background + `backdrop-filter: blur(22px) saturate(170%)` + a light line on the top edge, like iOS. The page shows through when you scroll. Browsers without blur get a solid dark bar (`@supports` fallback).

## PWA (install on the phone)
| File | Why |
|---|---|
| `/manifest.webmanifest` (view `manifest_view`) | name, icons, colors, `display: standalone`: opens full screen without the browser bar, start page /home/ |
| `/sw.js` (static `booking/static/booking/sw.js`, served from the root) | service worker: pages = network first, offline = last saved copy, so **the pass with the barcode opens without internet**; css / icons = cache first |
| `/offline/` | page when there is no internet and no saved copy |
| `booking/static/booking/icons/` | 192, 512, maskable 512, Apple touch icon |
POST requests (booking, payment) never go to the cache: money and places always go to the server.
Install: Android Chrome shows "Install"; iPhone Safari: Share -> Add to Home Screen (hint card on Home). HTTPS is required (Bakhyt's deploy).

## What we did not copy and why
Clubs map and city choice (one gym), marketplace, Gym Buddy, community / likes, promo codes, referral, Apple Health, hours in the gym (we scan only the entry).

## Tests
`test_radmir_FR20_pwa_files`, `test_radmir_FR20_member_tabs`, the full Russian translation test now checks the new pages too.

## Update after the review (week 13, step 18)
| Problem | Fix |
|---|---|
| Admin opened Staff -> the bottom bar became the guest bar with "Log in", pressing it logged him out | the Staff page sent a variable called `role` (the filter) that replaced the user role in the template. Renamed to `role_filter`. Tabs are now defined once per role in `booking/context.py TABS`, so the bar is the same on every page. Test `test_radmir_FR20_same_tab_bar_on_every_page` |
| Two different menus (top links + bottom bar) | ONE navigation: the floating Liquid Glass tab bar, on the phone and on the computer. The header has only the logo, language, notifications and the account menu |
| Tab bar | Apple style "lens": a lighter glass drop under the active tab. Hold and drag it to another tab, release = open it (`static/booking/app.js`). The tab bar stays still when pages change (View Transitions) |
| 4 language buttons | one button with a globe and a drop-down glass menu (EN · RU · KZ · 中文) |
| Hexagon on Home looked like the Invictus logo | our own logo: four rising slanted bars, the last one red (progress, "quattro"). Used in the header, the Home tab, the favicon and the app icons |
| Scrollbars | thin dark scrollbars, red on hover |
| PWA felt like a site: moved left / right, pinch zoom, keyboard opened by itself | no horizontal overflow (`overflow-x: clip`), no pinch and no double tap zoom, fields 16px+ so iPhone does not zoom in, no autofocus on phones (the barcode field at the desk gets the focus only with a mouse / scanner), no rubber band, no text selection on buttons |
| Phones kept the old css from the cache | service worker cache version `quat-v2`: a new version clears the old files |
