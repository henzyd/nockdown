# Session 1 play log (chronological)

- Main menu: tutorial bubble and animated hand point at the campaign button. Top bar shows player level, health, energy bar, three currencies (gem 0, coin 0, food 1000). Screenshot s1_01.
- Tapped campaign: map with a winding path of 7+ numbered level flags, only level 1 unlocked (others padlocked), shop and world-map buttons at the bottom. Hand points at level 1. Screenshot s1_02.
- Tapped level 1: goal popup with three empty stars and an accuracy-percent bar with three thresholds (low, mid, high). Play button costs 50 food. Screenshot s1_03.
- Tapped Play: food cost taken, level starts at once. A "How to play" overlay shows a dotted arc and a hand dragging; a demo enemy arrow is already flying. No energy cost seen. Screenshot s1_04.
- Control experiment: swipe (700,780)->(500,880) 800ms: archer raised bow but nothing clear hit. Drag backwards (down-left) from a point right of the archer, release to fire. Dotted arc preview appears while aiming.
- Swipe (800,700)->(500,800) 900ms: hit enemy, praise text "Excellent!", enemy speech bubble, enemy health bar turned red. Screenshot s1_05.
- 3 more identical swipes (700ms, 2s apart): enemy killed (ragdoll fall, blood), coins +4. Level progress bar at top fills as enemies die; a second enemy appears on a higher platform.
- Higher platform enemies need a steeper/stronger drag, e.g. (800,700)->(450,900). Killed second enemy (coins 9 total), third enemy spawned on yet another platform. Screenshot s1_06.
- Fired 4 more shots quickly (800,700)->(450,880): DEFEAT on level 1 (the tutorial level is not safe). Player health bar stayed 100 in my screenshots, so the enemy killed me with arrows between my screenshots. Real time, both sides shoot continuously, no turns.
- Defeat screen: kills x2, apples x0, arrows fired x10, accuracy 30 percent, reward 9 coins even on loss. Buttons: Shop, Replay (50 food), Map. Food went 1000 -> 963 (50 spent, some refunded or regenerated). No ad shown after the loss. Screenshot s1_07.
- Retry 1 via Replay: forced full-screen test ad after tapping Replay; an OS compatibility dialog appeared over it (dismissed OK). Ad had no close for ~8s; skip badge opened the app store page, back from the store showed an Interested / Not interested prompt, then a close X.
- Level 1 retry: aiming screenshot shows green dotted arc. Died again (3 enemies killed). Defeat 2: kills 1, arrows 8, accuracy 25 percent, coins 5.
- Retry 2: died again, defeat 3 (accuracy 50 percent, 6 coins). Player took roughly 66 damage per enemy hit; health regenerates slowly.
- Shop from defeat screen: hub (items, skills, crafting locked until 75 stars, gold, pets), tutorial hand led to items and a free starter bow (equipped, shows on character). Browsed all 5 item tabs, skills (level locked), pets, currency shop.
- Tapped a currency-shop tab and accidentally triggered the free-gold rewarded ad: 200 coins, then cooldown. Bought fire arrows (5 for 15 coins).
- Retry 3 with new bow: reached player level 2 (glow), killed 3 enemies, died to enemy 4. Defeat 4. Forced ad again after leaving the defeat screen.
- Last ad: close X only reachable via skip badge, store, back, Not interested, X; timing flaky. A tap landed on the ad CTA and opened the store page; my attempt to close it via adb was blocked by the permissions classifier, so I stopped there.
