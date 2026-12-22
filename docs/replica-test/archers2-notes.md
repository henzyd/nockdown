# Genre research: The Archers 2 (BYV)

Reference game played on an Android emulator, v1.8.2.1.2, to learn how a physics archery duel game is put together. These notes record **features and patterns in general terms** so Nockdown can design its own version of each. They deliberately leave out the reference game's names, art, numbers, level layouts and screen layouts.

Rule for every entry: the "Nockdown's own take" column must describe something different from the reference, not a restyle of it.

## How to read the table

| Column | Meaning |
|---|---|
| Feature | Short general name |
| What it does for the player | The job it does: motivation, challenge, relief, reward |
| When / where it appears | Trigger or screen, in general terms |
| Observations | How it behaves: feel, pacing, friction, what worked or annoyed |
| Nockdown's own take | Open question or idea for our version (fill in during design) |

## 1. Core shot and combat

| Feature | What it does for the player | When / where it appears | Observations | Nockdown's own take |
|---|---|---|---|---|
| Real-time duel (no turns) | Keeps tension high; you race the enemy | Every campaign level | Both sides shoot continuously with a short reload; there are no turns and no turn timer. The player is fragile (an enemy body hit took roughly two thirds of full health) so a single trade can decide it | |
| Drag-back slingshot aim | One gesture sets angle and power | Any time during a match | Press, drag backwards (away from the target, down and to the left), release to fire. Direction sets angle, length sets power. A very short drag shows nothing and fires weakly | |
| Full trajectory preview | Removes guesswork on the first levels | While dragging | A dotted arc of green dots shows the whole path to the enemy during the tutorial level; the tutorial itself also shows an animated ghost arc of white arrowheads. Confirmed: the green preview arc (red when too strong) appears only on the first enemy of the tutorial level; from the second enemy on there is no preview, even with the settings aiming-tip toggle on. All later aiming is by feel and learned recipes | |
| Wave of single enemies on platforms | A level is a chain of lone archers, each on a platform at a different height and distance | Level 1 onward | A progress bar with a sword icon at the top fills as enemies fall; each kill spawns the next enemy at a new spot, so you must re-aim every time. Enemy heights ranged from level with the player to well above | |
| Hit feedback and ragdoll | Makes each hit and kill readable | On hit / kill | Floating damage number, a short speech bubble on the enemy, praise text for good shots, enemy health bar under the platform changes colour, killed enemies ragdoll off-screen with a small blood splash | |
| Headshot multiplier | Rewards precision | On hit | Gear stat panel shows a large head-damage multiplier (about 3x) vs body, plus a crit chance stat | |
| Charged attack | A stronger shot variant of the bow | Bow description | Bow lists a "charged" attack that fires one arrow for about double damage; trigger not found during session | |
| Special arrow types | Tactical options (fire, freeze, poison, multi-shot, piercing) | Sold in shop; presumably chosen in match | Sold as small stacks of consumables for a few coins each. From level 2 a round selector on the right edge of the screen toggles plain and fire arrows (fire stack of 5 shown with a count); the choice persists between shots; a tutorial hand points at it. Fire arrow leaves an orange-yellow spark trail. A special arrow flew faster/farther than a plain shot with the same drag | |
| Active skills | Match-time abilities (rain of arrows, slow time, damage boost, double arrows, critical strike, shadow clone) | Shop skills screen | Each locked behind a player level (2, 3, 5 ...); two tabs, offence and defence | |
| Health and energy regeneration | Lets the player recover mid-fight | During match | Health regenerates slowly (a stat of about 1 per second) and an energy bar sits under health; health bar is red with number, energy bar blue | |
| Melee rusher enemy | A fast ground-level swordsman who walks in from the right edge after the first archers and kills the player in one hit on contact | Campaign level 2 onward (level 4 opens with one at once) | Takes ~5 s from the screen edge to the player; one hit takes more than the full health bar at level 2 gear; the only counter is killing/freezing it before contact; a freeze arrow stops it dead; the sudden one-hit kill was the main cause of defeats | |
| Armoured archers | Archers with a helmet that soak extra hits | Campaign level 3 | Two archers on screen at once; roughly one extra hit each | |
| Archer enemy durability and damage | Enemy archers take about 2 to 3 hits (headshots not obviously more); each enemy arrow that lands costs roughly 40 percent of starting health | Levels 1 to 3 | Player health regenerates about 5 per second out of combat; the helmet pops off visually when hit; a red screen vignette shows at low health | |
| Enemy kill drop | Kills give 1 coin each during the match and sometimes an apple drop | Levels 2 to 3 | Level clear pays a first-clear bonus ~100 coins; replaying a cleared level pays only a few coins | |

