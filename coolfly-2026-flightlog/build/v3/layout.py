"""Where everything sits on the world strip (1080 px wide, strip coordinates).

One aircraft (Dream ST with pilot) flies down the river from stop to stop. Each segment k goes from
STOPS[k-1] to STOPS[k] along WAYPOINTS[k]; points are the aircraft's centre. Coordinates were read
off the re-spaced strip (assets/work/v3_strip_respaced.png, build/v3/respace.py) with a 50/100 px grid.
"""
H_END = 28960                    # the finale cloud band ends here (build/v3/finale.py)
SLICE_H = 1810                   # background slices (16 x ~1.8k px, JPEG)

HERO_W = 196                     # hero sprite width
ALT = 80                         # shadow offset below the hero's centre (low flight, 5-10 m)

# segment k: waypoints from stop k-1 to stop k (both included). pauses: {point index: seconds}
# Every leg is about one phone screen (~1400-2400 strip px; build/v3/respace.py). The re-painted bands are
# desert 2270-2490, unicorn 6970-8420, insure 8890-10340, dte 15465-16865, park 17675-18825, forest 21540-22090,
# shanghai 23640-25090.
SEGMENTS = [
    dict(to="L01", pts=[(855, 790), (790, 905), (870, 1090), (900, 1250), (850, 1420), (680, 1525), (510, 1625),
                        (430, 1770), (455, 1950), (485, 2140), (470, 2240), (420, 2350), (360, 2450), (300, 2520),
                        (230, 2580), (120, 2750), (48, 2920), (45, 3070), (95, 3215), (225, 3310)]),   # CES deck
    dict(to="L02", pts=[(225, 3310), (330, 3480), (560, 3590), (820, 3710), (920, 3890), (900, 4110), (820, 4350),
                        (700, 4610), (560, 4850), (430, 5090), (360, 5330), (320, 5530), (290, 5690)]),  # 春晚 ice
    dict(to="L03", pts=[(290, 5690), (300, 5910), (440, 6110), (560, 6320), (520, 6570), (490, 6820), (505, 6920),
                        (570, 7030), (515, 7150), (470, 7240), (410, 7330), (350, 7470)]),             # 种子独角兽
    dict(to="L04", pts=[(350, 7470), (360, 7600), (445, 7710), (570, 7810), (640, 7900), (540, 8020), (520, 8110),
                        (510, 8210), (530, 8310), (560, 8400), (520, 8500), (460, 8600), (395, 8700), (355, 8800),
                        (335, 8900), (318, 9100), (327, 9300), (320, 9500), (295, 9700)]),                # 保险方案
    dict(to="L05", pts=[(295, 9700), (290, 9850), (305, 10000), (340, 10150), (430, 10290), (465, 10410), (480, 10630), (460, 10830),
                        (430, 11030)]),                                                               # EAA
    dict(to="L06", pts=[(430, 11030), (450, 11250), (380, 11510), (420, 11790), (480, 12010), (450, 12210), (450, 12420),
                        (530, 12630), (610, 12810), (645, 12990), (650, 13180)]),                       # launch
    dict(to="L07", pts=[(650, 13180), (640, 13390), (600, 13610), (620, 13850), (645, 14090), (700, 14330),
                        (845, 14525), (935, 14675), (1005, 14830), (995, 15010), (890, 15180)]),      # IFA basin
    dict(to="L08", pts=[(890, 15180), (830, 15340), (760, 15590), (600, 15870), (520, 16120), (480, 16370),
                        (430, 16620), (560, 16770), (690, 16870),
                        (775, 16920), (790, 17090), (795, 17240)]),                                   # 数贸会
    dict(to="L09", pts=[(795, 17240), (650, 17450), (600, 17640), (612, 17870), (615, 18220), (608, 18570), (590, 18870),
                        (585, 18990), (640, 19190), (710, 19310), (790, 19400)]),                     # robots
    dict(to="L10", pts=[(790, 19400), (640, 19620), (420, 19820), (230, 20030), (190, 20260), (290, 20500),
                        (420, 20700), (450, 20910), (440, 21100), (430, 21240)]),                      # Canada
    dict(to="L11", pts=[(430, 21240), (455, 21460), (495, 21720), (490, 22020),
                        (440, 22210), (450, 22410), (620, 22550), (790, 22620),
                        (790, 22620), (690, 22760), (620, 22790), (620, 22790), (520, 22970), (450, 23090),
                        (450, 23090), (330, 23190), (270, 23230)],
         pauses={6: 0.7, 9: 0.7, 12: 0.7}),                                                           # Maldives
    dict(to="L12", pts=[(270, 23230), (380, 23420), (560, 23580), (630, 23690), (720, 23870), (770, 24020), (690, 24220),
                        (710, 24440), (600, 24590), (400, 24690), (310, 24820), (360, 24960), (560, 25050),
                        (700, 25180), (750, 25300)]),                                                 # 进博会
    dict(to="S11", pts=[(750, 25300), (765, 25420), (735, 25540), (760, 25640), (735, 25740), (720, 25840),
                        (745, 25940), (800, 26040), (850, 26140), (820, 26250), (700, 26380), (600, 26470),
                        (560, 26560), (620, 26650), (820, 26860), (760, 27040), (650, 27160), (615, 27180)]),  # CES 2027
    # finale: tap 14 climbs out of the plaza into the sunset cloud sea, growing as it nears the camera, and is gone
    dict(to="FIN", pts=[(615, 27180), (608, 27300), (585, 27480), (556, 27700), (540, 27880)], speed=210),
]
START = (855, 790)               # hovering over the HQ helipad

