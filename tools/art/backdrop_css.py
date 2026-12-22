"""Stylesheet for the animated backdrops (shared by the board builder and preview_maps.py)."""
CSS = """.an{animation-iteration-count:infinite;animation-timing-function:ease-in-out;animation-direction:alternate;animation-fill-mode:both}
.spin,.tick,.fall,.glide,.march{animation-direction:normal;animation-timing-function:linear}
.spin{animation-name:spin}
.tick{animation-name:spin;animation-timing-function:steps(60)}
.an.rev{animation-direction:reverse}
.bob{animation-name:bob}.wave{animation-name:wave}.drift{animation-name:drift}.glide{animation-name:glide}
.sway{animation-name:sway}.swing{animation-name:swing}.flag{animation-name:flag}.flutter{animation-name:flutter}.sweep{animation-name:sweep}
.twinkle{animation-name:twinkle}.pulse{animation-name:pulse}.fall{animation-name:fall}.march{animation-name:march}
@keyframes spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes bob{from{transform:translateY(0)}to{transform:translateY(-12px)}}
@keyframes wave{from{transform:translateX(-26px)}to{transform:translateX(26px)}}
@keyframes drift{from{transform:translateX(-60px)}to{transform:translateX(60px)}}
@keyframes glide{from{transform:translateX(-300px)}to{transform:translateX(2300px)}}
@keyframes sway{from{transform:rotate(-3deg)}to{transform:rotate(3deg)}}
@keyframes swing{from{transform:rotate(-9deg)}to{transform:rotate(9deg)}}
@keyframes flag{from{transform:rotate(-10deg)}to{transform:rotate(10deg)}}
@keyframes flutter{from{transform:rotate(-1.2deg)}to{transform:rotate(1.2deg)}}
@keyframes sweep{from{transform:rotate(-6deg)}to{transform:rotate(6deg)}}
@keyframes twinkle{from{opacity:.25}to{opacity:1}}
@keyframes pulse{from{opacity:.5}to{opacity:1}}
@keyframes fall{from{transform:translateY(0)}to{transform:translateY(1080px)}}
@keyframes march{from{stroke-dashoffset:0}to{stroke-dashoffset:-18px}}
@media (prefers-reduced-motion: reduce){.an{animation:none}}
.still .an{animation:none}"""
