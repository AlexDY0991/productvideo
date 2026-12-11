"""Where everything sits on the world strip (1080 px wide, strip coordinates).

One aircraft (Dream ST with pilot) flies down the river from stop to stop. Each segment k goes from
STOPS[k-1] to STOPS[k] along WAYPOINTS[k]; points are the aircraft's centre. Coordinates were read
off the stitched strip (assets/work/v3_strip_full.png) with a 50/100 px grid.
"""
H_END = 21720                    # strip is cut here (the last tile's bottom edge is soft)
SLICE_H = 1810                   # background slices (12 x ~1.8k px, JPEG)

HERO_W = 196                     # hero sprite width
ALT = 80                         # shadow offset below the hero's centre (low flight, 5-10 m)

# segment k: waypoints from stop k-1 to stop k (both included). pauses: {point index: seconds}
SEGMENTS = [
    dict(to="L01", pts=[(855, 790), (790, 905), (870, 1090), (900, 1250), (850, 1420), (680, 1525), (510, 1625),
                        (430, 1770), (455, 1950), (520, 2150), (485, 2370), (500, 2580), (505, 2800), (525, 2945),
                        (477, 3195), (395, 3445), (340, 3695), (305, 3850), (230, 4030), (120, 4200), (48, 4370),
                        (45, 4520), (95, 4665), (225, 4760)]),                                    # CES deck
    dict(to="L02", pts=[(225, 4760), (330, 4930), (560, 5040), (820, 5160), (920, 5340), (900, 5560), (820, 5800),
                        (700, 6060), (560, 6300), (430, 6540), (360, 6780), (320, 6980), (290, 7140)]),  # 春晚 ice
    dict(to="L03", pts=[(290, 7140), (300, 7360), (440, 7560), (560, 7770), (520, 8020), (490, 8270), (450, 8500),
                        (410, 8750), (420, 9000), (465, 9220), (480, 9440), (460, 9640), (430, 9840)]),  # EAA
    dict(to="L04", pts=[(430, 9840), (450, 10060), (380, 10320), (420, 10600), (480, 10820), (450, 11020),
                        (450, 11230), (530, 11440), (610, 11620), (645, 11800), (650, 11990)]),        # launch
    dict(to="L05", pts=[(650, 11990), (640, 12200), (600, 12420), (620, 12660), (645, 12900), (700, 13140),
                        (845, 13335), (935, 13485), (1005, 13640), (995, 13820), (890, 13990)]),       # IFA basin
    dict(to="L06", pts=[(890, 13990), (830, 14150), (775, 14330), (790, 14500), (795, 14650)]),        # 数贸会
    dict(to="L07", pts=[(795, 14650), (650, 14860), (600, 15050), (585, 15250), (640, 15450), (710, 15570),
                        (790, 15660)]),                                                               # robots
    dict(to="L08", pts=[(790, 15660), (640, 15880), (420, 16080), (230, 16290), (190, 16520), (290, 16760),
                        (420, 16960), (450, 17170), (440, 17360), (430, 17500)]),                       # Canada
    dict(to="L09", pts=[(430, 17500), (455, 17720), (440, 17920), (450, 18120), (620, 18260), (790, 18330),
                        (790, 18330), (690, 18470), (620, 18500), (620, 18500), (520, 18680), (450, 18800),
                        (450, 18800), (330, 18900), (270, 18940)],
         pauses={6: 0.7, 9: 0.7, 12: 0.7}),                                                           # Maldives
    dict(to="L10", pts=[(270, 18940), (380, 19130), (560, 19290), (700, 19440), (750, 19560)]),        # 进博会
    dict(to="L11", pts=[(750, 19560), (765, 19680), (735, 19800), (690, 19895), (680, 19980), (600, 20040),
                        (500, 20110), (430, 20160)]),                                                 # HQ lawn
    dict(to="S11", pts=[(430, 20160), (530, 20250), (560, 20350), (610, 20430), (760, 20520), (620, 20730),
                        (575, 20880), (820, 21120), (760, 21300), (650, 21420), (615, 21440)]),         # CES 2027
]
START = (855, 790)               # hovering over the HQ helipad

# exhibition stands: static aircraft baked into the world (never flying)
STATICS = [
    dict(sprite="dreamst_empty", foot=(425, 4482), w=150),                 # CES round stand
    dict(sprite="dreamst_empty", foot=(264, 9794), w=112),                 # EAA white stand
    dict(sprite="dreamst_empty", foot=(585, 13697), w=108),                # IFA Berlin round stand
    dict(sprite="dreamst_empty", foot=(283, 14770), w=96),                 # 数贸会 hall, painted round stand
    dict(sprite="dreamst_empty", foot=(365, 19622), w=92, stand=(365, 19618, 62)),   # 进博会 hall floor
]

# stop tags baked into the world (index, label, x, y = top-left)
TAGS = [
    ("01", "CES · 拉斯维加斯", 36, 4262),
    ("02", "春晚 · 哈尔滨", 690, 6930),
    ("03", "EAA · 奥什科什", 400, 9560),
    ("04", "全球发布会 · 杭州", 620, 11600),
    ("05", "IFA · 柏林", 330, 13440),
    ("06", "数贸会 · 杭州", 250, 14440),
    ("07", "珠海 · 东莞", 120, 15630),
    ("08", "加拿大", 760, 17320),
    ("09", "马尔代夫", 700, 18170),
    ("10", "进博会 · 上海", 200, 19700),
    ("11", "总部 · 杭州", 610, 20190),
    ("→", "下一站 · CES 2027", 40, 21285),
]

# event cards: stop id -> top-left of the card image (stop cards are 962 px wide with their shadow)
CARDS = {
    "S01": (548, 2300),
    "L01": (118, 5015),
    "L02": (118, 7395),
    "L03": (118, 10095),
    "L04": (0, 12245),
    "L05": (0, 14245),
    "L06": (0, 13880),
    "L07": (0, 14890),
    "L08": (118, 17755),
    "L09": (118, 19195),
    "L10": (0, 18790),
    "L11": (118, 19390),
    "S11": (30, 20600),
}
