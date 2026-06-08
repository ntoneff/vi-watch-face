#!/usr/bin/env python3
"""Generate watchface.xml for the VI watch face (v3).

Outer ring: 16 curved "hour sections" (8 on the right arc, 8 on the left arc, with
gaps at top & bottom). Each section is a rounded capsule housing that hour's 30-min
chunk circles (2 normally; 1 for the 07:00 and 22:00 hours). Chunk colour is
time-driven and mutually exclusive (exactly one drawn -> no halo):
  past=#24496b  current=#e8a33c  future=#5b9bd5   capsule=#0f1d30
Centre: block countdown, digital time, date, month progress bar, HR/STEPS/BATT.
Ambient = time + current chunk only. All names verified against the WFF v1 XSD.
Run:  python3 scripts/gen_watchface.py
"""
import math
import os

# ---- VI tokens -----------------------------------------------------------
NAVY, CAPSULE, PAST, CURRENT, FUTURE = "#0a1628", "#17293f", "#24496b", "#e8a33c", "#5b9bd5"
TEXT, MUTED, DIM, CYAN_BRIGHT, GREEN = "#c8dce8", "#7a94a8", "#5a7a90", "#7ec8e3", "#3ddc84"
TRACK = "#1b3350"
GREY = "#97a0a8"   # neutral grey for the battery icon

# ---- canvas / geometry ---------------------------------------------------
W = H = 450
CX = CY = 225.0
DAY_START, CHUNK = 7 * 60 + 30, 30      # 07:30, 30-min blocks
RING_R = 203.0          # capsule + dot centreline radius (fat capsule still clears
                        # the rim: outer edge ~216 < 219 device radius)
DOT = 16                # chunk circle diameter; floats inside the capsule (~5px margin)
LABEL_R = 177.0         # hour-label radius (snug just inside the fatter sections)
SEC = 360.0 / 16        # 22.5 deg per section, spread evenly around the full circle
DOT_OFF = 4.2           # +/- degrees for the two chunk slots within a section
CAP_HS = 6.0            # capsule half-span; with the round caps this leaves a clear
                        # ~3 deg gap between sections (no overlap)
ARC_TH = 26             # capsule thickness (fat; circles sit inside with margin)
TOP = -90               # 12 o'clock in math-screen degrees

NOW = "[HOUR_0_23]*60+[MINUTE]"

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def polar(angle_deg, r):
    a = math.radians(angle_deg)
    return CX + r * math.cos(a), CY + r * math.sin(a)

def dot(name, angle, color, alpha_attr, alpha_expr):
    px, py = polar(angle, RING_R)
    x, y = round(px - DOT / 2), round(py - DOT / 2)
    return ('      <PartDraw name="%s" x="%d" y="%d" width="%d" height="%d" alpha="%d">\n'
            '        <Ellipse x="0" y="0" width="%d" height="%d"><Fill color="%s"/></Ellipse>\n'
            '        <Transform target="alpha" value="%s"/>\n'
            '      </PartDraw>') % (name, x, y, DOT, DOT, alpha_attr, DOT, DOT, color, esc(alpha_expr))

def arc(center_math, hs, color):
    # Arc angles use 0 = 12 o'clock, so add 90 to the math-screen angle.
    s, e = center_math - hs + 90, center_math + hs + 90
    return ('        <Arc centerX="225" centerY="225" width="%d" height="%d" '
            'startAngle="%.2f" endAngle="%.2f" direction="CLOCKWISE">'
            '<Stroke color="%s" thickness="%d" cap="ROUND"/></Arc>') % (
            2 * RING_R, 2 * RING_R, s, e, color, ARC_TH)

def label(h12, lx, ly, idx):
    return ('      <PartText name="hl%d" x="%d" y="%d" width="34" height="20">\n'
            '        <Text align="CENTER"><Font family="rajdhani_medium" size="16" color="%s">%d</Font></Text>\n'
            '      </PartText>') % (idx, round(lx - 17), round(ly - 10), DIM, h12)

