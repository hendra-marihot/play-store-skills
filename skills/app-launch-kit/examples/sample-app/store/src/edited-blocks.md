# Daily Drop: what was edited in the copied templates

`store/src/` starts as a copy of `assets/store-src/`. These are the only blocks that changed. Everything else runs as shipped.

## `shared.css` `:root`

Mirrors `lib/theme/tokens.dart`. The Google Font import line above `:root` was changed to Nunito as well.

```css
:root {
  --font: "Nunito", "Trebuchet MS", sans-serif;
  --bg: #F2F8FF;        /* page background: the app's scaffold colour */
  --ink: #0F2740;       /* outlines, shadows, body text */
  --head: #FFFFFF;      /* headline fill (outlined in --ink) */
  --sub: #0F2740;
  --c1: #4FB3FF;        /* brand blue */
  --c2: #A7E3FF;
  --c3: #1E6FD9;
  --c4: #FFD166;        /* accent: the goal ring when complete */
  --chip: #1E6FD9;
  --chip-ink: #FFFFFF;
  --stroke: 7px;
  --shadow: 6px;
  --radius: 44px;
}
```

## `capture.sh`

Coordinates are device pixels on a 1080×2400 AVD, read off `adb exec-out screencap`. The crop was detected (status bar 63 px, gesture bar 63 px on an AVD without a cutout) and left as printed.

```bash
PKG=com.example.dailydrop; ACTIVITY=$PKG/.MainActivity

# ---- flow: one shot per card. Cold-launch between flows if back-presses drift. ----
t 540 1500; t 540 1500            # onboarding: Next, Next
t 540 2080                        # "Turn on reminders": no system dialog, capture.sh pre-granted POST_NOTIFICATIONS
shot home                         # today's ring at 75 %, demo data
t 540 1180; shot logged           # one-tap glass; ring animates to 87 %
t 405 2290; shot reminders        # Reminders tab
t 675 2290; shot history          # History tab (banner slot is empty in SCREENSHOT_MODE)
swipe_up; shot streaks            # streak row below the chart
t 945 2290; shot settings         # Settings tab
adb shell am force-stop $PKG; adb shell am start -n $ACTIVITY >/dev/null; sleep 4
t 540 1500; t 540 1500; shot onboarding-goal   # the goal picker screen
```

## `render.sh` card list

```bash
card phone-1-home.png       home.png       "Drink enough,|every day"     "One tap per glass. The ring does the rest."     640
card phone-2-logged.png     logged.png     "One tap|to log"              "Glass, bottle or your own sizes"               640
card phone-3-reminders.png  reminders.png  "Nudges only|when you want"   "Pick the hours. Snooze from the notification." 640
card phone-4-history.png    history.png    "See the|week"                "Charts for the week and the month"             640
card phone-5-streaks.png    streaks.png    "Keep the|streak"             "Every day you hit the goal counts"             640
card phone-6-goal.png       onboarding-goal.png "A goal that|fits you"   "Set from your weight and activity"             640
card phone-7-settings.png   settings.png   "Yours to|tune"               "Sizes, hours, units, export"                   640
text phone-8-claim.png "100%|OFFLINE" "No account. No cloud." "FREE, NO PRO TIER"
# ---- tablet 7"/10" (optional on Play; reuse phone captures, wider device) ----
card tablet7-1-home.png home.png "Drink enough,|every day" "Built for big screens too" 760
card tablet7-2-history.png history.png "See the|week" "Charts for the week and the month" 760
for f in 1-home 2-history; do [ -f "$OUT/tablet7-$f.png" ] && cp "$OUT/tablet7-$f.png" "$OUT/tablet10-$f.png"; done
```

Pills on the promo and the card headlines never say "NO ADS": the History tab carries a banner. The home shot's pill is "AD-FREE LOGGING", which is true for that screen.

## `promo.html` CONTENT block

```js
const BRAND = {
  hookQuestion: 'How much did you drink today?',
  hookNumber: 75, hookSuffix: '%',
  hookStamp: 'ALMOST THERE',
  wallTitle: 'All the|ways to log', wallSub: 'Glass, bottle, your own sizes',
  claimTitle: '100%|OFFLINE', claimSub: 'No account. No cloud.', claimChip: 'FREE, NO PRO TIER',
  endTitle: 'DAILY DROP', endSub: 'Drink enough, every day.', endMeta: 'TRACK · REMIND · HISTORY', endChip: 'FREE ON GOOGLE PLAY',
};
const SHOTS = [
  ['home.png',      'One tap|per glass',      'The ring does the rest',    'AD-FREE LOGGING', 'var(--c4)',   'var(--ink)'],
  ['reminders.png', 'Nudges only|when you want', 'Pick the hours',         'YOUR HOURS',      'var(--head)', 'var(--ink)'],
  ['history.png',   'See the|week',           'Charts and streaks',        'WEEK · MONTH',    'var(--c2)',   'var(--ink)'],
  ['streaks.png',   'Keep the|streak',        'Every goal day counts',     '12 DAYS',         'var(--c4)',   'var(--ink)'],
];
const WALL = [['Glass', 'c1'], ['Bottle', 'c2'], ['Mug', 'c3'], ['Custom', 'c4'], ['Half glass', 'c1']];
```

Cut: 3.2 s hook + 4 × 1.9 s shots + 3.4 s wall + 2.4 s claim + 3.4 s end = 20.0 s. Product on screen at 3.2 s.

## `feature.html` and `endcard.html` text nodes

- Feature graphic: `DAILY DROP` / `Drink enough, every day.` / sticker `TRACK · REMIND · HISTORY`.
- End card: `DAILY DROP` / `Drink enough, every day.` / meta `TRACK · REMIND · HISTORY` / sticker `FREE ON GOOGLE PLAY`.