## 2. Progression and modes

| Feature | What it does for the player | When / where it appears | Observations | Nockdown's own take |
|---|---|---|---|---|
| Main menu hub | One screen to every mode, the shop and the character | App start | Big mode buttons on the right, the player's character standing on the left with three small buttons under them (they look like appearance, inventory and a codex or collection). Player level, health and an energy-style bar top left; three currencies top right, each with a "+" | |
| Star-gated mode (Endless) | Gives a long-term goal for replaying campaign levels well; opens the late-game content hub | Main menu button shows "0/30" stars until unlocked | The popup lists unlock by collecting 30 stars OR by watching a rewarded ad. After unlocking, the button reads Endless and opens a hub with: Classic (survive as many enemies as possible, enemies get stronger the further you go), Boss Fight (locked, about 300 stars), Hit the Target (a third tile, locked), and a Battle Pass. Quests inside the hub need 60 stars | |
| Local two-player mode | Couch versus play on one device | Main menu | Setup screen is split in two: each side has its own Hero and Bag buttons, a health bar of about 1000, a row of 5 hearts (probably rounds or lives), and an arrow selector (plain vs fire) at the bottom; a central Play button starts the match. Leaving it to the main menu triggered a forced full-screen ad. Match itself not played | |
| Forced first tap | Steers a new player straight into play | First launch | A speech bubble from the character plus an animated hand point at the campaign button | |
| Campaign map | Shows progress as a winding path of numbered flags over a cartoon overworld | After tapping campaign | Levels lock in sequence (only level 1 open at start), with a shortcut to the shop, a world-map button for other regions, and an arrow to the next page of levels | |
| Level goal popup | Sets expectations before play | Tap a level flag | Three empty stars and an accuracy bar with three thresholds (roughly 10, 25, 50 percent); the Play button shows the food cost (about 50) | |
| Accuracy-based stars | Replaying for mastery | Level result | Confirmed on a win: accuracy bar with thresholds at 10, 25, 50 percent filled three segments at 100 percent, "Perfect" label, three big stars with a glow. Win screen offers Shop, Replay and Continue (hand points to Continue); coin reward about 90 on level 1 versus 5 to 9 for a loss | |
| Player level and XP | Gates skills and gives a sense of growth | During play | A thin XP bar under the level tag fills with kills; a level-up on kill 3 of level 1 gave a glow and light-beam effect. Level 2 reached after the first couple of kills | |
| Tutorial-driven shop visit | Teaches gear before it is needed | After first defeat, Shop button | Hand points to the items section, then a free starter bow, then back button; first-ever weapon is free and shows on the character at once | |
| Crafting station (star-gated) | Late-game sink for stars and items | Shop hub | Locked until about 75 stars; tapping it shows a "collect N stars" popup | |
| Pet collection | Collect-them-all companions | Shop hub, "pets" hut | Grid of greyed-out animals; each carries a small badge showing how it is unlocked (coins, gems, ads, food, stars, other) | |
| Hero classes | Lets the player pick a playstyle | Character button 1 on the main menu | Horizontal carousel of three classes: Archer (owned), Thrower (spear and shield) and Wizard (spells, shields, area attacks). Each has a More info card with three one-line strengths. Locked classes show "collect 30 stars" or a gem price (about 100). A shield-style button toggles armour visuals off (plain silhouettes) | |
| Battle Pass | Season-style reward ladder | Endless hub, bottom right | Two tracks: a free lane and a premium lane (locked behind an Activate button, a real-money step). Rewards are coins, crystals, chests and a skill item; the free level-1 reward (about 500 coins) can be claimed, with an optional "x2" rewarded-ad button. Progress is measured in kills (0/200 for the next tier) | |
| Quests | Daily-style goals | Endless hub | Locked until the player has about 60 stars | |
| Mail | Delivers gifts and notices | Envelope on main menu, red badge | One welcome letter with a gem gift, a Claim button that turns grey, and a note that letters are deleted after 10 days | |
| Statistics page | Shows personal records | Hamburger menu | Ten tiles: stars, best endless score, headshots, headshot combo, apples, arrows fired, accuracy, kills, deaths, money earned | |
| Star goal by accuracy | Stars are earned by hit percentage: thresholds at roughly 10, 25 and 50 percent | Level goal popup and win screen | Win screen shows a 'Perfect' label above the accuracy bar; first levels give 3 stars easily with good aim | |
| Endless Classic run | Survive waves of archers (some helmeted, two at once) with the same aim controls; a kill counter shows centre-top and a token counter top-right; the run ends when health hits zero | Endless, Classic | Same 8-ish kills lasted about 25 s with no special arrows; Battle Summary shows a new-highscore number and rewards (~10 coins plus a few battle-pass tokens); a 'Take the Bonus' rewarded-ad offer doubles it, with a small 'No, thanks' link; screens s3_05, s3_06 | |