# exhibition stands: static aircraft baked into the world (never flying)
STATICS = [
    dict(sprite="dreamst_empty", foot=(425, 3032), w=150),                 # CES round stand
    dict(sprite="dreamst_empty", foot=(700, 9905), w=104),                 # 保险方案: parked under the umbrella
    dict(sprite="dreamst_empty", foot=(264, 10984), w=112),                 # EAA white stand
    dict(sprite="dreamst_empty", foot=(585, 14887), w=108),                # IFA Berlin round stand
    dict(sprite="dreamst_empty", foot=(283, 17360), w=96),                 # 数贸会 hall, painted round stand
    dict(sprite="dreamst_empty", foot=(365, 25362), w=92, stand=(365, 25358, 62)),   # 进博会 hall floor
]

# stop pins (index, label, x, y = where the pin's tip touches the ground). They are overlay images that drop in when
# the aircraft arrives (build/v3/clay.py), so they can be redesigned without re-uploading the background slices.
TAGS = [
    ("01", "CES · 拉斯维加斯", 76, 2916),
    ("02", "春晚 · 哈尔滨", 730, 5584),
    ("03", "种子独角兽 · 杭州", 150, 7300),
    ("04", "保险方案 · 杭州", 190, 9560),
    ("05", "EAA · 奥什科什", 440, 10854),
    ("06", "全球发布会 · 杭州", 660, 12894),
    ("07", "IFA · 柏林", 370, 14734),
    ("08", "数贸会 · 杭州", 290, 17134),
    ("09", "珠海 · 东莞", 160, 19474),
    ("10", "全球交付", 800, 21164),
    ("11", "马尔代夫", 740, 22564),
    ("12", "进博会 · 上海", 330, 25305),
    ("→", "下一站 · CES 2027", 80, 27129),
]

# event cards: stop id -> top-left of the card image (stop cards are 962 px wide with their shadow)
CARDS = {
    "S01": (548, 2070),
    "L01": (118, 3565),
    "L02": (118, 5945),
    "L03": (118, 7760),
    "L04": (118, 9960),
    "L05": (118, 11285),
    "L06": (0, 13435),
    "L07": (0, 15435),
    "L08": (0, 17495),
    "L09": (0, 18630),               # above the stop: the Urban + robot fly below it
    "L10": (118, 21495),
    "L11": (118, 23485),
    "L12": (0, 25555),
    "S11": (30, 26340),
}
FINALE_Y = 28030                 # top of the finale sign, on the calm stretch of the cloud sea
