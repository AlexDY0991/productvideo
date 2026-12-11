"""Where everything sits on the world strip (1080 px wide, strip coordinates).

One aircraft (Dream ST with pilot) flies down the river from stop to stop. Each segment k goes from
STOPS[k-1] to STOPS[k] along WAYPOINTS[k]; points are the aircraft's centre. Coordinates were read
off the re-spaced strip (assets/work/v3_strip_respaced.png, build/v3/respace.py) with a 50/100 px grid.
"""
H_END = 28040                    # the finale cloud band ends here (build/v3/finale.py)
SLICE_H = 1810                   # background slices (16 x ~1.8k px, JPEG)

HERO_W = 196                     # hero sprite width
ALT = 80                         # shadow offset below the hero's centre (low flight, 5-10 m)

# segment k: waypoints from stop k-1 to stop k (both included). pauses: {point index: seconds}
# Every leg is about one phone screen (~2100 strip px; build/v3/respace.py). The re-painted bands are
# desert 2270-2490, farm 7200-7320, dte 12495-13895, park 14705-15855, forest 18570-19120,
# shanghai 20670-22120, campus 22615-24065, lake 24785-25585.
SEGMENTS = [
    dict(to="L01", pts=[(855, 790), (790, 905), (870, 1090), (900, 1250), (850, 1420), (680, 1525), (510, 1625),
                        (430, 1770), (455, 1950), (485, 2140), (470, 2240), (420, 2350), (360, 2450), (300, 2520),
                        (230, 2580), (120, 2750), (48, 2920), (45, 3070), (95, 3215), (225, 3310)]),   # CES deck
    dict(to="L02", pts=[(225, 3310), (330, 3480), (560, 3590), (820, 3710), (920, 3890), (900, 4110), (820, 4350),
                        (700, 4610), (560, 4850), (430, 5090), (360, 5330), (320, 5530), (290, 5690)]),  # 春晚 ice
    dict(to="L03", pts=[(290, 5690), (300, 5910), (440, 6110), (560, 6320), (520, 6570), (490, 6820), (450, 7050),
                        (465, 7440), (480, 7660), (460, 7860), (430, 8060)]),                         # EAA
    dict(to="L04", pts=[(430, 8060), (450, 8280), (380, 8540), (420, 8820), (480, 9040), (450, 9240), (450, 9450),
                        (530, 9660), (610, 9840), (645, 10020), (650, 10210)]),                       # launch
    dict(to="L05", pts=[(650, 10210), (640, 10420), (600, 10640), (620, 10880), (645, 11120), (700, 11360),
                        (845, 11555), (935, 11705), (1005, 11860), (995, 12040), (890, 12210)]),      # IFA basin
    dict(to="L06", pts=[(890, 12210), (830, 12370), (760, 12620), (600, 12900), (520, 13150), (480, 13400),
                        (430, 13650), (560, 13800), (690, 13900),
                        (775, 13950), (790, 14120), (795, 14270)]),                                   # 数贸会
    dict(to="L07", pts=[(795, 14270), (650, 14480), (600, 14670), (612, 14900), (615, 15250), (608, 15600), (590, 15900),
                        (585, 16020), (640, 16220), (710, 16340), (790, 16430)]),                     # robots
    dict(to="L08", pts=[(790, 16430), (640, 16650), (420, 16850), (230, 17060), (190, 17290), (290, 17530),
                        (420, 17730), (450, 17940), (440, 18130), (430, 18270)]),                      # Canada
    dict(to="L09", pts=[(430, 18270), (455, 18490), (495, 18750), (490, 19050),
                        (440, 19240), (450, 19440), (620, 19580), (790, 19650),
                        (790, 19650), (690, 19790), (620, 19820), (620, 19820), (520, 20000), (450, 20120),
                        (450, 20120), (330, 20220), (270, 20260)],
         pauses={6: 0.7, 9: 0.7, 12: 0.7}),                                                           # Maldives
    dict(to="L10", pts=[(270, 20260), (380, 20450), (560, 20610), (630, 20720), (720, 20900), (770, 21050), (690, 21250),
                        (710, 21470), (600, 21620), (400, 21720), (310, 21850), (360, 21990), (560, 22080),
                        (700, 22210), (750, 22330)]),                                                 # 进博会
    dict(to="L11", pts=[(750, 22330), (765, 22450), (735, 22570), (680, 22700), (540, 22800), (380, 22900), (240, 23020),
                        (250, 23130), (400, 23210), (570, 23300), (680, 23420), (780, 23560), (690, 23710),
                        (510, 23810), (470, 23920), (560, 24020),
                        (500, 24130), (430, 24180)]),                                                 # HQ lawn
    dict(to="S11", pts=[(430, 24180), (530, 24270), (560, 24370), (610, 24450), (760, 24540), (620, 24750),
                        (520, 24880), (360, 25050), (320, 25250), (380, 25450), (500, 25600),
                        (575, 25700), (820, 25940), (760, 26120), (650, 26240), (615, 26260)]),       # CES 2027
    # finale: tap 13 climbs out of the plaza into the sunset cloud sea, growing as it nears the camera, and is gone
    dict(to="FIN", pts=[(615, 26260), (608, 26380), (585, 26560), (556, 26780), (540, 26960)], speed=210),
]
START = (855, 790)               # hovering over the HQ helipad

# exhibition stands: static aircraft baked into the world (never flying)
STATICS = [
    dict(sprite="dreamst_empty", foot=(425, 3032), w=150),                 # CES round stand
    dict(sprite="dreamst_empty", foot=(264, 8014), w=112),                 # EAA white stand
    dict(sprite="dreamst_empty", foot=(585, 11917), w=108),                # IFA Berlin round stand
    dict(sprite="dreamst_empty", foot=(283, 14390), w=96),                 # 数贸会 hall, painted round stand
    dict(sprite="dreamst_empty", foot=(365, 22392), w=92, stand=(365, 22388, 62)),   # 进博会 hall floor
]

# stop pins (index, label, x, y = where the pin's tip touches the ground). They are overlay images that drop in when
# the aircraft arrives (build/v3/clay.py), so they can be redesigned without re-uploading the background slices.
TAGS = [
    ("01", "CES · 拉斯维加斯", 76, 2916),
    ("02", "春晚 · 哈尔滨", 730, 5584),
    ("03", "EAA · 奥什科什", 440, 7884),
    ("04", "全球发布会 · 杭州", 660, 9924),
    ("05", "IFA · 柏林", 370, 11764),
    ("06", "数贸会 · 杭州", 290, 14164),
    ("07", "珠海 · 东莞", 160, 16504),
    ("08", "加拿大", 800, 18194),
    ("09", "马尔代夫", 740, 19594),
    ("10", "进博会 · 上海", 330, 22335),
    ("11", "总部 · 杭州", 725, 24295),
    ("→", "下一站 · CES 2027", 80, 26209),
]

# event cards: stop id -> top-left of the card image (stop cards are 962 px wide with their shadow)
CARDS = {
    "S01": (548, 2070),
    "L01": (118, 3565),
    "L02": (118, 5945),
    "L03": (118, 8315),
    "L04": (0, 10465),
    "L05": (0, 12465),
    "L06": (0, 14525),
    "L07": (0, 15660),               # above the stop: the Urban + robot fly below it
    "L08": (118, 18525),
    "L09": (118, 20515),
    "L10": (0, 22585),
    "L11": (118, 23410),             # above the stop: sparkles on the lawn
    "S11": (30, 25420),
}
FINALE_Y = 27110                 # top of the finale sign, on the calm stretch of the cloud sea