## 3. Gear and customisation

| Feature | What it does for the player | When / where it appears | Observations | Nockdown's own take |
|---|---|---|---|---|
| Bows | Core damage upgrade | Shop items, first tab | Grid of bows with rarity tag, a level number, damage and charged-attack stats; price from free (starter) through a few hundred to thousands of coins. Equipping changes the bow drawn on the character | |
| Arrow types (consumable) | Per-match tactical ammo | Shop items, second tab | Cheap packs of about 5 arrows for 10 to 25 coins; effects: fire, freeze, poison, jagged, double, triple. Detail card shows damage percent and effect text | |
| Helmet, armour, quiver slots | Defence and ammo capacity | Shop items, tabs three to five | Armour slots follow the usual head/body split; quivers range from cheap bag to expensive (thousands of coins) | |
| Character stats panel | Summarises the loadout | Shop pets and character screens | Shows damage, armour, headshot multiplier, crit chance, health regen and energy regen | |
| Equip, sell, upgrade flow | Ownership loop | Bag screen | Bought items auto-appear on the character for armour; a bought bow lands in the bag and must be tapped, then Equip. Item card has Equip/Unequip, a coin-pile (sell) button and a hammer (upgrade) button. Shop previews the item on the character with the new health total before purchase | |
| Inventory screen | Manage loadout | Character button 2 | Four armour slots (helmet, body, quiver, wings), a bow slot, a special-arrow slot (with count), a plain-arrow slot, a stat strip (damage, armour, head multiplier 300 percent, crit 0 percent, health and energy regen 1/sec), and three bag tabs: main bag (24 cells), extra bag (200 gems or about 12000 coins) and chests | |
| Skill books screen | Pick match abilities | Character button 3 | Three empty slots under the character plus a book bag of 24 cells and a second tab | |
| Item detail popup | Informs the purchase | Tap any shop item | Card with image, stats, rarity ribbon, class tag, description, one big price button and a red X | |

## 4. Economy