def sections():
    """(hour24, center_angle_math) for 16 equal sections around the full circle.
    A seam sits at the top (and bottom), so they read as 8 right + 8 left."""
    start = -90 + SEC / 2                       # first section just clockwise of 12 o'clock
    return [(7 + g, start + SEC * g) for g in range(16)]   # hours 7..22 clockwise

def ring():
    caps, fut, cur, pst, labs = [], [], [], [], []
    for idx, (h, center) in enumerate(sections()):
        slot1, slot2 = center - DOT_OFF, center + DOT_OFF   # two equal slots per section
        if h == 7:
            blocks = [(0, slot1)]          # only 07:30 -> slot 1
        elif h == 22:
            blocks = [(29, slot1)]         # only 22:00 -> slot 1
        else:
            blocks = [(2 * (h - 7) - 1, slot1),   # :00 chunk -> slot 1
                      (2 * (h - 7), slot2)]       # :30 chunk -> slot 2
        caps.append(arc(center, CAP_HS, CAPSULE))   # every capsule the same size
        for i, ang in blocks:
            bs = DAY_START + CHUNK * i
            be = bs + CHUNK
            fut.append(dot("f%d" % i, ang, FUTURE, 0, "(%s) < %d ? 255 : 0" % (NOW, bs)))
            cur.append(dot("c%d" % i, ang, CURRENT, 0,
                           "((%s) >= %d) && ((%s) < %d) ? 255 : 0" % (NOW, bs, NOW, be)))
            pst.append(dot("p%d" % i, ang, PAST, 0, "(%s) >= %d ? 255 : 0" % (NOW, be)))
        lx, ly = polar(center, LABEL_R)
        labs.append(label(h % 12 or 12, lx, ly, idx))
    amb = '      <Variant mode="AMBIENT" target="alpha" value="0"/>\n'
    def grp(name, body, amb_alpha=None):
        # amb_alpha: None = shown at full in ambient; 0 = hidden; N = shown dimmed
        v = ('      <Variant mode="AMBIENT" target="alpha" value="%d"/>\n' % amb_alpha) if amb_alpha is not None else ""
        return ('    <Group name="%s" x="0" y="0" width="450" height="450">\n%s%s\n    </Group>') % (name, v, "\n".join(body))
    capsules = ('    <PartDraw name="capsules" x="0" y="0" width="450" height="450" alpha="255">\n%s\n%s    </PartDraw>'
                ) % ("\n".join(caps), amb)
    return "\n".join([capsules,
                      grp("ring_future", fut, 150),   # remaining focus blocks: dimmed cyan in AOD
                      grp("ring_past", pst, 0),
                      grp("ring_current", cur),       # current block: full (orange) in AOD
                      grp("hour_labels", labs, 0)])

def stat(name, cx, lbl, value_inner, color):
    return (
        '      <PartText name="%s_l" x="%d" y="298" width="100" height="18">\n'
        '        <Text align="CENTER"><Font family="rajdhani_medium" size="15" color="%s">%s</Font></Text>\n'
        '      </PartText>\n'
        '      <PartText name="%s_v" x="%d" y="312" width="100" height="40">\n'
        '        <Text align="CENTER"><Font family="rajdhani_semibold" size="28" color="%s"><Template>%s</Template></Font></Text>\n'
        '      </PartText>') % (name, cx - 50, DIM, lbl, name, cx - 50, color, value_inner)

def square_rect(name, x, y, size, color, alpha_expr):
    return ('      <PartDraw name="%s" x="%d" y="%d" width="%d" height="%d" alpha="255">\n'
            '        <Rectangle x="0" y="0" width="%d" height="%d"><Fill color="%s"/></Rectangle>\n'
            '        <Transform target="alpha" value="%s"/>\n'
            '      </PartDraw>') % (name, x, y, size, size, size, size, color, esc(alpha_expr))