| Feature | What it does for the player | When / where it appears | Observations | Nockdown's own take |
|---|---|---|---|---|
| Three currencies | Separates premium, soft and consumable resources | Top bar, always visible | One premium gem-type currency, one soft coin-type currency, and one food-style resource that starts at 1000. Food is the entry fee for every level attempt and replay (about 50 each) and regenerates slowly over time (about +1 every few seconds), with a partial refund feel after a loss. Coins come from kills (about 1 per kill) and a loss payout of 5 to 9 per attempt, plus ad gifts; they buy bows, arrows and armour. Gems were never earned in session 1; in session 2 the mail gift gave 25 gems. Bought gear costs: starter helmet about 180, starter body armour about 240 (adds about 40 health), second bow about 540 (damage 24 to 29, charged shot becomes two arrows) | |
| Cheap consumable arrow packs | Special arrows are sold in small packs for tens of coins (about 5 arrows per pack) and appear in the in-match selector | Shop, arrows tab | Bought three packs of freeze arrows for earned coins; the stack count shows on its selector icon; armour and bows cost hundreds, skills cost 500 and up, shields 750 and up, so arrows are the only affordable upgrade early | |

## 5. Monetisation and ads

| Feature | What it does for the player | When / where it appears | Observations | Nockdown's own take |
|---|---|---|---|---|
| Forced full-screen ad after a loss | Revenue | Pressing Replay on the defeat screen, and again when leaving to the map | Seen 3 times in about 5 defeats; the ad has no close button for several seconds, then a small skip badge and a close X; back key does not close it. Sometimes the whole sequence took 20+ seconds. Ads in this build were test ads | |
| Rewarded ad for free coins | Opt-in currency | Currency shop, "free gold" card | Watch ad for about 200 coins; then a roughly one-minute cooldown timer. Same pattern for free food | |
| Premium currency packs and chests | Real-money sales | Currency shop tabs | Gem bundles priced in local currency, gold bundles priced in gems (a gem-to-coin exchange), food bundles priced in gems | |
| Starter offer timer | Urgency | Shop hub, top-left card | A hero-bundle card with a countdown of about 48 hours | |
| Plus buttons on currency bar | Always-visible route to the store | Top bar everywhere | Each currency has a green plus | |
| Ads while the match runs | Pressing Replay on a defeat screen starts the next match immediately and the forced interstitial plays on top of it | Replay button after defeat (about every other press) | The enemies keep moving behind the ad, so a replay with ad starts with the player already under fire and often dead; going via Map to Play shows no ad | |

## 6. Retention

| Feature | What it does for the player | When / where it appears | Observations | Nockdown's own take |
|---|---|---|---|---|
| Timed gift cooldowns | Return reasons | Currency shop | Free gifts re-arm on a short timer | |
| Daily reward calendar | Login habit | Currency store (Crystals button), first card | 15-day grid of rewards: coins early, chests every few days (wooden, purple, golden), food, gems; day 1 about 100 coins; Claim button, or a "Double reward" rewarded-ad button; a "Next day" locked state after claiming | |
| Free timed chest | Play-by-the-clock reward | Main menu chest button | Shows Ready; Collect moves a wooden chest into the bag chest tab and starts about a 30 minute timer. Opening it (tutorial hand) plays a grey-ruin scene, you tap the chest and a burst reveals the loot (coins here, up to food, gems, a skill item). Optional "Claim x2" via rewarded ad | |
| Chest tiers for gems | Gem sink | Crystals store | Four paid chests (master, mystic, royal, heroic) from about 80 up to about 750 gems | |
| Settings | Comfort options | Hamburger menu | Sound, music, sign in, left-hand layout, background pick, colour pick, aiming-indicator toggle, save/load game, ad consent | |

## 7. Feel: feedback, juice, onboarding

| Feature | What it does for the player | When / where it appears | Observations | Nockdown's own take |
|---|---|---|---|---|
| "How to play" overlay | Teaches drag-and-release in-level | Level 1 start | A hand animation and ghost arc loop, with a sample enemy arrow in the air; it re-shows on every retry of level 1 | |
| Enemy speech bubbles and praise text | Personality | On hits | Short comedic bubble on the enemy; large outlined praise words mid-screen | |
| Food refund on a loss | Softens retry cost | Defeat screen | Entry cost seems partly refunded or regenerates quickly; food trickles up over time (+1 popups) | |
| Pause menu | Safe stop | Pause button during a match | Dimmed scene with Resume, Reload and Exit stacked in the centre, small toggles for background, colour, music and sound top-right, and a banner ad at the bottom. Exiting mid-level spends the entry cost without refund | |
| Defeat summary | Shows stats and consolation | Defeat | Kills, food items collected, arrows fired, accuracy percent, and a coin reward even for a loss; buttons for shop, replay (with food cost) and map | |
| Difficulty ramp on level 1 | Teaches aiming by feel | Level 1 | Four enemies; platform heights and positions change from attempt to attempt (the same slot can be low or high). Enemies shoot every ~3 seconds and each hit takes 70 to 100 of a hundred-plus health, so the player survives only 1-2 hits; enemy 3 and 4 reliably get one or two shots off. Cheap gear (about 40 extra health and +5 damage) made the win possible. Enemies have a short health bar and die in one to two hits | |
| First level is punishing | Teaches that gear matters | Level 1 | Lost four times with blind aiming; the game nudges the player to the shop right after the first loss | |

## 8. Look and theme

- Art style: flat black stickman silhouettes for player and enemies over softly blurred, layered forest backdrops; menus and map use bright cartoon vector art with thick outlines.
- Palette: menus are a minty forest green with dark navy panels; the map is saturated grass green with yellow and orange trees; defeat screen is pure black with a red ribbon; shop uses a blue-grey panel with light-blue item cards.
- Typography: chunky rounded sans, white with dark outline and drop shadow for headings and praise text; plain white numerals on bars.
- Buttons and panels: rounded rectangles with a darker bottom bevel; colour codes purpose (green go/buy, yellow secondary, orange/cyan/purple/green for shop categories, red X for close, blue for shop link on defeat).
- Icons: glossy cartoon icons (coins, gem, food roll, crossed swords, bow, anvil). Currency bar uses thin dark pills with a green plus.
- Environments: only the forest backdrop seen in level 1; the campaign map uses a separate illustrated overworld and a world-map screen for other regions.
- Character art: plain black figure; the equipped bow is drawn on the character (a bare bow shows after the free bow is taken). Armour display not seen.
- Animation: idle sway, bow draw while dragging, ragdoll tumble on death, glow and light beam on level up, hand-pointer tutorial animation.
- Effects: floating damage numbers, small blood splash, arrow trail streak; no screen shake or slow-mo seen.
- Environments seen in session 2: the second-world and world maps are bright ocean-blue with floating islands (green fields, tan woods, red lava, purple graveyard, dark crystal island) each with a dark enemy silhouette behind a padlock shield; the chest-opening scene is a desaturated grey ruined-city backdrop with a spotlighted chest; the endless hub uses a darker forest and a shield-and-wings emblem; the battle pass is a split purple (premium, top) and blue (free, bottom) screen with a green progress rail.
- Win celebration: black screen, green ribbon "Complete", three glowing stars. Defeat: black screen, red ribbon.
- Character look: buying armour changes the black figure at once (shirt and boots show; a metal bucket helmet); the second bow is a gold antler shape.
- Ads look: test ads from two networks, full portrait ad shown in a landscape game (black side bars).
- Audio: not observable through screenshots.

## 9. Controls