MONS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

def month_label(name, x, y, w, color, alpha, text):
    return ('      <PartText name="%s" x="%d" y="%d" width="%d" height="16" alpha="255">\n'
            '        <Transform target="alpha" value="%s"/>\n'
            '        <Text align="CENTER"><Font family="rajdhani_medium" size="16" color="%s">%s</Font></Text>\n'
            '      </PartText>') % (name, x, y, w, esc(alpha), color, text)

def months_strip(y1, y2):
    """JAN..DEC in two rows of six: past months cyan, current bright, future dim grey."""
    MPITCH, MW = 38.0, 34
    cx0 = 225 - 5 * MPITCH / 2     # centre 6 items per row
    out = []
    for row, ys in ((range(1, 7), y1), (range(7, 13), y2)):
        for col, m in enumerate(row):
            x = round(cx0 + col * MPITCH - MW / 2)
            lbl = MONS[m - 1]
            out.append(month_label("mo%dp" % m, x, ys, MW, FUTURE, "%d < [MONTH] ? 255 : 0" % m, lbl))   # past
            out.append(month_label("mo%dc" % m, x, ys, MW, TEXT,   "%d == [MONTH] ? 255 : 0" % m, lbl))  # current
            out.append(month_label("mo%df" % m, x, ys, MW, DIM,    "%d > [MONTH] ? 255 : 0" % m, lbl))   # future
    return "\n".join(out)

def arc_seg(name, theta, hw, r, th, color, alpha_expr):
    """A small curved day-segment centred at polar angle theta (0=right,90=down,
    180=left,270=top), half-width hw degrees, at radius r, thickness th."""
    d = int(2 * r)
    s = (((theta - hw) + 90) % 360 + 360) % 360   # Arc angles: 0=12 o'clock
    e = (((theta + hw) + 90) % 360 + 360) % 360
    return ('      <PartDraw name="%s" x="0" y="0" width="450" height="450" alpha="255">\n'
            '        <Arc centerX="225" centerY="225" width="%d" height="%d" startAngle="%.2f" endAngle="%.2f" direction="CLOCKWISE"><Stroke color="%s" thickness="%d" cap="BUTT"/></Arc>\n'
            '        <Transform target="alpha" value="%s"/>\n'
            '      </PartDraw>') % (name, d, d, s, e, color, th, esc(alpha_expr))

def num_at(name, x, y, day, color, alpha_expr):
    return ('      <PartText name="%s" x="%d" y="%d" width="34" height="26" alpha="255">\n'
            '        <Transform target="alpha" value="%s"/>\n'
            '        <Text align="CENTER"><Font family="rajdhani_semibold" size="18" color="%s">%d</Font></Text>\n'
            '      </PartText>') % (name, x, y, esc(alpha_expr), color, day)