- Match: one-finger drag-and-release anywhere on the right of the archer. Drag backwards (down-left) to aim and charge; release fires. No on-screen fire button. Only on-screen control seen was a pause button top-right.
- Menus: single taps; hand pointer shows required taps during tutorial; red X closes popups; arrow button bottom-left goes back; home button top-right returns to the main menu.
- Aim indicator: green dotted arc appears while dragging far enough; the bow rotates to the aim angle.
- Timing: no turn timer; enemies shoot every few seconds.
- adb recipes (full-res, release fires): `input swipe 800 700 500 800 700` hit the first enemy (close, level height); `800 700 450 900 600` for the second (higher); `800 700 560 880 500` for the third; the fourth on a high far platform was never reliably hit (tried about ten variants up to `800 700 350 930`).
- Holding a swipe for 3 s gives time to screenshot the aim state.
- Session 2 recipes (full-res, swipe 500 ms, start 800,700): 800 700 500 800 kills the first (level-height, far) enemy; 800 700 450 900 kills the second (high, far); for the third (mid-distance, varies in height) 800 700 560 880 when head is high (~y 120 on a 1200 wide screenshot) and 800 700 540 860 when mid; for the fourth (far right, varies) 800 700 500 860 killed it when it was near head-height y 245 (screenshot scale); 800 700 500 930 and 480 880 missed at head y 120.
- Hold-and-release: the touch-and-hold method works but gives no preview after the tutorial. Enemy positions change each attempt, so a recipe is a starting point only.
- In-match buttons: pause top-right; arrow selector on the right edge from level 2; no fire button.
- Settings: left-hand layout toggle exists; an aiming-tip toggle exists.


### Aim calibration (session 3, about 19 usable samples)

- The aim preview (tutorial enemy only) is a dotted arc of the first ~8 dots, drawn WHITE on the forest background (green elsewhere); it shows only the start of the path (about 8 of ~20 steps), not where the arrow lands.
- Launch speed is exactly proportional to the horizontal drag up to a cap: about 0.34 px of arrow travel per time step per px of drag (x), with a vector length cap at about 215 px of drag (speed ~73 px per step); dragging further changes only the direction.
- Gravity is constant, about 2.25 px per step squared. Aim direction is the drag direction (within ~2 degrees); the shot launches from near the bow (about 18 px right and 140 px above the platform centre).
- Only the drag vector from the touch-down point appears to matter in the samples taken (every sample used the same touch-down point; the 'different touch-down point' check was not possible because the player died during sampling).
- Consequence for Nockdown: aiming is very forgiving in direction but power saturates early, so almost every shot is a full-power shot at a chosen angle; a tool shot at the enemy head hit first try on the tutorial enemy and most later shots hit (accuracy 75 to 100 percent per level).
- The match does not slow down while aiming; enemies keep shooting during a held touch.

## 10. Screen inventory

| Screen | How to reach it | What's on it | Screenshot file(s) |
|---|---|---|---|
| Main menu | App start / home button | Character, three small buttons, mode buttons, currency bar, tutorial bubble | s1_01_main_menu.png |
| Campaign map | Campaign button | Level flags on a path, shop, world map, next-page arrow, back | s1_02_campaign_map.png |
| Level goal popup | Tap a level flag | Stars, accuracy bar, play with food cost, close X | s1_03_level_goal_popup.png |
| In-match HUD (tutorial) | Play | Health and energy bars, level tag, progress bar, coin counter, pause | s1_04_howtoplay.png, s1_30_match_hud_with_arrows.png |
| Aiming | Drag in match | Dotted green arc, bow rotates | s1_12_aiming_indicator.png |
| Hit reaction | Hit an enemy | Praise word, bubble, health bar colour | s1_05_first_hit.png |
| Kill and level-up | Kill an enemy | Ragdoll, damage number, glow | s1_06_enemy_killed.png, s1_31_levelup_kill_damage_number.png |
| Defeat screen | Lose | Banner, stats, coin reward, shop/replay/map | s1_07_defeat_screen.png, s1_13_defeat_third.png |
| Forced ad | Replay or leave after defeat | Full-screen ad, skip badge, close X after delay | s1_09_forced_ad.png, s1_10_ad_closable_state.png |
| Shop hub | Shop button | Items, skills, crafting, gold, pets, offer card | s1_14_shop_tab1.png |
| Shop items (5 tabs) | Items | Bows, arrows, helmets, armour, quivers | s1_15_shop_items.png, s1_18 to s1_21 |
| Item detail | Tap item | Stats, rarity, price, X | s1_16_free_bow_taken.png, s1_22_arrow_detail.png, s1_28_after_buy_arrows.png |
| Skills | Shop, skills | Level-locked ability tiles, two tabs | s1_23_shop_skills.png |
| Crafting locked popup | Shop, crafting | "Collect N stars" message | s1_24_shop_crafting_locked_popup.png |
| Currency shop | Shop, gold | Tabs for chests, gems, gold, food; free ad gifts; real-money items | s1_25_shop_gold.png, s1_27_shop_gold_free_cooldown.png |
| Reward popup | Watch rewarded ad | Congratulations with amount | s1_26_reward_ad_gold_popup.png |
| Pets and stats | Shop, pets | Pet grid, character stat panel | s1_29_shop_pets.png |

| Hamburger menu | Top-right button on the main menu | Settings, Statistics, About us | s2_01_hamburger.png |
| Settings | Hamburger, Settings | Sound, music, sign in, left hand, aiming toggle, background, colour, save/load, ad consent | s2_02_settings.png, s2_55_settings_toggled.png |
| Statistics | Hamburger, Statistics | Ten stat tiles | s2_03_statistics.png |
| About us | Hamburger, About us | Studio logo, other games, rate, social, version, terms, privacy | s2_04_about.png |
| Mail | Envelope on main menu | One letter, claim button | s2_05_mail.png, s2_06_mail_claimed.png |
| Hero class carousel | Character button 1 | Archer, Thrower, Wizard, armour toggle | s2_07_btn1.png, s2_09_class_carousel.png, s2_11_armor_btn.png |
| Class info card | More info | Three strengths with icons | s2_08_class_info.png, s2_10_wizard_info.png |
| Equipment and bag | Character button 2 | Slots, stats, bag tabs, item card | s2_12_btn2.png, s2_13_btn2_tab2.png, s2_13b_btn2_tab3.png, s2_14_slot_bow.png, s2_20_inv_with_chest.png, s2_50_inv_after_buy.png, s2_51_bow_equipped.png |
| Skill books | Character button 3 | Three slots, book bag | s2_15_btn3.png |
| Free chest popup | Main menu chest button | Content ranges, Collect | s2_16_chest_screen.png, s2_19_after_collect.png |
| Chest opening | Open from bag chest tab | Grey ruin scene, tap chest, loot, Claim x2 or Close | s2_21_chest_tab.png, s2_22_chest_detail.png, s2_23_chest_anim.png, s2_25_chest_tap1.png, s2_26_chest_tap_result.png, s2_27_after_chest.png |
| Crystals store | Main menu Crystals button | Daily reward, elite pack, four chests, gem packs, tabs chests/crystals/gold/food | s2_28_crystals.png |
| Daily reward | Crystals store, first card | 15-day calendar | s2_29_daily_reward.png, s2_30_daily_claimed.png |
| VIP | Main menu VIP button | Subscription tiers, benefits list | s2_31_vip.png |
| Pets and pet card | Main menu Pets | Grid and detail | s2_32_pets.png, s2_33_pet_detail.png |
| Endless unlock popup | Main menu star button | Unlock by stars or ad | s2_34_star_mode.png, s2_35_endless_unlocked.png |
| Endless hub | Endless button | Classic, Boss Fight, Hit the Target, Battle Pass | s2_36_endless_menu.png, s2_37_classic_info.png, s2_38_boss_fight.png |
| Battle pass | Endless hub | Free and premium rails, claim | s2_39_battlepass.png, s2_40_bp_claim.png, s2_41_quests.png |
| Two-player setup | 2 Players button | Hero, Bag, health, hearts, arrows, Play | s2_42_two_players.png |
| Campaign map (level 1 open) | Campaign | Flags, shop, world map | s2_43_campaign_map.png, s2_59_after_win.png |
| Shop items | Shop, Items | Bows, arrows, helmets, armour, quivers | s2_44_shop_bows.png, s2_45b_armour.png, s2_46_buy_detail.png, s2_47_bought_shirt.png, s2_48_bow_detail.png, s2_49_equipped_gear.png |
| World map | Campaign, World Map | Regions with locks, change world | s2_52_world_map.png, s2_53_world_map_right.png, s2_54_change_world.png |
| Pause | Pause button in match | Resume, reload, exit, toggles | s2_56_pause.png |
| Win screen | Win a level | Ribbon, stars, accuracy, reward, shop/replay/continue | s2_57_win_anim.png, s2_58_win_screen.png |
| Level 2 HUD | Level 2 | Arrow selector with fire stack | s2_60_level2_start.png, s2_61_fire_arrow.png |
| Ground melee enemy | Level 2 | Swordsman running in from the right on the ground | s3_01_melee_swordsman_level2.png |
| Arrow selector with three stacks | Level 2 with bought freeze arrows | Normal, fire stack, freeze stack | s3_02_arrow_selector_level2.png |
| Level 2 win screen | Win level 2 | 3 stars, Perfect, 86 percent, ~100 coins, double-reward ad sign | s3_03_level2_win_3stars.png |
| Armoured archers | Level 3 | Two helmeted archers at once | s3_04_level3_helmeted_archers.png |