def calendar():
    """Weekday name above the clock; the month's days as a curved arc of segments
    over the top (inside the hour-number ring), blue weekday / green weekend,
    past+today bright / future dim; today's date number just inside that segment;
    and the months-of-year strip below. Weekday derived live from [DAY_OF_WEEK]/[DAY]."""
    N = 31
    DAY_R, DAY_TH, HW = 152.0, 9, 2.2     # day-arc radius / thickness / segment half-width
    NUM_R = 131.0                          # today's number sits just inside the arc
    SPAN = 165.0                           # arc span over the top
    STEP = SPAN / (N - 1)
    A0 = 270 - SPAN / 2                    # first day (polar: 270=top)
    YWEEKDAY, YMONTH1, YMONTH2 = 190, 293, 311
    TODAY_WE = "([DAY_OF_WEEK] == 1) || ([DAY_OF_WEEK] == 7)"
    p = []

    def text_el(name, y, w, color, alpha, font, size, body):
        return ('      <PartText name="%s" x="0" y="%d" width="%d" height="26" alpha="255">\n'
                '        <Transform target="alpha" value="%s"/>\n'
                '        <Text align="CENTER"><Font family="%s" size="%d" color="%s">%s</Font></Text>\n'
                '      </PartText>') % (name, y, w, esc(alpha), font, size, color, body)

    # Full weekday name above the clock (green weekend / blue weekday)
    wkday = '<Template>%s<Parameter expression="[DAY_OF_WEEK_F]"/></Template>'
    p.append(text_el("wd_we", YWEEKDAY, 450, GREEN,  "(%s) ? 255 : 0" % TODAY_WE, "rajdhani_medium", 24, wkday))
    p.append(text_el("wd_wk", YWEEKDAY, 450, FUTURE, "(%s) ? 0 : 255" % TODAY_WE, "rajdhani_medium", 24, wkday))

    # Day arc + today's date number (one pre-positioned number per day, shown only if today)
    segs, nums = [], []
    for i in range(N):
        D = i + 1
        theta = A0 + i * STEP
        wd = "((([DAY_OF_WEEK] - 1 + %d - [DAY]) %% 7) + 7) %% 7" % D   # 0=Sun .. 6=Sat
        weekend = "((%s == 0) || (%s == 6))" % (wd, wd)
        exists = "%d <= [DAYS_IN_MONTH]" % D
        grade = "(%d <= [DAY]) ? 255 : 70" % D                         # past+today bright, future dim
        a_wk = "(%s) && !(%s) ? (%s) : 0" % (exists, weekend, grade)
        a_we = "(%s) && (%s) ? (%s) : 0" % (exists, weekend, grade)
        segs.append(arc_seg("dw%d" % D, theta, HW, DAY_R, DAY_TH, FUTURE, a_wk))   # weekday -> blue
        segs.append(arc_seg("de%d" % D, theta, HW, DAY_R, DAY_TH, GREEN, a_we))    # weekend -> green
        nx, ny = polar(theta, NUM_R)
        nx, ny = round(nx - 17), round(ny - 13)
        # today's number, coloured to match its segment (green weekend / blue weekday)
        nums.append(num_at("dng%d" % D, nx, ny, D, GREEN,
                           "(%s) && (%d == [DAY]) && (%s) ? 255 : 0" % (exists, D, weekend)))
        nums.append(num_at("dnb%d" % D, nx, ny, D, FUTURE,
                           "(%s) && (%d == [DAY]) && !(%s) ? 255 : 0" % (exists, D, weekend)))
    p.append("\n".join(segs))
    p.append("\n".join(nums))

    # Months of the year (two rows of six)
    p.append(months_strip(YMONTH1, YMONTH2))
    return "\n".join(p)

def sleep_complication(slot_id, provider, x, y, w, h, icon_color, text_color):
    """Sleep score: complication supplies only the TEXT value; the icon is OUR own
    bundled moon (res/drawable/ic_moon) so it renders everywhere, not just on the
    watch. defaultSystemProvider=STEP_COUNT keeps it populated on the emulator."""
    iy = (h - 22) // 2
    return ('    <ComplicationSlot slotId="%d" name="sleep" x="%d" y="%d" width="%d" height="%d" supportedTypes="SHORT_TEXT EMPTY">\n'
            '      <Variant mode="AMBIENT" target="alpha" value="0"/>\n'
            '      <DefaultProviderPolicy defaultSystemProvider="STEP_COUNT" defaultSystemProviderType="SHORT_TEXT" primaryProvider="%s" primaryProviderType="SHORT_TEXT"/>\n'
            '      <BoundingBox x="0" y="0" width="%d" height="%d"/>\n'
            '      <Complication type="SHORT_TEXT">\n'
            '        <PartImage x="0" y="%d" width="22" height="22" tintColor="%s"><Image resource="ic_moon"/></PartImage>\n'
            '        <PartText x="26" y="2" width="%d" height="%d">\n'
            '          <Text align="START" ellipsis="TRUE"><Font family="rajdhani_semibold" size="20" color="%s"><Template><![CDATA[%%s]]><Parameter expression="[COMPLICATION.TEXT]"/></Template></Font></Text>\n'
            '        </PartText>\n'
            '      </Complication>\n'
            '    </ComplicationSlot>') % (slot_id, x, y, w, h, provider, w, h, iy, icon_color, w - 30, h, text_color)