## Session log

- **2026-12-22, session 0 (setup):** installed on the Medium_Phone emulator. The game runs in landscape (2400x1080) under Android's 16 KB page-size compatibility mode, with no visible problems. On first launch it goes straight to the main menu, which shows a tutorial prompt.
- **2026-12-22, session 1:** reached level 1 only, lost it 4 times (tutorial level is hard with blind adb aiming; the fourth enemy sits on a high far platform). Ads: 4 full-screen forced interstitials after defeats/leaving, 1 opt-in rewarded ad (accidental tap; paid 200 coins). Blocker: the final forced ad ended up on the app-store page; closing it was denied by the permissions classifier, so the game is NOT on its main menu (a store page overlays the ad). Not covered: the three character buttons, hamburger menu, star mode, 2 Players, world map, pause screen, win screen, chests, daily rewards. Key screenshots: s1_01, s1_12, s1_14, s1_15, s1_25, s1_29, s1_31 in docs/replica-test/screenshots/.
- **2026-12-22, session 2:** covered the whole main menu (hamburger, mail, 3 character buttons, chest, Crystals store with daily reward, VIP, Pets, Endless unlock and hub, battle pass, 2 Players setup, world map). Won level 1 (3 stars, attempt 4 after buying cheap gear); lost level 1 three times and level 2 once (left via Exit). Ads: 3 forced interstitials (after leaving 2 Players, after leaving the shop, after pressing home from the map) plus 1 opt-in rewarded (Endless unlock). Two Play Store escapes (the AppLovin test ad shows no X until its Google Play CTA is hit; used the authorised back / force-stop / relaunch). No real-money purchases. Remaining gaps: levels 2 to 5 (and any new enemy types, biomes, wind, shields), Classic endless play, Boss Fight and Hit the Target modes, a skill used in a match, the Thrower and Wizard in play, quests, the premium pass contents, Orcs Woods and later worlds, 2 Players match, shop skills and crafting after unlocking, more chest tiers.
- **2026-12-22, session 3:** calibrated aiming (see section 9: speed linear in drag, cap ~215 px, g ~2.25) and patched the aim tool for white dots and orange-platform player detection. Won level 1 (replay), level 2 (3 stars, after six defeats to the melee rusher; won by using freeze arrows bought for earned coins) and level 3 (3 stars, first try). Lost level 4 (opens with a swordsman, then more enemies) 5 times. Ads: about 8 forced interstitials (closed with the X after ~5 s), none on the map-to-Play path, 0 opt-in rewarded. No Play Store escapes. No real-money purchases. Also played one Endless Classic run (score 5, ~10 coins + 5 battle-pass tokens, a post-run bonus offer for a rewarded ad was declined) and left via a back button that triggered an AppLovin test ad with no close X, escaped by force-stopping and relaunching the game (not the Play Store). Remaining gaps: levels 4+, boss, new biomes (levels 1-3 all forest), skills used in a match, Boss Fight mode, 2 Players match.
- **2026-12-22, public research:** second-hand findings on later content are in public-research.md (not first-hand; confidence-tagged).