def build():
    p = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Generated by scripts/gen_watchface.py - do not edit by hand. -->',
         '<WatchFace width="%d" height="%d" clipShape="CIRCLE">' % (W, H),
         '  <Metadata key="CLOCK_TYPE" value="DIGITAL"/>',
         '  <Metadata key="PREVIEW_TIME" value="10:08:32"/>',
         '  <Scene backgroundColor="#000000">']
    p.append('''    <PartDraw name="bg_disc" x="0" y="0" width="450" height="450" alpha="255">
      <Ellipse x="0" y="0" width="450" height="450"><Fill color="%s"/></Ellipse>
      <Variant mode="AMBIENT" target="alpha" value="0"/>
    </PartDraw>''' % NAVY)
    # Circular SEGMENT panel under the months: a filled disc (radius 167, ~10px
    # padding inside the hour-number ring at 177) with everything above the chord
    # (y=336) painted back to the bg, so only the segment below the chord remains.
    # Drawn early so all content sits on top.
    p.append('''    <PartDraw name="segment_panel" x="0" y="0" width="450" height="450" alpha="255">
      <Ellipse x="58" y="53" width="334" height="334"><Fill color="#000000"/></Ellipse>
      <Rectangle x="0" y="0" width="450" height="331"><Fill color="%s"/></Rectangle>
      <Variant mode="AMBIENT" target="alpha" value="0"/>
    </PartDraw>''' % NAVY)
    p.append('    <!-- Hour sections (8 right, 8 left), each housing its 30-min chunks -->')
    p.append(ring())
    p.append('''    <DigitalClock x="0" y="0" width="450" height="450">
      <TimeText format="hh:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER" x="0" y="193" width="450" height="124" alpha="255">
        <Variant mode="AMBIENT" target="alpha" value="0"/>
        <Font family="rajdhani_semibold" size="102" color="%s"/>
      </TimeText>
      <TimeText format="hh:mm" hourFormat="SYNC_TO_DEVICE" align="CENTER" x="0" y="193" width="450" height="124" alpha="0">
        <Variant mode="AMBIENT" target="alpha" value="255"/>
        <Font family="rajdhani_light" size="102" color="%s"/>
      </TimeText>
    </DigitalClock>''' % (TEXT, TEXT))
    info = ['    <Group name="info" x="0" y="0" width="450" height="450">',
            '      <Variant mode="AMBIENT" target="alpha" value="0"/>']
    info.append(calendar())

    # --- Cluster of 3 equal radial dials in the upper-middle (inside the day arc):
    #     steps (left) | countdown (centre, raised) | battery (right) ---
    DSIDE, DCD = 50, 76          # side dials (steps/battery) / countdown dial (50% larger)
    CYC, CYS = 142, 167          # countdown centre y (raised) / steps & battery y (flanking)
    cd_end = esc("(1800 - (([MINUTE] % 30) * 60 + [SECOND])) / 5")
    step_end = esc("([STEP_PERCENT] > 100 ? 100 : [STEP_PERCENT]) * 3.6")
    batt_end = "[BATTERY_PERCENT] * 3.6"

    def dial(name, cx, cy, d, fill, end_expr, centre, th=5, cap="ROUND"):
        return (f'      <PartDraw name="{name}_track" x="0" y="0" width="450" height="450" alpha="255">\n'
                f'        <Arc centerX="{cx}" centerY="{cy}" width="{d}" height="{d}" startAngle="0" endAngle="360" direction="CLOCKWISE"><Stroke color="{TRACK}" thickness="{th}" cap="{cap}"/></Arc>\n'
                f'      </PartDraw>\n'
                f'      <PartDraw name="{name}_fill" x="0" y="0" width="450" height="450" alpha="255">\n'
                f'        <Arc centerX="{cx}" centerY="{cy}" width="{d}" height="{d}" startAngle="0" endAngle="360" direction="CLOCKWISE"><Stroke color="{fill}" thickness="{th}" cap="{cap}"/><Transform target="endAngle" value="{end_expr}"/></Arc>\n'
                f'      </PartDraw>\n{centre}')

    def dial_num(name, cx, cy, value_inner, size, color, suffix="", suffix_size=18, family="rajdhani_semibold"):
        suf = f'<Font family="{family}" size="{suffix_size}" color="{color}">{suffix}</Font>' if suffix else ""
        return (f'      <PartText name="{name}" x="{cx - 36}" y="{cy - 25}" width="72" height="50" alpha="255">\n'
                f'        <Text align="CENTER"><Font family="{family}" size="{size}" color="{color}"><Template>{value_inner}</Template></Font>{suf}</Text>\n'
                f'      </PartText>')

    bx = 299   # battery dial centre x
    batt_icon = (f'      <PartImage name="batt_icon" x="{bx - 13}" y="{CYS - 13}" width="26" height="26" tintColor="{FUTURE}"><Image resource="ic_bolt"/></PartImage>')

    info.append(dial("step", 151, CYS, DSIDE, FUTURE, step_end,
                     dial_num("step_num", 151, CYS, '%.1fk<Parameter expression="[STEP_COUNT] / 1000"/>', 19, TEXT)))
    # seconds remaining in the current 30-min block, ## under the minutes (true MM:SS)
    cd_lbl = ('      <PartText name="cd_lbl" x="195" y="148" width="60" height="16" alpha="255">\n'
              '        <Text align="CENTER"><Font family="rajdhani_medium" size="12" color="' + MUTED + '">min left</Font></Text>\n'
              '      </PartText>')
    cd_min = '%d<Parameter expression="30 - [MINUTE] % 30"/>'
    info.append(dial("cd", 225, CYC, DCD, CURRENT, cd_end,
                     dial_num("cd_num", 225, CYC - 5, cd_min, 38, CURRENT, family="rajdhani_bold") + "\n" + cd_lbl, th=11, cap="BUTT"))
    info.append(dial("batt", bx, CYS, DSIDE, FUTURE, batt_end, batt_icon))

    # HR on the segment panel: our own heart icon + live [HEART_RATE] (no complication).
    info.append('      <PartImage name="hr_icon" x="158" y="346" width="22" height="22" tintColor="%s"><Image resource="ic_heart"/></PartImage>' % FUTURE)
    info.append('      <PartText name="hr_val" x="184" y="342" width="46" height="30">\n'
                '        <Text align="START"><Font family="rajdhani_semibold" size="20" color="%s"><Template>%%d<Parameter expression="[HEART_RATE]"/></Template></Font></Text>\n'
                '      </PartText>' % TEXT)
    info.append('    </Group>')
    p.append("\n".join(info))

    # Sleep score: complication for the value, paired with OUR moon icon.
    # ComplicationSlot must be a direct Scene child (not allowed inside a Group).
    SH = "com.samsung.android.wear.shealth/com.samsung.android.wear.shealth.complications"
    sleep_prov = SH + ".sleep.SleepComplicationProviderService"
    p.append(sleep_complication(2, sleep_prov, 210, 341, 110, 28, CYAN_BRIGHT, TEXT))

    p.append('  </Scene>')
    p.append('</WatchFace>')
    return "\n".join(p) + "\n"

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "..", "watchface", "src", "main", "res", "raw", "watchface.xml")
    with open(out, "w") as f:
        f.write(build())
    print("wrote", os.path.relpath(out))
